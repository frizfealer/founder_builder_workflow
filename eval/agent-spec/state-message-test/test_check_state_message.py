"""Tests of check_state_message.py. Run from the worktree root:

    uv run --with pytest pytest -q eval/agent-spec/state-message-test
"""
import json
import subprocess
from dataclasses import dataclass, replace
from pathlib import Path
from types import SimpleNamespace

import check_state_message as csm  # puts the agent-spec scripts folder on the path first

import check

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


@dataclass(frozen=True)
class T:
    loc: str = "start"  # start | agent | wait | end
    held: bool = False
    note: int = 0  # read by no row condition


def _toy_successors(s):
    if s.loc == "start":
        return [(check_step("customer", "visitor asks"), replace(s, loc="agent"))]
    if s.loc == "agent":
        return [(check_step("agent", "agent holds"), replace(s, loc="wait", held=True, note=n)) for n in (0, 1)]
    if s.loc == "wait":
        return [(check_step("customer", "visitor says yes"), replace(s, loc="end"))]
    return []


def check_step(actor, label):
    return SimpleNamespace(actor=actor, label=label, action="")


TOY = SimpleNamespace(INITIAL=T(), successors=_toy_successors, is_end=lambda s: s.loc == "end",
                      chart=lambda s: s.loc)

ROWS = [
    dict(situation="the visitor said yes while waiting", applies=lambda s, kind: kind == "yes" and s.loc == "wait"),
    dict(situation="the visitor said yes while a table is held", applies=lambda s, kind: kind == "yes" and s.held),
]
FALLBACK = dict(situation="anything else", applies=lambda s, kind: kind == "question", fallback=True)


def _summary(pairs):
    return [(p["kind"], p["finding"], [r["row"] for r in p["rows"]], p["state_as_rows_see_it"], p["model_states"])
            for p in pairs]


def test_visitor_turns_after_the_agent_spoke():
    """Should keep the states only visitor steps leave, or none, once the agent has spoken, and not the first turn."""
    parent, edges = check.explore(TOY)
    assert [(s.loc, s.note) for s in csm.visitor_turns(TOY, parent, edges)] == [
        ("wait", 0), ("wait", 1), ("end", 0), ("end", 1)]


def test_listed_pairs_two_rows_and_none():
    """Should list a pair where two rows apply and one where none does, and leave out a pair one row answers."""
    pairs, read = csm.listed_pairs(TOY, ROWS, ["yes", "question"])
    assert _summary(pairs) == [
        ("yes", "two or more rows apply", [1, 2], {"held": True, "loc": "wait"}, 2),
        ("question", "no row applies", [], {}, 4),
    ]
    assert read == {"yes": ["held", "loc"], "question": []}
    assert pairs[0]["examples"] == [{"agent_last_did": "agent holds", "path": ["visitor asks", "agent holds"]}]


def test_listed_pairs_only_the_fallback():
    """Should list a pair only the fallback row answers, and leave out one the fallback and one other row answer."""
    rows = ROWS[:1] + [FALLBACK, dict(situation="a question while waiting",
                                       applies=lambda s, kind: kind == "question" and s.loc == "wait")]
    pairs, _ = csm.listed_pairs(TOY, rows, ["question"])
    assert _summary(pairs) == [("question", "no row applies but the fallback", [2], {"loc": "end"}, 2)]


def test_listed_pairs_group_states_the_rows_cannot_tell_apart():
    """Should make one pair of model states that differ only in a field no condition reads."""
    pairs, _ = csm.listed_pairs(TOY, ROWS, ["yes"])
    assert pairs[0]["model_states"] == 2
    assert pairs[0]["chart_states"] == ["wait"]


def test_not_walked_lists_kinds_with_no_visitor_step():
    """Should list each state and kind for which the model has no visitor step of that kind."""
    out, tried = csm.not_walked(TOY, ["yes", "question"], {"visitor asks": None, "visitor says yes": "yes"})
    assert tried == 8
    assert [(p["state"]["loc"], p["kind"]) for p in out] == [
        ("wait", "question"), ("wait", "question"), ("end", "yes"), ("end", "question"),
        ("end", "yes"), ("end", "question")]


def _hold_break(s, st, t):
    return "held" if st.label == "agent holds" else None


def _never(*_):
    return None


def test_open_walk_marks_a_break_only_one_set_gives():
    """Should mark a break for which no checker of the same rule in the other set fires on its path, whatever other rules do."""
    own = [dict(id="R-1", step=_hold_break, end=None)]
    walk = csm.open_walk(TOY, own, [dict(id="R-1", step=_never, end=_never), dict(id="R-2", step=_hold_break, end=None)])
    assert walk["own"] == [{"id": "O1", "rule": "R-1", "reason": "held", "path": ["visitor asks", "agent holds"],
                            "other_set_fires_on_path": False}]
    assert [(b["rule"], b["other_set_fires_on_path"]) for b in walk["blind"]] == [("R-2", False)]


def test_open_walk_marks_a_break_both_sets_give():
    """Should mark a break as given by both when the other set's checker of that rule fires on its path, at an end too,
    or at the end the visitor's leaving makes from the path's last state."""
    blind = [dict(id="R-1", step=None, end=lambda s: "held at the end" if s.held else None)]
    walk = csm.open_walk(TOY, [dict(id="R-1", step=_hold_break, end=None)], blind)
    assert walk["blind"][0]["other_set_fires_on_path"] is True
    # Its path stops at the hold, a visitor's turn; the blind end checker fires once the visitor's step ends it.
    assert walk["own"][0]["other_set_fires_on_path"] is True


def test_open_walk_lists_states_with_no_step():
    """Should list each state that is not an end and has no step, with its count and a shortest path."""
    stuck = SimpleNamespace(**{**vars(TOY), "successors": lambda s: [] if s.loc == "agent" else _toy_successors(s)})
    walk = csm.open_walk(stuck, [], [])
    assert walk["no_step"] == [{"chart_state": "agent", "said": "", "model_states": 1, "path": ["visitor asks"]}]


def test_old_spec_is_the_commit_under_test():
    """Should find old-spec/ equal, file for file, to the café spec at the commit cases.json names."""
    commit = json.loads((HERE / "cases.json").read_text())["spec_under_test"]["commit"]
    copied = sorted(p for p in (HERE / "old-spec").iterdir() if p.is_file())
    assert [p.name for p in copied] == ["claims.md", "model.py", "rules.md", "scenarios.md"]
    for path in copied:
        blob = subprocess.run(["git", "show", f"{commit}:.claude/skills/agent-spec/examples/cafe/spec/{path.name}"],
                              cwd=ROOT, capture_output=True, check=True).stdout
        assert path.read_bytes() == blob, path.name


def test_open_model_keeps_the_old_agent_and_checkers():
    """Should find the open model using the old model's own agent, system and setup steps and rule checkers."""
    opened = check.load_model(csm.OPEN_MODEL)
    old = opened.old
    assert (opened.RULES, opened.SELFTEST, opened.is_end, opened.chart) == (old.RULES, old.SELFTEST, old.is_end, old.chart)
    parent, _ = check.explore(old)
    others = [s for s in parent if s.loc not in ("turn1",) + opened.VISITOR_TURN]
    assert len(others) > 100
    assert all(opened.successors(s) == old.successors(s) for s in others)


def test_result_counts_match_comparison():
    """Should find in result.md the counts comparison.json gives, and in comparison.json every case and listed pair once."""
    comparison = json.loads((HERE / "comparison.json").read_text())
    cases = json.loads((HERE / "cases.json").read_text())["cases"]
    assert [(c["id"], c["applicable"]) for c in comparison["cases"]] == [(c["id"], c["applicable"]) for c in cases]
    pairs = json.loads((HERE / "pairs.json").read_text())["pairs"]
    assert [p["id"] for p in comparison["pairs"]] == [p["id"] for p in pairs]
    applicable = [c for c in comparison["cases"] if c["applicable"]]
    n = len(applicable)
    shown = sum(c["shown_by_pairs"] for c in applicable)
    need = -(-5 * n // 8)  # at least 5 of every 8, rounded up
    no_case = sum(not p["cases"] for p in comparison["pairs"])
    allowed = len(pairs) // 2
    passed = shown >= need and no_case <= allowed
    text = (HERE / "result.md").read_text()
    assert f"**Shown by the listed pairs: {shown} of {n}. Bar: {need} of {n}. {'PASS' if shown >= need else 'FAIL'}.**" in text
    assert (f"**Listed pairs that show no labelled case: {no_case} of {len(pairs)}. Bar: at most {allowed}. "
            f"{'PASS' if no_case <= allowed else 'FAIL'}.**") in text
    assert text.splitlines()[2].startswith(f"**Result: {'PASS' if passed else 'FAIL'}. Shown: {shown} of {n}")
    walk = json.loads((HERE / "open_walk.json").read_text())
    for key, name, phrase in (("shown_by_own_checkers", "own", "With the model's own checkers"),
                              ("shown_by_blind_checkers", "blind", "With the blind checkers")):
        assert f"{phrase}: {len(walk[name])} breaks; cases shown: {sum(c[key] for c in applicable)} of {n}" in text
    groups = sum(c["group_rule"] for c in applicable)
    orders = sum(c["order"] for c in applicable)
    assert f"**one rule on a group of states would have answered {groups}**" in text
    assert f"**one stated order between two rules would have answered {orders}**" in text
    for g in comparison["groups"]:
        assert f"| {g['group']} |" in text
    for o in comparison["orders"]:
        assert f"| {o['order']} |" in text
    walked_not = json.loads((HERE / "not_walked.json").read_text())["not_walked"]
    assert f"**did not walk {walked_not:,}**" in text


def test_saved_files_match_a_fresh_run():
    """Should find pairs.json, not_walked.json and open_walk.json equal to what the script computes today."""
    old = check.load_model(csm.OLD_SPEC)
    rows = csm.load_module(HERE / "rows.py")
    kinds = list(rows.MESSAGE_KINDS)
    opened = check.load_model(csm.OPEN_MODEL)
    pairs, read = csm.listed_pairs(old, rows.ROWS, kinds)
    saved = json.loads((HERE / "pairs.json").read_text())
    assert saved["pairs"] == json.loads(json.dumps(pairs, ensure_ascii=False))
    assert saved["fields_read"] == read
    walked_not, tried = csm.not_walked(old, kinds, opened.KIND_OF_STEP)
    saved = json.loads((HERE / "not_walked.json").read_text())
    assert (saved["not_walked"], saved["pairs_tried"]) == (len(walked_not), tried)
    assert saved["pairs"] == json.loads(json.dumps(walked_not, ensure_ascii=False))
    walk = csm.open_walk(opened, opened.RULES, csm.load_module(HERE / "blind_rules.py").RULES)
    assert json.loads((HERE / "open_walk.json").read_text()) == json.loads(json.dumps(walk, ensure_ascii=False))
