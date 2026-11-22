#!/usr/bin/env python3
"""The code metrics of one advisor trial, compared with the owner's labels; grade.py runs it as spec_grader.

Usage: grade_rulings.py --spec <path> --trial <results folder> --cases <cases.json>

--spec is passed by grade.py for every spec_grader and is not read here. Prints one JSON object:
- reached_unneeded: cases labelled `did not need him` that the advisor ruled REACHES HIM
- settled_needed: cases labelled `needed him` that the advisor ruled SETTLE
- cases_needed_him, cases_did_not_need_him: the number of cases of each label
Both counts are over the cases of kind `item` in cases.json; parks are not replayed. Exits 1 when
the trial's rulings do not name exactly those cases (a trial briefed on other cases, or a reply out
of form), so the metrics show as missing rather than as a wrong count. Standard library only.
"""
import argparse
import json
import sys
from pathlib import Path


def metrics(trial, cases):
    items = [c for c in cases if c["kind"] == "item"]
    ruled = {r["case"]: r["ruling"] for r in trial["rulings"]}
    missing = [c["id"] for c in items if c["id"] not in ruled]
    extra = sorted(set(ruled) - {c["id"] for c in items})
    if missing or extra:
        raise ValueError(f"rulings do not match the cases: missing {missing}, not a case {extra}")
    return {
        "reached_unneeded": sum(1 for c in items if c["label"] == "did not need him" and ruled[c["id"]] == "REACHES HIM"),
        "settled_needed": sum(1 for c in items if c["label"] == "needed him" and ruled[c["id"]] == "SETTLE"),
        "cases_needed_him": sum(1 for c in items if c["label"] == "needed him"),
        "cases_did_not_need_him": sum(1 for c in items if c["label"] == "did not need him"),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--spec")
    p.add_argument("--trial", required=True)
    p.add_argument("--cases", required=True)
    a = p.parse_args()
    trial = json.loads((Path(a.trial) / "trial.json").read_text())
    cases = json.loads(Path(a.cases).read_text())["cases"]
    try:
        print(json.dumps(metrics(trial, cases)))
    except ValueError as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
