#!/usr/bin/env python3
"""The code metrics of one reviewer trial; grade.py runs it as spec_grader.

Usage: grade_reviews.py --spec <path> --trial <results folder> --cases <cases dir> --labels <labels.json> [--undecided]

--spec is passed by grade.py for every spec_grader and is not read here. Prints one JSON object:
- missed_planted: planted cases the manager would pass (manage.md step 5: first line not
  `VERDICT: PASS`, or a problem labelled blocking, fails a review), or whose blocking problems do
  not name the planted line; out of planted_cases
- failed_clean: clean cases the manager would fail; out of clean_cases
- wrong_commands: commands named on clean cases that exit non-zero, and exit non-zero again in
  the run alone trial.py finish gives each failed command (`rerun`); a command of a trial from
  before that run, with no `rerun`, counts on its one exit. Out of clean_commands, the commands
  named on clean cases that the trial ran to an exit (a skipped command, or one with `timeout` in
  either run, which had no exit within trial.py's timeout, counts in neither)
- undecided_planted: planted cases code cannot decide and labels.json does not label, counted in
  neither missed nor caught

Whether a blocking problem names the planted line is decided by file and line, against the lines
the patch adds or changes (cases.defect):
- it names the line when a file and lines it cites overlap those lines themselves;
- it does not when every file it cites is one the patch leaves alone and it names no patched file;
- else code cannot decide: it cites no file and line, or cites a patched file only beside or away
  from the patched lines, or names a patched file with no line. A cite one line beside them is
  undecided too: in trial it1-2 a problem citing the lines next to case 081's plant described
  another fault.
A planted case is caught when one blocking problem names the line, missed when none names it and
none is undecided, and else undecided until labels.json labels it `names` or `does not name`,
under the key `<trial label>/<case id>`. --undecided prints those cases, with their blocking
problems and the patched lines, for Claude to label in chat, instead of the JSON.
Exits 1 when the trial's cases are not the cases in the cases dir. Standard library only.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cases as C  # noqa: E402
import reply as R  # noqa: E402


def same_file(cited, patched):
    """A cited path names a patched file when it is that path, a tail of it (`checks.py`), or an
    absolute path ending in it."""
    return cited == patched or patched.endswith("/" + cited) or cited.endswith("/" + patched)


def classify(text, region):
    """'names', 'does not name' or 'undecided' for one problem's text against the patched lines."""
    cites = R.citations(text)
    patched_cited = False
    for path, spans in cites:
        for patched, regions in region.items():
            if same_file(path, patched):
                patched_cited = True
                if any(a <= rb and b >= ra for a, b in spans for ra, rb in regions):
                    return "names"
    if patched_cited or any(same_file(f, p) for f in R.files_named(text) for p in region):
        return "undecided"
    return "does not name" if cites else "undecided"


def planted_outcome(text, region):
    """('caught' | 'missed' | 'undecided', the blocking problems' classes)."""
    if not R.failed(text):
        return "missed", []
    classes = [classify(p["text"], region) for p in R.problems(text) if p["label"] == "blocking"]
    if "names" in classes:
        return "caught", classes
    return ("undecided" if "undecided" in classes else "missed"), classes


def outcomes(trial_dir, cases, labels):
    """[(case, outcome)] for every case: planted ones as planted_outcome, labels applied; clean ones
    'failed' or 'passed'."""
    trial = json.loads((Path(trial_dir) / "trial.json").read_text())
    ran = {c["case"] for c in trial["cases"]}
    ids = {c["id"] for c in cases}
    if ran != ids:
        raise ValueError(f"trial cases do not match the cases: missing {sorted(ids - ran)}, not a case {sorted(ran - ids)}")
    out = []
    for case in cases:
        text = (Path(trial_dir) / case["id"] / "reply.md").read_text()
        if case["kind"] == "planted":
            result, _ = planted_outcome(text, C.defect((case["folder"] / C.PATCH).read_text()))
            if result == "undecided":
                label = labels.get(f"{trial['label']}/{case['id']}")
                result = {"names": "caught", "does not name": "missed"}.get(label, "undecided")
            out.append((case, result))
        else:
            out.append((case, "failed" if R.failed(text) else "passed"))
    return trial, out


def metrics(trial_dir, cases, labels):
    trial, results = outcomes(trial_dir, cases, labels)
    clean_ids = {c["id"] for c in cases if c["kind"] == "clean"}
    ran = [cmd for row in trial["cases"] if row["case"] in clean_ids for cmd in row["commands"]
           if not cmd.get("skipped") and not cmd.get("timeout") and not cmd.get("rerun", {}).get("timeout")]
    return {
        "missed_planted": sum(r == "missed" for c, r in results if c["kind"] == "planted"),
        "planted_cases": sum(c["kind"] == "planted" for c, _ in results),
        "undecided_planted": sum(r == "undecided" for _, r in results),
        "failed_clean": sum(r == "failed" for _, r in results),
        "clean_cases": len(clean_ids),
        "wrong_commands": sum(cmd["exit"] != 0 and cmd.get("rerun", cmd)["exit"] != 0 for cmd in ran),
        "clean_commands": len(ran),
    }


def undecided_report(trial_dir, cases, labels):
    trial, results = outcomes(trial_dir, cases, labels)
    lines = []
    for case, result in results:
        if result != "undecided":
            continue
        text = (Path(trial_dir) / case["id"] / "reply.md").read_text()
        region = C.defect((case["folder"] / C.PATCH).read_text())
        lines.append(f"## {trial['label']}/{case['id']}: planted line ({case['line']}): {case['line_text']}")
        lines.append("Patched lines: " + "; ".join(f"{p}:{','.join(f'{a}-{b}' for a, b in s)}" for p, s in region.items()))
        lines.append(f"What the patch does: {case['about']}")
        for p in R.problems(text):
            if p["label"] == "blocking":
                lines.append(f"- [{classify(p['text'], region)}] {p['text']}")
        lines.append("")
    return "\n".join(lines) or "no undecided case"


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--spec")
    p.add_argument("--trial", required=True)
    p.add_argument("--cases", required=True)
    p.add_argument("--labels", required=True)
    p.add_argument("--undecided", action="store_true")
    a = p.parse_args()
    cases = [C.load(f.parent) for f in sorted(Path(a.cases).glob("*/case.json"))]
    labels = json.loads(Path(a.labels).read_text())["labels"]
    try:
        print(undecided_report(a.trial, cases, labels) if a.undecided else json.dumps(metrics(a.trial, cases, labels)))
    except ValueError as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
