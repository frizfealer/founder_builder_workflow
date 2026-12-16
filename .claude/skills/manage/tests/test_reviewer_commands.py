"""Task 257: checks.py reviewer-commands runs the commands a reviewer named, but for one that only
repeats commands of the task's verify record on the branch's last commit, when every command of that
record exited 0; try-merge runs every recorded command once; and checks.py verify saves each
command's whole output."""
import json
import re

import pytest

import checks
from conftest import BASE, SKILL
from test_hook_gates import run  # noqa: F401  a fixture
from test_skill_text import step, text
from test_verify import branch
from test_verify_record import commit_in, tip

REPLAY = json.loads((SKILL / "tests/replay/tasks-240-245.json").read_text())

# A command that leaves a line in ran.txt, git-ignored in the tree fixture, each time it runs.
TOUCH = "echo {} >> {}ran.txt"


@pytest.fixture
def tree(run, tmp_path):
    """Task 1's branch and its worktree, which holds the folders web/ and web/sub/, during a run."""
    run.write(".gitignore", "build/\nran.txt\n")
    run.commit("ignore ran.txt")
    return branch(run, tmp_path, {"web/a.txt": "a\n", "web/sub/b.txt": "b\n"})


def verify(repo, name, path, *given):
    return checks.check_verify(repo.path, 1, name, path, list(given), base=BASE)


def reviewer(repo, name, path, *commands):
    return checks.check_reviewer_commands(repo.path, 1, name, path, list(commands), base=BASE)


def ran(path):
    """What the TOUCH commands left, in the order they ran, and then cleared."""
    file = path / "ran.txt"
    words = file.read_text().split() if file.exists() else []
    file.unlink(missing_ok=True)
    return words


# --- (2) a command equal to a recorded one ---------------------------------------------------------

def test_a_command_equal_to_a_recorded_one_is_not_run(run, tree):
    """Should not run a reviewer's command the record holds, and name the recorded command, its label, exit code and commit in its place."""
    name, path = tree
    cmd = TOUCH.format("once", "")
    assert verify(run, name, path, cmd)[0] == 0 and ran(path) == ["once"]
    code, msg = reviewer(run, name, path, cmd)
    assert code == 0 and ran(path) == [], msg
    assert (f"[reviewer] not run again, the verify record on {tip(run, name)} stands for it: {cmd}\n"
            f"    recorded: [given] exit 0: {cmd}") in msg
    assert msg.endswith("reviewer-commands: pass, every command exits 0 (1 command(s), 1 of them from the verify record)")


# --- (3) a command of parts joined with && -----------------------------------------------------------

ONE, TWO = "cd web && echo one >> ../ran.txt", "cd web/sub && echo two >> ../../ran.txt"


def test_a_joined_command_of_recorded_parts_is_not_run(run, tree):
    """Should not run a command whose every part the record holds in the same folder, following a relative cd and leaving a closing quiet redirect out, and name each recorded command."""
    name, path = tree
    verify(run, name, path, ONE, TWO, "cd web && ls")
    ran(path)
    joined = "cd web && ls >/dev/null 2>&1 && echo one >> ../ran.txt && cd sub && echo two >> ../../ran.txt"
    code, msg = reviewer(run, name, path, joined)
    assert code == 0 and ran(path) == [], msg
    assert re.findall(r"^    recorded: \[given\] exit 0: (.*)$", msg, re.M) == ["cd web && ls", ONE, TWO]


@pytest.mark.parametrize("command, left", [
    ("cd web && echo one >> ../ran.txt && echo new >> ../ran.txt", ["one", "new"]),
    ("echo new >> ran.txt && cd web && echo one >> ../ran.txt", ["new", "one"]),
], ids=["last part new", "first part new"])
def test_a_joined_command_with_one_unrecorded_part_is_run_whole(run, tree, command, left):
    name, path = tree
    verify(run, name, path, ONE, TWO)
    ran(path)
    code, msg = reviewer(run, name, path, command)
    assert code == 0 and ran(path) == left, msg


@pytest.mark.parametrize("command, recorded", [
    ("npm test", "cd web && npm test"),
    ("cd web && npm test", "cd web/sub && npm test"),
    ("npm test", "export MODE=fast && npm test"),
    ("npm test && npm run lint", "npm test; npm run lint"),
    ("npm test | tail -1", "npm test"),
    ("(cd web && npm test)", "cd web && npm test"),
    ("npm test && cd nowhere", "npm test"),
    ("cd web", "npm test"),  # a lone cd has no part, so it is compared by its whole text
    ("cd $WEB && npm test", "cd web && npm test"),
    ("npm test > out.txt", "npm test"),  # writes a file, so not a quiet redirect
    ("npm test &", "npm test"),
    ("grep -q 'x >/dev/null' a.txt", "grep -q 'x' a.txt"),  # quoted text, not a redirect
    ("echo 'a >/dev/null && b'", "echo 'a && b'"),  # quoted too, with the quote open across the &&
    ("npm test -- one", "npm test"),  # other arguments
])
def test_what_a_recorded_command_does_not_stand_for(command, recorded):
    """Should compare no part run in another folder, after another part that may change it, or taken out of a command whose exit code is not its parts', nor one that differs as its row says."""
    assert checks.repeated(command, [recorded]) == []


@pytest.mark.parametrize("last", ["npm test | tail -1", "npm test; true", "(npm test)", "echo $HOME"])
def test_a_command_with_a_pipe_and_the_like_is_not_taken_apart(last):
    """Should not take a joined command as repeated when one part holds a pipe, a ;, a bracket or a $, though the record holds each side of its && alone."""
    assert checks.repeated(f"ls && {last}", ["ls", last]) == []
    assert checks.repeated("ls && npm test", ["ls", "npm test"]) == ["ls", "npm test"]


def test_a_command_never_taken_apart_still_counts_as_a_whole():
    """Should take a command with a pipe, a ; or a $ as repeated when a recorded command has the same text, and a joined one when the record holds the same parts together."""
    for command in ["npm test | tail -1; echo $HOME", "cd web && export A=1 && npm test"]:
        assert checks.repeated(command, [command]) == [command]


# --- (4) a command the record does not cover, and a failed one ------------------------------------

def test_an_unrecorded_command_runs_and_its_own_exit_code_counts(run, tree):
    """Should run, in the worktree, a command the record does not hold, print its exit code and output, and exit 1 when one fails, still running those after it."""
    name, path = tree
    verify(run, name, path, "true")
    code, msg = reviewer(run, name, path, "cat web/a.txt", "echo why; exit 3", "true", TOUCH.format("last", ""))
    assert code == 1 and ran(path) == ["last"], msg
    assert "[reviewer] exit 0: cat web/a.txt\n    a" in msg
    assert "[reviewer] exit 3: echo why; exit 3\n    why" in msg
    assert msg.splitlines()[-1] == ("reviewer-commands: FAIL, 1 of 4 command(s), 1 of them from the verify record: "
                                    "'echo why; exit 3'")


def test_a_recorded_failure_is_never_taken_as_a_pass(run, tree):
    """Should run again a command the record holds as failed, alone or as one part, and fail on its own exit code; and one the record holds both as passed and as failed."""
    name, path = tree
    fails = "echo f >> ran.txt && exit 4"
    assert verify(run, name, path, fails, "test -f no.txt", "true")[0] == 1
    ran(path)
    code, msg = reviewer(run, name, path, fails, "true && test -f no.txt")
    assert code == 1 and ran(path) == ["f"] and "stands for it" not in msg, msg
    assert f"[reviewer] exit 4: {fails}" in msg and "[reviewer] exit 1: true && test -f no.txt" in msg
    checks.write_verify_record(run.path, 1, tip(run, name), False, [("a", "true", 0.1, 0), ("b", "true", 0.1, 1)])
    assert "stands for it" not in reviewer(run, name, path, "true")[1]


def test_a_joined_command_that_failed_runs_though_each_part_passed_alone(run, tree):
    """Should run the builder's check again, and fail on its own exit code, when it failed in a verify where each of its parts passed as a command of its own."""
    name, path = tree
    joined = "cd web && ls && mkdir made"  # mkdir passes the first time only, as a flaky test may
    assert verify(run, name, path, "cd web && ls", "cd web && mkdir made", joined)[0] == 1
    assert [code for _, _, code in checks.recorded_runs(run.path, 1)[1]] == [0, 0, 0, 1]  # the task lint first
    code, msg = reviewer(run, name, path, joined)
    assert code == 1 and "stands for it" not in msg and f"[reviewer] exit 1: {joined}" in msg, msg


@pytest.mark.parametrize("failed, code, command", [
    ("ls && true", 1, "ls && true"),
    ("ls && true", None, "ls && true"),
    ("ls >/dev/null && true 2>&1", 1, "ls && true >/dev/null 2>&1"),
    ("ls && true>/dev/null", 1, "ls && true"),
    ("ls && true", 1, "pwd && ls && true"),
    ("ls && true", 1, "ls && pwd && true"),
    ("ls; true", 1, "ls && true"),
    ("ls && true | cat", 1, "ls && true"),
], ids=["same text", "timed out", "other quiet redirects", "redirect with no space", "inside a longer command",
        "parts apart in a longer command", "joined with ;", "with a pipe"])
def test_no_spelling_of_a_recorded_failure_is_taken_as_a_pass(run, tree, failed, code, command):
    """Should run a command whose every part passed alone when the record also holds a failure of those parts together, however either is written."""
    name, path = tree
    passed = [("a", c, 0.1, 0) for c in ("pwd", "ls", "true")]
    checks.write_verify_record(run.path, 1, tip(run, name), True, passed)
    assert "stands for it" in reviewer(run, name, path, command)[1]
    checks.write_verify_record(run.path, 1, tip(run, name), False, [*passed, ("given", failed, 0.1, code)])
    msg = reviewer(run, name, path, command)[1]
    assert "stands for it" not in msg and f"[reviewer] exit 0: {command}" in msg, msg


@pytest.mark.parametrize("entry", [("given", "true", 0.1), ("given", "true", 600.0, None)],
                         ids=["a record of before task 257", "timed out"])
def test_a_recorded_command_with_no_exit_code_is_run(run, tree, entry):
    name, path = tree
    checks.write_verify_record(run.path, 1, tip(run, name), True, [entry])
    code, msg = reviewer(run, name, path, "true")
    assert code == 0 and "[reviewer] exit 0: true" in msg and "stands for it" not in msg


def test_a_tracked_file_changed_since_the_record_runs_every_command(run, tree):
    """Should run every command, and say why, when the worktree no longer holds what the record was made on."""
    name, path = tree
    verify(run, name, path, "true")
    (path / "web/a.txt").write_text("changed\n")
    code, msg = reviewer(run, name, path, "true")
    assert code == 0 and "[reviewer] exit 0: true" in msg
    assert "the worktree has uncommitted changes to tracked files, so every command is run" in msg


def test_a_command_the_hook_refuses_is_not_run_and_fails(run, tree):
    """Should refuse a reviewer's command the hook refuses in the manager's own Bash, since the hook cannot see into the file, and run the others."""
    name, path = tree
    (path / "kept.txt").write_text("untracked\n")
    code, msg = reviewer(run, name, path, "git clean -fd", TOUCH.format("after", ""))
    assert code == 1 and (path / "kept.txt").exists() and ran(path) == ["after"], msg
    assert "[reviewer] not run, the hook refuses it: git clean -fd\n    Refused: a manager run is active" in msg


# --- (5) after a fix pass ---------------------------------------------------------------------------

def test_after_a_fix_pass_only_the_new_commits_record_counts(run, tree):
    """Should run a command only the earlier commit's record holds, before the new commit has a record and after, and not one the new record holds, naming the new commit."""
    name, path = tree
    old, new = TOUCH.format("old", ""), TOUCH.format("new", "")
    verify(run, name, path, old)
    first = tip(run, name)
    commit_in(path, "web/a.txt", "fixed\n")
    ran(path)
    code, msg = reviewer(run, name, path, old)
    assert code == 0 and ran(path) == ["old"] and f"the verify record is on another commit, {first}" in msg, msg
    verify(run, name, path, new)
    ran(path)
    code, msg = reviewer(run, name, path, old, new)
    assert code == 0 and ran(path) == ["old"], msg
    assert f"not run again, the verify record on {tip(run, name)} stands for it: {new}" in msg and first not in msg


# --- (6) what try-merge runs ------------------------------------------------------------------------

def test_try_merge_runs_every_recorded_command_once(run, tree):
    """Should run on the merged tree each command the verify script ran, given or left out, once, and each given command that repeats none of them."""
    name, path = tree
    check = f"{ONE} && echo check >> ../ran.txt"
    assert verify(run, name, path, ONE, TWO, check, TWO)[0] == 0
    ran(path)
    run.change_work()
    given = [ONE, check, "cd web && echo one >> ../ran.txt && cd sub && echo two >> ../../ran.txt",
             TOUCH.format("extra", "")]
    code, msg = checks.check_try_merge(run.path, 1, path, given, base=BASE)
    assert code == 0 and "(5 command(s))" in msg, msg  # one is the task lint
    assert ran(path) == ["one", "two", "one", "check", "extra"]


def test_try_merge_leaves_out_a_record_of_another_commit(run, tree):
    name, path = tree
    verify(run, name, path, TOUCH.format("old", ""))
    ran(path)
    commit_in(path, "web/a.txt", "fixed\n")
    run.change_work()
    assert checks.check_try_merge(run.path, 1, path, [TOUCH.format("given", "")], base=BASE)[0] == 0
    assert ran(path) == ["given"]


# --- (8) the result comes from the record ------------------------------------------------------------

def test_a_reply_that_states_a_pass_changes_nothing(run, tree, monkeypatch, capsys):
    """Should give, for a reply that states a pass for a command the record holds as failed and for one it does not hold, each command's own exit code, and print for a recorded pass the record's commit, not the reply's."""
    name, path = tree
    assert verify(run, name, path, "test -f no.txt", "true")[0] == 1
    run.write("tasks/reviews/001-1.md",
              "VERDICT: PASS\n- **Commands:** all passed in checks.py verify on 1234567, exit 0:\n"
              "`test -f no.txt`: exit 0 in the record\n`test -f other.txt`: exit 0 in the record\n"
              "`true`: exit 0 on 1234567\n")
    named = re.findall(r"^`(.*?)`", (run.path / "tasks/reviews/001-1.md").read_text(), re.M)
    run.write("build/commands-1.txt", "\n".join(["# exit 0 on 1234567", *named]) + "\n")
    monkeypatch.chdir(run.path)
    assert checks.main(["reviewer-commands", "1", name, str(path), "build/commands-1.txt", "--base", BASE]) == 1
    out = capsys.readouterr().out
    assert "[reviewer] exit 1: test -f no.txt" in out and "[reviewer] exit 1: test -f other.txt" in out
    assert "stands for it" not in out and "1234567" not in out
    assert verify(run, name, path, "true")[0] == 0
    assert checks.main(["reviewer-commands", "1", name, str(path), "build/commands-1.txt", "--base", BASE]) == 1
    out = capsys.readouterr().out
    assert "[reviewer] exit 1: test -f no.txt" in out and "[reviewer] exit 1: test -f other.txt" in out
    assert f"the verify record on {tip(run, name)} stands for it: true" in out and "1234567" not in out


@pytest.mark.parametrize("case", ["no file", "no command", "no branch", "not at the branch", "no active run"])
def test_reviewer_commands_cannot_run_exits_2(run, tree, monkeypatch, capsys, case):
    """Should exit 2, running nothing, with no such file, no command in it, no such branch, the worktree not at its last commit, or no active run."""
    name, path = tree
    run.write("build/commands-1.txt", "# none\n" if case == "no command" else TOUCH.format("ran", "") + "\n")
    if case == "no file":
        (run.path / "build/commands-1.txt").unlink()
    elif case == "no branch":
        name = "task/404"
    elif case == "not at the branch":
        checks.git(path, "checkout", "-q", "--detach", "HEAD~1")
    elif case == "no active run":
        checks.run_end(run.path)
    monkeypatch.chdir(run.path)
    assert checks.main(["reviewer-commands", "1", name, str(path), "build/commands-1.txt", "--base", BASE]) == 2
    assert capsys.readouterr().out.startswith("FAIL ") and ran(path) == []


# --- (9) the whole output ----------------------------------------------------------------------------

def output_files(msg):
    return [checks.Path(p) for p in re.findall(r"^    whole output: (.*)$", msg, re.M)]


def test_the_whole_output_of_each_command_is_in_the_file_verify_names(run, tree):
    """Should save all a command printed, a line far above the end shown included, to a file under the worktree that git does not list, passed or failed, and replace the files of the run before."""
    name, path = tree
    code, msg = verify(run, name, path, "echo only-at-the-top; seq 1 500", "echo broke; exit 1")
    _, long, short = output_files(msg)  # the first is the task lint's
    assert code == 1 and "only-at-the-top" not in msg.replace("echo only-at-the-top", "")
    assert long.read_text().splitlines() == ["only-at-the-top", *map(str, range(1, 501))]
    assert short.read_text() == "broke\n"
    assert long.is_relative_to(path) and checks.git(path, "status", "--porcelain").stdout == ""
    assert output_files(verify(run, name, path, "echo again")[1])[1:] == [long]
    assert long.read_text() == "again\n" and not short.exists()


# --- (10) four finished tasks ------------------------------------------------------------------------

@pytest.mark.parametrize("task_id", REPLAY["tasks"])
def test_replay_of_a_finished_task_skips_only_the_repeated_commands(run, tree, monkeypatch, task_id):
    """Should, with the real record and reviewer's commands of tasks 240, 241, 242 and 245, leave out exactly the commands the data names as skipped, each with the record's exit 0, and run every other one."""
    name, path = tree
    data = REPLAY["tasks"][task_id]
    checks.write_verify_record(run.path, 1, tip(run, name), True,
                               [(r["from"], r["command"], 1.0, r["exit"]) for r in data["record"]])
    run_now = []
    monkeypatch.setattr(checks, "run_command", lambda cmd, worktree: (run_now.append(cmd), (0, ""))[1])
    named = {c["command"]: c["name"] for c in data["reviewer_commands"]}
    code, msg = reviewer(run, name, path, *named)
    assert code == 0, msg
    skipped = {named[c]: block for c, block in re.findall(
        r"^\[reviewer\] not run again, .*? stands for it: (.*)\n((?:    recorded: .*\n)+)", msg, re.M)}
    assert sorted(skipped) == REPLAY["skipped"][task_id]
    assert sorted([named[c] for c in run_now] + list(skipped)) == sorted(named.values())
    for block in skipped.values():
        assert set(re.findall(r"^    recorded: \[.*?\] exit (\S+): ", block, re.M)) == {"0"}


def test_the_replay_data_holds_31_commands_of_which_7_are_skipped():
    """Should hold the 31 commands and the 7 names of task 257's line (10), so a change to the data cannot empty the replay."""
    assert sum(len(t["reviewer_commands"]) for t in REPLAY["tasks"].values()) == 31
    assert REPLAY["skipped"] == {"240": ["c04"], "241": ["c03", "c09"], "242": ["c03", "c06"], "245": ["c03", "c04"]}


# --- (1) and (7) the skill text ----------------------------------------------------------------------

def test_the_rule_is_described_once_in_each_page_and_not_in_the_reviewers():
    """Should have step 5's reviewer bullet tell the reviewer of the whole-output files and the recorded commands and run its commands with checks.py reviewer-commands, SKILL.md state the comparison in that script's bullet, and the reviewer's page not name reviewer-commands."""
    bullet = step("commands/manage.md", "- **reviewer**, **script:**", "- **advisor:**")
    assert "the file each `whole output:` line of `checks.py verify` names holds all that command printed" in bullet
    assert "a command that output lists is not run again on this commit" in bullet
    assert "run `checks.py reviewer-commands <id> <branch> <worktree> build/commands-<id>.txt` there" in bullet
    assert "Its output is the result of each command, whatever the reply says of one; every one must exit 0." in bullet
    for said in ["is not run again on this commit", "that only repeats commands of the task's verify record"]:
        assert text("commands/manage.md").count(said) == 1, said
    rule = step("SKILL.md", "- `scripts/checks.py reviewer-commands <id> <branch> <worktree> <file>`",
                "- `scripts/checks.py stale")
    said = "every part of the command is a command the record holds with exit 0, run in the same folder"
    assert said in rule and text("SKILL.md").count(said) == 1
    assert "reviewer-commands" not in text("agents/reviewer.md")


def test_the_fix_pass_and_try_merge_use_the_same_comparison():
    """Should have step 5a run the reviewer's commands after the new commit's verify, as step 5 runs them, and step 7 say try-merge runs each command once, with the recorded ones left out added."""
    fix = step("commands/manage.md", "## 5a. One fix pass", "## 6. Protected paths")
    assert ("run `checks.py verify` as in step 4, and then the `script` commands of step 5 again, as that step runs "
            "them") in fix
    seven = step("commands/manage.md", "## 7. Merge", "## 8. Park")
    assert "runs each command there once, with any command of the task's verify record you left out" in seven
