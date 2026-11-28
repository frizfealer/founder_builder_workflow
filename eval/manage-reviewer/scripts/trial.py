#!/usr/bin/env python3
"""One trial of the manager's reviewer on every case in eval/manage-reviewer/cases/.

Usage (from the repo root):
  trial.py prepare <label>          build each case's work in a worktree of its own under
                                    build/review/<label>/, and write the reviewer's brief
                                    for each case to results/<label>/<case>/brief.md
  trial.py brief <label> <case>     print one case's brief (prepare writes the same text)
  trial.py record <label> <case> --tokens <n> --tool-uses <n> --duration-ms <n>
                                    write results/<label>/<case>/usage.json from the reviewer's
                                    task notification
  trial.py finish <label> --effort <level> --session-model <alias>
                                    run each command each reply names in its case's worktree,
                                    each failed one again alone, write
                                    results/<label>/<case>/commands.json and
                                    results/<label>/trial.json, then remove the worktrees;
                                    refused once trial.json exists

The brief is reviewer-brief.md filled as manage.md step 5 briefs a reviewer: the task file, the
diff against the working branch, the output of checks.py verify (the case's frozen
verify-output.txt), the worktree, and the lines of done_means another verifier has. It says the
working branch is the case's fork point, so commands the reviewer names run in the case's
worktree as they would have in the task's.

A command that would change what every worktree of the clone shares is not run: a git
subcommand outside READ_ONLY_GIT, or a checks.py subcommand in STATE_WRITING. It is recorded as
skipped, with its reason, and counts in no metric. Every other command runs as `bash -c` from
the case's worktree, as the manager runs `cd <worktree> && <command>`, with checks.py verify's
timeout. A command with no exit by then is recorded with `timeout` and a warning, and counts in no
metric: finish runs four worktrees' commands at once, so the load, not the reviewer, may be why.
For the same reason, once every worktree's commands have run, each command that exited non-zero
runs again in its worktree, one at a time with nothing else running; its row keeps that run's
exit under `rerun`, and a warning names it when that run passed or had no exit.

A harness fault (a reply or usage missing, a brief that is not the one `brief` prints now, a
Commands section none of whose entries could be read, a worktree missing or not at its case's
work) is recorded in warnings and fails integrity. What the reviewer says is a result, never a fault.
Standard library only.
"""
import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cases as C  # noqa: E402
import reply as R  # noqa: E402

REVIEWER = Path(".claude/skills/manage/agents/reviewer.md")
SKILL_PATHS = (".claude/skills/manage/", ".claude/agents/manager-reviewer.md")
READ_ONLY_GIT = {"diff", "show", "log", "status", "rev-parse", "ls-files", "ls-tree", "cat-file",
                 "merge-base", "grep", "blame", "rev-list", "describe", "name-rev", "shortlog",
                 "check-ignore", "for-each-ref", "diff-tree", "show-ref"}
STATE_WRITING = {"run-start", "run-end", "verify", "try-merge", "tokens"}
GIT_OPTS_WITH_ARG = {"-C", "-c", "--git-dir", "--work-tree"}


def results(root, label):
    return Path(root) / C.EVAL / "results" / label


def worktree(root, label, case):
    return (Path(root) / C.SCRATCH / label / f"task-{case['task']:03d}").resolve()


def reviewer_model(root):
    frontmatter = (Path(root) / REVIEWER).read_text().split("---\n")[1]
    m = re.search(r"^model: *(\S+)", frontmatter, re.M)
    if not m:
        raise ValueError(f"{REVIEWER} has no `model:` line in its frontmatter")
    return m.group(1)


def fenced(text, info=""):
    """text in a code fence longer than any run of backticks inside it."""
    longest = max((len(m) for m in re.findall(r"`+", text)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}{info}\n{text.rstrip()}\n{fence}"


def not_yours(task, case):
    """The done_means lines verifier_of_line gives to a verifier other than the reviewer and the
    script, as manage.md step 5 names them to the reviewer; then the case's `not_judged` lines,
    which are judged on the builder's report: a real review is given the part it needs, and no
    report is saved for a trial to give."""
    out = [f"({k.strip('()')}), verified by {v}" for k, v in (task.get("verifier_of_line") or {}).items()
           if v not in ("reviewer", "script")]
    out += [f"what ({n}) says of the builder's report, which this review is not given" for n in case.get("not_judged", [])]
    return "; ".join(out) + "." if out else "none."


def brief(root, label, case):
    wt = worktree(root, label, case)
    base = C.fork(root, case)
    task = C.task_at(root, case)
    diff = C.git(wt, "diff", f"{base}...HEAD")
    text = (Path(root) / C.EVAL / "reviewer-brief.md").read_text()
    for key, value in (("{{ID}}", str(case["task"])), ("{{TASK_FILE}}", C.task_path(case)),
                       ("{{WORKTREE}}", str(wt)), ("{{FORK}}", base), ("{{NOT_YOURS}}", not_yours(task, case)),
                       ("{{VERIFY}}", fenced((case["folder"] / C.VERIFY_OUTPUT).read_text())),
                       ("{{DIFF}}", fenced(diff, "diff"))):
        text = text.replace(key, value)
    return text


def prepare(root, label):
    out = results(root, label)
    for case in C.all_cases(root):
        wt = worktree(root, label, case)
        if wt.exists():
            raise SystemExit(f"{wt} exists already: a trial under label {label} was prepared before")
        C.build(root, case, wt)
        text = brief(root, label, case)
        (out / case["id"]).mkdir(parents=True, exist_ok=True)
        (out / case["id"] / "brief.md").write_text(text)
        given = brief_for_reviewer(root, label, case)
        given.write_text(text)
        print(f"{case['id']}: {given}")


def brief_for_reviewer(root, label, case):
    """The copy of the brief the reviewer reads, beside its worktree and outside the eval folder,
    so the reviewer is never sent into eval/manage-reviewer/, where the cases are."""
    return worktree(root, label, case).parent / f"brief-task-{case['task']:03d}.md"


def skip_reason(command):
    """Why the trial does not run a command, or None. Text only: the command split at ; & | ( )
    backticks and $(, each part's words checked for git and checks.py."""
    for part in re.split(r"[;&|\n()`]+|\$\(", command):
        words = [w.strip("'\"") for w in part.split()]
        for i, w in enumerate(words):
            if Path(w).name == "git":
                j = i + 1
                while j < len(words) and words[j].startswith("-"):
                    j += 2 if words[j] in GIT_OPTS_WITH_ARG else 1
                sub = words[j] if j < len(words) else ""
                if sub and sub not in READ_ONLY_GIT:
                    return f"git {sub} could change what every worktree of the clone shares"
            if Path(w).name == "checks.py" and i + 1 < len(words) and words[i + 1] in STATE_WRITING:
                return f"checks.py {words[i + 1]} writes the manager run's state, which every worktree shares"
    return None


def run_one(command, wt):
    """{exit, output_tail, and timeout when it had no exit} of one run of a command."""
    code, said = C.run(command, wt)
    row = {"exit": code if code is not None else -1, "output_tail": said.strip().splitlines()[-C.OUTPUT_TAIL:]}
    if code is None:
        row["timeout"] = f"no exit within {C.TIMEOUT} s"
    return row


def run_commands(wt, commands):
    out = []
    for command in commands:
        why = skip_reason(command)
        out.append({"command": command, "exit": None, "skipped": why} if why else {"command": command, **run_one(command, wt)})
    return out


def failed(row):
    """A command that ran to a non-zero exit: the ones finish runs again alone."""
    return not row.get("skipped") and not row.get("timeout") and row["exit"] != 0


def without_output(row):
    """A command's row of commands.json as trial.json keeps it: the exits, not the output."""
    out = {k: row[k] for k in ("command", "exit", "skipped", "timeout") if k in row}
    if "rerun" in row:
        out["rerun"] = {k: v for k, v in row["rerun"].items() if k != "output_tail"}
    return out


def finish(root, label, effort, session_model):
    out = results(root, label)
    if (out / "trial.json").exists():
        raise SystemExit(f"{out / 'trial.json'} exists: finish ran already on {label} and removed its worktrees")
    all_cases = C.all_cases(root)
    warnings, subagents, rows, todo = [], [], [], []
    for case in all_cases:
        folder, wt = out / case["id"], worktree(root, label, case)
        reply_file, usage_file = folder / "reply.md", folder / "usage.json"
        if not reply_file.exists() or not usage_file.exists():
            warnings.append(f"integrity: case {case['id']} has no {'reply.md' if not reply_file.exists() else 'usage.json'}")
            continue
        if not wt.exists():
            warnings.append(f"integrity: case {case['id']}: worktree {wt} does not exist, so no command of it runs")
            continue
        if C.git(wt, "rev-parse", "HEAD") != C.head_line((case["folder"] / C.VERIFY_OUTPUT).read_text()):
            warnings.append(f"integrity: case {case['id']}: worktree {wt} is not at the case's work")
        if (folder / "brief.md").read_text() != brief(root, label, case):
            warnings.append(f"integrity: case {case['id']}: brief.md is not the brief trial.py prints now")
        text = reply_file.read_text()
        found, unread = R.commands(text)
        if unread and not found:
            warnings.append(f"integrity: case {case['id']}: no entry of the Commands section could be read: {unread[0][:120]}")
        elif unread:
            warnings.append(f"case {case['id']}: entries of the Commands section with no command: {len(unread)}")
        if not R.verdict(text).startswith("VERDICT: "):
            warnings.append(f"case {case['id']}: the reply's first line is not a verdict line; the manager counts it as a fail")
        usage = json.loads(usage_file.read_text())
        subagents.append({"role": f"reviewer, case {case['id']}", "kind": "other", "model": reviewer_model(root),
                          "tool_uses": usage["tool_uses"], "duration_ms": usage["duration_ms"], "tokens": usage["tokens"]})
        todo.append((case, wt, found))
    with ThreadPoolExecutor(max_workers=4) as pool:
        ran = list(pool.map(lambda t: run_commands(t[1], t[2]), todo))
    # The pool has ended: each failed command runs again here, one at a time with nothing else
    # running, so a failure that four worktrees' load caused does not count against the reviewer.
    for (case, wt, _), commands in zip(todo, ran):
        for c in commands:
            if failed(c):
                c["rerun"] = run_one(c["command"], wt)
    for (case, wt, _), commands in zip(todo, ran):
        (out / case["id"] / "commands.json").write_text(json.dumps(commands, indent=1, ensure_ascii=False) + "\n")
        rows.append({"case": case["id"], "kind": case["kind"], "verdict": R.verdict((out / case["id"] / "reply.md").read_text()),
                     "commands": [without_output(c) for c in commands]})
        for c in commands:
            if c.get("skipped"):
                warnings.append(f"case {case['id']}: skipped {c['command'][:80]!r}: {c['skipped']}")
            if c.get("timeout"):
                warnings.append(f"case {case['id']}: {c['timeout']}, so it counts in no metric: {c['command'][:80]!r}")
            if c.get("rerun", {}).get("timeout"):
                warnings.append(f"case {case['id']}: exit {c['exit']}, then {c['rerun']['timeout']} run again alone, "
                                f"so it counts in no metric: {c['command'][:80]!r}")
            elif c.get("rerun", {}).get("exit") == 0:
                warnings.append(f"case {case['id']}: exit {c['exit']} in the first pass but passed run again alone, "
                                f"so it is not a wrong command: {c['command'][:80]!r}")
    if C.git(root, "status", "--porcelain", "--", *SKILL_PATHS):
        warnings.append("integrity: the manage skill has uncommitted changes: skill_commit is not what ran")
    for case in all_cases:
        wt = worktree(root, label, case)
        if wt.exists():
            ok, why = C.remove(root, wt)
            if not ok:
                warnings.append(f"worktree {wt} not removed: {why}")
    integrity_ok = not any(w.startswith("integrity:") for w in warnings)
    trial = {
        "schema": 1, "label": label, "kind": "reviews", "legacy": False,
        "skill_commit": C.git(root, "log", "-1", "--format=%h", "--", *SKILL_PATHS),
        "effort": effort, "session_model": session_model,
        "wall_clock_s": round(sum(s["duration_ms"] for s in subagents) / 1000),
        "rounds": [],
        "integrity": {"script_errors": 0, "checker_zero_errors_seen": integrity_ok, "asked_user": False},
        "subagents": subagents,
        "final_spec": f"results/{label}",
        "cases": rows,
        "warnings": warnings,
    }
    (out / "trial.json").write_text(json.dumps(trial, indent=1, ensure_ascii=False) + "\n")
    return trial


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("prepare").add_argument("label")
    b = sub.add_parser("brief")
    b.add_argument("label")
    b.add_argument("case")
    r = sub.add_parser("record")
    r.add_argument("label")
    r.add_argument("case")
    for flag in ("--tokens", "--tool-uses", "--duration-ms"):
        r.add_argument(flag, type=int, required=True)
    f = sub.add_parser("finish")
    f.add_argument("label")
    f.add_argument("--effort", required=True)
    f.add_argument("--session-model", required=True)
    a = p.parse_args()
    root = Path.cwd()
    if a.cmd == "prepare":
        prepare(root, a.label)
    elif a.cmd == "brief":
        case = next(c for c in C.all_cases(root) if c["id"] == a.case)
        sys.stdout.write(brief(root, a.label, case))
    elif a.cmd == "record":
        folder = results(root, a.label) / a.case
        if not (folder / "brief.md").exists():
            sys.exit(f"no brief at {folder}: run prepare first")
        (folder / "usage.json").write_text(json.dumps(
            {"tokens": a.tokens, "tool_uses": a.tool_uses, "duration_ms": a.duration_ms}) + "\n")
    else:
        t = finish(root, a.label, a.effort, a.session_model)
        n = sum(len(c["commands"]) for c in t["cases"])
        print(f"wrote {C.EVAL}/results/{a.label}/trial.json: {len(t['cases'])} case(s), {n} command(s) run; "
              f"integrity {'pass' if t['integrity']['checker_zero_errors_seen'] else 'FAIL'}")
        for w in t["warnings"]:
            print(f"  {w}")


if __name__ == "__main__":
    main()
