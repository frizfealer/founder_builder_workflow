"""Task 273: the scripts, not the manager's reading, decide which commands run. checks.py verify runs
no given check the lists already cover and runs the task lint in every pass; tasks.py lint refuses two
wordings in the done_means of a task not yet started; and checks.py try-merge runs nothing when the
working branch changed only files under tasks/."""
import json
import re
import shutil

import pytest

import checks
import tasks
from conftest import BASE, SKILL, TAGS, task
from test_hook_gates import MERGE, hook, run  # noqa: F401  run: a fixture
from test_reviewer_commands import ran
from test_skill_text import step
from test_verify import branch
from test_verify_record import saved_review, tip

ONE, TWO = "cd web && echo one >> ../ran.txt", "cd web && echo two >> ../ran.txt"


@pytest.fixture
def listed(run, tmp_path):
    """Task 1's branch, which touches the skill alpha whose list holds ONE and TWO, and its worktree,
    during a run."""
    run.write(".gitignore", "build/\nran.txt\n")
    run.write("web/a.txt", "a\n")
    run.write(".claude/skills/alpha/verify.txt", f"{ONE}\n{TWO}\n")
    run.commit("alpha lists two commands")
    return branch(run, tmp_path, {".claude/skills/alpha/SKILL.md": "# alpha\n"}, name="task/001")


def verify(repo, name, path, *given):
    return checks.check_verify(repo.path, 1, name, path, list(given), base=BASE)


def record_entries(repo):
    """The list the task's last verify record holds, as it is written."""
    value = [v for k, v in checks.run_state(repo.path) if k == checks.VERIFY_STATE][-1]
    return json.loads(value.split(" ", 3)[3])


# --- (1) a given check the lists already cover ---------------------------------------------------

@pytest.mark.parametrize("check, stands", [
    (ONE, [ONE]),
    ("cd web && echo one >> ../ran.txt && echo two >> ../ran.txt", [ONE, TWO]),
    ("cd ./web && echo two >> ../ran.txt >/dev/null 2>&1", [TWO]),
], ids=["the same command", "two listed commands joined", "a quiet redirect"])
def test_a_given_check_of_listed_commands_is_not_run_again(run, listed, check, stands):
    """Should run each listed command once and not the given check, and name, in the output and in the record, the listed commands that stand for it."""
    name, path = listed
    code, msg = verify(run, name, path, check)
    assert code == 0 and ran(path) == ["one", "two"], msg
    assert (f"[given] not run again, the listed commands stand for it: {check}\n"
            + "".join(f"    listed: [alpha] exit 0: {c}\n" for c in stands)) in msg
    assert msg.endswith("(3 command(s))")
    assert record_entries(run)[3:] == [{"given": check, "listed": stands}]
    assert [c for _, c, _ in checks.recorded_runs(run.path, 1)[1]] == [ONE, TWO, checks.TASK_LINT]
    assert [t[1] for t in checks.parse_record(f"1 abc passed {json.dumps(record_entries(run))}")[3]] == [
        ONE, TWO, checks.TASK_LINT]


@pytest.mark.parametrize("check, left", [
    ("cd web && echo one >> ../ran.txt && echo new >> ../ran.txt", ["one", "new"]),
    ("echo one >> ran.txt", ["one"]),
    ("cd web && echo one >> ../ran.txt | cat", ["one"]),
    ("cd web && echo one >> ../ran.txt; true", ["one"]),
    ("cd web && echo  one >> ../ran.txt", ["one"]),
], ids=["one part more", "another folder", "a pipe", "a ;", "other text"])
def test_a_given_check_that_differs_in_any_part_runs_whole(run, listed, check, left):
    name, path = listed
    code, msg = verify(run, name, path, check)
    assert code == 0 and ran(path) == ["one", "two", *left], msg
    assert f"[given] exit 0: {check}" in msg and "stand for it" not in msg
    assert [r[:2] for r in record_entries(run)][3:] == [["given", check]]


def test_a_given_check_is_compared_with_the_lists_only(run, listed):
    """Should run a given check whose parts only other given checks hold, since no list runs them."""
    name, path = listed
    parts = ["echo x >> ran.txt", "echo y >> ran.txt"]
    assert verify(run, name, path, *parts, " && ".join(parts))[0] == 0
    assert ran(path) == ["one", "two", "x", "y", "x", "y"]


def test_a_failed_listed_command_fails_the_check_it_stands_for(run, listed):
    """Should exit 1 and record failed, showing the listed command's exit code, when the command that stands for the given check fails."""
    name, path = listed
    run.write(".claude/skills/alpha/verify.txt", "cd web && test -f gone.txt\n")
    run.commit("alpha's command fails")
    code, msg = verify(run, name, path, "cd web && test -f gone.txt")
    assert code == 1 and "    listed: [alpha] exit 1: cd web && test -f gone.txt" in msg, msg
    assert checks.verify_record(run.path, 1) == (tip(run, name), "failed")


def test_the_reviewer_and_the_trial_merge_take_the_listed_commands_for_the_check(run, listed):
    """Should have reviewer-commands take the check as recorded, and try-merge run each listed command once and the check not at all, when verify left the check out."""
    name, path = listed
    check = "cd web && echo one >> ../ran.txt && echo two >> ../ran.txt"
    verify(run, name, path, check)
    ran(path)
    code, msg = checks.check_reviewer_commands(run.path, 1, name, path, [check], base=BASE)
    assert code == 0 and ran(path) == [] and "1 of them from the verify record" in msg, msg
    run.change_work()
    code, msg = checks.check_try_merge(run.path, 1, path, [check], base=BASE)
    assert code == 0 and ran(path) == ["one", "two"], msg


# --- (2) the task lint in every pass -------------------------------------------------------------

@pytest.fixture
def real_lint(run):
    """The working branch with the real tasks.py and the allowed tags, so the lint is the real one."""
    shutil.copy(SKILL / "scripts/tasks.py", run.path / checks.SKILL_DIR / "scripts")
    run.write("tasks/tags.txt", "\n".join(TAGS) + "\n")
    run.commit("the real lint")
    return run


def lint_runs(msg):
    return re.findall(rf"^\[(.*)\] exit (\d): {re.escape(checks.TASK_LINT)}$", msg, re.M)


def test_the_lint_runs_once_when_no_list_holds_it(real_lint, tmp_path):
    """Should run the task lint, and record it like any command, for a branch that touches no folder with a list."""
    name, path = branch(real_lint, tmp_path, {"notes.txt": "n\n"})
    code, msg = verify(real_lint, name, path)
    assert code == 0 and lint_runs(msg) == [(checks.EVERY_PASS, "0")] and "2 task(s), 0 problem(s)" in msg, msg
    [(label, command, seconds, exit_code)] = record_entries(real_lint)
    assert (label, command, exit_code) == (checks.EVERY_PASS, checks.TASK_LINT, 0) and seconds > 0


def test_the_lint_runs_once_when_a_list_and_the_check_hold_it_too(real_lint, tmp_path):
    """Should run the lint once, under the skill's label, when the skill's list holds it and the builder gives it as its check."""
    real_lint.write(f"{checks.SKILL_DIR}/verify.txt", f"true\n{checks.TASK_LINT}\n")
    real_lint.commit("the manager's list")
    name, path = branch(real_lint, tmp_path, {f"{checks.SKILL_DIR}/SKILL.md": "# manage\n"})
    code, msg = verify(real_lint, name, path, checks.TASK_LINT)
    assert code == 0 and lint_runs(msg) == [("manage", "0")], msg


def test_a_task_file_that_does_not_lint_fails_the_pass(real_lint, tmp_path):
    """Should exit 1 and record failed for a branch whose task file does not lint, though it touches no folder with a list."""
    name, path = branch(real_lint, tmp_path, {"tasks/003.json": json.dumps(task(3) | {"tags": ["slicing"]})})
    code, msg = verify(real_lint, name, path, "true")
    assert code == 1 and lint_runs(msg) == [(checks.EVERY_PASS, "1")], msg
    assert checks.verify_record(real_lint.path, 1)[1] == "failed"


def test_the_lint_is_spelled_as_the_managers_list_spells_it():
    assert checks.TASK_LINT in checks.verify_commands((SKILL / "verify.txt").read_text())


# --- (3) the two wordings of a done line that lint refuses ---------------------------------------

EACH_FOLDERS = "the commands of each skill's, eval folder's and product folder's verify.txt"
EVERY_LIST = "every command of every verify.txt"


def refused(done_means, status="Ready"):
    errs = tasks.lint_task("001.json", task(1, status=status) | {"done_means": done_means}, TAGS)
    return [e for e in errs if "done_means holds" in e]


@pytest.mark.parametrize("status", ["Proposed", "Backlog", "Ready"])
@pytest.mark.parametrize("done_means, wording", [
    (f"(2) tasks.py lint passes and {EACH_FOLDERS} pass.", EACH_FOLDERS),
    (f"(1) It works. (2) The builder runs `checks.py verify` and {EVERY_LIST} the diff touches.", EVERY_LIST),
    (EACH_FOLDERS.upper(), EACH_FOLDERS),
    ("Every command of every verify.txt passes.", EVERY_LIST),
    ("the commands of each skill's, eval folder's and product folder's `verify.txt` pass", EACH_FOLDERS),
    ("`every command` of every `verify.txt` passes", EVERY_LIST),
    (EACH_FOLDERS.replace(" ", "   "), EACH_FOLDERS),
    ("every command  of every   verify.txt passes", EVERY_LIST),
], ids=["each folder's", "every list", "each folder's, case", "every list, case", "each folder's, backticks",
        "every list, backticks", "each folder's, spaces", "every list, spaces"])
def test_lint_refuses_the_two_wordings_in_a_task_not_started(status, done_means, wording):
    """Should give one problem, which quotes the wording and says to name the commands checks.py verify runs."""
    [err] = refused(done_means, status)
    assert wording in err and "name the commands `checks.py verify` runs for the task's branch instead" in err


@pytest.mark.parametrize("status", ["In progress", "Done", "Dropped"])
@pytest.mark.parametrize("wording", [EACH_FOLDERS, EVERY_LIST])
def test_lint_leaves_the_two_wordings_in_a_task_already_started(status, wording):
    assert refused(wording, status) == []


@pytest.mark.parametrize("done_means", [
    "tasks.py lint passes and the commands `checks.py verify` runs for the task's branch pass.",
    # one folder's list
    "The commands of examples/habit_tracker/verify.txt pass.",
    "Every verify.txt command for the habit tracker passes.",
    "For examples/habit_tracker, every verify.txt command passes.",
    "Every command of examples/habit_tracker/verify.txt passes.",
    # folders in general, in other words: the list of two is closed
    "The commands of each skill's verify.txt pass.",
    "The verify.txt of each skill, eval folder and product folder passes.",
    "The commands of each skill's, eval folder's, and product folder's verify.txt pass.",
    "The builder runs all the folders' verify.txt lists.",
    "Every command of each verify.txt passes.",
])
def test_lint_passes_every_other_wording(done_means):
    assert refused(done_means) == []


def test_the_reference_page_lists_the_wordings_lint_refuses():
    page = step("references/task-fields.md", "**The commands a done line names.**", "`tokens.agents` is")
    assert re.findall(r'- "(.*?)"', page) == list(tasks.EVERY_LIST_WORDINGS) == [EACH_FOLDERS, EVERY_LIST]


# --- (5) a trial merge with nothing new to try ---------------------------------------------------

def change(repo, rel, text="changed on the working branch\n"):
    repo.write(rel, text)
    repo.commit(f"change {rel}")


def try_merge(repo, path):
    return checks.check_try_merge(repo.path, 1, path, ["echo tried >> ran.txt"], base=BASE)


@pytest.mark.parametrize("changed", [[], ["tasks/RUNS.md"], ["tasks/RUNS.md", "tasks/reviews/002-1.md"]],
                         ids=["nothing", "one file", "two files"])
def test_try_merge_runs_nothing_when_only_task_files_changed(run, listed, changed):
    """Should exit 0, run no command, the recorded ones included, and say why, when the working branch changed at most files under tasks/ since the branch was cut."""
    name, path = listed
    verify(run, name, path)
    ran(path)
    cut = checks.git(path, "merge-base", BASE, "HEAD").stdout[:7]
    for rel in changed:
        change(run, rel)
    code, msg = try_merge(run, path)
    assert code == 0 and ran(path) == [], msg
    assert msg == (f"task 1: no trial merge and no command run: since the branch was cut at {cut}, {BASE} changed "
                   f"only files under tasks/ ({len(changed)} file(s))")


@pytest.mark.parametrize("changed", ["other.txt", "tasks.txt", "docs/tasks/a.md"])
def test_try_merge_runs_as_before_when_any_other_file_changed(run, listed, changed):
    _, path = listed
    change(run, "tasks/RUNS.md")
    change(run, changed)
    code, msg = try_merge(run, path)
    assert code == 0 and ran(path) == ["tried"] and "merges with work and every check passes" in msg, msg


def test_try_merge_runs_when_a_file_moved_into_tasks(run, listed):
    """Should merge and run the commands when a file outside tasks/ was renamed into it, which git can show as the new name alone."""
    _, path = listed
    run.git("mv", "web/a.txt", "tasks/a.txt")
    run.commit("move a.txt")
    assert try_merge(run, path)[0] == 0 and ran(path) == ["tried"]


def test_try_merge_still_exits_2_with_uncommitted_changes(run, listed, monkeypatch):
    """Should refuse a worktree with uncommitted changes before it looks at what the working branch changed."""
    _, path = listed
    (path / "web/a.txt").write_text("half done\n")
    monkeypatch.chdir(run.path)
    assert checks.main(["try-merge", "1", str(path), "true", "--base", BASE]) == 2


def test_the_merge_hook_still_wants_a_verify_pass_on_the_last_commit(run, listed):
    """Should refuse the merge after a try-merge that ran nothing until checks.py verify has passed on the branch's last commit."""
    name, path = listed
    saved_review(run)
    assert try_merge(run, path)[0] == 0
    code, err = hook(run, MERGE)
    assert code == 2 and "checks.py verify fails: task 1 has no verify record in this run" in err
    assert verify(run, name, path)[0] == 0
    assert hook(run, MERGE) == (0, "")


# --- (4) the skill text --------------------------------------------------------------------------

def test_the_manager_passes_a_worktrees_path_and_never_changes_into_it():
    """Should have the manager's page keep its Bash in the main folder, with the three ways to work on a worktree from there, and give it no command that starts in a worktree through cd."""
    s = step("commands/manage.md", "**The main folder and the worktrees.**", "**Agents and tokens.**")
    assert "Your own Bash stays in the main folder too: never `cd` into a worktree" in s
    assert "give a script the worktree's path, use `git -C <worktree>`" in s
    assert "`checks.py reviewer-commands <id> <branch> <worktree> <file>`" in s
    page = step("commands/manage.md", "**The commands first.**", "## 9. End")
    assert "cd <worktree>" not in page


def test_the_pages_say_what_verify_and_try_merge_leave_out():
    """Should say in step 4 and SKILL.md that verify runs the lint in every pass and leaves out a given check the lists cover, and in step 7 and SKILL.md when try-merge runs nothing."""
    four = step("commands/manage.md", "**The commands first.**", "**The builder's decisions (advisor, job c).**")
    bullet = step("SKILL.md", "- `scripts/checks.py verify", "- `scripts/checks.py reviewer-commands")
    for place in (four, bullet):
        assert "`tasks.py lint` in every pass" in place
        assert "`not run again`" in place
    seven = step("commands/manage.md", "## 7. Merge", "## 8. Park")
    trial = step("SKILL.md", "- `scripts/checks.py try-merge", "- `scripts/checks.py new-tasks")
    for place in (seven, trial):
        assert "changed only files under `tasks/` since the branch was cut" in place
        assert "it makes no trial merge and runs no command, says so and exits 0" in place
    fields = step("references/task-fields.md", "**The commands a done line names.**", "`tokens.agents` is")
    assert "the commands `checks.py verify` runs for the task's branch" in fields
