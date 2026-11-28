"""Task 72: each skill lists the commands that must pass for a change to it, and checks.py verify
runs them, read from the working branch, with the builder's check, before any reviewer reads."""
import re
import shutil
import time

import pytest

import checks
from conftest import BASE, SKILL

ALPHA_FAILS = "test ! -f .claude/skills/alpha/broken.txt"


@pytest.fixture
def skills(repo):
    """The working branch with three skill folders: alpha and beta with a verify.txt, gamma
    without one, and two existing tests, one under a tests/ folder and one named test_*.py."""
    repo.write(".claude/skills/alpha/SKILL.md", "# alpha\n")
    repo.write(".claude/skills/alpha/verify.txt", f"# alpha's commands\n\necho alpha-one\n{ALPHA_FAILS}\n")
    repo.write(".claude/skills/alpha/tests/test_alpha.py", "def test_a():\n    assert 1 == 1\n")
    repo.write(".claude/skills/beta/SKILL.md", "# beta\n")
    repo.write(".claude/skills/beta/verify.txt", "echo beta-one\n")
    repo.write(".claude/skills/gamma/SKILL.md", "# gamma\n")
    repo.write("tools/test_tool.py", "def test_t():\n    assert 2 == 2\n")
    repo.commit("three skills")
    return repo


def branch(repo, tmp_path, files=(), deleted=(), name="task/1"):
    """A task branch in its own worktree with one commit: files written, paths deleted."""
    path = tmp_path / name.replace("/", "-")
    repo.git("worktree", "add", "-q", "-b", name, str(path), BASE)
    for rel, text in dict(files).items():
        (path / rel).parent.mkdir(parents=True, exist_ok=True)
        (path / rel).write_text(text)
    for rel in deleted:
        checks.git(path, "rm", "-q", rel)
    checks.git(path, "add", "-A")
    checks.git(path, "commit", "-q", "-m", "task 1: work")
    return name, path


def verify(repo, name, path, *extra):
    return checks.check_verify(repo.path, 1, name, path, list(extra), base=BASE)


def test_verify_failing_command_exits_1_and_names_it(skills, tmp_path, monkeypatch, capsys):
    """Should exit 1 when a command of a touched folder's list fails, name that command in the result, and still run the commands after it."""
    name, path = branch(skills, tmp_path, {".claude/skills/alpha/broken.txt": "x\n"})
    monkeypatch.chdir(skills.path)
    assert checks.main(["verify", "1", name, str(path), "echo given-ran", "--base", BASE]) == 1
    out = capsys.readouterr().out
    assert f"[alpha] exit 1: {ALPHA_FAILS}" in out
    assert out.splitlines()[-1].startswith("verify: FAIL") and ALPHA_FAILS in out.splitlines()[-1]
    assert "[given] exit 0: echo given-ran" in out and "given-ran" in out.split("[given]")[1]


def test_verify_prints_end_of_output_and_passes(skills, tmp_path):
    """Should exit 0 when every command exits 0, printing each command with its exit code and the end of its output, and skipping blank and # lines."""
    name, path = branch(skills, tmp_path, {".claude/skills/alpha/SKILL.md": "# alpha, changed\n"})
    code, msg = verify(skills, name, path, "seq 1 50")
    assert code == 0, msg
    assert "[alpha] exit 0: echo alpha-one\n    alpha-one" in msg
    assert "alpha's commands" not in msg
    given = msg.split("[given] exit 0: seq 1 50")[1]
    assert "    50" in given and "    31" in given and "    30\n" not in given
    assert msg.splitlines()[-1] == "verify: pass, every command exits 0 (3 command(s))"


@pytest.mark.parametrize("how", ["changed", "deleted"])
def test_verify_reads_list_from_working_branch(skills, tmp_path, how):
    """Should run the working branch's list when the task's branch changes or deletes its verify.txt, so the branch cannot shorten the list that judges it."""
    files = {".claude/skills/alpha/broken.txt": "x\n"}
    if how == "changed":
        files[".claude/skills/alpha/verify.txt"] = "true\n"
    name, path = branch(skills, tmp_path, files,
                        deleted=[".claude/skills/alpha/verify.txt"] if how == "deleted" else ())
    code, msg = verify(skills, name, path)
    assert code == 1, msg
    assert f"[alpha] exit 1: {ALPHA_FAILS}" in msg
    assert "[alpha] exit 0: true" not in msg


def test_verify_runs_both_lists_of_two_touched_folders(skills, tmp_path):
    """Should run the list of each of two skill folders the diff touches, and nothing for a folder it does not touch."""
    name, path = branch(skills, tmp_path, {".claude/skills/alpha/SKILL.md": "a\n",
                                           ".claude/skills/beta/SKILL.md": "b\n"})
    code, msg = verify(skills, name, path)
    assert code == 0, msg
    assert "skill folders the diff touches: alpha, beta" in msg
    assert "[alpha] exit 0: echo alpha-one" in msg and "[beta] exit 0: echo beta-one" in msg
    assert "gamma" not in msg


def test_verify_touching_no_skill_folder_runs_only_given_commands(skills, tmp_path):
    """Should run only the given commands when the diff touches no skill folder, and fail when one of them fails."""
    name, path = branch(skills, tmp_path, {"notes.txt": "n\n"})
    code, msg = verify(skills, name, path, "echo given-one", "false")
    assert code == 1, msg
    assert "skill folders the diff touches: none" in msg
    assert "[given] exit 0: echo given-one" in msg and "[given] exit 1: false" in msg
    assert not re.search(r"^\[(alpha|beta)\]", msg, re.M)
    assert verify(skills, name, path, "echo given-one")[0] == 0


def test_verify_folder_without_list_prints_one_line_and_passes(skills, tmp_path):
    """Should print one line for a touched skill folder with no verify.txt on the working branch, and not fail for it."""
    name, path = branch(skills, tmp_path, {".claude/skills/gamma/SKILL.md": "g\n",
                                           ".claude/skills/gamma/verify.txt": "false\n"})
    code, msg = verify(skills, name, path)
    assert code == 0, msg
    assert [line for line in msg.splitlines() if "gamma/" in line] == [
        f".claude/skills/gamma/: no verify.txt on {BASE}, so no command of its own runs"]


def test_verify_prints_changed_existing_tests_not_added_ones(skills, tmp_path):
    """Should print each test file the working branch held that the diff changes or deletes, under a tests/ folder or named test_*.py, and no test file the branch added."""
    name, path = branch(skills, tmp_path,
                        {".claude/skills/alpha/tests/test_alpha.py": "def test_a():\n    assert True\n",
                         ".claude/skills/alpha/tests/test_new.py": "def test_n():\n    pass\n",
                         "tools/test_added.py": "def test_x():\n    pass\n",
                         ".claude/skills/beta/SKILL.md": "b\n"},
                        deleted=["tools/test_tool.py"])
    code, msg = verify(skills, name, path)
    tests = msg.split("existing test files the diff changes: ")[1].splitlines()
    assert tests[0] == "2"
    assert "    .claude/skills/alpha/tests/test_alpha.py (changed)" in tests
    assert "    tools/test_tool.py (deleted)" in tests
    assert "test_new.py" not in msg and "test_added.py" not in msg
    assert "beta/SKILL.md" not in msg


GRADER_TESTS = "uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests"


@pytest.mark.parametrize("also_skill", [False, True])
def test_verify_runs_the_eval_folders_list_when_only_eval_changes(skills, tmp_path, also_skill):
    """Should run the grader's tests from the working branch's eval/agent-spec/verify.txt on a diff that touches only eval/agent-spec/, and run that command once when a touched skill's list holds it too (task 103)."""
    skills.write("eval/agent-spec/verify.txt", (SKILL.parents[2] / "eval/agent-spec/verify.txt").read_text())
    skills.write("eval/agent-spec/new-format/grader/tests/test_grader.py", "def test_g():\n    assert True\n")
    skills.write("eval/agent-spec/review-packet.md", "# packet\n")
    skills.write(".claude/skills/beta/verify.txt", f"{GRADER_TESTS}\n")
    skills.commit("an eval folder with its list")
    files = {"eval/agent-spec/review-packet.md": "# packet, changed\n"}
    if also_skill:
        files[".claude/skills/beta/SKILL.md"] = "b\n"
    name, path = branch(skills, tmp_path, files)
    code, msg = verify(skills, name, path)
    assert code == 0, msg
    assert f"skill folders the diff touches: {'beta' if also_skill else 'none'}" in msg
    assert "eval folders the diff touches: agent-spec" in msg
    assert re.findall(r"^\[.*\] exit 0: (.*)$", msg, re.M) == [GRADER_TESTS]
    assert "1 passed" in msg


REVIEWER_EVAL_TESTS = "uv run --with pytest pytest -q eval/manage-reviewer/tests"


def test_verify_runs_the_reviewer_evals_suite_when_its_folder_changes(skills, tmp_path):
    """Should run the reviewer eval's own test suite, from the working branch's real eval/manage-reviewer/verify.txt, on a diff that changes a file under eval/manage-reviewer/, and pass (task 146)."""
    real = SKILL.parents[2] / "eval/manage-reviewer"
    junk = shutil.ignore_patterns("__pycache__", ".pytest_cache")
    for folder in ("scripts", "tests"):
        shutil.copytree(real / folder, skills.path / "eval/manage-reviewer" / folder, ignore=junk)
    skills.write("eval/manage-reviewer/verify.txt", (real / "verify.txt").read_text())
    skills.write("eval/manage-reviewer/README.md", "# reviewer eval\n")
    skills.commit("the reviewer's eval with its list")
    name, path = branch(skills, tmp_path, {"eval/manage-reviewer/README.md": "# reviewer eval, changed\n"})
    code, msg = verify(skills, name, path)
    assert code == 0, msg
    assert "eval folders the diff touches: manage-reviewer" in msg
    assert re.findall(r"^\[(.*)\] exit 0: (.*)$", msg, re.M) == [("eval/manage-reviewer", REVIEWER_EVAL_TESTS)]
    assert re.search(r"^    \d+ passed", msg, re.M) and "failed" not in msg


@pytest.mark.parametrize("case", ["no branch", "no task file", "uncommitted", "not at the branch"])
def test_verify_cannot_run_exits_2(skills, tmp_path, monkeypatch, capsys, case):
    """Should exit 2, running no command, when there is no such branch, no task file on the working branch, or the worktree holds uncommitted changes or is not at the branch's last commit."""
    name, path = branch(skills, tmp_path, {".claude/skills/beta/SKILL.md": "b\n"})
    task_id = "9" if case == "no task file" else "1"
    if case == "no branch":
        name = "task/404"
    elif case == "uncommitted":
        (path / ".claude/skills/beta/SKILL.md").write_text("half done\n")
    elif case == "not at the branch":
        checks.git(path, "checkout", "-q", "--detach", "HEAD~1")
    monkeypatch.chdir(skills.path)
    assert checks.main(["verify", task_id, name, str(path), "echo given-ran", "--base", BASE]) == 2
    out = capsys.readouterr().out
    assert out.startswith("FAIL ") and "given-ran" not in out


def test_verify_timeout_kills_the_command_and_its_children(skills, tmp_path, monkeypatch):
    """Should fail a command that has not exited within VERIFY_TIMEOUT and kill the processes it started, not only its shell."""
    name, path = branch(skills, tmp_path, {".claude/skills/beta/SKILL.md": "b\n"})
    marker = tmp_path / "child-ran"
    monkeypatch.setattr(checks, "VERIFY_TIMEOUT", 0.5)
    cmd = f"echo started; sh -c 'sleep 1; touch {marker}'; true"
    code, msg = verify(skills, name, path, cmd)
    assert code == 1, msg
    assert f"[given] exit none, no exit within 0.5 s: {cmd}\n    started" in msg
    time.sleep(1.5)
    assert not marker.exists()


# --- the lists and the protected-path rule -------------------------------------------------------

LISTS = {
    "manage": ["uv run --isolated --with pytest --with pytest-xdist pytest -q -n 4 .claude/skills/manage/tests",
               "python3 .claude/skills/manage/scripts/tasks.py lint"],
    "agent-spec": ["uv run --with pytest pytest -q .claude/skills/agent-spec/tests",
                   "uv run python .claude/skills/agent-spec/scripts/check.py "
                   ".claude/skills/agent-spec/examples/cafe/spec"],
    "skill-iterate": ["uv run --with pytest pytest -q .claude/skills/skill-iterate/tests"],
    "agent-spec-to-pytest-bdd": [
        f"cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && {c}"
        for c in ["uv run python generate_features.py --check", "uv run pytest -q",
                  "uv run python variant_results.py --check"]],
}


def test_each_skill_lists_the_commands_the_task_notes_name():
    """Should give each of the four skill folders a verify.txt that holds the commands task 72's notes list for it, with no listed command calling a model; a later task may add commands to a list."""
    skills = SKILL.parent
    for skill, commands in LISTS.items():
        listed = checks.verify_commands((skills / skill / "verify.txt").read_text())
        assert [c for c in commands if c not in listed] == [], skill
        assert [c for c in listed if checks.paid_calls(c)] == [], skill


def test_skill_tests_line_states_the_verify_test_command():
    """Should state, in SKILL.md's line that starts `Tests:`, the manager's test command as its verify.txt runs it, on more than one worker (task 141)."""
    command = LISTS["manage"][0]
    assert command in checks.verify_commands((SKILL / "verify.txt").read_text())
    assert re.search(r"-n [2-9]", command)
    assert f"Tests: `{command}`." in text("SKILL.md")


def test_protected_list_names_every_verify_txt():
    """Should protect each skill's verify.txt under the named rule, so a task changes one only when its may_edit names it."""
    rules = checks.parse_list((SKILL / "protected-paths.txt").read_text())
    assert ("named", ".claude/skills/*/verify.txt") in rules
    for skill in LISTS:
        assert "named" in {r for r, p in rules if checks.matches(p, f".claude/skills/{skill}/verify.txt")}


def test_eval_list_runs_the_grader_tests_and_is_protected():
    """Should list the grader's tests in eval/agent-spec/verify.txt, calling no model, and protect each eval folder's verify.txt under the named rule (task 103)."""
    listed = checks.verify_commands((SKILL.parents[2] / "eval/agent-spec/verify.txt").read_text())
    assert GRADER_TESTS in listed and [c for c in listed if checks.paid_calls(c)] == []
    rules = checks.parse_list((SKILL / "protected-paths.txt").read_text())
    assert "named" in {r for r, p in rules if checks.matches(p, "eval/agent-spec/verify.txt")}


# --- the skill text --------------------------------------------------------------------------------

def text(doc):
    return " ".join((SKILL / doc).read_text().split())


def test_step_4_runs_verify_before_any_reviewer_or_advisor():
    """Should run checks.py verify with the builder's check in step 4, before job (c) and step 5's reviewer and advisor bullets, and say what exit 1 and exit 2 do (moved from step 5 by task 75)."""
    t = text("commands/manage.md")
    s = t[t.index("## 4. Work"):t.index("## 5. Verify")]
    five = t[t.index("## 5. Verify"):t.index("## 5a. One fix pass")]
    assert s.index("**The commands first.**") < s.index("**The builder's decisions (advisor, job c).**")
    assert "run `checks.py verify <id> <branch> <worktree> '<check>'` in the main folder" in s
    assert "with the check that builder reports as the extra command, before any advisor or reviewer is dispatched on its work" in s
    assert "When there is no builder (its `runs_as` is iterate or you) or the builder reports no check, give no extra command." in s
    assert "then `checks.py verify` again and job (c) on its decisions, in that order (step 4)" in five
    assert "On exit 1 dispatch no advisor and no reviewer: it is a failed step 5." in s
    assert "that retry (step 5, On a fail) gets the output quoted as the fault to fix" in s
    assert "when it has, park (reason `failed`) with the output" in s
    assert "On exit 2 it cannot run: park (reason `failed`) with the output." in s
    assert "the output of a `checks.py verify` that failed" in five


def test_reviewer_brief_holds_verify_output_tests_and_earlier_problems():
    """Should give the reviewer the output of checks.py verify, the changed existing test files it printed, and after a retry the Problems section of the review before it."""
    t = text("commands/manage.md")
    s = t[t.index("- **reviewer**, **script:**"):t.index("- **advisor:**")]
    assert "the output of `checks.py verify` with the changed existing test files it printed" in s
    assert "For the reviewer after a retry, add the **Problems** section of the review before it, quoted." in s
    assert "When no review came before it, because the retry followed a `checks.py verify` that failed, add that failed output instead, quoted." in s


def test_try_merge_runs_the_verify_commands():
    """Should have step 7's try-merge run every command checks.py verify ran in step 4 (step 5 before task 75)."""
    t = text("commands/manage.md")
    s = t[t.index("## 7. Merge"):t.index("## 8. Park")]
    assert "every command `checks.py verify` ran in step 4, each skill's list and the builder's check" in s


def test_skill_lists_verify_under_what_the_scripts_enforce():
    """Should list checks.py verify under What the scripts enforce in SKILL.md."""
    t = text("SKILL.md")
    s = t[t.index("## What the scripts enforce"):t.index("## Commands and agents")]
    assert "`scripts/checks.py verify <id> <branch> <worktree> [<command>...]`" in s
    assert "reads each one's `verify.txt` from the working branch with git, never from the worktree's files" in s


def test_reviewer_reads_the_output_tests_and_earlier_problems_with_tools_and_labels_unchanged():
    """Should tell the reviewer the output is evidence a part may cite, to judge each changed assertion with a weakened one blocking, and to check earlier blocking problems first, keeping its tools and three labels."""
    raw = (SKILL / "agents/reviewer.md").read_text()
    t = text("agents/reviewer.md")
    assert "The output of `checks.py verify` is evidence" in t
    assert "A part may cite it" in t
    assert "say whether each changed assertion is right" in t
    assert "A weakened assertion that lets the work pass" in t and "is blocking." in t
    assert "On a retry, check first that each blocking problem of the review before yours is fixed" in t
    assert "When the brief quotes a failed `checks.py verify` instead, check first that each command that failed there exits 0" in t
    assert re.search(r"^tools: Read, Grep, Glob$", raw, re.M)
    for label in ["- **blocking**:", "- **minor**:", "- **pre-existing**:"]:
        assert label in t, label
