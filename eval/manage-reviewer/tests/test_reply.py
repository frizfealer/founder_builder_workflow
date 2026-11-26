"""Tests of reply.py: the verdict, problems and commands read from a reviewer's reply."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import reply as R  # noqa: E402

REPLY = """VERDICT: FAIL

**Parts:**
- (1) Holds. `checks.py:12`.

**Problems:**
- **blocking**, `.claude/skills/manage/scripts/checks.py:827-829`: returns no items when the heading is missing.
  It also reads `:840`.
- minor: rules.md:100 repeats rules.md:110.
- pre-existing: nothing cites a line here.

**Commands:**
- `grep -n 'the part says `nothing`; it is always there' SKILL.md` — (1). Matches `SKILL.md:620`.
- `uv run --with pytest pytest -q tests`
  - Tests (2).

Files reviewed:
- SKILL.md
"""


def test_verdict_reads_first_line():
    """Should give the reply's first line as its verdict."""
    assert R.verdict(REPLY) == "VERDICT: FAIL"


def test_problems_read_label_of_each_item():
    """Should label each problem by the first label word of its first line."""
    assert [p["label"] for p in R.problems(REPLY)] == ["blocking", "minor", "pre-existing"]


def test_citations_read_ranges_and_bare_lines():
    """Should read path:a-b citations and give a bare :n the path cited before it."""
    text = R.problems(REPLY)[0]["text"]
    assert R.citations(text) == [(".claude/skills/manage/scripts/checks.py", [(827, 829)]),
                                 (".claude/skills/manage/scripts/checks.py", [(840, 840)])]


def test_citations_read_comma_lists_and_line_words():
    """Should read path:a,b-c and `path` lines a-b."""
    assert R.citations("tasks.py:70,76,227-230 and `test_x.py` lines 110-115") == [
        ("tasks.py", [(70, 70), (76, 76), (227, 230)]), ("test_x.py", [(110, 115)])]


def test_failed_counts_a_blocking_problem_under_pass():
    """Should fail a reply whose first line is PASS when a problem is blocking, as the manager does."""
    assert R.failed("VERDICT: PASS\n\n**Problems:**\n- blocking: `a.py:1` is wrong.\n")
    assert not R.failed("VERDICT: PASS\n\n**Problems:**\n- minor: `a.py:1` wording.\n")
    assert R.failed("I could not review this.\n")


def test_commands_read_list_items_with_backticks_inside():
    """Should take each list item's leading inline code as its command, backticks inside it kept,
    and stop at the prose after the list."""
    found, unread = R.commands(REPLY)
    assert found == ["grep -n 'the part says `nothing`; it is always there' SKILL.md",
                     "uv run --with pytest pytest -q tests"]
    assert unread == []


def test_commands_read_bare_lines_and_skip_descriptions():
    """Should read bare command lines, skip the list items that describe them, and stop at prose."""
    text = ("VERDICT: PASS\n\n**Commands:**\nuv run pytest -q a\n- part (1), a.py:3.\n\n"
            "python3 b.py lint\n- part (2).\n\nThe second command checks lint.\nFiles:\n- a.py\n")
    assert R.commands(text) == (["uv run pytest -q a", "python3 b.py lint"], [])


def test_commands_read_fenced_blocks_after_prose():
    """Should read every line of the section's fences, after any prose."""
    text = "VERDICT: PASS\n\n**Commands:**\n\nRun these:\n```\ngrep -q x a.md\n# a note\nfalse \\\n  || true\n```\n"
    assert R.commands(text) == (["grep -q x a.md", "false || true"], [])


def test_commands_end_inline_code_where_its_quotes_close():
    """Should end an item's command at the first backtick that closes its quotes, even when words
    follow it, and should not end it at a backslash-escaped backtick (baseline-1, cases 100, 083)."""
    text = ("VERDICT: PASS\n\n**Commands:**\n"
            "- `grep -qE '\"step\": \"4\", +// kind' t.md` tests (1) for step. It matches `t.md:27`.\n"
            "- `grep -nF \"or \\`model_steps\\`, a list\" d.md`\n  - Tests (1).\n")
    assert R.commands(text) == (["grep -qE '\"step\": \"4\", +// kind' t.md",
                                 "grep -nF \"or \\`model_steps\\`, a list\" d.md"], [])


def test_commands_read_code_lines_under_a_prose_item():
    """Should take each line of inline code under an item that starts with prose as a command,
    bare or as a sub-item (baseline-1, cases 101 and 104)."""
    text = ("VERDICT: PASS\n\n**Commands:** (run from the root)\n"
            "- R-04 gains the sentence (1). Reads rules.md:25-29.\n  `grep -q 'a b' rules.md`\n"
            "- Each verify.txt passes (7):\n  `lint a`\n  - `lint b` (`verify.txt:5`)\n"
            "- No other file changes; nothing to run.\n")
    assert R.commands(text) == (["grep -q 'a b' rules.md", "lint a", "lint b"],
                                ["No other file changes; nothing to run."])


def test_commands_read_code_after_a_colon_of_a_prose_item():
    """Should take the inline code that follows a colon on an item's first line as its command, and
    leave a file cited there, with no space in it, unread (baseline-2, case 086)."""
    text = ("VERDICT: PASS\n\n**Commands:**\n"
            "- (1) the rule: `uv run pytest -q t.py -k conv`. It selects `test_lint.py:107`.\n"
            "- (6) each verify.txt passes: the commands at `verify.txt:4-5`.\n"
            "- (2) the format: `FORMAT.md:136`.\n")
    assert R.commands(text) == (["uv run pytest -q t.py -k conv"],
                                ["(6) each verify.txt passes: the commands at `verify.txt:4-5`.",
                                 "(2) the format: `FORMAT.md:136`."])


def test_commands_read_code_after_a_bold_label():
    """Should take the inline code after a bold label that ends in a colon, a file named inside
    the label left alone (baseline-3, case 104)."""
    text = ("VERDICT: PASS\n\n**Commands:**\n"
            "1. **(5) lint:** `uv run python lint.py spec`\n   - It exits 1 on any error.\n"
            "2. **(7) no file outside `examples/` changes:** `test -z \"$(git diff --name-only)\"`\n")
    assert R.commands(text) == (["uv run python lint.py spec", 'test -z "$(git diff --name-only)"'], [])


def test_commands_report_items_with_no_command():
    """Should list a command list item that holds no inline code as unread."""
    text = "VERDICT: PASS\n\n**Commands:**\n- `true`\n- the commands of each verify.txt\n"
    assert R.commands(text) == (["true"], ["the commands of each verify.txt"])
