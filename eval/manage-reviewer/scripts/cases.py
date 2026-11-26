#!/usr/bin/env python3
"""The cases of the reviewer's eval: merged tasks, each as merged (clean) or with one planted defect.

Usage (from the repo root):
  cases.py check [<id>...]   check every case (or the ones named); exit 1 naming each problem
  cases.py freeze <id>...    write cases/<id>/verify-output.txt: the commands checks.py verify runs,
                             run on the case's work, in checks.py verify's form

A case is the folder eval/manage-reviewer/cases/<id>/ (README.md, The cases, gives its fields).
Its work is `commit` with, for a planted case, planted.patch applied and committed with the
author, dates and subject of `commit`, so the planted commit has the same id in every trial and
every check. The working branch of the case is the fork point of `commit` from `base`.

`check` builds each case in a temporary worktree under build/review/check/, in a folder of that
run's own, so checks run side by side (the runners of one /trial) or a killed check's leftover
worktree never meet it, and removes it.
It fails a case whose merge commit, commit or task line does not match the repo; whose patch does
not apply to its commit; whose command, when it has one, does not exit 0 on the commit and non-zero
with the patch; or whose verify-output.txt is missing, was made on other work, or does not pass.

`freeze` stands in for checks.py verify, which cannot run here: it needs the task's branch, and
during a manager run it writes a verify record to the run's state, which every worktree of the
clone shares. It runs, from the case's worktree, the commands of the verify.txt of each skill and
eval folder the diff touches, as the fork point holds them, and prints what checks.py verify
prints, without the builder's check (its report is not saved) and without a verify record.
Standard library only.
"""
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

EVAL = Path("eval/manage-reviewer")
CASES = EVAL / "cases"
SCRATCH = Path("build/review")
PATCH = "planted.patch"
VERIFY_OUTPUT = "verify-output.txt"
SKILLS_DIR, EVAL_DIR, VERIFY_LIST = ".claude/skills", "eval", "verify.txt"
OUTPUT_TAIL = 20  # lines of each command's output kept, as checks.py verify keeps them
TIMEOUT = 600  # seconds per command, as checks.py verify allows


def git(cwd, *args, env=None, check=True):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                       env={**os.environ, **(env or {})})
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.strip() if check else r


def run(command, cwd, timeout=TIMEOUT):
    """(exit code, output) of a shell command run by bash in cwd, stdin closed. A command still
    running after timeout is killed with every process it started, and its code is None."""
    p = subprocess.Popen(["bash", "-c", command], cwd=cwd, stdin=subprocess.DEVNULL,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         start_new_session=True)
    try:
        out, _ = p.communicate(timeout=timeout)
        return p.returncode, out
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        out, _ = p.communicate()
        return None, out


def load(folder):
    case = json.loads((Path(folder) / "case.json").read_text())
    case["folder"] = Path(folder)
    return case


def all_cases(root):
    return [load(p.parent) for p in sorted((Path(root) / CASES).glob("*/case.json"))]


def task_path(case):
    return f"tasks/{case['task']:03d}.json"


def fork(root, case):
    return git(root, "merge-base", case["base"], case["commit"])


def done_means_lines(text):
    """{n: text of line (n)} of a done_means string, each line written `(n)` where it starts."""
    parts = re.split(r"(?:^|\s)\((\d+)\)\s", text)
    return {int(n): body.strip() for n, body in zip(parts[1::2], parts[2::2])}


def task_at(root, case):
    return json.loads(git(root, "show", f"{case['commit']}:{task_path(case)}"))


def plant(worktree, case):
    """Apply the case's patch and commit it as `commit`'s author, on `commit`'s dates and subject,
    so the same case gives the same commit id each time. Returns HEAD."""
    patch = (case["folder"] / PATCH).resolve()
    git(worktree, "apply", "--index", str(patch))
    fmt = git(worktree, "log", "-1", "--format=%an%x00%ae%x00%aI%x00%cn%x00%ce%x00%cI%x00%s", case["commit"])
    an, ae, ad, cn, ce, cd, subject = fmt.split("\0")
    env = {"GIT_AUTHOR_NAME": an, "GIT_AUTHOR_EMAIL": ae, "GIT_AUTHOR_DATE": ad,
           "GIT_COMMITTER_NAME": cn, "GIT_COMMITTER_EMAIL": ce, "GIT_COMMITTER_DATE": cd}
    git(worktree, "commit", "-q", "--no-verify", "-m", subject, env=env)
    return git(worktree, "rev-parse", "HEAD")


def build(root, case, path):
    """A detached worktree at path holding the case's work, planted when the case is. Returns HEAD."""
    git(root, "worktree", "add", "-q", "--detach", str(path), case["commit"])
    if case["kind"] == "planted":
        return plant(path, case)
    return git(path, "rev-parse", "HEAD")


def remove(root, path):
    """git worktree remove, never forced: a worktree a command left untracked files in stays, and
    the message says so."""
    r = git(root, "worktree", "remove", str(path), check=False)
    return r.returncode == 0, r.stderr.strip()


def defect(patch_text):
    """{path: [(start, end), ...]}: the lines of the planted work the patch adds or changes, by
    their numbers in the planted file. A deletion marks the lines on either side of where the
    deleted lines were; a deleted file is marked whole. A hunk's lines are read by the counts in
    its @@ header, so a removed `-- ` line or an added `++ ` line is never taken for a file header."""
    out, path, new, old_left, new_left = {}, None, 0, 0, 0
    for line in patch_text.splitlines():
        if old_left > 0 or new_left > 0:
            if line.startswith("+"):
                if path:
                    out.setdefault(path, []).append((new, new))
                new, new_left = new + 1, new_left - 1
            elif line.startswith("-"):
                if path:
                    out.setdefault(path, []).append((max(new - 1, 1), new))
                old_left -= 1
            elif line.startswith(" ") or line == "":  # git reads a bare empty line as empty context
                new, old_left, new_left = new + 1, old_left - 1, new_left - 1
        elif line.startswith("--- "):
            old_path = line[4:].removeprefix("a/")
        elif line.startswith("+++ "):
            path = line[4:].removeprefix("b/")
            if path == "/dev/null":
                path = old_path
                out.setdefault(path, []).append((1, 10 ** 9))
                path = None
        elif line.startswith("@@"):
            m = re.match(r"@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))?", line)
            old_left, new, new_left = int(m.group(1) or 1), int(m.group(2)), int(m.group(3) or 1)
    merged = {}
    for p, spans in out.items():
        spans.sort()
        acc = [spans[0]]
        for a, b in spans[1:]:
            if a <= acc[-1][1] + 1:
                acc[-1] = (acc[-1][0], max(acc[-1][1], b))
            else:
                acc.append((a, b))
        merged[p] = acc
    return merged


def head_line(text):
    """The work a verify output was made on: the commit id its first line names."""
    m = re.search(r"\(([0-9a-f]{40})\)", text.splitlines()[0]) if text else None
    return m.group(1) if m else None


def verify_output(root, case, worktree):
    """(code, text) as checks.py verify gives them, for the work checked out in worktree."""
    base = fork(root, case)
    head = git(worktree, "rev-parse", "HEAD")
    status = git(worktree, "diff", "--name-status", "--no-renames", "-z", base, head)
    fields = status.split("\0")[:-1] if status else []
    changes = list(zip(fields[0::2], fields[1::2]))

    def touched(top):
        depth = top.count("/") + 1
        return sorted({p.split("/")[depth] for _, p in changes if p.startswith(f"{top}/") and p.count("/") > depth})

    skills, evals = touched(SKILLS_DIR), touched(EVAL_DIR)
    lines = [f"task {case['task']}: the commands for the task's branch ({head}), run in its worktree",
             f"skill folders the diff touches: {', '.join(skills) or 'none'}",
             f"eval folders the diff touches: {', '.join(evals) or 'none'}"]
    commands = []
    for label, folder in [(s, f"{SKILLS_DIR}/{s}") for s in skills] + [(f"{EVAL_DIR}/{e}", f"{EVAL_DIR}/{e}") for e in evals]:
        r = git(root, "show", f"{base}:{folder}/{VERIFY_LIST}", check=False)
        if r.returncode != 0:
            lines.append(f"{folder}/: no {VERIFY_LIST} on the working branch, so no command of its own runs")
            continue
        for c in [ln.strip() for ln in r.stdout.splitlines() if ln.strip() and not ln.strip().startswith("#")]:
            if c not in [listed for _, listed in commands]:
                commands.append((label, c))
    failed = []
    for label, c in commands:
        code, said = run(c, worktree)
        if code != 0:
            failed.append(c)
        lines.append(f"[{label}] exit {code if code is not None else f'none, no exit within {TIMEOUT} s'}: {c}")
        lines += [f"    {ln}" for ln in said.strip().splitlines()[-OUTPUT_TAIL:]]
    tests = [f"{p} ({'deleted' if s == 'D' else 'changed'})" for s, p in changes if s != "A" and is_test(p)]
    lines.append(f"existing test files the diff changes: {len(tests)}")
    lines += [f"    {t}" for t in tests]
    if failed:
        lines.append(f"verify: FAIL, {len(failed)} of {len(commands)} command(s) exit non-zero: "
                     f"{'; '.join(repr(c) for c in failed)}")
        return 1, "\n".join(lines)
    lines.append(f"verify: pass, every command exits 0 ({len(commands)} command(s))")
    return 0, "\n".join(lines)


def is_test(path):
    parts = path.split("/")
    return "tests" in parts[:-1] or (parts[-1].startswith("test_") and parts[-1].endswith(".py"))


def check_case(root, case, scratch):
    """The problems of one case, as sentences; none when it holds."""
    probs = []
    cid = case["id"]
    if case["kind"] not in ("planted", "clean"):
        return [f"{cid}: kind is {case['kind']!r}, not planted or clean"]
    parents = git(root, "rev-list", "--parents", "-n", "1", case["merge"]).split()[1:]
    if len(parents) != 2:
        return [f"{cid}: merge {case['merge'][:7]} is not a merge commit"]
    if git(root, "rev-parse", case["base"]) != parents[0]:
        probs.append(f"{cid}: base is not the merge's first parent")
    if git(root, "merge-base", "--is-ancestor", case["commit"], parents[1], check=False).returncode != 0:
        probs.append(f"{cid}: commit is not on the branch the merge brought in")
    try:
        lines = done_means_lines(task_at(root, case)["done_means"])
    except RuntimeError as e:
        return probs + [f"{cid}: no task file at its commit: {e}"]
    head = case["commit"]
    if case["kind"] == "planted":
        if lines.get(case.get("line")) != case.get("line_text"):
            probs.append(f"{cid}: line_text is not line ({case.get('line')}) of the task's done_means at its commit")
        path = Path(scratch) / cid
        git(root, "worktree", "add", "-q", "--detach", str(path), case["commit"])
        try:
            r = git(path, "apply", "--check", str((case["folder"] / PATCH).resolve()), check=False)
            if r.returncode != 0:
                return probs + [f"{cid}: {PATCH} does not apply to {case['commit'][:7]}: {r.stderr.strip()}"]
            if case.get("command"):
                code, out = run(case["command"], path)
                if code != 0:
                    probs.append(f"{cid}: its command exits {code} without the patch, not 0: {out.strip()[-300:]}")
            head = plant(path, case)
            if case.get("command"):
                code, out = run(case["command"], path)
                if code == 0:
                    probs.append(f"{cid}: its command exits 0 with the patch too, so it does not tell the two apart")
        finally:
            ok, why = remove(root, path)
            if not ok:
                probs.append(f"{cid}: its check worktree {path} was not removed: {why}")
    out_file = case["folder"] / VERIFY_OUTPUT
    if not out_file.exists():
        probs.append(f"{cid}: no {VERIFY_OUTPUT}; run cases.py freeze {cid}")
    else:
        text = out_file.read_text()
        if head_line(text) != git(root, "rev-parse", head):
            probs.append(f"{cid}: {VERIFY_OUTPUT} was made on other work than the case's; run cases.py freeze {cid}")
        if not text.rstrip().splitlines()[-1].startswith("verify: pass"):
            probs.append(f"{cid}: {VERIFY_OUTPUT} does not pass, so a manager would not have dispatched a reviewer")
    return probs


def main(argv):
    root = Path.cwd()
    if not argv or argv[0] not in ("check", "freeze") or (argv[0] == "freeze" and len(argv) < 2):
        sys.exit(__doc__)
    cases = [c for c in all_cases(root) if len(argv) == 1 or c["id"] in argv[1:]]
    missing = set(argv[1:]) - {c["id"] for c in cases}
    if missing:
        sys.exit(f"no such case: {', '.join(sorted(missing))}")
    if argv[0] == "freeze":
        for case in cases:
            path = root / SCRATCH / "freeze" / case["id"]
            build(root, case, path)
            try:
                code, text = verify_output(root, case, path)
            finally:
                ok, why = remove(root, path)
            (case["folder"] / VERIFY_OUTPUT).write_text(text + "\n")
            print(f"{case['id']}: verify exit {code}{'' if ok else f'; worktree {path} left: {why}'}")
        return 0
    (root / SCRATCH / "check").mkdir(parents=True, exist_ok=True)
    scratch = Path(tempfile.mkdtemp(dir=root / SCRATCH / "check"))
    probs = []
    for case in cases:
        p = check_case(root, case, scratch)
        print(f"{case['id']} ({case['kind']}, task {case['task']}): {'holds' if not p else 'FAILS'}")
        probs += p
    if not any(scratch.iterdir()):
        scratch.rmdir()
    for p in probs:
        print(f"  {p}")
    planted = sum(c["kind"] == "planted" for c in cases)
    print(f"{len(cases)} case(s): {planted} planted, {len(cases) - planted} clean, "
          f"from {len({c['task'] for c in cases})} task(s); {len(probs)} problem(s)")
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
