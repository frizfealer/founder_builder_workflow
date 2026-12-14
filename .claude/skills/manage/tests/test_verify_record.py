"""Task 75: checks.py verify records, in the run's state, the commit it ran on and whether every
command passed; the merge hook lets a task branch merge only when that record says passed on the
branch's last commit; and the manage command runs verify before the advisor's job (c)."""
import subprocess
import sys
import time

import pytest

import checks
from conftest import BASE, SKILL
from test_hook_gates import MERGE, hook
from test_skill_text import step
from test_verify import ALPHA_FAILS, branch


@pytest.fixture
def run(repo):
    """The working branch with skill alpha, whose verify.txt fails while broken.txt exists, build/
    git-ignored, and a manager run marked active."""
    repo.write(".gitignore", "build/\n")
    repo.write(".claude/skills/alpha/SKILL.md", "# alpha\n")
    repo.write(".claude/skills/alpha/verify.txt", f"echo alpha-one\n{ALPHA_FAILS}\n")
    repo.commit("skill alpha")
    assert checks.run_start(repo.path, base=BASE)[0]
    return repo


def tip(repo, name):
    return repo.git("rev-parse", name).strip()


def verify(repo, task_id, name, path, *extra):
    return checks.check_verify(repo.path, task_id, name, path, list(extra), base=BASE)


def commit_in(path, rel, text):
    (path / rel).parent.mkdir(parents=True, exist_ok=True)
    (path / rel).write_text(text)
    checks.git(path, "add", "-A")
    checks.git(path, "commit", "-q", "-m", "task 1: more work")


# --- (2) the record checks.py verify writes ------------------------------------------------------

def test_verify_records_passed_on_the_branch_last_commit(run, tmp_path):
    """Should record, as its last step, that the task passed on the branch's last commit when every command exits 0."""
    name, path = branch(run, tmp_path, {".claude/skills/alpha/SKILL.md": "a\n"})
    code, msg = verify(run, 1, name, path)
    assert code == 0, msg
    assert checks.verify_record(run.path, 1) == (tip(run, name), "passed")
    assert f"verify record: task 1 passed on {tip(run, name)}" in msg


def test_verify_records_failed_when_a_command_fails(run, tmp_path):
    """Should record that the task failed on the branch's last commit when a command exits non-zero."""
    name, path = branch(run, tmp_path, {".claude/skills/alpha/broken.txt": "x\n"})
    code, msg = verify(run, 1, name, path)
    assert code == 1, msg
    assert checks.verify_record(run.path, 1) == (tip(run, name), "failed")


def test_verify_records_passed_with_no_command_to_run(run, tmp_path):
    """Should record passed when the diff touches no skill folder and no command is given, so verify ran with nothing to run."""
    name, path = branch(run, tmp_path, {"notes.txt": "n\n"})
    code, msg = verify(run, 1, name, path)
    assert code == 0 and "(0 command(s))" in msg, msg
    assert checks.verify_record(run.path, 1) == (tip(run, name), "passed")


def test_verify_on_a_newer_commit_replaces_the_record(run, tmp_path):
    """Should replace the task's record when verify runs again on a newer commit, a failed one by a passed one."""
    name, path = branch(run, tmp_path, {".claude/skills/alpha/broken.txt": "x\n"})
    assert verify(run, 1, name, path)[0] == 1
    checks.git(path, "rm", "-q", ".claude/skills/alpha/broken.txt")
    checks.git(path, "commit", "-q", "-m", "task 1: fix")
    assert verify(run, 1, name, path)[0] == 0
    assert checks.verify_record(run.path, 1) == (tip(run, name), "passed")


def test_verify_record_of_one_task_leaves_the_other_in_place(run, tmp_path):
    """Should leave task 2's record as it is when verify records task 1, and the reverse."""
    one, one_path = branch(run, tmp_path, {".claude/skills/alpha/broken.txt": "x\n"}, name="task/001")
    two, two_path = branch(run, tmp_path, {"notes.txt": "n\n"}, name="task/002")
    assert verify(run, 2, two, two_path)[0] == 0
    assert verify(run, 1, one, one_path)[0] == 1
    assert checks.verify_record(run.path, 2) == (tip(run, two), "passed")
    assert checks.verify_record(run.path, 1) == (tip(run, one), "failed")


# marker_path runs git on every call, three times per record, which made the 300 records take
# 20 s; it is cached here so that only the appends, the part that races, take time. The appends
# then take milliseconds, so a writer that reaches the start after it has passed would run alone
# and the test would pass without the race; such a writer exits 3 instead.
WRITER = """
import functools, sys, time
sys.path.insert(0, {scripts!r})
import checks
checks.marker_path = functools.cache(checks.marker_path)
task_id, start = int(sys.argv[1]), float(sys.argv[2])
if time.time() >= start:
    sys.exit(3)
while time.time() < start:
    pass
for n in range({n}):
    checks.write_verify_record({repo!r}, task_id, f"{{task_id}}{{n:039d}}", n % 2 == 1)
"""


def test_records_written_at_the_same_moment_keep_both_tasks(run):
    """Should keep every record of two tasks whose writers run at the same moment, each task's last one its record."""
    n = 300
    code = WRITER.format(scripts=str(SKILL / "scripts"), repo=str(run.path), n=n)
    start = time.time() + 2
    writers = [subprocess.Popen([sys.executable, "-c", code, str(i), str(start)]) for i in (1, 2)]
    assert [w.wait(timeout=60) for w in writers] == [0, 0]
    assert checks.verify_record(run.path, 1) == (f"1{n - 1:039d}", "passed")
    assert checks.verify_record(run.path, 2) == (f"2{n - 1:039d}", "passed")
    lines = [v for k, v in checks.run_state(run.path) if k == "verify"]
    written = sorted(f"{i} {i}{m:039d} {'passed' if m % 2 else 'failed'} []" for i in (1, 2) for m in range(n))
    assert sorted(lines) == written
    history = checks.marker_path(run.path).parent / checks.VERIFY_HISTORY  # task 252: kept past the run
    assert sorted(history.read_text().splitlines()) == written


def test_two_verify_runs_side_by_side_keep_both_records(run, tmp_path):
    """Should keep both tasks' records when checks.py verify runs for two tasks at once, as tasks run side by side."""
    one, one_path = branch(run, tmp_path, {"one.txt": "1\n"}, name="task/001")
    two, two_path = branch(run, tmp_path, {"two.txt": "2\n"}, name="task/002")
    script = str(SKILL / "scripts/checks.py")
    runs = [subprocess.Popen([sys.executable, script, "verify", str(i), b, str(p), "sleep 0.5", "--base", BASE],
                             cwd=run.path, stdout=subprocess.DEVNULL)
            for i, b, p in ((1, one, one_path), (2, two, two_path))]
    assert [r.wait(timeout=60) for r in runs] == [0, 0]
    assert checks.verify_record(run.path, 1) == (tip(run, one), "passed")
    assert checks.verify_record(run.path, 2) == (tip(run, two), "passed")


def test_verify_outside_a_run_writes_no_record(repo, tmp_path):
    """Should run the commands and say no record is written when no manager run is active."""
    name, path = branch(repo, tmp_path, {"notes.txt": "n\n"})
    code, msg = checks.check_verify(repo.path, 1, name, path, [], base=BASE)
    assert code == 0 and "verify record: none written, no manager run is active" in msg
    assert not checks.marker_path(repo.path).exists()


def test_a_new_run_starts_with_no_record(run, tmp_path):
    """Should start each run with no record, so a task verified in an earlier run has none."""
    name, path = branch(run, tmp_path, {"notes.txt": "n\n"})
    assert verify(run, 1, name, path)[0] == 0
    checks.run_end(run.path)
    assert checks.run_start(run.path, base=BASE)[0]
    assert checks.verify_record(run.path, 1) is None


# --- (3) the merge hook reads the record ---------------------------------------------------------

def saved_review(repo):
    repo.write("tasks/reviews/001-1.md", "VERDICT: PASS\n- **Parts:** ...\n")


def test_hook_passes_a_merge_whose_record_matches(run, tmp_path):
    """Should allow the merge of a task branch once checks.py verify passed on its last commit and every other merge check passes."""
    name, path = branch(run, tmp_path, {".claude/skills/alpha/SKILL.md": "a\n"}, name="task/001")
    assert verify(run, 1, name, path)[0] == 0
    saved_review(run)
    assert hook(run, MERGE) == (0, "")


def test_hook_refuses_with_no_record(run, tmp_path):
    """Should refuse the merge when the task has no verify record in this run, and say the record is missing."""
    branch(run, tmp_path, {"notes.txt": "n\n"}, name="task/001")
    saved_review(run)
    code, err = hook(run, MERGE)
    assert code == 2
    assert "task 1 (task/001): checks.py verify fails: task 1 has no verify record in this run" in err
    assert sum(f"checks.py {c} fails" in err for c in ["protected", "owner", "review", "advice", "merge-limit"]) == 0


def test_hook_refuses_a_failed_record(run, tmp_path):
    """Should refuse the merge when the record on the branch's last commit says failed, and say so."""
    name, path = branch(run, tmp_path, {".claude/skills/alpha/broken.txt": "x\n"}, name="task/001")
    assert verify(run, 1, name, path)[0] == 1
    saved_review(run)
    code, err = hook(run, MERGE)
    assert code == 2
    assert f"checks.py verify fails: task 1's verify record says failed, on task/001's last commit {tip(run, name)}" in err


def test_hook_refuses_a_record_on_an_older_commit(run, tmp_path):
    """Should refuse the merge when the record is on an older commit than the branch's last, naming both commits."""
    name, path = branch(run, tmp_path, {"notes.txt": "n\n"}, name="task/001")
    assert verify(run, 1, name, path)[0] == 0
    older = tip(run, name)
    commit_in(path, "late.txt", "after verify\n")
    saved_review(run)
    code, err = hook(run, MERGE)
    assert code == 2
    assert (f"checks.py verify fails: task 1's verify record is on another commit, {older}, not "
            f"task/001's last commit {tip(run, name)}") in err


def test_hook_runs_no_command(run, tmp_path):
    """Should judge the merge from the record alone, running none of the commands of the touched skill's verify.txt."""
    run.write(".claude/skills/alpha/verify.txt", "touch ran.txt\n")
    run.commit("alpha's command leaves a file")
    name, path = branch(run, tmp_path, {".claude/skills/alpha/SKILL.md": "a\n"}, name="task/001")
    checks.write_verify_record(run.path, 1, tip(run, name), True)
    saved_review(run)
    assert hook(run, MERGE) == (0, "")
    assert not (path / "ran.txt").exists() and not (run.path / "ran.txt").exists()


# --- (1) and (3) the skill text ------------------------------------------------------------------

def test_step_4_runs_verify_before_job_c():
    """Should have step 4 run checks.py verify after each builder returns and before the advisor's job (c), dispatching no advisor on exit 1."""
    four = step("commands/manage.md", "## 4. Work", "## 5. Verify")
    assert four.index("run `checks.py verify <id> <branch> <worktree> '<check>'`") < four.index(
        "**The builder's decisions (advisor, job c).**")
    assert "After each builder returns, here and in steps 5, 5a and 8, run `checks.py verify" in four
    assert "On exit 1 dispatch no advisor and no reviewer: it is a failed step 5." in four
    assert "On exit 0 go on to job (c) below" in four
    assert "once `checks.py verify` has exited 0 on the branch's last commit, read its decisions" in four


def test_step_5_uses_the_step_4_output_and_runs_verify_only_after_a_builder_commits():
    """Should have step 5 give the reviewer the output of step 4's verify, never run verify again on the same commit, and run it again after a retry and the fix pass."""
    five = step("commands/manage.md", "## 5. Verify", "## 5a. One fix pass")
    assert ("Step 4 ran `checks.py verify` on the branch's last commit, and step 5 starts only once it "
            "exited 0 there. Do not run it again on that commit") in five
    assert "the output of `checks.py verify` with the changed existing test files it printed" in five
    assert "then `checks.py verify` again and job (c) on its decisions, in that order (step 4)" in five
    fix = step("commands/manage.md", "## 5a. One fix pass", "## 6. Protected paths")
    assert "Once its builder has committed, run `checks.py verify` as in step 4" in fix


def test_step_7_handles_the_verify_refusal():
    """Should say in step 7 that the hook checks the verify record, and that a missing record or one on another commit gets one more verify run and one more try before a park as failed."""
    seven = step("commands/manage.md", "## 7. Merge", "## 8. Park")
    assert "and the task's verify record, which only `checks.py verify` writes, says passed on the branch's last commit" in seven
    assert ("When the hook refuses only on `checks.py verify` because the record is missing or on another "
            "commit, as for a task carried over from an earlier run") in seven
    assert ("run `checks.py verify` once on the branch's last commit, in the main folder with the task's worktree as its "
            "argument, as in step 4") in seven
    assert "Park (reason `failed`) only when that verify exits 1 or 2, or the hook refuses a second time" in seven


def test_skill_and_advisor_agree_with_the_new_order():
    """Should list the verify record check under What the scripts enforce in SKILL.md, and tell the advisor in job (c) that the commands passed first."""
    s = step("SKILL.md", "## What the scripts enforce", "## Commands and agents")
    assert "`scripts/checks.py verify <id> <branch> <worktree> [<command>...]`: in step 4, after each builder returns and before any advisor or reviewer" in s
    assert "and the task's verify record says passed and names the branch's last commit" in s
    c = step("agents/advisor.md", "## (c)", "## (d)")
    assert "You are asked only once `checks.py verify` has passed on the branch's last commit" in c
