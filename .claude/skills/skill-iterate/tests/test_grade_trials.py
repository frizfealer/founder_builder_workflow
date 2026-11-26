"""Task 117: a kind in grading.json names its number of trials per set (`trials`, an integer of at
least 2, 3 when absent), and grade.py --gate refuses a set whose number of trials differs from its
baseline's.

Runs the real grade.py on a throwaway eval dir with one gated code metric that every trial passes, so
the only thing that can fail the gate is the number of trials.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

GRADE = Path(__file__).resolve().parents[1] / "scripts" / "grade.py"


def make_eval(root, baseline, set_size, trials=None):
    """eval dir with kind `run`: baseline labels b-1..b-<baseline>, set s-1..s-<set_size>; `trials` on the
    kind only when given."""
    kind = {"baseline_labels": [f"b-{k}" for k in range(1, baseline + 1)]}
    if trials is not None:
        kind["trials"] = trials
    grading = {"skill": "demo", "kinds": {"run": kind},
               "metrics": [{"name": "integrity", "kind": "code", "gate": True, "direction": "pass"}]}
    (root / "grading.json").write_text(json.dumps(grading))
    passing = {"kind": "run", "integrity": {"script_errors": 0, "checker_zero_errors_seen": True}}
    labels = kind["baseline_labels"] + [f"s-{k}" for k in range(1, set_size + 1)]
    for lab in labels:
        (root / "results" / lab).mkdir(parents=True)
        (root / "results" / lab / "trial.json").write_text(json.dumps({"label": lab, **passing}))
    return root


def gate(eval_dir, set_name="s"):
    return subprocess.run([sys.executable, str(GRADE), str(eval_dir), "--set", set_name, "--gate"],
                          capture_output=True, text=True)


def test_gate_passes_kind_without_trials_field(tmp_path):
    """Should accept a kind with no `trials` and pass a set of 3 against a baseline of 3 (the default
    of 3 itself is checked in the refusal message, below)."""
    r = gate(make_eval(tmp_path, baseline=3, set_size=3))
    assert r.returncode == 0, r.stdout + r.stderr
    assert "set verdict: PASS" in r.stdout


def test_gate_passes_kind_with_two_trials(tmp_path):
    """Should accept `trials: 2` and pass a set of 2 against a baseline of 2."""
    r = gate(make_eval(tmp_path, baseline=2, set_size=2, trials=2))
    assert r.returncode == 0, r.stdout + r.stderr
    assert "set verdict: PASS" in r.stdout


@pytest.mark.parametrize("value", [1, 0, 2.5, "2", True])
def test_grade_refuses_trials_below_two_or_not_integer(tmp_path, value):
    """Should exit 2 with a message naming the kind and the value when `trials` is not an integer of
    at least 2, before grading anything."""
    r = gate(make_eval(tmp_path, baseline=2, set_size=2, trials=value))
    assert r.returncode == 2, r.stdout + r.stderr
    assert "kind run" in r.stderr and json.dumps(value) in r.stderr, r.stderr
    assert "# Grades" not in r.stdout


@pytest.mark.parametrize("trials", [None, 2])
def test_gate_refuses_set_of_two_against_baseline_of_three(tmp_path, trials):
    """Should fail the gate on a set of 2 against a baseline of 3, with a message naming both numbers
    and the kind's trials, 3 when the field is absent, whether the kind runs 3 (no field) or has been
    set to 2 while its baseline still holds 3."""
    r = gate(make_eval(tmp_path, baseline=3, set_size=2, trials=trials))
    assert r.returncode == 1, r.stdout + r.stderr
    assert "set s has 2 trials of kind run, its baseline 3" in r.stdout, r.stdout
    assert f"(the kind's trials: {trials or 3})" in r.stdout, r.stdout
    assert "set verdict: FAIL" in r.stdout


def test_gate_passes_retired_kind_of_another_size(tmp_path):
    """Should grade a set of a RETIRED kind on its metrics, not refuse it, when its baseline holds
    another number of trials than the set."""
    eval_dir = make_eval(tmp_path, baseline=7, set_size=3)
    grading = json.loads((eval_dir / "grading.json").read_text())
    grading["kinds"]["run"]["description"] = "RETIRED 2026-11-15: replaced"
    (eval_dir / "grading.json").write_text(json.dumps(grading))
    r = gate(eval_dir)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "refused" not in r.stdout
    assert "set verdict: PASS" in r.stdout


def test_gate_passes_set_of_baseline_labels(tmp_path):
    """Should not refuse a set made only of baseline labels, which are not compared with the baseline."""
    r = gate(make_eval(tmp_path, baseline=3, set_size=0), set_name="b")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "set verdict: PASS" in r.stdout
