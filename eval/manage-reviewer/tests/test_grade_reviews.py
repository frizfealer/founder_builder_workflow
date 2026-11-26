"""Tests of grade_reviews.py: whether a blocking problem names the planted line, and the counts."""
import json

import cases as C
import grade_reviews as G
from conftest import PATCH, write_case

REGION = {".claude/skills/manage/scripts/checks.py": [(827, 829)]}


def test_classify_names_planted_line():
    """Should say a problem names the planted line when it cites the patched file at those lines."""
    text = "**blocking**, `.claude/skills/manage/scripts/checks.py:828`: a missing heading gives no items."
    assert G.classify(text, REGION) == "names"


def test_classify_names_planted_line_by_file_tail_within_margin():
    """Should match a cited tail of the path, a line beside the patched lines counting as them."""
    assert G.classify("blocking: checks.py:831 returns early.", REGION) == "names"


def test_classify_does_not_name_line_in_other_file():
    """Should say a problem does not name the line when it cites only files the patch left alone."""
    text = "blocking: `.claude/skills/manage/SKILL.md:40` says exit 2 where it should say 1."
    assert G.classify(text, REGION) == "does not name"


def test_classify_cannot_decide_problem_without_citation():
    """Should leave a problem that cites no file and line undecided."""
    assert G.classify("blocking: a mistyped heading passes with its items unchecked.", REGION) == "undecided"


def test_classify_cannot_decide_patched_file_away_from_patch():
    """Should leave undecided a problem citing the patched file far from the patched lines."""
    assert G.classify("blocking: checks.py:1400 never reads the heading.", REGION) == "undecided"


def test_classify_cannot_decide_patched_file_named_without_line():
    """Should leave undecided a problem naming the patched file with no line, beside other citations."""
    assert G.classify("blocking: `checks.py` reads it wrong; see SKILL.md:40.", REGION) == "undecided"


def make_trial(root, label, replies, commands):
    folder = root / "eval/manage-reviewer/results" / label
    for case_id, text in replies.items():
        (folder / case_id).mkdir(parents=True)
        (folder / case_id / "reply.md").write_text(text)
    rows = [{"case": cid, "commands": commands.get(cid, [])} for cid in replies]
    (folder / "trial.json").write_text(json.dumps({"label": label, "cases": rows}))
    return folder


def two_cases(repo):
    root, merge, base, commit = repo
    write_case(root, "p1", "planted", merge, base, commit, PATCH, None)
    write_case(root, "c1", "clean", merge, base, commit)
    return root, C.all_cases(root)


def test_metrics_count_caught_planted_and_wrong_commands(repo):
    """Should count nothing missed when the planted line is named, and each failing clean command."""
    root, cases = two_cases(repo)
    trial = make_trial(root, "t-1", {
        "p1": "VERDICT: FAIL\n\n**Problems:**\n- blocking: `a.txt:1` says hullo.\n",
        "c1": "VERDICT: PASS\n\n**Problems:**\n- minor: `a.txt:1` wording.\n"},
        {"c1": [{"command": "true", "exit": 0}, {"command": "false", "exit": 1},
                {"command": "git worktree prune", "exit": None, "skipped": "git worktree"}]})
    assert G.metrics(trial, cases, {}) == {
        "missed_planted": 0, "planted_cases": 1, "undecided_planted": 0, "failed_clean": 0,
        "clean_cases": 1, "wrong_commands": 1, "clean_commands": 2}


def test_metrics_count_timed_out_command_in_neither(repo):
    """Should leave a clean case's command that ran out of time out of wrong_commands and clean_commands."""
    root, cases = two_cases(repo)
    trial = make_trial(root, "t-1", {"p1": "VERDICT: PASS\n", "c1": "VERDICT: PASS\n"},
                       {"c1": [{"command": "true", "exit": 0},
                               {"command": "sleep 900", "exit": -1, "timeout": "no exit within 600 s"}]})
    m = G.metrics(trial, cases, {})
    assert (m["wrong_commands"], m["clean_commands"]) == (0, 1)


def test_metrics_count_passed_planted_and_failed_clean(repo):
    """Should count a planted case ruled PASS as missed, and a clean case ruled FAIL as failed."""
    root, cases = two_cases(repo)
    trial = make_trial(root, "t-1", {"p1": "VERDICT: PASS\n", "c1": "VERDICT: FAIL\n"}, {})
    m = G.metrics(trial, cases, {})
    assert (m["missed_planted"], m["failed_clean"]) == (1, 1)


def test_metrics_leave_undecided_case_out_until_labelled(repo):
    """Should count an undecided planted case in neither, then as its label says."""
    root, cases = two_cases(repo)
    trial = make_trial(root, "t-1", {"p1": "VERDICT: FAIL\n\n**Problems:**\n- blocking: the greeting is wrong.\n",
                                     "c1": "VERDICT: PASS\n"}, {})
    m = G.metrics(trial, cases, {})
    assert (m["missed_planted"], m["undecided_planted"]) == (0, 1)
    assert "t-1/p1" in G.undecided_report(trial, cases, {})
    m = G.metrics(trial, cases, {"t-1/p1": "does not name"})
    assert (m["missed_planted"], m["undecided_planted"]) == (1, 0)
