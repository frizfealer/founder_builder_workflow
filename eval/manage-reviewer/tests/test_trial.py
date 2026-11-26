"""Tests of trial.py: which commands a trial runs, and the brief's fences."""
import trial as T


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
