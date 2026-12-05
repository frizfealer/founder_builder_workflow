import json
import re
import shutil
import threading
import urllib.request
from collections import Counter
from pathlib import Path

import pytest

import tasks
from conftest import BASE, TAGS, task


def as_files(*ts):
    return {f"{t['id']:03d}.json": t for t in ts}


def test_lint_valid_tasks():
    """Should report no problem for complete, consistent tasks."""
    assert tasks.lint(as_files(task(1), task(2, depends_on=[{"id": 1, "soft": False}])), TAGS) == []


def test_lint_ready_task_without_done_means():
    """Should fail a Ready task that has no done means."""
    errs = tasks.lint(as_files(task(1) | {"done_means": ""}), TAGS)
    assert any("Ready task needs done_means" in e for e in errs)


def test_lint_unknown_dependency():
    """Should fail a dependency on a task id that does not exist."""
    errs = tasks.lint(as_files(task(1, depends_on=[{"id": 9, "soft": True}])), TAGS)
    assert any("task 9, which does not exist" in e for e in errs)


def test_lint_invalid_values():
    """Should fail a status, verifier and runs-as value outside the allowed sets."""
    errs = tasks.lint(as_files(task(1) | {"status": "Doing", "verified_by": ["builder"], "runs_as": "x"}), TAGS)
    assert len(errs) == 3


def test_lint_file_name_must_match_id():
    """Should fail a task whose file name does not carry its id."""
    assert any("file name" in e for e in tasks.lint({"007.json": task(1)}, TAGS))


def test_lint_needs_you_requires_question():
    """Should fail a Needs you task that holds no parked question."""
    assert any("needs_you" in e for e in tasks.lint(as_files(task(1, status="Needs you")), TAGS))


# --- task 111: what the recommended answer leaves open --------------------------------------------

# A needs_you in the form before task 111: question, recommendation and if_vetoed, no leaves_open.
PARKED_BEFORE_111 = {"question": "checks.py verify failed after the retry: the grader's tests fail. Set it Ready again?",
                     "recommendation": "yes, once the new baseline is set",
                     "if_vetoed": "It stays parked."}


def parked(task_id, needs_you):
    return task(task_id, status="Needs you") | {"needs_you": needs_you}


@pytest.mark.parametrize("leaves_open", ["nothing", "Its branch stays; should the next run rebuild it from the "
                                                    "working branch? Recommended: yes."])
def test_lint_passes_needs_you_with_leaves_open(leaves_open):
    """Should pass a parked task whose needs_you says what the recommended answer leaves open, the word nothing included, whatever its id."""
    ny = PARKED_BEFORE_111 | {"leaves_open": leaves_open}
    for task_id in (50, 106, 112):
        assert tasks.lint(as_files(parked(task_id, ny)), TAGS) == []


@pytest.mark.parametrize("task_id", [50, 111, 112])
@pytest.mark.parametrize("leaves_open", [None, "", "  "])
def test_lint_refuses_needs_you_without_leaves_open(task_id, leaves_open):
    """Should refuse a needs_you written after task 111 that lacks leaves_open or leaves it empty, an old task parked again included, and name the part."""
    ny = PARKED_BEFORE_111 | ({} if leaves_open is None else {"leaves_open": leaves_open})
    errs = tasks.lint(as_files(parked(task_id, ny)), TAGS)
    assert any("needs_you" in e and "leaves_open" in e for e in errs), errs


@pytest.mark.parametrize("task_id", [106, 110])
def test_lint_passes_a_task_parked_before_task_111(task_id):
    """Should pass the needs_you of a task a run that started before task 111 merged could park, in the form before it, and still refuse an empty leaves_open on it."""
    assert tasks.lint(as_files(parked(task_id, PARKED_BEFORE_111)), TAGS) == []
    errs = tasks.lint(as_files(parked(task_id, PARKED_BEFORE_111 | {"leaves_open": ""})), TAGS)
    assert any("leaves_open" in e for e in errs), errs


def test_lint_missing_tags():
    """Should fail a task that has no tags field, and one whose tags list is empty."""
    no_field = {k: v for k, v in task(1).items() if k != "tags"}
    assert any("missing fields ['tags']" in e for e in tasks.lint(as_files(no_field), TAGS))
    assert any("1 to 3 tags" in e for e in tasks.lint(as_files(task(1) | {"tags": []}), TAGS))


def test_lint_unknown_tag():
    """Should fail a tag that tags.txt does not list."""
    errs = tasks.lint(as_files(task(1) | {"tags": ["manager", "ui"]}), TAGS)
    assert any("['ui'] are not in tasks/tags.txt" in e for e in errs)


def test_lint_four_tags():
    """Should fail a task with more than 3 tags."""
    errs = tasks.lint(as_files(task(1) | {"tags": ["manager", "repo", "manager", "repo"]}), TAGS)
    assert any("1 to 3 tags" in e for e in errs)


def test_lint_repo_task_files():
    """Should report no problem for every task file in the repo against the repo's tags.txt."""
    root = Path(__file__).resolve().parents[4]
    assert tasks.lint(tasks.load_all(root), tasks.load_tags(root)) == []


def test_next_highest_priority():
    """Should take the high-priority Ready task over a lower id with medium priority."""
    t, _ = tasks.pick_next(as_files(task(1), task(2, priority="high")))
    assert t["id"] == 2


def test_next_most_dependents_breaks_tie():
    """Should take, among equal priorities, the task that more open tasks depend on."""
    ts = as_files(task(1), task(2), task(3, status="Backlog", depends_on=[{"id": 2, "soft": True}]))
    assert tasks.pick_next(ts)[0]["id"] == 2


def test_next_lowest_id_breaks_tie():
    """Should take the lowest id when priority and dependents are equal."""
    assert tasks.pick_next(as_files(task(2), task(1)))[0]["id"] == 1


def test_next_hard_dependency_not_done():
    """Should not take a Ready task whose hard dependency is not Done, and say why."""
    ts = as_files(task(1, status="Backlog"), task(2, depends_on=[{"id": 1, "soft": False}]))
    t, why = tasks.pick_next(ts)
    assert t is None
    assert "task 2 waits on 1" in why


def test_next_soft_dependency_not_done():
    """Should take a Ready task whose only unfinished dependency is soft."""
    ts = as_files(task(1, status="Backlog"), task(2, depends_on=[{"id": 1, "soft": True}]))
    assert tasks.pick_next(ts)[0]["id"] == 2


def test_next_none_ready():
    """Should say no task is Ready when none is."""
    assert tasks.pick_next(as_files(task(1, status="Backlog"))) == (None, "no task is Ready")


def _board_on_repo_tasks(tmp_path, capsys):
    """Copy the repo's tasks/ into tmp_path, run tasks.py board there, return (stdout, html, task files)."""
    root = Path(__file__).resolve().parents[4]
    shutil.copytree(root / "tasks", tmp_path / "tasks")
    assert tasks.main(["--root", str(tmp_path), "board"]) == 0
    files = sorted((tmp_path / "tasks").glob("*.json"))
    html = (tmp_path / "build" / "task-board.html").read_text()
    return capsys.readouterr().out, html, files


def test_board_embeds_every_task_file(tmp_path, capsys):
    """Should embed exactly as many tasks as there are task files in tasks/."""
    _, html, files = _board_on_repo_tasks(tmp_path, capsys)
    blob = re.search(r'<script type="application/json" id="data">(.*?)</script>', html, re.S).group(1)
    embedded = json.loads(blob)["tasks"]
    assert len(embedded) == len(files)
    assert sorted(t["id"] for t in embedded) == sorted(int(p.stem) for p in files)


def test_board_prints_counts_per_status(tmp_path, capsys):
    """Should print, for every status, the number of task files with that status."""
    out, _, files = _board_on_repo_tasks(tmp_path, capsys)
    printed = dict(line.split(": ") for line in out.splitlines() if line.split(": ")[0] in tasks.STATUSES)
    in_files = Counter(json.loads(p.read_text())["status"] for p in files)
    assert {s: int(n) for s, n in printed.items()} == {s: in_files.get(s, 0) for s in tasks.STATUSES}


def test_board_escapes_script_end_in_data(tmp_path, capsys):
    """Should keep a "</script>" inside a task's text from ending the embedded data early."""
    (tmp_path / "tasks").mkdir()
    (tmp_path / "tasks" / "tags.txt").write_text("\n".join(TAGS) + "\n")
    tasks.write(tmp_path, task(1) | {"notes": "see </script><b>"})
    tasks.main(["--root", str(tmp_path), "board"])
    html = (tmp_path / "build" / "task-board.html").read_text()
    assert "</script><b>" not in html


def test_board_shows_a_summary_why_first(tmp_path):
    """Should embed a task's summary why in the board page and list it as the first row of an opened card's summary, before what (task 201)."""
    (tmp_path / "tasks").mkdir()
    (tmp_path / "tasks" / "tags.txt").write_text("\n".join(TAGS) + "\n")
    why = "The owner could not tell why task 200 was needed; seen in the run report."
    tasks.write(tmp_path, task(1) | {"summary": SUMMARY | {"why": why}})
    assert tasks.main(["--root", str(tmp_path), "board"]) == 0
    html = (tmp_path / "build" / "task-board.html").read_text()
    blob = re.search(r'<script type="application/json" id="data">(.*?)</script>', html, re.S).group(1)
    assert json.loads(blob)["tasks"][0]["summary"]["why"] == why
    rows = html[html.index("const rows = sm"):html.index("depends on")]
    order = ['["why", sm.why]', '["what", ', '["outcome", sm.outcome]', '["scope", sm.scope]',
             '["risk", sm.risk]', '["cost", sm.cost]']
    at = [rows.index(o) for o in order]
    assert at == sorted(at), at


def test_board_server_reads_task_files_per_request(tmp_path):
    """Should serve a changed task title on the next request, and an error once the tasks stop linting."""
    (tmp_path / "tasks").mkdir()
    (tmp_path / "tasks" / "tags.txt").write_text("\n".join(TAGS) + "\n")
    tasks.write(tmp_path, task(1))
    server = tasks.board_server(tmp_path, 0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_address[1]}"

    def get(path):
        with urllib.request.urlopen(url + path) as r:
            return r.read().decode()
    try:
        assert json.loads(get("/tasks.json"))["tasks"][0]["title"] == "Task 1"
        tasks.write(tmp_path, task(1) | {"title": "Renamed"})
        assert json.loads(get("/tasks.json"))["tasks"][0]["title"] == "Renamed"
        assert "Renamed" in get("/")
        tasks.write(tmp_path, task(1) | {"tags": ["ui"]})
        assert "do not lint" in json.loads(get("/tasks.json"))["error"]
    finally:
        server.shutdown()
        server.server_close()


def test_lint_outside_needs_known_value():
    """Should accept outside_needs that lists values from the fixed set, and an empty list."""
    assert tasks.lint(as_files(task(1) | {"outside_needs": ["claude-api"]}, task(2) | {"outside_needs": []}), TAGS) == []


def test_lint_outside_needs_unknown_value():
    """Should fail outside_needs that holds a value outside the fixed set, or is not a list."""
    for bad in (["claude-api", "github"], "claude-api", ["claude-api", "claude-api"]):
        errs = tasks.lint(as_files(task(1) | {"outside_needs": bad}), TAGS)
        assert any("outside_needs" in e for e in errs), bad


def test_lint_owner_verified_date():
    """Should accept owner_verified as a date or empty, and fail any other value."""
    assert tasks.lint(as_files(task(1) | {"owner_verified": "2026-11-17"}, task(2) | {"owner_verified": ""}), TAGS) == []
    for bad in ("yes", True, "17/11/2026"):
        errs = tasks.lint(as_files(task(1) | {"owner_verified": bad}), TAGS)
        assert any("owner_verified" in e for e in errs), bad


def test_lint_decided_for_you_with_or_without_why():
    """Should accept a decided_for_you entry with or without why, and reject a why that is not non-empty text."""
    entry = {"chosen": "a", "rejected": "b", "would_change": "c"}
    assert tasks.lint(as_files(task(1) | {"decided_for_you": [entry, entry | {"why": "a is simpler."}]}), TAGS) == []
    for bad in ("", "  ", None, 3, ["a"]):
        errs = tasks.lint(as_files(task(1) | {"decided_for_you": [entry | {"why": bad}]}), TAGS)
        assert any("decided_for_you" in e for e in errs), bad
    errs = tasks.lint(as_files(task(1) | {"decided_for_you": [entry | {"reason": "x"}]}), TAGS)
    assert any("decided_for_you" in e for e in errs)


# --- task 71: the four-part summary -------------------------------------------------------------

SUMMARY = {"outcome": "The board shows every task.", "scope": "Changes the board page only.",
           "risk": "A task missing from the board; the board test guards it.",
           "cost": "One builder run; task 66 used 455,419 agent tokens."}


def test_lint_summary_with_four_parts():
    """Should accept a summary holding outcome, scope, risk and cost, each non-empty text."""
    assert tasks.lint(as_files(task(72) | {"summary": SUMMARY}, task(5) | {"summary": SUMMARY}), TAGS) == []


@pytest.mark.parametrize("part", tasks.SUMMARY_PARTS)
def test_lint_summary_lacking_a_part(part):
    """Should reject a summary that lacks one of its four parts, whatever the task's id or status."""
    for t in (task(72), task(5), task(5, status="Done") | {"finished": "2026-11-20"}):
        errs = tasks.lint(as_files(t | {"summary": {k: v for k, v in SUMMARY.items() if k != part}}), TAGS)
        assert any(f"summary lacks the part(s) ['{part}']" in e for e in errs), (t["id"], part)


@pytest.mark.parametrize("part", tasks.SUMMARY_PARTS)
@pytest.mark.parametrize("empty", ["", "   ", None, 3, ["text"]])
def test_lint_summary_with_an_empty_part(part, empty):
    """Should reject a summary one of whose parts is empty or not text."""
    errs = tasks.lint(as_files(task(5) | {"summary": SUMMARY | {part: empty}}), TAGS)
    assert any(f"summary part(s) ['{part}'] must be non-empty text" in e for e in errs)


@pytest.mark.parametrize("bad", ["Outcome: x. Scope: y.", ["x"], {}, None, SUMMARY | {"how": "x"}])
def test_lint_summary_not_an_object_of_the_four_parts(bad):
    """Should reject a summary that is not an object, and one with a part outside its parts."""
    assert any("summary" in e for e in tasks.lint(as_files(task(5) | {"summary": bad}), TAGS))


@pytest.mark.parametrize("status", ["Proposed", "Ready"])
def test_lint_new_proposed_or_ready_task_needs_summary(status):
    """Should reject a Proposed or Ready task with an id above 71 that has no summary."""
    errs = tasks.lint(as_files(task(72, status=status)), TAGS)
    assert any(f"a {status} task with an id above 71 needs a summary" in e for e in errs)
    assert tasks.lint(as_files(task(72, status=status) | {"summary": SUMMARY}), TAGS) == []


@pytest.mark.parametrize("status", ["Backlog", "In progress", "Done", "Dropped"])
def test_lint_new_task_of_other_status_passes_without_summary(status):
    """Should not ask a task above 71 for a summary unless it is Proposed or Ready."""
    t = task(72, status=status) | ({"finished": "2026-11-20"} if status in tasks.CLOSED else {})
    assert tasks.lint(as_files(t), TAGS) == []


@pytest.mark.parametrize("task_id", [1, 70, 71])
@pytest.mark.parametrize("status", ["Proposed", "Ready"])
def test_lint_task_up_to_71_passes_with_or_without_summary(task_id, status):
    """Should pass a Proposed or Ready task with an id of 71 or below, with a summary or without one."""
    assert tasks.lint(as_files(task(task_id, status=status)), TAGS) == []
    assert tasks.lint(as_files(task(task_id, status=status) | {"summary": SUMMARY}), TAGS) == []


# --- task 73: the summary's what ----------------------------------------------------------------

WHAT = ["Each skill gets a short list of the commands that must pass for any change to it.",
        "A script runs those lists, and the builder's own check, before any reviewer."]


@pytest.mark.parametrize("what", [WHAT[:1], WHAT, WHAT * 3])
def test_lint_summary_with_a_what_of_one_to_six_texts(what):
    """Should accept a summary whose what is a list of 1 to 6 non-empty texts, for a task above 73 and one up to it."""
    for t in (task(74), task(74, status="Ready"), task(73), task(5)):
        assert tasks.lint(as_files(t | {"summary": SUMMARY | {"what": what}}), TAGS) == [], (t["id"], what)


@pytest.mark.parametrize("bad", ["Each skill gets a list.", {"1": "x"}, None, 3, [], WHAT * 3 + ["x"],
                                 ["x", ""], ["   "], ["x", None], [3], [["x"]]])
def test_lint_summary_with_a_bad_what(bad):
    """Should reject a what that is not a list, is empty, holds more than 6 entries or holds an entry that is not non-empty text, whatever the task's id or status."""
    for t in (task(74), task(73), task(5, status="Done") | {"finished": "2026-11-20"}):
        errs = tasks.lint(as_files(t | {"summary": SUMMARY | {"what": bad}}), TAGS)
        assert any("summary what must be a list of 1 to 6 non-empty texts" in e for e in errs), (t["id"], bad)


@pytest.mark.parametrize("status", ["Proposed", "Ready"])
def test_lint_new_proposed_or_ready_task_needs_what(status):
    """Should reject a Proposed or Ready task with an id above 73 whose summary has no what, and one with no summary at all."""
    errs = tasks.lint(as_files(task(74, status=status) | {"summary": SUMMARY}), TAGS)
    assert any(f"a {status} task with an id above 73 needs a summary what" in e for e in errs), errs
    errs = tasks.lint(as_files(task(74, status=status)), TAGS)
    assert any(f"a {status} task with an id above 71 needs a summary (what, outcome" in e for e in errs), errs


@pytest.mark.parametrize("status", ["Backlog", "In progress", "Done", "Dropped"])
def test_lint_task_above_73_of_other_status_passes_without_what(status):
    """Should not ask a task above 73 for a what unless it is Proposed or Ready."""
    t = task(74, status=status) | ({"finished": "2026-11-20"} if status in tasks.CLOSED else {})
    assert tasks.lint(as_files(t | {"summary": SUMMARY}), TAGS) == []


@pytest.mark.parametrize("task_id", [1, 72, 73])
@pytest.mark.parametrize("status", ["Proposed", "Ready"])
def test_lint_task_up_to_73_passes_with_or_without_what(task_id, status):
    """Should pass a Proposed or Ready task with an id of 73 or below, with a what or without one."""
    assert tasks.lint(as_files(task(task_id, status=status) | {"summary": SUMMARY}), TAGS) == []
    assert tasks.lint(as_files(task(task_id, status=status) | {"summary": SUMMARY | {"what": WHAT}}), TAGS) == []


@pytest.mark.parametrize("part", tasks.SUMMARY_PARTS)
def test_lint_summary_with_what_still_checks_the_other_four(part):
    """Should still reject a summary that has a what but lacks or empties one of the other four parts."""
    full = SUMMARY | {"what": WHAT}
    errs = tasks.lint(as_files(task(74) | {"summary": {k: v for k, v in full.items() if k != part}}), TAGS)
    assert any(f"summary lacks the part(s) ['{part}']" in e for e in errs), part
    errs = tasks.lint(as_files(task(74) | {"summary": full | {part: ""}}), TAGS)
    assert any(f"summary part(s) ['{part}'] must be non-empty text" in e for e in errs), part


# --- task 99: the risk starts with its level ------------------------------------------------------

LEVELLED = {"what": WHAT, "outcome": SUMMARY["outcome"], "scope": SUMMARY["scope"], "cost": SUMMARY["cost"]}


@pytest.mark.parametrize("level", ["Low.", "Medium.", "High."])
@pytest.mark.parametrize("status", ["Proposed", "Ready"])
def test_lint_new_task_whose_risk_starts_with_a_level_passes(level, status):
    """Should accept a Proposed or Ready task with an id of 100 or more whose summary risk starts with Low., Medium. or High."""
    risk = f"{level} A task missing from the board; the board test guards it."
    assert tasks.lint(as_files(task(100, status=status) | {"summary": LEVELLED | {"risk": risk}}), TAGS) == []


@pytest.mark.parametrize("risk", ["A task missing from the board; the board test guards it.", "low. A task missing.",
                                  "Low risk: a task missing.", "Low A task missing.", "Lower. A task missing.",
                                  "None. A task missing.", " Low. A task missing."])
@pytest.mark.parametrize("status", ["Proposed", "Ready"])
def test_lint_new_task_whose_risk_starts_with_no_level(risk, status):
    """Should reject a Proposed or Ready task with an id of 100 or more whose summary risk starts with none of Low., Medium., High."""
    errs = tasks.lint(as_files(task(100, status=status) | {"summary": LEVELLED | {"risk": risk}}), TAGS)
    assert any(f"a {status} task with an id above 99 needs a summary risk that starts with "
               "Low., Medium. or High." in e for e in errs), errs


@pytest.mark.parametrize("status", ["Backlog", "In progress", "Done", "Dropped"])
def test_lint_task_above_99_of_other_status_passes_without_a_level(status):
    """Should not ask a task of 100 or more for a risk level unless it is Proposed or Ready."""
    t = task(100, status=status) | ({"finished": "2026-11-20"} if status in tasks.CLOSED else {})
    assert tasks.lint(as_files(t | {"summary": LEVELLED | {"risk": SUMMARY["risk"]}}), TAGS) == []


@pytest.mark.parametrize("task_id", [1, 74, 99])
@pytest.mark.parametrize("status", ["Proposed", "Ready"])
def test_lint_task_up_to_99_passes_with_or_without_a_level(task_id, status):
    """Should lint a Proposed or Ready task with an id of 99 or below as before: its risk passes with a level or without one."""
    for risk in (SUMMARY["risk"], "Low. " + SUMMARY["risk"]):
        assert tasks.lint(as_files(task(task_id, status=status) | {"summary": LEVELLED | {"risk": risk}}), TAGS) == []


# --- task 201: the summary's why ------------------------------------------------------------------

WHY = ("The owner could not tell from task 200's summary why it was needed, as the run report of "
       "2026-12-04 showed it; without a why he decides blind. Seen happening, not only feared.")
FULL = LEVELLED | {"risk": "Low. " + SUMMARY["risk"]}


@pytest.mark.parametrize("status", ["Proposed", "Ready"])
def test_lint_new_proposed_or_ready_task_needs_why(status):
    """Should reject a Proposed or Ready task added after task 201 whose summary has no why, and name why in the parts a task with no summary needs."""
    errs = tasks.lint(as_files(task(tasks.WHY_FROM_ID, status=status) | {"summary": FULL}), TAGS)
    assert any(f"a {status} task with an id above 201 needs a summary why" in e for e in errs), errs
    errs = tasks.lint(as_files(task(tasks.WHY_FROM_ID, status=status)), TAGS)
    assert any(f"a {status} task with an id above 71 needs a summary (why, what, outcome" in e for e in errs), errs
    assert tasks.lint(as_files(task(tasks.WHY_FROM_ID, status=status) | {"summary": FULL | {"why": WHY}}), TAGS) == []


@pytest.mark.parametrize("empty", ["", "   ", None, 3, ["text"], {"problem": "x"}])
def test_lint_summary_with_an_empty_why(empty):
    """Should reject a why that is not non-empty text, whatever the task's id or status."""
    for t in (task(tasks.WHY_FROM_ID), task(201), task(5, status="Done") | {"finished": "2026-11-20"}):
        errs = tasks.lint(as_files(t | {"summary": FULL | {"why": empty}}), TAGS)
        assert any("summary why must be non-empty text" in e for e in errs), (t["id"], empty)


@pytest.mark.parametrize("task_id", [1, 100, 201])
@pytest.mark.parametrize("status", ["Proposed", "Ready"])
def test_lint_task_up_to_201_passes_with_or_without_why(task_id, status):
    """Should pass a Proposed or Ready task with an id of 201 or below, written before task 201 merged, with a why or without one."""
    assert tasks.lint(as_files(task(task_id, status=status) | {"summary": FULL}), TAGS) == []
    assert tasks.lint(as_files(task(task_id, status=status) | {"summary": FULL | {"why": WHY}}), TAGS) == []


@pytest.mark.parametrize("status", ["Backlog", "In progress", "Done", "Dropped"])
def test_lint_task_above_201_of_other_status_passes_without_why(status):
    """Should not ask a task above 201 for a why unless it is Proposed or Ready."""
    t = task(tasks.WHY_FROM_ID, status=status) | ({"finished": "2026-11-20"} if status in tasks.CLOSED else {})
    assert tasks.lint(as_files(t | {"summary": FULL}), TAGS) == []


def test_lint_for_retry_strings():
    """Should accept for_retry as a list of strings and fail anything else."""
    assert tasks.lint(as_files(task(1) | {"for_retry": ["probe/fake.py: IndexError on a 4th hold"]}), TAGS) == []
    assert any("for_retry" in e for e in tasks.lint(as_files(task(1) | {"for_retry": "fix it"}), TAGS))


def test_lint_advisor_verifier():
    """Should accept advisor as a value of verified_by."""
    assert tasks.lint(as_files(task(1) | {"verified_by": ["reviewer", "advisor"]}), TAGS) == []


def test_lint_verifier_of_line_valid():
    """Should accept verifier_of_line mapping line numbers written (n) in done_means to verifiers."""
    t = task(1) | {"done_means": "(1) A file exists. (2) Labels agree.", "verifier_of_line": {"2": "advisor", "1": "you"}}
    assert tasks.lint(as_files(t, task(2) | {"verifier_of_line": {}}), TAGS) == []


def test_lint_verifier_of_line_key_not_written():
    """Should fail a verifier_of_line key that is not a line number written (n) in done_means."""
    for key in ("3", "(1)", "one"):
        t = task(1) | {"done_means": "(1) A file exists. (2) Labels agree.", "verifier_of_line": {key: "advisor"}}
        errs = tasks.lint(as_files(t), TAGS)
        assert any("verifier_of_line keys" in e for e in errs), key
    unnumbered = task(1) | {"verifier_of_line": {"1": "advisor"}}
    assert any("verifier_of_line keys" in e for e in tasks.lint(as_files(unnumbered), TAGS))


def test_lint_verifier_of_line_value_not_verifier():
    """Should fail a verifier_of_line value that is not a verifier, and a value that is not an object."""
    for value in ("builder", ["advisor"], None):
        t = task(1) | {"done_means": "(1) A file exists.", "verifier_of_line": {"1": value}}
        errs = tasks.lint(as_files(t), TAGS)
        assert any("verifier_of_line values" in e for e in errs), value
    errs = tasks.lint(as_files(task(1) | {"verifier_of_line": ["1", "advisor"]}), TAGS)
    assert any("verifier_of_line must be an object" in e for e in errs)


def test_line_verifiers_map_and_rest():
    """Should give a mapped line its one verifier, every other line all of verified_by, and an unnumbered done_means one line 1."""
    t = task(1) | {"done_means": "(1) a. (2) b. (3) c.", "verified_by": ["script", "you"],
                   "verifier_of_line": {"3": "advisor"}}
    assert tasks.line_verifiers(t) == {"1": {"script", "you"}, "2": {"script", "you"}, "3": {"advisor"}}
    assert tasks.line_verifiers(task(1)) == {"1": {"script"}}


def test_written_lines_only_where_a_line_starts():
    """Should count a (n) at the start of the text, of a text line, or after the punctuation that ends a line, and not one inside a line."""
    dm = "(1) A file. (2) The board shows (7) columns: (3) x; (4) 'y'. (5) z\n(6) w"
    assert tasks.written_lines(dm) == ["1", "2", "3", "4", "5", "6"]
    t = task(1) | {"done_means": "(1) The board shows (7) columns.", "verifier_of_line": {"7": "advisor"}}
    assert any("verifier_of_line keys" in e for e in tasks.lint(as_files(t), TAGS))


def test_written_lines_not_after_abbreviation():
    """Should not count a (n) after an abbreviation that never ends a sentence, such as e.g. or i.e., and still count one after etc."""
    dm = "(1) A case, e.g. (2) items, i.e. (3) pairs, cf. (4) x vs. (5) y. (2) Two, etc. (3) Three. E.g. (9) z"
    assert tasks.written_lines(dm) == ["1", "2", "3"]


def test_lint_outside_problems():
    """Should accept outside_problems as a non-empty list of a file and its problem, and fail anything else."""
    good = [{"file": "DECISIONS.md", "problem": "names no owner for monitoring"}]
    assert tasks.lint(as_files(task(1, status="Proposed") | {"outside_problems": good}), TAGS) == []
    for bad in ([], "DECISIONS.md", [{"file": "DECISIONS.md"}], [{"file": "", "problem": "x"}]):
        errs = tasks.lint(as_files(task(1, status="Proposed") | {"outside_problems": bad}), TAGS)
        assert any("outside_problems" in e for e in errs), bad


def test_lint_advisor_and_you_on_unmapped_line():
    """Should fail a task whose verified_by holds advisor and you while a line is mapped to neither, and pass once every line is mapped."""
    dm = "(1) A file exists. (2) Labels agree."
    both = task(1) | {"done_means": dm, "verified_by": ["advisor", "you"], "verifier_of_line": {"2": "advisor"}}
    errs = tasks.lint(as_files(both), TAGS)
    assert any("advisor and you" in e and "['1']" in e for e in errs)
    unnumbered = task(1) | {"verified_by": ["advisor", "you"]}
    assert any("advisor and you" in e for e in tasks.lint(as_files(unnumbered), TAGS))
    mapped = both | {"verifier_of_line": {"1": "you", "2": "advisor"}}
    assert tasks.lint(as_files(mapped), TAGS) == []
    assert tasks.lint(as_files(task(1) | {"verified_by": ["advisor", "reviewer"]}), TAGS) == []


# --- tasks at once (task 61) -----------------------------------------------------------------

SKILLS = ["agent-spec", "agent-spec-to-pytest-bdd", "manage"]


def iterate(task_id, skill):
    return task(task_id) | {"runs_as": "iterate", "title": f"Iterate {skill}: one change"}


def batch_ids(*ts, n=2, room=10):
    return [t["id"] for t in tasks.pick_batch(as_files(*ts), n, SKILLS, room, {})[0]]


def test_batch_independent_tasks_taken_together():
    """Should take two Ready tasks with no shared protected path, no hard dependency and the same tag."""
    assert batch_ids(task(1, may_edit=["DECISIONS.md"]), task(2, may_edit=[".claude/skills/manage/"])) == [1, 2]


def test_batch_hard_dependency_between_tasks():
    """Should never take two tasks one of which hard-depends on the other, in either direction."""
    a, b = task(1), task(2, depends_on=[{"id": 1, "soft": False}])
    assert tasks.conflict(a, b, SKILLS) == "task 2 hard-depends on task 1"
    assert tasks.conflict(b, a, SKILLS) == "task 2 hard-depends on task 1"


def test_batch_soft_dependency_between_tasks():
    """Should take two tasks one of which only soft-depends on the other."""
    a, b = task(1), task(2, depends_on=[{"id": 1, "soft": True}])
    assert tasks.conflict(a, b, SKILLS) is None
    assert batch_ids(a, b) == [1, 2]


@pytest.mark.parametrize("mine, theirs", [
    (["DECISIONS.md"], ["DECISIONS.md"]),
    ([".claude/skills/manage/"], [".claude/skills/manage/SKILL.md"]),
    (["eval/*/grading*.json"], ["eval/agent-spec/grading.json"]),
])
def test_batch_shared_protected_path(mine, theirs):
    """Should take only the first of two tasks whose may_edit name one protected path, also through a folder or a *."""
    a, b = task(1, may_edit=mine), task(2, may_edit=theirs)
    assert "both may edit" in tasks.conflict(a, b, SKILLS)
    assert batch_ids(a, b) == [1]


def test_batch_protected_paths_that_do_not_meet():
    """Should take both tasks when their may_edit name different paths, even a sibling of a named folder."""
    a = task(1, may_edit=[".claude/skills/manage/"])
    b = task(2, may_edit=[".claude/skills/manage-extra/x.md", "eval/agent-spec/calibration/"])
    assert batch_ids(a, b) == [1, 2]


def test_batch_two_iterate_tasks_on_one_skill():
    """Should take one iterate task per skill: a second on the same skill waits, one on another skill joins."""
    assert batch_ids(iterate(1, "agent-spec"), iterate(2, "agent-spec")) == [1]
    assert batch_ids(iterate(1, "agent-spec"), iterate(2, "agent-spec-to-pytest-bdd")) == [1, 2]


def test_batch_iterate_task_beside_other_task():
    """Should take a build task beside an iterate task when it may edit no path of that skill (task 115 holds back one that may: test_iterate_order.py)."""
    assert batch_ids(iterate(1, "agent-spec"), task(2, may_edit=[".claude/skills/manage/"])) == [1, 2]


def test_batch_iterate_task_naming_no_skill():
    """Should count an iterate task that names no skill, or two, as iterating every skill."""
    unnamed = task(2) | {"runs_as": "iterate", "title": "One change", "item": ""}
    assert batch_ids(iterate(1, "manage"), unnamed) == [1]
    both = task(2) | {"runs_as": "iterate", "title": "Iterate agent-spec and manage"}
    assert batch_ids(iterate(1, "manage"), both) == [1]


def test_batch_n_caps_the_batch():
    """Should take at most n tasks, in the order next would take them, and n = 1 is one at a time."""
    ts = [task(1), task(2, priority="high"), task(3), task(4)]
    assert batch_ids(*ts, n=3) == [2, 1, 3]
    assert batch_ids(*ts, n=1) == [tasks.pick_next(as_files(*ts))[0]["id"]] == [2]
    _, why = tasks.pick_batch(as_files(*ts), 3, SKILLS, 10, {})
    assert "task 4: 3 task(s) at once is the limit" in why


def test_batch_skips_conflict_and_fills_from_later_tasks():
    """Should leave out a task that conflicts with one taken and take the next independent one instead."""
    ts = [task(1, may_edit=["DECISIONS.md"]), task(2, may_edit=["DECISIONS.md"]), task(3)]
    assert batch_ids(*ts) == [1, 3]


def test_batch_none_takeable():
    """Should say why when no task can be taken, as next does."""
    assert tasks.pick_batch(as_files(task(1, status="Backlog")), 2, SKILLS, 10, {}) == ([], "no task is Ready")


def test_batch_cli_reads_n_from_limits(repo, capsys):
    """Should take tasks_at_once from limits.json when no n is given, and an n given on the command line over it."""
    repo.write_task(task(3))
    repo.write("tasks/tags.txt", "\n".join(TAGS) + "\n")
    repo.commit("three tasks")  # limits.json: 10 task merges per review, 2 tasks at once
    assert tasks.main(["--root", str(repo.path), "--base", BASE, "batch"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[:2] == ["task 1: Task 1", "task 2: Task 2"] and lines[2].startswith("why: ")
    assert tasks.main(["--root", str(repo.path), "--base", BASE, "batch", "3"]) == 0
    assert capsys.readouterr().out.startswith("task 1: Task 1\ntask 2: Task 2\ntask 3: Task 3\n")


# --- the task limit (task 68) ----------------------------------------------------------------

def merges_used(repo, n):
    """Two task merges, the review tag, then n task merges, with tasks 1 and 2 Ready and independent."""
    repo.write("tasks/tags.txt", "\n".join(TAGS) + "\n")
    repo.commit("tags")
    for i in (101, 102):
        repo.merge_task(i)
    repo.git("tag", "review/2026-11-19")
    for i in range(3, 3 + n):
        repo.merge_task(i)


@pytest.mark.parametrize("used, taken", [(9, ["task 1: Task 1"]), (10, [])])
def test_batch_takes_no_more_than_merges_left(repo, capsys, used, taken):
    """Should take at most the task limit minus the task merges since the latest review tag: 9 of 10 used and 2 independent Ready tasks gives 1 task, 10 of 10 gives none, and the why line names each task left out for it."""
    merges_used(repo, used)
    assert tasks.merges_left(repo.path, BASE) == 10 - used
    code = tasks.main(["--root", str(repo.path), "--base", BASE, "batch"])
    lines = capsys.readouterr().out.splitlines()
    assert code == (0 if taken else 1)
    assert lines[:-1] == taken
    left = [i for i in (1, 2) if f"task {i}: Task {i}" not in taken]
    for i in left:
        assert (f"task {i}: the task limit leaves room for {10 - used} more task merge(s) before the next "
                f"review tag") in lines[-1], i
    assert lines[-1].startswith("why: " if taken else "no task to take: ")


def test_batch_counts_every_task_merge_with_no_review_tag(repo, capsys):
    """Should count every task merge on the working branch when it has no review tag yet: 9 task merges and 2 independent Ready tasks gives 1 task."""
    repo.write("tasks/tags.txt", "\n".join(TAGS) + "\n")
    repo.commit("tags")
    for i in range(3, 12):
        repo.merge_task(i)
    assert tasks.merges_left(repo.path, BASE) == 1
    assert tasks.main(["--root", str(repo.path), "--base", BASE, "batch"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[:-1] == ["task 1: Task 1"]
    assert "task 2: the task limit leaves room for 1 more task merge(s) before the next review tag" in lines[-1]


@pytest.mark.parametrize("command", [["lint"], ["list"], ["next"], ["board"]])
def test_base_refused_outside_batch(repo, capsys, command):
    """Should exit 2 with the usage, not ignore --base, for every subcommand but batch."""
    repo.write("tasks/tags.txt", "\n".join(TAGS) + "\n")
    repo.commit("tags")
    assert tasks.main(["--root", str(repo.path), "--base", BASE, *command]) == 2
    assert "Usage" in capsys.readouterr().out
    assert tasks.main(["--root", str(repo.path), *command]) in (0, 1)


def test_batch_cli_fails_when_git_cannot_count(tmp_path, capsys, monkeypatch):
    """Should exit 2 with one FAIL line, not a traceback, when the root is not a git repo, so the task merges cannot be counted."""
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))  # no repo found above tmp_path
    (tmp_path / "tasks").mkdir()
    (tmp_path / "tasks/tags.txt").write_text("\n".join(TAGS) + "\n")
    tasks.write(tmp_path, task(1))
    (tmp_path / ".claude/skills/manage").mkdir(parents=True)
    (tmp_path / tasks.LIMITS).write_text(json.dumps({"task_merges_per_review": 10, "tasks_at_once": 2}))
    assert tasks.main(["--root", str(tmp_path), "--base", BASE, "batch"]) == 2
    out = capsys.readouterr().out.splitlines()
    assert len(out) == 1 and out[0].startswith("FAIL git")


@pytest.mark.parametrize("limits, said", [(None, "cannot be read from"), ({"tasks_at_once": 2}, "it is missing")])
def test_batch_cli_task_merges_per_review_missing(tmp_path, capsys, limits, said):
    """Should exit 2 with one line naming task_merges_per_review and limits.json, with no traceback, when n is given on the command line and limits.json is missing or lacks the key."""
    (tmp_path / "tasks").mkdir()
    (tmp_path / "tasks/tags.txt").write_text("\n".join(TAGS) + "\n")
    tasks.write(tmp_path, task(1))
    if limits is not None:
        (tmp_path / ".claude/skills/manage").mkdir(parents=True)
        (tmp_path / tasks.LIMITS).write_text(json.dumps(limits))
    assert tasks.main(["--root", str(tmp_path), "batch", "2"]) == 2
    out = capsys.readouterr().out.splitlines()
    assert len(out) == 1 and out[0].startswith("FAIL task_merges_per_review")
    assert said in out[0] and tasks.LIMITS in out[0]


def test_limits_keys_hold_integers_of_1_or_more():
    """Should ship tasks_at_once and task_merges_per_review in limits.json, each an integer of 1 or more, whatever values the owner sets."""
    limits = json.loads((Path(__file__).resolve().parents[1] / "limits.json").read_text())
    for key in ("tasks_at_once", "task_merges_per_review"):
        assert isinstance(limits[key], int) and not isinstance(limits[key], bool) and limits[key] >= 1, key


@pytest.mark.parametrize("limits, said", [({"task_merges_per_review": 10}, "it is missing"),
                                          ({"task_merges_per_review": 10, "tasks_at_once": 0}, "it is 0")])
def test_batch_cli_tasks_at_once_missing_or_zero(tmp_path, capsys, limits, said):
    """Should exit 2 with one line naming tasks_at_once and limits.json, with no traceback and not as no task to take, when tasks_at_once is missing or 0."""
    (tmp_path / "tasks").mkdir()
    (tmp_path / "tasks/tags.txt").write_text("\n".join(TAGS) + "\n")
    tasks.write(tmp_path, task(1))
    (tmp_path / ".claude/skills/manage").mkdir(parents=True)
    (tmp_path / tasks.LIMITS).write_text(json.dumps(limits))
    assert tasks.main(["--root", str(tmp_path), "batch"]) == 2
    out = capsys.readouterr().out.splitlines()
    assert len(out) == 1 and out[0].startswith("FAIL tasks_at_once in .claude/skills/manage/limits.json")
    assert said in out[0] and "no task to take" not in out[0]
