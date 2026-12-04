"""Task 198: the saved count of the spec gaps builds met (measurements/spec-gaps-2026-12-04.json).
Each row's quotes are in the files it names, its fields fit its state, and the result block and the
bar's verdict are what the rows give."""
import json
from collections import defaultdict

import pytest

from conftest import SKILL

REPO = SKILL.parents[2]
COUNT = SKILL / "measurements/spec-gaps-2026-12-04.json"
MATCHES = {"yes", "in action only", "no"}


def load():
    return json.loads(COUNT.read_text())


def fold(s):
    return " ".join(s.split())


def strings(value):
    """Every string a JSON value holds, so a quote is found whether the file escapes é or not."""
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        value = list(value.values())
    if isinstance(value, list):
        return [s for v in value for s in strings(v)]
    return []


def searchable(path):
    raw = path.read_text()
    if path.suffix == ".json":
        raw += " " + " ".join(strings(json.loads(raw)))
    return fold(raw)


def totals(rows):
    """The result block's numbers, counted from the rows. An item matches only when each of its cases does."""
    answered = [r for r in rows if r["owner_answer"]]
    items = defaultdict(list)
    for r in answered:
        items[r["item"]].append(r["match"])

    def count(rs, ok):
        return sum(r["match"] in ok for r in rs)

    strict, action = {"yes"}, {"yes", "in action only"}
    return {
        "gaps": len(rows),
        "settled_by_rules": sum(r["settled_by_rules"] is not None for r in rows),
        "answered": {"cases": len(answered), "items": len(items)},
        "matches": {"cases": count(answered, strict), "items": sum(set(m) <= strict for m in items.values())},
        "matches_in_action": {"cases": count(answered, action),
                              "items": sum(set(m) <= action for m in items.values())},
        "by_class": {c: {"answered": len(rs), "matches": count(rs, strict), "matches_in_action": count(rs, action)}
                     for c in ("failure", "request") for rs in [[r for r in answered if r["class"] == c]]},
        "mismatches_that_could_cost": {
            k: [r["id"] for r in answered if r["cost_if_mismatch"] and r["cost_if_mismatch"][k]]
            for k in ("narrow", "broad")},
    }


def bar_met(t):
    """Task 198's bar, as its notes set it: the default matches his answer in at least 4 of every 5 gaps
    he answered, counted per case and per item on the plain reading of 'matches', and no mismatch
    could have cost a booking or money."""
    return (5 * t["matches"]["cases"] >= 4 * t["answered"]["cases"]
            and 5 * t["matches"]["items"] >= 4 * t["answered"]["items"]
            and not t["mismatches_that_could_cost"]["narrow"])


def row(i, match, item=None, narrow=False):
    return {"id": f"G{i:02d}", "item": item or f"I{i:02d}", "class": "request", "settled_by_rules": None,
            "owner_answer": {"date": "2026-12-01", "text": "x"}, "match": match,
            "cost_if_mismatch": None if match == "yes" else {"narrow": narrow, "broad": narrow, "why": "x"}}


def test_each_source_quote_is_in_its_file():
    """Should find every row's quote, whitespace folded, in the repo file the row names as its source."""
    missing = []
    for r in load()["rows"]:
        assert r["sources"], r["id"]
        for s in r["sources"]:
            path = REPO / s["file"]
            if not path.is_file() or fold(s["quote"]) not in searchable(path):
                missing.append((r["id"], s["file"], s["quote"]))
    assert missing == []


def test_each_row_holds_the_fields_its_state_needs():
    """Should give every row a case, a class and a cautious default; an answered row a dated answer, an
    item and a match, with a cost under both readings when it is not a yes; an unanswered row none."""
    rows = load()["rows"]
    assert [r["id"] for r in rows] == [f"G{i:02d}" for i in range(1, len(rows) + 1)]
    for r in rows:
        assert r["case"] and r["met_by"] and r["cautious_default"], r["id"]
        assert r["class"] in ("failure", "request"), r["id"]
        if r["owner_answer"]:
            assert r["owner_answer"]["date"] >= "2026-11-25" and r["owner_answer"]["text"], r["id"]
            assert r["item"] and r["match"] in MATCHES, r["id"]
            cost = r["cost_if_mismatch"]
            if r["match"] == "yes":
                assert cost is None, r["id"]
            else:
                assert {type(cost["narrow"]), type(cost["broad"])} == {bool} and cost["why"], r["id"]
        else:
            assert r["item"] is None and r["match"] is None and r["cost_if_mismatch"] is None, r["id"]


def test_result_block_is_what_the_rows_give():
    """Should record in the result block exactly the totals counted from the rows, the bar's verdict included."""
    d = load()
    t = totals(d["rows"])
    assert {**t, "bar_met": bar_met(t)} == d["result"]


def test_count_misses_the_bar():
    """Should find the bar missed on the saved count: 18 of 24 cases and 10 of 16 items, both under 4 of 5."""
    t = totals(load()["rows"])
    assert (t["matches"]["cases"], t["answered"]["cases"]) == (18, 24)
    assert (t["matches"]["items"], t["answered"]["items"]) == (10, 16)
    assert bar_met(t) is False


@pytest.mark.parametrize("rows, met", [
    ([row(1, "yes"), row(2, "yes"), row(3, "yes"), row(4, "yes"), row(5, "no")], True),
    ([row(1, "yes"), row(2, "yes"), row(3, "yes"), row(4, "no"), row(5, "no")], False),
    ([row(1, "yes"), row(2, "yes"), row(3, "yes"), row(4, "yes"), row(5, "in action only")], True),
    ([row(1, "yes"), row(2, "yes"), row(3, "yes"), row(4, "yes"), row(5, "no", narrow=True)], False),
    ([row(1, "yes", "I1"), row(2, "no", "I1"), row(3, "yes"), row(4, "yes"), row(5, "yes"), row(6, "yes")], True),
    ([row(1, "yes", "I1"), row(2, "no", "I1"), row(3, "yes", "I2"), row(4, "no", "I2"), row(5, "yes"),
      row(6, "yes"), row(7, "yes"), row(8, "yes"), row(9, "yes"), row(10, "yes")], False),
])
def test_bar_counts_cases_items_and_cost(rows, met):
    """Should meet the bar at 4 of 5 per case and per item with no narrow cost, and miss it otherwise."""
    assert bar_met(totals(rows)) is met
