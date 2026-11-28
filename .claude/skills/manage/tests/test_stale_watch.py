"""Task 143: an iterate result is watched for what its eval's trials read. An eval whose name is no
skill folder's (manage-reviewer) names its skill in grading.json and the paths of that skill its
trials read in reads.txt; checks.py stale and tasks.py batch watch those paths and the eval's
folder, and fail closed on a name they cannot resolve. The cases run in throwaway repos."""
import json

import pytest

import checks
import tasks
from conftest import BASE, SKILL, TAGS, task

REAL_EVAL = SKILL.parents[2] / "eval/manage-reviewer"
REVIEWER = ".claude/skills/manage/agents/reviewer.md"


def kept_branch(repo, name):
    """A result branch cut from BASE with one commit the working branch has not merged."""
    repo.git("switch", "-q", "-c", name, BASE)
    repo.write(f"eval/{name.split('/')[1]}/results/{name.split('/')[2]}/trial.json", "{}\n")
    repo.commit(f"{name}: trial")
    repo.git("switch", "-q", BASE)


def reviewer_eval(repo):
    """The manager skill with its reviewer and other files, and eval/manage-reviewer/ with the
    real grading.json's skill and the real reads.txt."""
    repo.write(".claude/skills/manage/SKILL.md", "# manage\n")
    repo.write(REVIEWER, "# reviewer\n")
    repo.write(".claude/skills/manage/scripts/checks.py", "# checks\n")
    skill = json.loads((REAL_EVAL / "grading.json").read_text())["skill"]
    repo.write("eval/manage-reviewer/grading.json", json.dumps({"skill": skill}) + "\n")
    repo.write("eval/manage-reviewer/reads.txt", (REAL_EVAL / "reads.txt").read_text())
    repo.commit("the manager's reviewer and its eval")


def stale(repo, monkeypatch, capsys, name, branch):
    monkeypatch.chdir(repo.path)
    code = checks.main(["--base", BASE, "stale", name, branch])
    return code, capsys.readouterr().out


# --- (1) and (2) checks.py stale on an eval whose name is no skill folder's ----------------------

def test_stale_fails_naming_a_file_the_trials_read_of_an_eval_named_for_no_skill(repo, monkeypatch, capsys):
    """Should fail checks.py stale on a result branch of eval/manage-reviewer once the working branch changed the reviewer's instructions, naming that file."""
    reviewer_eval(repo)
    kept_branch(repo, "iterate/manage-reviewer/it1")
    assert stale(repo, monkeypatch, capsys, "manage-reviewer", "iterate/manage-reviewer/it1")[0] == 0
    repo.write(REVIEWER, "# reviewer, changed\n")
    repo.commit("a task changed the reviewer")
    code, out = stale(repo, monkeypatch, capsys, "manage-reviewer", "iterate/manage-reviewer/it1")
    assert code == 1
    assert REVIEWER in out


def test_stale_passes_when_only_other_files_of_the_skill_changed(repo, monkeypatch, capsys):
    """Should pass checks.py stale on a result branch of eval/manage-reviewer when the working branch changed only other files of the manager's folder, saying what it watched; a change in the eval's folder still fails it."""
    reviewer_eval(repo)
    kept_branch(repo, "iterate/manage-reviewer/it1")
    repo.write(".claude/skills/manage/SKILL.md", "# manage, changed\n")
    repo.write(".claude/skills/manage/scripts/checks.py", "# checks, changed\n")
    repo.commit("a task changed the manager's scripts and text")
    code, out = stale(repo, monkeypatch, capsys, "manage-reviewer", "iterate/manage-reviewer/it1")
    assert code == 0, out
    assert f"has not changed {REVIEWER}, eval/manage-reviewer/ since" in out
    repo.write("eval/manage-reviewer/PROMPT.md", "changed\n")
    repo.commit("a task changed the eval's prompt")
    code, out = stale(repo, monkeypatch, capsys, "manage-reviewer", "iterate/manage-reviewer/it1")
    assert code == 1 and "eval/manage-reviewer/PROMPT.md" in out


# --- (3) tasks.py batch on the same eval -----------------------------------------------------------

def plan(repo, capsys, iterate_status, kept):
    """tasks.py batch on an iterate task on eval/manage-reviewer and two build tasks of the
    manager's folder: one that may edit the reviewer, one that may edit only its scripts."""
    reviewer_eval(repo)
    repo.write("tasks/tags.txt", "\n".join(TAGS) + "\n")
    iterate = task(1, status=iterate_status, may_edit=[REVIEWER]) | {
        "runs_as": "iterate", "title": "Manager: the reviewer stops one mistake",
        "item": "One /iterate round on the manager's reviewer, measured with eval/manage-reviewer"}
    if iterate_status == "Needs you":
        iterate["needs_you"] = {"question": "Keep it?", "recommendation": "yes", "leaves_open": "nothing",
                                "if_vetoed": "It stays parked."}
    repo.write_task(iterate)
    repo.write_task(task(2, may_edit=[".claude/skills/manage/agents/"]))
    repo.write_task(task(3, may_edit=[".claude/skills/manage/scripts/", ".claude/skills/manage/SKILL.md"]))
    repo.commit("an iterate task on the reviewer, two tasks on the manager")
    if kept:
        kept_branch(repo, "iterate/manage-reviewer/it1")
    code = tasks.main(["--root", str(repo.path), "--base", BASE, "batch", "3"])
    return code, capsys.readouterr().out


@pytest.mark.parametrize("status, kept, taken", [("Ready", False, ["1", "3"]),
                                                 ("In progress", False, ["3"]),
                                                 ("Needs you", True, ["3"])])
def test_batch_holds_back_a_task_on_what_the_trials_read_and_not_one_on_other_paths(
        repo, capsys, status, kept, taken):
    """Should leave out a task whose may_edit names the reviewer's instructions while the iterate task on eval/manage-reviewer is Ready, In progress, or Needs you with its result branch kept, and take the task that may edit only other paths of the manager's folder."""
    code, out = plan(repo, capsys, status, kept)
    assert code == 0, out
    assert [line.split(":")[0].split()[1] for line in out.splitlines() if line.startswith("task ")] == taken
    assert ("task 2: waits on iterate task 1 on manage-reviewer, which is " + status) in out
    assert "may edit .claude/skills/manage/agents/ and its merge would make that result stale" in out
    assert "task 3: waits" not in out


def test_batch_takes_the_task_once_the_parked_iterate_task_keeps_no_branch(repo, capsys):
    """Should take the task that may edit the reviewer's instructions when the iterate task on eval/manage-reviewer is Needs you with no result branch kept."""
    code, out = plan(repo, capsys, "Needs you", kept=False)
    assert code == 0, out
    assert out.startswith("task 2: Task 2\ntask 3: Task 3\n")


# --- (4) an eval named for its skill, with no list, as before --------------------------------------

def test_an_eval_named_for_its_skill_with_no_list_watches_the_whole_skill_and_eval_folder(repo, monkeypatch, capsys):
    """Should watch the whole skill folder and the eval folder of an eval whose name is a skill folder's and that lists nothing, and flag a change anywhere in that folder."""
    repo.write(".claude/skills/manage/SKILL.md", "# manage\n")
    repo.write("eval/manage/grading.json", '{"skill": "manage"}\n')
    repo.commit("the manager's own eval")
    assert tasks.watched_paths(repo.path, "manage", BASE) == [".claude/skills/manage/", "eval/manage/"]
    kept_branch(repo, "iterate/manage/it1")
    repo.write(".claude/skills/manage/scripts/tasks.py", "# changed\n")
    repo.commit("a task changed the manager's scripts")
    code, out = stale(repo, monkeypatch, capsys, "manage", "iterate/manage/it1")
    assert code == 1 and ".claude/skills/manage/scripts/tasks.py" in out


# --- (5) fail closed ------------------------------------------------------------------------------

@pytest.mark.parametrize("files", [{}, {"eval/orphan/README.md": "# orphan\n"},
                                   {"eval/orphan/grading.json": '{"metrics": []}\n'},
                                   {"eval/orphan/grading.json": "{not json\n"}],
                         ids=["no folder", "no grading.json", "no skill in grading.json", "unreadable grading.json"])
def test_stale_exits_non_zero_for_a_name_it_cannot_resolve(repo, monkeypatch, capsys, files):
    """Should exit checks.py stale non-zero, saying it cannot tell what to watch, for a name that is neither a skill folder nor an eval whose grading.json names its skill."""
    if files:
        for path, text in files.items():
            repo.write(path, text)
        repo.commit("an eval folder that names no skill")
    kept_branch(repo, "iterate/orphan/it1")
    code, out = stale(repo, monkeypatch, capsys, "orphan", "iterate/orphan/it1")
    assert code == 2
    assert ("orphan is neither a skill folder nor an eval whose grading.json names its skill, so what its "
            "trials read is unknown") in out


def test_stale_exits_non_zero_when_the_list_names_a_path_the_skill_does_not_hold(repo, monkeypatch, capsys):
    """Should exit checks.py stale non-zero, naming the path, when the eval's reads.txt lists a path its skill's folder does not hold, so a misspelt list watches nothing in its place."""
    reviewer_eval(repo)
    repo.write("eval/manage-reviewer/reads.txt", "agents/reveiwer.md\n")
    repo.commit("a misspelt list")
    kept_branch(repo, "iterate/manage-reviewer/it1")
    code, out = stale(repo, monkeypatch, capsys, "manage-reviewer", "iterate/manage-reviewer/it1")
    assert code == 2
    assert "eval/manage-reviewer/reads.txt lists agents/reveiwer.md, which .claude/skills/manage/ does not hold" in out


def test_batch_exits_2_when_an_eval_folder_cannot_be_resolved(repo, capsys):
    """Should exit tasks.py batch with 2, naming the eval, when an eval folder names no skill and is no skill folder's, since the wait rule cannot tell what its result watches."""
    repo.write("tasks/tags.txt", "\n".join(TAGS) + "\n")
    repo.write("eval/orphan/README.md", "# orphan\n")
    repo.commit("an eval folder that names no skill")
    assert tasks.main(["--root", str(repo.path), "--base", BASE, "batch"]) == 2
    assert "FAIL orphan is neither a skill folder nor an eval" in capsys.readouterr().out


# --- (6) the reviewer's eval names what its trials read ---------------------------------------------

def test_the_reviewer_eval_names_the_reviewer_as_what_its_trials_read(repo):
    """Should have eval/manage-reviewer's real reads.txt and grading.json give the reviewer's instructions and the eval's folder as what is watched, and nothing else of the manager."""
    reviewer_eval(repo)
    assert tasks.watched_paths(repo.path, "manage-reviewer", BASE) == [REVIEWER, "eval/manage-reviewer/"]
