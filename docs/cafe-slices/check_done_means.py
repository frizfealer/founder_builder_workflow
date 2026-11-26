#!/usr/bin/env python3
"""Task 93's check: whether each line of its done_means holds on the branch checked out here.

Run from anywhere: python3 docs/cafe-slices/check_done_means.py
Prints one PASS or FAIL line per done_means line, with the evidence under it; exits 1 when any
line fails. It calls no model. Line 5 runs the commands of every skill's verify.txt, which takes
a few minutes. The temporary copy for line 2 goes to build/cafe-slices-copy/ (git-ignored),
made from HEAD, so commit before running it.

It imports nothing from the manager's scripts, so a change there cannot break this record's
check; it runs tasks.py and the verify.txt commands as commands, as a person would.
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # the repo or worktree this file is in; every path below is under it
SLICES = ROOT / "docs/cafe-slices"
README = SLICES / "README.md"
TRACKER_NOTE = ROOT / "docs/agents/issue-tracker.md"  # where setup-matt-pocock-skills records the tracker
FEATURES = ROOT / ".claude/skills/agent-spec-to-pytest-bdd/examples/cafe/features"
COPY = ROOT / "build/cafe-slices-copy"
TASKS_LINT = ".claude/skills/manage/scripts/tasks.py"
WORKING_BRANCH = "re-create-from-scratch"  # the branch task branches leave from, as the manager's checks.py names it
TIMEOUT = 600  # seconds per command, as the manager allows a verify.txt command
# What tasks.py lint prints when it passes. The count of tasks grows as the working branch adds
# tasks, so the README's copy of the output is matched by this form, not by its exact count.
LINT_PASSED = re.compile(r"^\d+ task\(s\), 0 problem\(s\)$", re.MULTILINE)

# What task 93's notes, step (b), say the tracker note must say, each as text the note holds.
TRACKER_NOTE_SAYS = {
    "one ticket is one file tasks/<id>.json": "one ticket is one file, `tasks/<id>.json`",
    "the id is one more than the highest in the folder": "one more than the highest id in `tasks/`",
    "its status is Proposed": "**Status:** `Proposed`",
    "only the owner sets Ready": "Only the owner sets `Ready`",
    "blockers go in depends_on as hard dependencies": '`depends_on`, each as a hard dependency',
    "acceptance criteria go in done_means as numbered lines": "go in `done_means` as numbered lines",
    "the five-part summary of task-fields.md": "five-part `summary`",
    "runs_as is build": "`runs_as` is `build`",
    "notes name the architecture notes": "`notes` name the architecture notes",
    "the builder follows them and coding-principles": "the builder follows them and the coding-principles skill",
    "every field passes tasks.py lint": "Every ticket passes `tasks.py lint`",
}


def run(command):
    p = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=TIMEOUT, cwd=ROOT)
    return p.returncode, (p.stdout + p.stderr).strip()


def flat(text):
    """The text with each run of whitespace as one space, so a phrase matches across a line wrap."""
    return " ".join(text.split())


def report(n, ok, evidence):
    print(f"({n}) {'PASS' if ok else 'FAIL'}")
    for line in evidence:
        print(f"    {line}")
    return ok


def drafts():
    return {int(p.stem): json.loads(p.read_text()) for p in sorted(SLICES.glob("*.json"))}


def line_1():
    text = flat(TRACKER_NOTE.read_text()) if TRACKER_NOTE.exists() else ""
    missing = [item for item, phrase in TRACKER_NOTE_SAYS.items() if phrase not in text]
    evidence = [f"{TRACKER_NOTE}: {'exists' if text else 'missing'}"]
    evidence += [f"says: {item}" for item in TRACKER_NOTE_SAYS if item not in missing]
    evidence += [f"does not say: {item}" for item in missing]
    return report(1, bool(text) and not missing, evidence)


def line_2(slices):
    evidence, ok = [], bool(slices)
    for task_id, t in slices.items():
        blockers = [d["id"] for d in t["depends_on"]]
        fine = (t["id"] == task_id and t["status"] == "Proposed"
                and all(not d["soft"] and d["id"] in slices for d in t["depends_on"]))
        ok &= fine
        evidence.append(f"{task_id}.json: id {t['id']}, status {t['status']}, blocked by {blockers or 'none'}"
                        + ("" if fine else "  <- not a Proposed draft blocked only by other drafts"))
    shutil.rmtree(COPY, ignore_errors=True)
    COPY.mkdir(parents=True)
    subprocess.run(f"git archive HEAD | tar -x -C {COPY}", shell=True, check=True, cwd=ROOT)
    for p in SLICES.glob("*.json"):
        shutil.copy(p, COPY / "tasks" / p.name)
    code, out = run(f"python3 {TASKS_LINT} lint --root {COPY}")
    readme = README.read_text()
    in_readme = LINT_PASSED.findall(readme)
    evidence += [f"tasks.py lint --root {COPY}: exit {code}: {out}",
                 f"a passing lint output is in {README}: {in_readme or 'none'}",
                 f"{README} has a Hand edits section: {'## Hand edits' in readme}"]
    ok &= code == 0 and bool(LINT_PASSED.fullmatch(out)) and bool(in_readme) and "## Hand edits" in readme
    return report(2, ok, evidence)


def when_steps(feature):
    """The scenario's steps from its When to its Then: what the visitor and the booking calls do."""
    steps, acting = [], False
    for line in feature.read_text().splitlines():
        word, _, rest = line.strip().partition(" ")
        if word == "Then":
            break
        acting |= word == "When"
        if acting and word in ("When", "And"):
            steps.append(rest)
    return steps


def line_3(slices):
    first = [t for t in slices.values() if not t["depends_on"]]
    if len(first) != 1:
        return report(3, False, [f"slices with no blocker: {[t['id'] for t in first]}, not exactly one"])
    t = first[0]
    gating = t["notes"].split("GATING SCENARIOS:")[1].split(".")[0] if "GATING SCENARIOS:" in t["notes"] else ""
    ids = [s.strip() for s in gating.split(",") if s.strip()]
    absent = [s for s in ids if not (FEATURES / f"{s}.feature").exists()]
    evidence = [f"first slice {t['id']}: {t['title']}",
                f"its path (item): {t['item']}",
                f"its gating scenarios: {ids or 'none named'}",
                f"each has a feature file in {FEATURES}: {not absent}" + (f" (absent: {absent})" if absent else "")]
    if not t["item"] or not ids or absent:
        return report(3, False, evidence)
    # One end-to-end path: the longest scenario runs from the visitor's ask to a booking, and every
    # other one follows its steps and leaves it only at its own last step (a branch off the path,
    # such as a taken table), so no scenario starts a path of its own.
    steps = {s: when_steps(FEATURES / f"{s}.feature") for s in ids}
    main = max(ids, key=lambda s: len(steps[s]))
    end_to_end = steps[main][-1] == "booking call answers booked"
    off_path = [s for s in ids if steps[main][:len(steps[s]) - 1] != steps[s][:-1]]
    evidence.append(f"the path, {main}: {' -> '.join(steps[main])}"
                    + ("" if end_to_end else "  <- does not end in a booking"))
    evidence += [f"{s} follows it for {len(steps[s]) - 1} step(s), then: {steps[s][-1]}"
                 + ("  <- leaves the path before its last step" if s in off_path else "")
                 for s in ids if s != main]
    return report(3, end_to_end and not off_path, evidence)


def line_4(slices):
    code, out = run(f"git diff --name-status {WORKING_BRANCH}...HEAD")
    changes = [line.split("\t") for line in out.splitlines()]
    outside = [path for _, *paths in changes for path in paths if not path.startswith("docs/")]
    in_tasks = [path for _, *paths in changes for path in paths if path.startswith("tasks/")]
    ready = [t["id"] for t in slices.values() if t["status"] == "Ready"]
    evidence = [f"git diff --name-status {WORKING_BRANCH}...HEAD: exit {code}"]
    evidence += [f"  {' '.join(c)}" for c in changes]
    evidence += [f"files under tasks/ the branch adds or changes: {in_tasks or 'none'}",
                 f"files outside docs/ the branch changes (anything built): {outside or 'none'}",
                 f"drafts that are Ready: {ready or 'none'}"]
    return report(4, code == 0 and not in_tasks and not outside and not ready, evidence)


def line_5():
    commands = [f"python3 {TASKS_LINT} lint"]
    for verify in sorted((ROOT / ".claude/skills").glob("*/verify.txt")):
        # a verify.txt holds one command per line; a blank line or a # comment is not one
        commands += [line.strip() for line in verify.read_text().splitlines()
                     if line.strip() and not line.strip().startswith("#")]
    evidence, ok = [], True
    for command in commands:
        code, out = run(command)
        ok &= code == 0
        evidence.append(f"exit {code}: {command}: {out.splitlines()[-1] if out else ''}")
    return report(5, ok, evidence)


def line_6():
    readme = README.read_text()
    flat_readme = flat(readme)
    passed, failed = "## Result: pass" in readme, "## Result: fail" in readme
    step_d = ("every task file to-tickets writes passes `tasks.py lint` after hand edits to field names at most,"
              " and the first slice is one end-to-end path") in flat_readme
    did_not_fit = readme.split("## What did not fit")[1].split("\n## ")[0].strip() if "## What did not fit" in readme else ""
    evidence = [f"result: {'pass' if passed else 'fail' if failed else 'not stated'}",
                f"quotes step (d)'s pass line: {step_d}",
                f"What did not fit section: {did_not_fit.splitlines()[0] if did_not_fit else 'missing'}"]
    return report(6, passed != failed and step_d and (passed or bool(did_not_fit)), evidence)


def main():
    slices = drafts()
    results = [line_1(), line_2(slices), line_3(slices), line_4(slices), line_5(), line_6()]
    print(f"{sum(results)} of {len(results)} done_means lines hold")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
