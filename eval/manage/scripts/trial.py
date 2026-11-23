#!/usr/bin/env python3
"""One trial of the manager's advisor, job (e), on the cases of kind `item` in eval/manage/cases.json.

Usage (from the repo root):
  trial.py brief                      print the advisor's brief: advisor-brief.md filled with the
                                      repo's absolute path, the items, the sections What needs the
                                      owner and What reaches the owner of the manage SKILL.md, and
                                      DECISIONS.md, as they stand
  trial.py save <label> --tokens <n> --tool-uses <n> --duration-ms <n>
                --effort <level> --session-model <alias>
                                      read results/<label>/brief.md and reply.md, write
                                      results/<label>/trial.json; the numbers come from the
                                      advisor's task notification

Item i of the brief is the i-th case of kind `item` in cases.json; `save` relies on that order, and
checks the saved brief is the one `brief` prints now. `save` records as the advisor's model the
`model:` of .claude/skills/manage/agents/advisor.md, the model a trial dispatched with no `model`
runs on (PROMPT.md step 3). A reply out of the advisor's return form, or
a brief that differs, is recorded as an integrity failure, not raised: it is a result of the trial.
Standard library only.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cases import parse_job_e  # noqa: E402

EVAL = Path("eval/manage")
SKILL = Path(".claude/skills/manage/SKILL.md")
ADVISOR = Path(".claude/skills/manage/agents/advisor.md")
# The sections job (e) rules by: the one list of reasons and how an item uses it (task 88).
OWNER_HEADINGS = ("## What needs the owner: four reasons", "## What reaches the owner")


def advisor_model(root):
    """The `model:` line of the advisor's frontmatter."""
    frontmatter = (root / ADVISOR).read_text().split("---\n")[1]
    m = re.search(r"^model: *(\S+)", frontmatter, re.M)
    if not m:
        raise ValueError(f"{ADVISOR} has no `model:` line in its frontmatter")
    return m.group(1)


def item_cases(root):
    return [c for c in json.loads((root / EVAL / "cases.json").read_text())["cases"] if c["kind"] == "item"]


def owner_sections(skill_text):
    """The sections of the manage SKILL.md headed by OWNER_HEADINGS, each up to the next section, in that
    order. Raises ValueError when a heading is not a line of its own."""
    out = []
    for heading in OWNER_HEADINGS:
        start = skill_text.index(f"\n{heading}\n") + 1
        end = skill_text.find("\n## ", start + len(heading))
        out.append(skill_text[start:end if end != -1 else None].strip())
    return "\n\n".join(out)


def run_of(case):
    """The run a case came from, as RUNS.md heads it: a RUNS.md case's `run`, or for a case from a
    saved job (e) reply, tasks/advice/run-<date>-<hhmm>.md, the run that reply was given in."""
    if case["run"].startswith("Run "):
        return case["run"]
    m = re.fullmatch(r"tasks/advice/run-(\d{4}-\d{2}-\d{2})-(\d{2})(\d{2})\.md", case["run"])
    if not m:
        raise ValueError(f"case {case['id']}: run {case['run']!r} is neither a RUNS.md heading nor a job (e) reply")
    return f"Run {m.group(1)} {m.group(2)}:{m.group(3)}"


def render_items(items):
    out = []
    for i, c in enumerate(items, 1):
        out.append(f"{i}. ({run_of(c)}) {c['item']}")
        out += [f"   - {p}" for p in c["parts"]]
    return "\n".join(out)


def brief(root):
    items = item_cases(root)
    text = (root / EVAL / "advisor-brief.md").read_text()
    for key, value in (("{{ROOT}}", str(root.resolve())), ("{{K}}", str(len(items))), ("{{ITEMS}}", render_items(items)),
                       ("{{OWNER_SECTIONS}}", owner_sections((root / SKILL).read_text())),
                       ("{{DECISIONS}}", (root / "DECISIONS.md").read_text().strip())):
        text = text.replace(key, value)
    return text


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True).stdout.strip()


def save(root, label, tokens, tool_uses, duration_ms, effort, session_model):
    folder = root / EVAL / "results" / label
    items = item_cases(root)
    warnings, rulings = [], []
    if (folder / "brief.md").read_text() != brief(root):
        warnings.append("brief.md is not the brief trial.py prints now: cases.json, advisor-brief.md, "
                        "the SKILL.md sections it quotes or DECISIONS.md changed since the trial was briefed")
    try:
        parsed = parse_job_e((folder / "reply.md").read_text())
        if len(parsed) != len(items):
            warnings.append(f"the reply rules on {len(parsed)} items; the brief gave {len(items)}")
        else:
            rulings = [{"case": c["id"], "ruling": r["ruling"], "option": r["option"]} for c, r in zip(items, parsed)]
    except ValueError as e:
        warnings.append(f"reply out of the advisor's return form: {e}")
    if git(root, "status", "--porcelain", "--", str(SKILL.parent), "DECISIONS.md"):
        warnings.append("the manage skill or DECISIONS.md has uncommitted changes: skill_commit is not what ran")
    trial = {
        "schema": 1, "label": label, "kind": "rulings", "legacy": False,
        "skill_commit": git(root, "log", "-1", "--format=%h", "--", str(SKILL.parent), "DECISIONS.md"),
        "effort": effort, "session_model": session_model,
        "wall_clock_s": round(duration_ms / 1000),
        "rounds": [],
        "integrity": {"script_errors": 0, "checker_zero_errors_seen": not warnings, "asked_user": False},
        "subagents": [{"role": "advisor (job e)", "kind": "other", "model": advisor_model(root), "tool_uses": tool_uses,
                       "duration_ms": duration_ms, "tokens": tokens}],
        "final_spec": f"results/{label}/reply.md",
        "rulings": rulings,
        "warnings": warnings,
    }
    (folder / "trial.json").write_text(json.dumps(trial, indent=1, ensure_ascii=False) + "\n")
    return trial


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("brief")
    s = sub.add_parser("save")
    s.add_argument("label")
    s.add_argument("--tokens", type=int, required=True)
    s.add_argument("--tool-uses", type=int, required=True)
    s.add_argument("--duration-ms", type=int, required=True)
    s.add_argument("--effort", required=True)
    s.add_argument("--session-model", required=True)
    a = p.parse_args()
    root = Path.cwd()
    if a.cmd == "brief":
        sys.stdout.write(brief(root))
        return
    t = save(root, a.label, a.tokens, a.tool_uses, a.duration_ms, a.effort, a.session_model)
    print(f"wrote {EVAL}/results/{a.label}/trial.json: {len(t['rulings'])} rulings, warnings: {t['warnings'] or 'none'}")


if __name__ == "__main__":
    main()
