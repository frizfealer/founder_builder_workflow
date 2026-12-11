"""Task 229, part B: a task's token guess is a field lint reads, token_guess, and tasks.py guess <tag>
computes it from the agent tokens of finished tasks."""
import json
import re

import pytest

import tasks
from conftest import SKILL, TAGS, task

LATER = "2026-12-11"  # a day after TOKEN_GUESS_AFTER


def finished(task_id, agents, tags=("manager",), status="Done", runs_as="build"):
    return task(task_id, status=status) | {"finished": "2026-12-01", "tags": list(tags), "runs_as": runs_as,
                                           "tokens": {"agents": agents, "main_session": "not recorded"}}


def guess(tmp_path, capsys, files, tag):
    (tmp_path / "tasks").mkdir()
    (tmp_path / "tasks/tags.txt").write_text("\n".join(TAGS) + "\n")
    for t in files:
        (tmp_path / f"tasks/{t['id']:03d}.json").write_text(json.dumps(t))
    code = tasks.main(["--root", str(tmp_path), "guess", tag])
    return code, capsys.readouterr().out


def test_guess_prints_count_middle_half_and_median_of_finished_tasks_with_the_tag(tmp_path, capsys):
    """Should count only Done tasks from id 150 on that carry the tag, ran as an agent's task and have tokens, and print their middle half and median."""
    counted = [finished(150 + i, agents) for i, agents in
               enumerate([100_000, 200_000, 300_000, 400_000, 500_000, 600_000, 700_000])]
    left_out = [finished(149, 9_000_000),                                   # below id 150
                finished(170, 9_000_000, tags=["repo"]),                    # another tag
                finished(171, 9_000_000, status="Dropped"),                 # not finished by its work
                finished(172, 0, runs_as="you"),                            # the owner's own task
                finished(173, 0) | {"tokens": None},                        # no tokens recorded
                task(174, status="In progress") | {"tags": ["manager"]}]           # not finished
    code, out = guess(tmp_path, capsys, counted + left_out, "manager")
    assert code == 0
    assert out.splitlines() == ["tag manager: 7 finished task(s) from id 150 on",
                                "middle half: 200,000 to 600,000",
                                "median: 400,000",
                                'token_guess: {"low": 200000, "high": 600000}']


def test_guess_raises_a_low_under_the_floor_in_the_field_it_gives(tmp_path, capsys):
    """Should print the middle half as it is, and a token_guess whose low is the floor when the first quartile is under it."""
    code, out = guess(tmp_path, capsys, [finished(150 + i, a) for i, a in enumerate([50_000, 60_000, 70_000])],
                      "manager")
    assert code == 0
    assert out.splitlines() == ["tag manager: 3 finished task(s) from id 150 on",
                                "middle half: 50,000 to 70,000",
                                "median: 60,000",
                                'token_guess: {"low": 200000, "high": 200000} (its low raised to the floor of 200,000)']


def test_guess_with_one_task_gives_its_tokens(tmp_path, capsys):
    """Should give the one task's tokens as the middle half and the median."""
    code, out = guess(tmp_path, capsys, [finished(150, 345_000)], "manager")
    assert code == 0
    assert "middle half: 345,000 to 345,000" in out and "median: 345,000" in out


def test_guess_with_no_finished_task_of_the_tag_exits_1(tmp_path, capsys):
    """Should say no finished task carries the tag, and exit 1."""
    code, out = guess(tmp_path, capsys, [finished(150, 345_000)], "repo")
    assert (code, out.strip()) == (1, "no finished task from id 150 on carries the tag repo")


def test_guess_refuses_a_tag_not_in_tags_txt(tmp_path, capsys):
    """Should exit 2 for a tag tasks/tags.txt does not hold."""
    code, out = guess(tmp_path, capsys, [finished(150, 345_000)], "nope")
    assert code == 2 and "'nope' is not a tag of tasks/tags.txt" in out


def test_guess_runs_while_a_new_draft_fails_lint(tmp_path, capsys):
    """Should give the guess while the draft it is for fails lint for want of token_guess, leaving that task out and saying so."""
    draft = task(230, status="Proposed") | {"added": LATER, "tags": ["manager"]}
    assert tasks.lint_task("230.json", draft, TAGS)
    code, out = guess(tmp_path, capsys, [finished(150, 345_000), draft], "manager")
    assert code == 0
    assert out.splitlines() == ["tag manager: 1 finished task(s) from id 150 on",
                                "middle half: 345,000 to 345,000",
                                "median: 345,000",
                                'token_guess: {"low": 345000, "high": 345000}',
                                "left out 1 task(s) that fail tasks.py lint"]


def test_the_cutoff_is_the_day_task_229_merged():
    """Should hold TOKEN_GUESS_AFTER at the finished date of task 229 once it is Done, the merge date done_means (5) names."""
    t = json.loads((SKILL.parents[2] / "tasks/229.json").read_text())
    if t["status"] == "Done":
        assert t["finished"] == tasks.TOKEN_GUESS_AFTER


def test_guess_without_a_tag_prints_usage(capsys):
    """Should print the usage and exit 2 when no tag is given."""
    assert tasks.main(["guess"]) == 2
    assert "tasks.py guess <tag>" in capsys.readouterr().out


# --- lint ------------------------------------------------------------------------------------------

def later(status="Proposed", runs_as="build", **fields):
    return task(1, status=status) | {"added": LATER, "runs_as": runs_as} | fields


@pytest.mark.parametrize("status", ["Proposed", "Ready"])
@pytest.mark.parametrize("runs_as", ["build", "iterate", "measurement"])
def test_lint_fails_a_later_draft_without_token_guess(status, runs_as):
    """Should fail a Proposed or Ready task added after the cutoff that runs as an agent's task and has no token_guess, naming the guess command."""
    errs = tasks.lint_task("001.json", later(status, runs_as), TAGS)
    assert errs == [f"001.json: a {status} task that runs as {runs_as} and was added after 2026-12-10 needs "
                    f"token_guess, {{\"low\": <int>, \"high\": <int>}}: the middle half `tasks.py guess <tag>` "
                    f"prints for one of its tags, its low not under 200,000"]


@pytest.mark.parametrize("t", [
    later(runs_as="you"),                                    # the owner's own task
    later(status="Backlog"), later(status="Done", finished="2026-12-12"),
    task(1) | {"added": "2026-12-10"},                       # added on the day task 229 merged
], ids=["runs-as-you", "backlog", "done", "added-on-the-cutoff"])
def test_lint_passes_a_task_the_rule_leaves_out(t):
    """Should pass, without token_guess, a task the owner runs, one not Proposed or Ready, and one added up to the cutoff."""
    assert tasks.lint_task("001.json", t, TAGS) == []


def test_lint_passes_a_later_draft_with_a_guess_from_the_floor_up():
    """Should pass a later draft whose low is the floor and not above its high."""
    assert tasks.lint_task("001.json", later(token_guess={"low": 200_000, "high": 200_000}), TAGS) == []
    assert tasks.lint_task("001.json", later(token_guess={"low": 320_000, "high": 850_000}), TAGS) == []


def test_lint_fails_a_low_under_the_floor():
    """Should fail a Proposed or Ready task whose low is under 200,000."""
    for status in ["Proposed", "Ready"]:
        errs = tasks.lint_task("001.json", later(status, token_guess={"low": 199_999, "high": 400_000}), TAGS)
        assert errs == ["001.json: token_guess low 199,999 is under the floor of 200,000 no guess goes below "
                        "(root DECISIONS.md); raise it to at least that"], status


def test_lint_fails_a_low_above_its_high():
    """Should fail a token_guess whose low is above its high."""
    errs = tasks.lint_task("001.json", later(token_guess={"low": 500_000, "high": 400_000}), TAGS)
    assert errs == ["001.json: token_guess low 500,000 is above its high 400,000; write the middle half "
                    "`tasks.py guess <tag>` prints for one of its tags, its low not under 200,000"]


@pytest.mark.parametrize("value", [[200_000, 400_000], {"low": 200_000}, {"low": "200000", "high": 400_000},
                                   {"low": True, "high": 400_000}, {"low": 200_000, "high": 400_000, "x": 1}, None])
def test_lint_fails_a_token_guess_of_another_shape(value):
    """Should fail a token_guess that is not two whole numbers, low and high."""
    errs = tasks.lint_task("001.json", later(token_guess=value), TAGS)
    assert errs == ['001.json: token_guess must be {"low": <int>, "high": <int>}, the middle half `tasks.py '
                    'guess <tag>` prints for one of its tags, its low not under 200,000']


def test_task_fields_describes_token_guess_and_the_guess_command():
    """Should give token_guess a row of the field table and say in Cost what tasks.py guess prints and that lint reads the field, pointing to the floor's one place."""
    t = " ".join((SKILL / "references/task-fields.md").read_text().split())
    row = next(line for line in (SKILL / "references/task-fields.md").read_text().splitlines()
               if line.startswith("| `token_guess` |"))
    for part in ['`{"low": <int>, "high": <int>}`', "rejects any other shape and a low above its high",
                 "a low under the floor, `TOKEN_GUESS_FLOOR` in `scripts/tasks.py`",
                 "runs as build, iterate or measurement, was added after 2026-12-10, and has none"]:
        assert part in row, part
    cost = t[t.index("- **Cost:**"):t.index("A Ready task must have")]
    for part in ["`python3 scripts/tasks.py guess <tag>` reads it from the record: of the tasks from id 150 on that "
                 "are Done, ran as build, iterate or measurement, have `tokens` and carry the tag, it prints how "
                 "many they are, their middle half and their median, and the `token_guess` they give",
                 "the same range goes in `token_guess`, which lint reads",
                 "the scripts hold that floor in one place, `TOKEN_GUESS_FLOOR` in `scripts/tasks.py`"]:
        assert part in cost, part
    assert "200,000" not in t and tasks.TOKEN_GUESS_AFTER == "2026-12-10" and tasks.GUESS_FROM_ID == 150


def test_the_floor_is_written_once_in_the_scripts():
    """Should write the number 200,000 in one place in the manager's scripts, the constant lint and guess read."""
    found = [(p.name, m.group()) for p in sorted((SKILL / "scripts").glob("*.py"))
             for m in re.finditer(r"(?<![\d_,.])200[_,]?000(?![\d_,])", p.read_text())]
    assert found == [("tasks.py", "200_000")]
    assert tasks.TOKEN_GUESS_FLOOR == 200_000
