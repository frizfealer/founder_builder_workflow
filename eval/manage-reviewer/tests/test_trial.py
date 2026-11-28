"""Tests of trial.py: which commands a trial runs, the brief's fences, and what finish records."""
import functools
import json
import threading

import pytest

import cases as C
import grade_reviews as G
import trial as T
from conftest import freeze, git, write_case


def replied_case(repo, tmp_path, reply):
    """(root, case, results folder): a clean case with its verify output, the reviewer's frontmatter
    and brief template committed, and a reply and usage saved for trial t-1."""
    root, merge, base, commit = repo
    case = C.load(write_case(root, "001", "clean", merge, base, commit))
    freeze(root, case, tmp_path)
    (root / C.EVAL / "reviewer-brief.md").write_text("Review task {{ID}} in {{WORKTREE}}.\n{{DIFF}}\n")
    (root / T.REVIEWER).parent.mkdir(parents=True)
    (root / T.REVIEWER).write_text("---\nmodel: opus\n---\n")
    git(root, "add", ".claude")
    git(root, "commit", "-q", "-m", "reviewer")
    folder = T.results(root, "t-1") / "001"
    folder.mkdir(parents=True)
    (folder / "reply.md").write_text(reply)
    (folder / "usage.json").write_text(json.dumps({"tokens": 1, "tool_uses": 1, "duration_ms": 1000}))
    return root, case, folder


def test_finish_records_missing_worktree_and_refuses_second_run(repo, tmp_path):
    """Should record a case whose worktree is gone as an integrity fault, and refuse to finish twice."""
    root, case, folder = replied_case(repo, tmp_path, "VERDICT: PASS\n")
    (folder / "brief.md").write_text("a brief\n")
    trial = T.finish(root, "t-1", "high", "opus")
    assert not trial["integrity"]["checker_zero_errors_seen"]
    assert any(w.startswith("integrity: case 001: worktree") and "does not exist" in w for w in trial["warnings"])
    with pytest.raises(SystemExit, match="ran already"):
        T.finish(root, "t-1", "high", "opus")


def test_finish_records_timed_out_command_apart_from_its_exit(repo, tmp_path, monkeypatch):
    """Should mark a command with no exit within the timeout in trial.json, warn of it, and keep integrity."""
    root, case, folder = replied_case(repo, tmp_path, "VERDICT: PASS\n\n**Commands:**\n```\nsleep 5\ntrue\n```\n")
    C.build(root, case, T.worktree(root, "t-1", case))
    (folder / "brief.md").write_text(T.brief(root, "t-1", case))
    monkeypatch.setattr(C, "run", functools.partial(C.run, timeout=1))
    trial = T.finish(root, "t-1", "high", "opus")
    sleep, true = trial["cases"][0]["commands"]
    assert sleep["exit"] == -1 and "timeout" in sleep and true == {"command": "true", "exit": 0}
    assert any("sleep 5" in w and "counts in no metric" in w for w in trial["warnings"])
    assert trial["integrity"]["checker_zero_errors_seen"]


def ready(root, case):
    """Build the case's worktree for trial t-1 and save the brief finish compares."""
    C.build(root, case, T.worktree(root, "t-1", case))
    (T.results(root, "t-1") / case["id"] / "brief.md").write_text(T.brief(root, "t-1", case))


def second_case(root, tmp_path, reply):
    """A clean case 002 of a second merged task, replied to in trial t-1, beside case 001."""
    base = git(root, "rev-parse", "HEAD")
    git(root, "checkout", "-q", "-b", "task/002")
    (root / "tasks/002.json").write_text(json.dumps({"id": 2, "done_means": "(1) b.txt says four."}))
    (root / "b.txt").write_text("four\n")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "task 2: work")
    commit = git(root, "rev-parse", "HEAD")
    git(root, "checkout", "-q", "main")
    git(root, "merge", "-q", "--no-ff", "-m", "Merge task 2", "task/002")
    case = C.load(write_case(root, "002", "clean", git(root, "rev-parse", "HEAD"), base, commit, task=2))
    freeze(root, case, tmp_path / "002")
    folder = T.results(root, "t-1") / "002"
    folder.mkdir(parents=True)
    (folder / "reply.md").write_text(reply)
    (folder / "usage.json").write_text(json.dumps({"tokens": 1, "tool_uses": 1, "duration_ms": 1000}))
    return case


def test_finish_reruns_failed_command_and_counts_it_right_when_it_passes_alone(repo, tmp_path):
    """Should keep both exits of a command that fails at first and passes run again alone, warn of it,
    and leave it out of wrong_commands."""
    flag = tmp_path / "ran-once"
    flaky = f"test -e {flag} || {{ touch {flag}; exit 3; }}"
    root, case, folder = replied_case(repo, tmp_path, f"VERDICT: PASS\n\n**Commands:**\n```\n{flaky}\ntrue\n```\n")
    ready(root, case)
    trial = T.finish(root, "t-1", "high", "opus")
    first, true = trial["cases"][0]["commands"]
    assert first == {"command": flaky, "exit": 3, "rerun": {"exit": 0}} and true == {"command": "true", "exit": 0}
    saved = json.loads((folder / "commands.json").read_text())[0]
    assert saved["exit"] == 3 and saved["rerun"]["exit"] == 0
    assert any("exit 3" in w and "passed run again alone" in w and flaky[:40] in w for w in trial["warnings"])
    assert trial["integrity"]["checker_zero_errors_seen"]
    m = G.metrics(T.results(root, "t-1"), C.all_cases(root), {})
    assert (m["wrong_commands"], m["clean_commands"]) == (0, 2)


def test_finish_reruns_failed_commands_one_at_a_time_after_first_pass(repo, tmp_path, monkeypatch):
    """Should run each failed command again only once every first run has ended, one at a time, and
    count a command that fails both times in wrong_commands."""
    reply = "VERDICT: PASS\n\n**Commands:**\n```\nsleep 0.3; false\nfalse\ntrue\n```\n"
    root, case, _ = replied_case(repo, tmp_path, reply)
    other = second_case(root, tmp_path, reply)
    ready(root, case)
    ready(root, other)
    events, seen, lock, real_run = [], set(), threading.Lock(), C.run

    def logged_run(command, cwd, **kw):
        with lock:
            key = (command, str(cwd))
            phase = "again" if key in seen else "first"
            seen.add(key)
            events.append(("start", phase, key))
        try:
            return real_run(command, cwd, **kw)
        finally:
            with lock:
                events.append(("end", phase, key))

    monkeypatch.setattr(C, "run", logged_run)
    trial = T.finish(root, "t-1", "high", "opus")
    again = [i for i, e in enumerate(events) if e[1] == "again"]
    last_first_end = max(i for i, e in enumerate(events) if e[:2] == ("end", "first"))
    assert len(again) == 8 and min(again) > last_first_end
    assert [events[i][0] for i in again] == ["start", "end"] * 4
    assert [events[i][2] for i in again[0::2]] == [events[i][2] for i in again[1::2]]
    for row in trial["cases"]:
        assert [c.get("rerun") for c in row["commands"]] == [{"exit": 1}, {"exit": 1}, None]
    m = G.metrics(T.results(root, "t-1"), C.all_cases(root), {})
    assert (m["wrong_commands"], m["clean_commands"]) == (4, 6)


def test_skip_reason_runs_read_only_git_and_checks():
    """Should run git diff, git show and read-only checks.py subcommands."""
    assert T.skip_reason("git diff --quiet abc...HEAD -- a.md") is None
    assert T.skip_reason("bash -c 'diff <(git -C . show abc:a.md) a.md'") is None
    assert T.skip_reason("python3 .claude/skills/manage/scripts/checks.py report-form tasks/RUNS.md") is None


def test_skip_reason_skips_commands_that_change_shared_state():
    """Should skip a git subcommand that writes, and a checks.py subcommand that writes run state."""
    assert "git worktree" in T.skip_reason("true && git worktree prune")
    assert "git commit" in T.skip_reason("x=$(git commit -m y)")
    assert "run-start" in T.skip_reason("python3 .claude/skills/manage/scripts/checks.py run-start")


def test_fenced_uses_fence_longer_than_backticks_inside():
    """Should fence text holding a code fence with a longer fence."""
    assert T.fenced("a\n```\nb\n```", "diff").startswith("````diff\n")
