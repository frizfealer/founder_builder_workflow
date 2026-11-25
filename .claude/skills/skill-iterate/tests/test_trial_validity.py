"""Task 113: /trial step 5b runs the validity commands of eval/<skill>/validity.txt on every trial
before grading; a trial that fails one is a harness failure, rerun once under the same label with
the failed folder kept as <label>-invalid, and a second failure stops the set ungraded.

The commands of eval/agent-spec/validity.txt are read and run as step 5b says, on trials whose
outcome is known: it6-3, whose owner stand-in quoted three passages the record does not hold
(task 106), fails; the baseline trials and it6's other trials pass. The wording of steps 5b, 7
and 8 is held to the rules of the task's notes, and grade.py is run to show that a folder set
aside as step 5b says is not graded.
"""
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1]
REPO = SKILL.parents[2]
TRIAL_MD = SKILL / "commands" / "trial.md"
ITERATE_MD = SKILL / "commands" / "iterate.md"
GRADE = SKILL / "scripts" / "grade.py"
EVAL = REPO / "eval" / "agent-spec"


def flat(text):
    return " ".join(text.split())


def step(name, nxt):
    """The text of step `name` of commands/trial.md up to step `nxt`, whitespace collapsed."""
    return flat(re.search(rf"^{name}\. (.*?)^{nxt}\. ", TRIAL_MD.read_text(), re.S | re.M).group(1))


def validity_commands(eval_dir):
    """The commands of validity.txt as step 5b reads them: every line not blank and not a comment."""
    lines = (eval_dir / "validity.txt").read_text().splitlines()
    return [l for l in lines if l.strip() and not l.lstrip().startswith("#")]


def run_validity(eval_dir, label):
    """Run each validity command from the repo root with the trial's results folder last; one
    finished process per command."""
    folder = f"eval/{eval_dir.name}/results/{label}"
    return [subprocess.run(shlex.split(c) + [folder], cwd=REPO, capture_output=True, text=True)
            for c in validity_commands(eval_dir)]


def test_validity_txt_names_check_standin():
    """Should name the frozen check_standin.py as eval/agent-spec's one validity command."""
    assert validity_commands(EVAL) == ["python3 eval/agent-spec/new-format/grader/check_standin.py"]


def test_validity_fails_trial_with_quote_not_in_record():
    """Should exit 1 on it6-3, whose stand-in quoted three passages the record does not hold, by
    finding those quotes rather than by crashing."""
    (run,) = run_validity(EVAL, "it6-3")
    assert run.returncode == 1, run.stderr
    assert "NOT IN RECORD" in run.stdout, run.stdout
    assert "3 with a quote not in the record." in run.stdout, run.stdout


@pytest.mark.parametrize("label", ["base-1125-1", "base-1125-2", "base-1125-3", "it6-1", "it6-2", "it6-4"])
def test_validity_passes_trial_with_every_quote_in_record(label):
    """Should exit 0 on the baseline trials and on it6's trials whose quotes are all in the record."""
    assert [r.returncode for r in run_validity(EVAL, label)] == [0]


def test_trial_md_states_the_validity_step():
    """Should say in step 5b to run each validity command on each trial before grading, rerun a
    failed trial once under the same label with its folder kept as <set>-k-invalid, note the rerun
    in trial.json warnings, stop the set ungraded on a second failure, and never rerun for a gated metric."""
    s = step("5b", "6")
    assert "When `eval/<skill>/validity.txt` exists, run each of its commands on each trial before grading." in s
    assert "from the repo root with the trial's results folder, `eval/<skill>/results/<set>-k`, as its last argument" in s
    assert "exits nonzero makes the trial a harness failure" in s
    assert "rerun the trial once, under the same label, by step 3's rule for a trial that dies on infrastructure" in s
    assert "move `results/<set>-k/` to `results/<set>-k-invalid/`" in s
    assert "`trial.json.warnings`" in s and "kept as results/<set>-k-invalid/" in s
    assert ("When the rerun fails a validity command too, set it aside the same way, as `results/<set>-k-invalid-2/` "
            "with its `trial.json` renamed to `trial.invalid.json`") in s
    assert "Then the set stops: skip step 6, grade nothing, commit the set's folders in step 7" in s
    assert "Only a validity command's exit code makes a trial invalid." in s
    assert "fails a gated metric in step 6 is a result of the skill and is never rerun for that" in s
    text = TRIAL_MD.read_text()
    assert text.index("5. Validate") < text.index("5b. ") < text.index("6. Run `/grade")


def test_trial_md_commits_and_reports_the_set_aside_folder():
    """Should commit each <set>-k-invalid folder with the run's folders in step 7, and name every
    rerun and its cause in step 8's report."""
    assert ("and `eval/<skill>/results/<set>-<k>-invalid/` and `eval/<skill>/results/<set>-<k>-invalid-2/` "
            "for each attempt step 5b set aside") in step("7", "8")
    report = flat(TRIAL_MD.read_text().split("\n8. ", 1)[1])
    assert "every rerun with its cause" in report
    assert "for a step 3 rerun, the infrastructure failure" in report
    assert "for a step 5b rerun, the trial's label, the validity command and the last 20 lines of its output" in report


def test_iterate_md_skips_grading_a_stopped_set():
    """Should skip /iterate's grade and verdict steps when /trial stops the set ungraded."""
    text = flat(ITERATE_MD.read_text())
    assert "When `/trial` stops the set ungraded, skip steps 5 and 6" in text
    assert "records the stop in place of grade table rows and a verdict" in text
    assert "it holds up the next `/iterate` (the second precondition) until the human rules on the stop" in text


def test_grade_skips_a_folder_set_aside(tmp_path):
    """Should leave out of grade.py's labels a results folder whose trial.json step 5b renamed,
    while it still lists a folder that holds trial.json."""
    old = re.search(r"rename the `(trial\.json)` in it to `([^`]+)`", step("5b", "6")).groups()
    assert old == ("trial.json", "trial.invalid.json")
    (tmp_path / "grading.json").write_text(json.dumps({"skill": "demo", "kinds": {"k": {"baseline_labels": []}}, "metrics": []}))
    trial = json.dumps({"label": "s-1", "kind": "unlisted"})
    for folder, name in (("s-1", "trial.json"), ("s-1-invalid", "trial.invalid.json"),
                         ("s-1-invalid-2", "trial.invalid.json")):
        (tmp_path / "results" / folder).mkdir(parents=True)
        (tmp_path / "results" / folder / name).write_text(trial)
    out = subprocess.run([sys.executable, str(GRADE), str(tmp_path), "--set", "s"], capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    assert "skip s-1: kind unlisted" in out.stderr
    assert "s-1-invalid" not in out.stdout + out.stderr
