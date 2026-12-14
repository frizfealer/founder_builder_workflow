"""Task 252: checks.py verify gives each command's wall time in its output and in the task's verify
record, keeps every record in a history that outlives the run, and flags a command that got over
25% slower than in the previous merged task's record, or that took over half of VERIFY_TIMEOUT.
A flag is a report: it changes neither verify's exit code nor the merge hook's decision."""
import re

import pytest

import checks
from conftest import BASE, SKILL
from test_hook_gates import MERGE, hook
from test_skill_text import step, text
from test_verify import branch


@pytest.fixture
def run(repo):
    """The working branch with build/ git-ignored and a manager run marked active."""
    repo.write(".gitignore", "build/\n")
    repo.commit("ignore build/")
    assert checks.run_start(repo.path, base=BASE)[0]
    return repo


def verify(repo, task_id, name, path, *extra):
    return checks.check_verify(repo.path, task_id, name, path, list(extra), base=BASE)


def merged_record(repo, task_id, times):
    """A passed verify record of task task_id, as an earlier run wrote it, on a commit the working
    branch holds through a task merge."""
    repo.merge_task(task_id)
    checks.write_verify_record(repo.path, task_id, repo.git("rev-parse", f"task/{task_id}").strip(), True, times)


def unmerged_record(repo, task_id, times):
    """A passed verify record of task task_id on a branch the working branch does not hold."""
    repo.git("switch", "-q", "-c", f"task/{task_id}", BASE)
    repo.write(f"work-{task_id}.txt", "not merged\n")
    repo.commit(f"task {task_id}: work")
    repo.git("switch", "-q", BASE)
    checks.write_verify_record(repo.path, task_id, repo.git("rev-parse", f"task/{task_id}").strip(), True, times)


def printed_times(msg):
    """(folder, command, seconds) of each line under the output's wall-time heading."""
    block = msg.split("wall time of each command, in seconds:\n")[1]
    return [(f, c, float(s)) for s, f, c in re.findall(r"^    (\d+\.\d) \[(.*?)\] (.*)$", block, re.M)]


def flags(msg):
    return [line for line in msg.splitlines() if line.startswith("slower: ")]


def last_record(repo):
    return checks.parse_record([v for k, v in checks.run_state(repo.path) if k == "verify"][-1])


# --- (1) the times in the output and in the record -----------------------------------------------

def test_output_and_record_hold_the_same_time_for_each_command(run, tmp_path):
    """Should print each command's wall time in seconds, and write the same numbers into the task's verify record."""
    name, path = branch(run, tmp_path, {"notes.txt": "n\n"})
    code, msg = verify(run, 1, name, path, "sleep 0.3", "true")
    assert code == 0, msg
    shown = printed_times(msg)
    assert [(f, c) for f, c, _ in shown] == [("given", "sleep 0.3"), ("given", "true")]
    assert shown[0][2] >= 0.3 and shown[1][2] < 0.3
    task_id, commit, result, times = last_record(run)
    assert (task_id, commit, result) == (1, run.git("rev-parse", name).strip(), "passed")
    assert [tuple(t) for t in times] == shown


def test_a_record_kept_from_an_earlier_run_outlives_it(run, tmp_path):
    """Should keep the record in the history after run-end, while the new run's state starts with none."""
    name, path = branch(run, tmp_path, {"notes.txt": "n\n"})
    verify(run, 1, name, path, "true")
    checks.run_end(run.path)
    assert checks.run_start(run.path, base=BASE)[0]
    assert checks.verify_record(run.path, 1) is None
    history = (checks.marker_path(run.path).parent / checks.VERIFY_HISTORY).read_text().splitlines()
    assert [checks.parse_record(v)[0] for v in history] == [1]


def test_a_record_written_before_times_were_kept_still_reads():
    """Should read a record line with no times, the form a run that started before task 252 holds."""
    assert checks.parse_record("7 abc123 passed") == (7, "abc123", "passed", [])


# --- (2) growth over 25% against the previous merged task's record -------------------------------

def test_flags_only_the_command_over_25_percent_slower_than_the_previous_merged_record(run, tmp_path, monkeypatch):
    """Should flag, with both times, a command over 25% slower than in the newest merged record of another task, and not one within 25%, one under the floor, one with no earlier time, nor compare with an unmerged record or the same text from another folder."""
    monkeypatch.setattr(checks, "GROWTH_FLOOR", 1.0)
    merged_record(run, 4, [["given", "sleep 1.5", 5.0]])  # older: the record of task 2 replaces it
    merged_record(run, 2, [["given", "sleep 1.5", 1.0], ["given", "sleep 1.3", 1.2], ["given", "sleep 0.5", 0.1]])
    unmerged_record(run, 3, [["given", "sleep 1.5", 10.0]])
    merged_record(run, 5, [["alpha", "sleep 1.1", 0.1]])  # same text, another folder
    name, path = branch(run, tmp_path, {"notes.txt": "n\n"})
    code, msg = verify(run, 1, name, path, "sleep 1.5", "sleep 1.3", "sleep 0.5", "sleep 1.1")
    assert code == 0, msg
    seconds = dict((c, s) for _, c, s in printed_times(msg))
    assert flags(msg) == [f"slower: task 1: [given] sleep 1.5 took {seconds['sleep 1.5']} s, "
                          f"over 25% longer than the 1.0 s it took for task 2"], msg


def test_the_real_floor_spares_a_command_under_10_seconds(run):
    """Should not flag a command at 9.9 s, and flag one at 12.0 s, over an earlier 1.0 s, with GROWTH_FLOOR as it ships."""
    merged_record(run, 2, [["given", "fast", 1.0], ["given", "slow", 1.0]])
    got = checks.slower_flags(run.path, 1, [("given", "fast", 9.9), ("given", "slow", 12.0)], base=BASE)
    assert got == ["task 1: [given] slow took 12.0 s, over 25% longer than the 1.0 s it took for task 2"]


def test_no_earlier_record_flags_nothing(run, tmp_path, monkeypatch):
    """Should say no command is flagged when no earlier record holds any of them."""
    monkeypatch.setattr(checks, "GROWTH_FLOOR", 0.1)
    name, path = branch(run, tmp_path, {"notes.txt": "n\n"})
    code, msg = verify(run, 1, name, path, "sleep 0.3")
    assert code == 0 and flags(msg) == ["slower: none"], msg


# --- (3) over half of VERIFY_TIMEOUT --------------------------------------------------------------

def test_flags_a_command_over_half_the_timeout_whatever_its_earlier_time(run, tmp_path, monkeypatch):
    """Should flag a command that took over half of VERIFY_TIMEOUT, with no earlier time and with an earlier time just as long."""
    monkeypatch.setattr(checks, "VERIFY_TIMEOUT", 2)
    merged_record(run, 2, [["given", "sleep 1.1", 1.1]])
    name, path = branch(run, tmp_path, {"notes.txt": "n\n"})
    code, msg = verify(run, 1, name, path, "sleep 1.1", "sleep 1.2")
    assert code == 0, msg
    seconds = dict((c, s) for _, c, s in printed_times(msg))
    assert flags(msg) == [
        f"slower: task 1: [given] sleep 1.1 took {seconds['sleep 1.1']} s, over half of the 2 s limit "
        f"on one command; it took 1.1 s for task 2",
        f"slower: task 1: [given] sleep 1.2 took {seconds['sleep 1.2']} s, over half of the 2 s limit "
        f"on one command; no earlier time"], msg


# --- (4) a flag fails nothing ----------------------------------------------------------------------

@pytest.mark.parametrize("cmd, code", [("sleep 1.2", 0), ("sleep 1.2; false", 1)])
def test_a_flag_changes_neither_the_exit_code_nor_the_record(run, tmp_path, monkeypatch, cmd, code):
    """Should exit, and record passed or failed, by the commands' exit codes alone when a command is flagged."""
    monkeypatch.setattr(checks, "VERIFY_TIMEOUT", 2)
    name, path = branch(run, tmp_path, {"notes.txt": "n\n"})
    got, msg = verify(run, 1, name, path, cmd)
    assert len(flags(msg)) == 1 and flags(msg)[0] != "slower: none", msg
    assert got == code, msg
    assert checks.verify_record(run.path, 1)[1] == ("passed" if code == 0 else "failed")


def test_a_flag_changes_nothing_the_merge_hook_decides(run, tmp_path, monkeypatch):
    """Should let the merge hook allow the merge of a task whose verify passed with a flagged command."""
    monkeypatch.setattr(checks, "VERIFY_TIMEOUT", 2)
    name, path = branch(run, tmp_path, {"notes.txt": "n\n"}, name="task/001")
    code, msg = verify(run, 1, name, path, "sleep 1.2")
    assert code == 0 and flags(msg)[0].startswith("slower: task 1: [given] sleep 1.2 took"), msg
    run.write("tasks/reviews/001-1.md", "VERDICT: PASS\n- **Parts:** ...\n")
    assert hook(run, MERGE) == (0, "")


# --- (5) and (6) the skill text --------------------------------------------------------------------

def test_the_times_and_the_flag_are_described_once_where_verify_is():
    """Should describe the times and the flag once in each of SKILL.md and commands/manage.md, in the place that describes checks.py verify, and have step 9 put each flag line in the run report."""
    skill = step("SKILL.md", "- `scripts/checks.py verify", "- `scripts/checks.py stale")
    four = step("commands/manage.md", "**The commands first.**", "**The builder's decisions (advisor, job c).**")
    for doc, place in (("SKILL.md", skill), ("commands/manage.md", four)):
        assert text(doc).count("over 25% longer") == 1 and "over 25% longer" in place, doc
        assert text(doc).count("over half of") == 1 and "over half of" in place, doc
        assert "wall time" in place, doc
    end = step("commands/manage.md", "## 9. End", "```markdown")
    assert "under `### Slower commands`" in end, end
    template = (SKILL / "commands/manage.md").read_text().split("```markdown\n")[1]
    assert "### Tokens\n" in template.split("### Slower commands\n- <a slower: line")[0], template
    assert "### Fallback row" in template.split("### Slower commands\n")[1], template
