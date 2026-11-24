"""List the combinations of conditions no row of a decision table claims, and those two rows claim.

Run from the worktree root (standard library only, no model call):

    python3 eval/agent-spec/decision-table-test/check_tables.py eval/agent-spec/decision-table-test/tables.md

The format it reads, one section per table:

    ## T-1 <the decision the agent faces>

    | condition | values |
    |---|---|
    | <name> | <value>, <value>[, ...] |

    | spec row | <name> | ... | the agent |
    |---|---|---|---|
    | <situation from rules.md> | <value or any> | ... | <what the agent does> |

A table has 1 to 3 conditions, each with 2 to 4 values; a condition cell holds one declared value
or `any`, which stands for every value. Rows are numbered from 1 in the order they appear. A table
that breaks the format stops the script with a ValueError naming the problem. Prints one line per
finding and exits 0 whatever it finds: it measures, it does not gate.
"""
import itertools
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ANY = "any"


@dataclass
class Result:
    title: str
    conditions: list[str]
    unclaimed: list[dict[str, str]]
    claimed_twice: list[tuple[dict[str, str], list[int]]]


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _tables(lines: list[str]) -> list[list[list[str]]]:
    """The markdown tables in lines, each as its rows of cells, the separator row dropped."""
    tables, current = [], []
    for line in lines + [""]:
        if line.lstrip().startswith("|"):
            current.append(_cells(line))
        elif current:
            tables.append([row for row in current if not all(re.fullmatch(":?-+:?", c) for c in row)])
            current = []
    return tables


def _check_section(title: str, lines: list[str]) -> Result:
    tables = _tables(lines)
    if len(tables) != 2:
        raise ValueError(f"{title}: expected a condition table and a row table, found {len(tables)} tables")
    domain_table, row_table = tables
    if domain_table[0] != ["condition", "values"]:
        raise ValueError(f"{title}: the first table's header must be | condition | values |")
    domains = {}
    for row in domain_table[1:]:
        if len(row) != 2:
            raise ValueError(f"{title}: condition row {row!r} has {len(row)} cells, needs 2")
        name, values = row
        if name in domains:
            raise ValueError(f"{title}: condition {name!r} is named more than once")
        domains[name] = [v.strip() for v in values.split(",")]
        if not 2 <= len(domains[name]) <= 4:
            raise ValueError(f"{title}: condition {name!r} needs 2 to 4 values, has {len(domains[name])}")
    conditions = list(domains)
    if not 1 <= len(conditions) <= 3:
        raise ValueError(f"{title}: a table has at most 3 conditions, this one has {len(conditions)}")
    if row_table[0] != ["spec row", *conditions, "the agent"]:
        raise ValueError(f"{title}: the row table's header must be | spec row | {' | '.join(conditions)} | the agent |")

    claims = {combo: [] for combo in itertools.product(*domains.values())}
    for number, row in enumerate(row_table[1:], 1):
        if len(row) != len(conditions) + 2:
            raise ValueError(f"{title}: row {number} has {len(row)} cells, the header {len(conditions) + 2}")
        options = []
        for name, cell in zip(conditions, row[1:-1]):
            if cell != ANY and cell not in domains[name]:
                raise ValueError(f"{title}: row {number}: {cell!r} is not a value of {name!r}")
            options.append(domains[name] if cell == ANY else [cell])
        for combo in itertools.product(*options):
            claims[combo].append(number)

    def named(combo):
        return dict(zip(conditions, combo))

    return Result(
        title=title,
        conditions=conditions,
        unclaimed=[named(c) for c, rows in claims.items() if not rows],
        claimed_twice=[(named(c), rows) for c, rows in claims.items() if len(rows) > 1],
    )


def check(text: str) -> list[Result]:
    """One Result per `## ` section of text, in order."""
    sections, title, lines = [], None, []
    for line in text.splitlines():
        if line.startswith("## "):
            if title is not None:
                sections.append((title, lines))
            title, lines = line[3:].strip(), []
        elif title is not None:
            lines.append(line)
    if title is not None:
        sections.append((title, lines))
    return [_check_section(t, ls) for t, ls in sections]


def format_results(results: list[Result]) -> str:
    def show(combo):
        return ", ".join(f"{k}={v}" for k, v in combo.items())

    out = []
    for r in results:
        out.append(f"{r.title}: {len(r.unclaimed)} unclaimed, {len(r.claimed_twice)} claimed twice")
        out += [f"  unclaimed: {show(c)}" for c in r.unclaimed]
        out += [f"  claimed twice by rows {', '.join(map(str, rows))}: {show(c)}" for c, rows in r.claimed_twice]
    unclaimed = sum(len(r.unclaimed) for r in results)
    twice = sum(len(r.claimed_twice) for r in results)
    out.append(f"total: {unclaimed} unclaimed, {twice} claimed twice")
    return "\n".join(out) + "\n"


def main(argv: list[str]) -> int:
    (path,) = argv
    sys.stdout.write(format_results(check(Path(path).read_text())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
