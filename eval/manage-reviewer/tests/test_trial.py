"""Tests of trial.py: which commands a trial runs, the brief's fences, and what finish records."""
import functools
import json

import pytest

import cases as C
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
