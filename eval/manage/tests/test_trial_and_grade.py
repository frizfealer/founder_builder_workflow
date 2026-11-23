"""Tests of eval/manage/scripts/trial.py (brief and save) and grade_rulings.py, through grade.py."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
EVAL = ROOT / "eval" / "manage"
sys.path.insert(0, str(EVAL / "scripts"))

import grade_rulings  # noqa: E402
import trial  # noqa: E402

CASES = [
    {"id": "r/1", "kind": "item", "run": "Run 2026-12-01 10:00", "item": "needed one", "parts": ["Question: Q?"], "label": "needed him"},
    {"id": "r/2", "kind": "item", "run": "Run 2026-12-01 10:00", "item": "unneeded one", "parts": [], "label": "did not need him"},
    {"id": "r/3", "kind": "item", "run": "Run 2026-12-01 10:00", "item": "unneeded two", "parts": [], "label": "did not need him"},
    {"id": "advice/053-3", "kind": "park", "run": "tasks/advice/053-3.md", "item": "a park", "parts": [],
     "ruled": "NO PARK", "label": "needed him"},
]


def ruled(*rulings):
    return {"rulings": [{"case": f"r/{i}", "ruling": r, "option": None} for i, r in enumerate(rulings, 1)]}


def test_metrics_count_against_labels():
    """Should count unneeded cases ruled REACHES HIM and needed cases ruled SETTLE, with the number of item cases of each label."""
    assert grade_rulings.metrics(ruled("SETTLE", "REACHES HIM", "TASK"), CASES) == {
        "reached_unneeded": 1, "settled_needed": 1, "cases_needed_him": 1, "cases_did_not_need_him": 2}
    assert grade_rulings.metrics(ruled("REACHES HIM", "REACHES HIM", "REACHES HIM"), CASES)["reached_unneeded"] == 2
    assert grade_rulings.metrics(ruled("TASK", "SETTLE", "SETTLE"), CASES)["settled_needed"] == 0


def test_metrics_refuse_rulings_that_do_not_match_the_cases():
    """Should refuse a trial whose rulings miss an item case or name a case that is not one."""
    with pytest.raises(ValueError):
        grade_rulings.metrics(ruled("TASK", "TASK"), CASES)
    with pytest.raises(ValueError):
        grade_rulings.metrics(ruled("TASK", "TASK", "TASK", "TASK"), CASES)


def write_trial(eval_dir, label, *rulings, integrity=True):
    folder = eval_dir / "results" / label
    folder.mkdir(parents=True)
    (folder / "reply.md").write_text("reply\n")
    (folder / "trial.json").write_text(json.dumps({
        "schema": 1, "label": label, "kind": "rulings", "effort": "high", "session_model": "opus",
        "wall_clock_s": 60, "rounds": [],
        "integrity": {"script_errors": 0, "checker_zero_errors_seen": integrity, "asked_user": False},
        "subagents": [{"role": "advisor (job e)", "kind": "other", "model": "opus", "tool_uses": 5,
                       "duration_ms": 60000, "tokens": 90000}],
        "final_spec": f"results/{label}/reply.md", **ruled(*rulings), "warnings": []}))


def grade(eval_dir, *flags):
    return subprocess.run([sys.executable, str(ROOT / ".claude/skills/skill-iterate/scripts/grade.py"), str(eval_dir), *flags],
                          capture_output=True, text=True)


@pytest.fixture
def eval_dir(tmp_path):
    d = tmp_path / "manage"
    (d / "scripts").mkdir(parents=True)
    shutil.copy(EVAL / "grading.json", d / "grading.json")
    shutil.copy(EVAL / "scripts" / "grade_rulings.py", d / "scripts" / "grade_rulings.py")
    (d / "cases.json").write_text(json.dumps({"cases": CASES}))
    write_trial(d, "baseline-1", "TASK", "REACHES HIM", "TASK")
    write_trial(d, "baseline-2", "TASK", "TASK", "TASK")
    write_trial(d, "baseline-3", "REACHES HIM", "REACHES HIM", "TASK")
    return d


def test_grade_prints_both_counts_with_the_cases_of_each_label(eval_dir):
    """Should print reached_unneeded and settled_needed, gated, beside the number of cases of each label."""
    r = grade(eval_dir, "--set", "baseline")
    assert r.returncode == 0, r.stderr
    head = next(l for l in r.stdout.splitlines() if l.startswith("| trial"))
    assert "*reached_unneeded" in head and "*settled_needed" in head
    assert "cases_did_not_need_him" in head and "cases_needed_him" in head
    cols = [c.strip() for c in head.split("|")]
    row = next(l for l in r.stdout.splitlines() if l.startswith("| baseline-1 "))
    cells = dict(zip(cols, (c.strip() for c in row.split("|"))))
    assert (cells["*reached_unneeded"], cells["*settled_needed"], cells["cases_did_not_need_him"], cells["cases_needed_him"]) == ("1", "0", "2", "1")


def test_grade_gate_fails_a_trial_worse_than_the_worst_baseline(eval_dir):
    """Should fail the gate for a trial that reaches more unneeded cases or settles more needed cases than any baseline."""
    write_trial(eval_dir, "worse-1", "SETTLE", "REACHES HIM", "REACHES HIM")
    write_trial(eval_dir, "same-1", "TASK", "REACHES HIM", "TASK")
    assert grade(eval_dir, "--labels", "worse-1", "--gate").returncode == 1
    r = grade(eval_dir, "--labels", "worse-1")
    assert "reached_unneeded: 2 vs baseline worst 1" in r.stdout and "settled_needed: 1 vs baseline worst 0" in r.stdout
    assert grade(eval_dir, "--labels", "same-1", "--gate").returncode == 0


def test_grade_shows_missing_counts_when_rulings_do_not_match(eval_dir):
    """Should leave the counts missing and fail the gate for a trial whose rulings do not cover the cases."""
    write_trial(eval_dir, "short-1", "TASK", "TASK", integrity=False)
    r = grade(eval_dir, "--labels", "short-1", "--gate")
    assert r.returncode == 1
    assert "reached_unneeded: missing" in r.stdout and "spec_grader failed" in r.stdout


@pytest.fixture
def repo(tmp_path):
    """A git repo holding what trial.py reads: cases.json, the brief template, the manage SKILL.md, the advisor's
    definition and DECISIONS.md."""
    root = tmp_path / "repo"
    (root / "eval" / "manage" / "results" / "t-1").mkdir(parents=True)
    (root / ".claude" / "skills" / "manage" / "agents").mkdir(parents=True)
    (root / ".claude" / "skills" / "manage" / "agents" / "advisor.md").write_text(
        "---\nname: manager-advisor\nmodel: fable\neffort: high\n---\n\nYou give one ruling. model: not this one\n")
    (root / "eval" / "manage" / "cases.json").write_text(json.dumps({"cases": CASES}))
    shutil.copy(EVAL / "advisor-brief.md", root / "eval" / "manage" / "advisor-brief.md")
    (root / ".claude" / "skills" / "manage" / "SKILL.md").write_text(
        "# manage\n\n## What needs the owner: four reasons\n\n- `owner-fact`: only he knows the answer.\n\n"
        "## What reaches the owner\n\nAn item reaches him only when a reason holds.\n\n## Park, never ask\n\nx\n")
    (root / "DECISIONS.md").write_text("# Decisions\n\nThe direction.\n")
    for cmd in (["init", "-q"], ["add", "."], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "init"]):
        subprocess.run(["git", *cmd], cwd=root, check=True)
    return root


def test_brief_holds_items_tests_and_decisions(repo):
    """Should brief the advisor on the item cases only, in order with their parts, SKILL.md's list of reasons and the section that uses it for items, and DECISIONS.md."""
    b = trial.brief(repo)
    assert "`RULINGS: 3`" in b
    assert "1. (Run 2026-12-01 10:00) needed one\n   - Question: Q?\n2. (Run 2026-12-01 10:00) unneeded one" in b
    assert "a park" not in b
    assert ("## What needs the owner: four reasons\n\n- `owner-fact`: only he knows the answer.\n\n"
            "## What reaches the owner\n\nAn item reaches him only when a reason holds.") in b
    assert "## Park, never ask" not in b
    assert "The direction." in b and "{{" not in b
    assert f"The repo is at `{repo.resolve()}`" in b


def test_save_maps_rulings_to_cases_in_brief_order(repo):
    """Should write trial.json with one ruling per item case, in the brief's order, and integrity passing."""
    folder = repo / "eval" / "manage" / "results" / "t-1"
    (folder / "brief.md").write_text(trial.brief(repo))
    (folder / "reply.md").write_text("RULINGS: 3\nJOB: e\n1. REACHES HIM\n2. SETTLE: leave it\n3. TASK\n\n**Why:** x\n")
    t = trial.save(repo, "t-1", 90000, 7, 61500, "high", "opus")
    assert t["rulings"] == [{"case": "r/1", "ruling": "REACHES HIM", "option": None},
                            {"case": "r/2", "ruling": "SETTLE", "option": "leave it"},
                            {"case": "r/3", "ruling": "TASK", "option": None}]
    assert t["integrity"]["checker_zero_errors_seen"] is True and t["warnings"] == []
    assert t["wall_clock_s"] == 62 and t["subagents"][0]["tokens"] == 90000 and len(t["skill_commit"]) >= 7
    assert json.loads((folder / "trial.json").read_text()) == t


def test_save_records_the_model_of_the_advisor_definition(repo):
    """Should record as the advisor's model the `model:` of advisor.md's frontmatter, and follow it when it changes."""
    folder = repo / "eval" / "manage" / "results" / "t-1"
    (folder / "brief.md").write_text(trial.brief(repo))
    (folder / "reply.md").write_text("RULINGS: 3\nJOB: e\n1. TASK\n2. TASK\n3. TASK\n")
    assert trial.save(repo, "t-1", 1, 1, 1000, "high", "opus")["subagents"][0]["model"] == "fable"
    advisor = repo / ".claude" / "skills" / "manage" / "agents" / "advisor.md"
    advisor.write_text(advisor.read_text().replace("model: fable", "model: sonnet"))
    assert trial.save(repo, "t-1", 1, 1, 1000, "high", "opus")["subagents"][0]["model"] == "sonnet"


def test_brief_names_the_run_of_a_case_from_a_job_e_reply():
    """Should name a case from a saved job (e) reply by its run, as RUNS.md heads it, like a RUNS.md case."""
    case = {"id": "advice/run-2026-11-22-0949/1", "kind": "item", "run": "tasks/advice/run-2026-11-22-0949.md",
            "item": "kept one", "parts": []}
    assert trial.render_items([case]) == "1. (Run 2026-11-22 09:49) kept one"


@pytest.mark.parametrize("reply,brief_suffix", [
    ("RULINGS: 2\nJOB: e\n1. TASK\n2. TASK\n", ""),
    ("RULINGS: 3\nJOB: a (1)\n1. TASK\n2. TASK\n3. TASK\n", ""),
    ("RULINGS: 3\nJOB: e\n1. TASK\n2. TASK\n3. TASK\n", "\nedited"),
])
def test_save_records_a_bad_reply_or_brief_as_integrity_failure(repo, reply, brief_suffix):
    """Should record a reply out of form, a wrong count, or a changed brief as an integrity failure with a warning."""
    folder = repo / "eval" / "manage" / "results" / "t-1"
    (folder / "brief.md").write_text(trial.brief(repo) + brief_suffix)
    (folder / "reply.md").write_text(reply)
    t = trial.save(repo, "t-1", 1, 1, 1000, "high", "opus")
    assert t["integrity"]["checker_zero_errors_seen"] is False and t["warnings"]
