"""Tests of check_tables.py. Run from the worktree root:

    uv run --with pytest pytest -q eval/agent-spec/decision-table-test
"""
from pathlib import Path

import pytest

import check_tables

HERE = Path(__file__).parent

FULL = """\
# Decision tables

## T-1 Which order the customer means

| condition | values |
|---|---|
| open orders | none, one, several |
| order named | yes, no |

| spec row | open orders | order named | the agent |
|---|---|---|---|
| row a | any | yes | does a |
| row b | none | no | does b |
| row c | one | no | does c |
| row d | several | no | does d |
"""

UNCLAIMED = """\
## T-1 Which order the customer means

| condition | values |
|---|---|
| open orders | none, one, several |
| order named | yes, no |

| spec row | open orders | order named | the agent |
|---|---|---|---|
| row a | any | yes | does a |
| row d | several | no | does d |
"""

CLAIMED_TWICE = """\
## T-1 Which order the customer means

| condition | values |
|---|---|
| open orders | none, several |
| order named | yes, no |

| spec row | open orders | order named | the agent |
|---|---|---|---|
| row a | any | yes | does a |
| row b | none | no | does b |
| row d | several | any | does d |
"""


def test_check_full_table():
    """Should report no unclaimed and no doubly claimed combination for a table whose rows cover each combination once."""
    [result] = check_tables.check(FULL)
    assert result.title == "T-1 Which order the customer means"
    assert result.unclaimed == []
    assert result.claimed_twice == []


def test_check_table_with_unclaimed_combinations():
    """Should list exactly the combinations no row claims, after expanding `any`."""
    [result] = check_tables.check(UNCLAIMED)
    assert result.unclaimed == [
        {"open orders": "none", "order named": "no"},
        {"open orders": "one", "order named": "no"},
    ]
    assert result.claimed_twice == []


def test_check_table_with_doubly_claimed_combination():
    """Should list a combination two rows claim, with the numbers of both rows."""
    [result] = check_tables.check(CLAIMED_TWICE)
    assert result.unclaimed == []
    assert result.claimed_twice == [
        ({"open orders": "several", "order named": "yes"}, [1, 3]),
    ]


def test_check_several_tables():
    """Should check each table under its own heading on its own conditions."""
    results = check_tables.check(FULL + "\n" + UNCLAIMED.replace("T-1", "T-2"))
    assert [r.title for r in results] == [
        "T-1 Which order the customer means",
        "T-2 Which order the customer means",
    ]
    assert [len(r.unclaimed) for r in results] == [0, 2]


def test_format_lists_each_finding():
    """Should print one line per unclaimed and per doubly claimed combination, and the totals."""
    text = check_tables.format_results(check_tables.check(UNCLAIMED + "\n" + CLAIMED_TWICE.replace("T-1", "T-2")))
    assert "  unclaimed: open orders=none, order named=no" in text
    assert "  claimed twice by rows 1, 3: open orders=several, order named=yes" in text
    assert text.rstrip().endswith("total: 2 unclaimed, 1 claimed twice")


@pytest.mark.parametrize(
    "broken, message",
    [
        (FULL.replace("| row b | none |", "| row b | some |"), "not a value"),
        (FULL.replace("| order named | yes, no |", "| order named | yes |"), "2 to 4 values"),
        (FULL.replace("| row b | none | no | does b |", "| row b | none | does b |"), "cells"),
        (FULL.replace("| spec row | open orders |", "| spec row | open order |"), "header"),
    ],
)
def test_check_rejects_malformed_table(broken, message):
    """Should stop with a message naming the problem when a table breaks the format."""
    with pytest.raises(ValueError, match=message):
        check_tables.check(broken)


def test_saved_output_matches_tables():
    """Should find check_output.txt equal to what the script prints on tables.md today."""
    got = check_tables.format_results(check_tables.check((HERE / "tables.md").read_text()))
    assert got == (HERE / "check_output.txt").read_text()


def test_check_rejects_more_than_three_conditions():
    """Should stop when a table has more than three conditions."""
    text = """\
## T-1 Too many

| condition | values |
|---|---|
| a | x, y |
| b | x, y |
| c | x, y |
| d | x, y |

| spec row | a | b | c | d | the agent |
|---|---|---|---|---|---|
| row | any | any | any | any | does |
"""
    with pytest.raises(ValueError, match="at most 3 conditions"):
        check_tables.check(text)
