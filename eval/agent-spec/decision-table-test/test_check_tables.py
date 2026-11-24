"""Tests of check_tables.py. Run from the worktree root:

    uv run --with pytest pytest -q eval/agent-spec/decision-table-test
"""
import json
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
        (FULL.replace("| row d | several | no | does d |", "| row d | several | no | does d |\n|  |  |  |  |"), "row 5"),
        (FULL.replace("| order named | yes, no |", "| order named | yes, no | extra |"), "customer means: condition row"),
        (FULL.replace("| order named | yes, no |", "| open orders | yes, no |"), "more than once"),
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


def test_tables_rows_keep_spec_words():
    """Should find each row's spec row and the agent cells word for word in one row of the spec's "What the agent does"."""
    rules = (HERE.parent / "results/ans-1/spec-final/rules.md").read_text()
    section = rules[rules.index("## What the agent does"):rules.index("## Decisions")]
    spec_rows = {tuple(check_tables._cells(line)[:2]) for line in section.splitlines() if line.startswith("|")}
    tables = (HERE / "tables.md").read_text()
    rows = [line for line in tables.splitlines() if line.startswith("|")]
    starts = [i for i, line in enumerate(rows) if line.startswith("| spec row |")]
    ends = [i for i, line in enumerate(rows) if line.startswith("| condition |")][1:] + [len(rows)]
    table_rows = [check_tables._cells(line) for s, e in zip(starts, ends) for line in rows[s + 2:e]]
    assert len(table_rows) == 15
    assert [(r[0], r[-1]) for r in table_rows if (r[0], r[-1]) not in spec_rows] == []


def test_report_counts_match_comparison():
    """Should find in report.md the counts comparison.json gives, and every unclaimed line once in comparison.json."""
    comparison = json.loads((HERE / "comparison.json").read_text())
    gaps = json.loads((HERE / "gaps.json").read_text())
    assert [g["id"] for g in comparison["gaps"]] == [g["id"] for g in gaps] == list(range(1, 10))
    results = check_tables.check((HERE / "tables.md").read_text())
    unclaimed = [f"{r.title}: " + ", ".join(f"{k}={v}" for k, v in c.items()) for r in results for c in r.unclaimed]
    assert [u["combination"] for u in comparison["unclaimed"]] == unclaimed
    shown = sum(g["shown"] for g in comparison["gaps"])
    no_gap = sum(not u["gaps"] for u in comparison["unclaimed"])
    report = (HERE / "report.md").read_text()
    assert f"**Shown: {shown} of 9. Bar: 5. {'PASS' if shown >= 5 else 'FAIL'}.**" in report
    assert f"**{no_gap} match no gap**" in report


def test_report_tables_match_tables_md():
    """Should find every table line of tables.md, in order, in the copy in report.md."""
    def table_lines(text):
        return [line for line in text.splitlines() if line.startswith("|")]

    report = (HERE / "report.md").read_text()
    copy = report[report.index("## The tables"):]
    assert table_lines(copy) == table_lines((HERE / "tables.md").read_text())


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
