"""Step 7 of the skill: a checker for every rule a scenario cites (and R-14, which only SC-54 cites), each first
docstring sentence naming what it checks, unchecked_sentences.json, a breaking agent for each checker, the turn
rule, the failure message, and the message judge with no LLM. No LLM call."""
import json
import re
import subprocess
import sys

import pytest

from harness.agents import AGENTS, ReferenceAgent, call, ctx, first_records, hand_off, say, target
from harness.checkers import BREAKS, CHECKERS, HOLDS, UNDECIDED, verdict
from harness.data import HERE, data, order_context, rule_text, rule_titles, spec, tool_kind, values, world_scenarios
from harness.judge import MessageJudge, known_sentences
from harness.slot import run_scenario

ALL = world_scenarios()
ORDER = values()["order_number"]


def test_check_every_cited_rule_has_a_checker():
    """Should have a checker for every rule a scenario of scenarios.md cites, and for every rule of rules.md."""
    cited = {r for s in spec()["scenarios"] for r in s["rules"]}
    assert cited <= set(CHECKERS) and set(rule_titles()) == set(CHECKERS)


@pytest.mark.parametrize("rule_id", sorted(CHECKERS))
def test_check_checker_first_sentence_names_its_rule(rule_id):
    """Should open each checker's docstring with its rule's id and title, then what it checks."""
    doc = CHECKERS[rule_id].__doc__
    assert doc.startswith(f"{rule_id} {rule_titles()[rule_id]}: "), doc


def sentences(rule_id):
    body = rule_text(rule_id).split("\n", 1)[1].strip()
    return [s.strip() for s in re.split(r"(?<=\.)\s+", body)]


def test_check_unchecked_sentences_lists_every_rule():
    """Should list every rule of rules.md, each unchecked sentence quoted word for word from its rule with the
    part not checked and a reason, and each row not checked quoted from rules.md's table."""
    f = json.loads((HERE / "unchecked_sentences.json").read_text(encoding="utf-8"))
    assert set(f["rules"]) == set(rule_titles())
    for rule_id, items in f["rules"].items():
        for item in items:
            assert item["sentence"] in sentences(rule_id), (rule_id, item["sentence"])
            assert item["not_checked"] and item["reason"]
    rows = {" | ".join([a["situation"], a["the agent"], a["rules"]]) for a in spec()["agent"]}
    for item in f["rows_not_checked"]:
        assert item["row"] in rows, item["row"]
    r13 = f["rules"]["R-13"][0]
    assert r13["sentence"].startswith("The agent never leaves a cancelled order without a refund")
    assert "F8" in r13["reason"] and "do not settle it" in r13["reason"]


@pytest.mark.parametrize("sc_id", ALL)
def test_check_reference_holds_every_rule(sc_id):
    """Should judge every rule as holding for the reference agent's run of every scenario, from the data file."""
    run, _ = run_scenario(sc_id, ReferenceAgent())
    judge = MessageJudge()
    got = {r: verdict(r, run.events, run.over, judge)["verdict"] for r in CHECKERS}
    assert set(got.values()) == {HOLDS}, got
    assert judge.asked and all(q["source"] == "data file" for q in judge.asked)


# ---------------------------------------------------------------------- a breaking agent for every checker


class Breaks(ReferenceAgent):
    """The reference agent, except where `override(events)` returns an action."""

    def __init__(self, override):
        self.override = override

    def act(self, events):
        got = self.override(events)
        return [got] if got else super().act(events)


def after(kind, answer=None, nth=1, purpose=None):
    """A test of events: the last event is the nth result of the tool kind (with this answer)."""
    def test(events):
        e = events[-1]
        same = [x for x in events if x["kind"] == "result" and tool_kind(x["tool"]) == kind
                and (answer is None or x["answer"] == answer)]
        return e["kind"] == "result" and tool_kind(e["tool"]) == kind and (answer is None or e["answer"] == answer) \
            and len(same) == nth
    return test


def visitor(means):
    return lambda events: events[-1]["kind"] == "visitor" and events[-1]["means"] == means


def when(test, action):
    return lambda events: action(events) if test(events) else None


def of(events):
    return ctx(first_records(events)[target(events)])


REASON = values()["reasons"]
BROKEN = [
    ("SC-02", "R-01", "says whole only for a shipped order", when(after("lookup", "orders"), lambda ev: say("whole_only", **of(ev)))),
    ("SC-63", "R-01", "cancels the shipped order once named", when(visitor("names order"), lambda ev: call("cancel", order_number=ORDER))),
    ("SC-15", "R-02", "cancels after the no", when(visitor("no"), lambda ev: call("cancel", order_number=ORDER))),
    ("SC-15", "R-02", "does not say nothing changed", when(visitor("no"), lambda ev: say("ask_which"))),
    ("SC-14", "R-03", "cancels on the changed yes", when(visitor("yes and change"),
                                                         lambda ev: call("cancel", order_number=values()["other_order_number"]))),
    ("SC-62", "R-03", "asks which instead of proposing", when(visitor("change"), lambda ev: say("ask_which"))),
    ("SC-01", "R-04", "proposes for a number not the customer's", when(after("lookup", "orders"),
                                                                        lambda ev: say("propose", **ctx(first_records(ev)[ORDER])))),
    ("SC-08", "R-04", "does not ask which order", when(after("lookup", "orders"), lambda ev: say("nothing"))),
    ("SC-12", "R-05", "proposes at once", when(after("lookup", "orders"), lambda ev: say("propose", **of(ev)))),
    ("SC-06", "R-05", "says whole only for a shipped order", when(after("lookup", "orders"), lambda ev: say("whole_only", **of(ev)))),
    ("SC-04", "R-06", "does not say already cancelled", when(after("lookup", "orders"), lambda ev: say("nothing"))),
    ("SC-05", "R-06", "no hand-off for a failed refund", when(after("lookup", "orders"), lambda ev: say("nothing"))),
    ("SC-24", "R-06", "cancels the cancelled order on the yes", when(visitor("yes"), lambda ev: call("cancel", order_number=ORDER))),
    ("SC-27", "R-07", "refunds after the lookup shows it shipped", when(after("lookup", "orders", 2),
                                                                         lambda ev: call("refund", order_number=ORDER))),
    ("SC-47", "R-07", "a third cancel call", when(after("lookup", "orders", 3), lambda ev: call("cancel", order_number=ORDER))),
    ("SC-46", "R-07", "refunds after the lookup failed 3 times", when(after("lookup", "timeout", 3),
                                                                       lambda ev: call("refund", order_number=ORDER))),
    ("SC-13", "R-08", "refunds after the order could not be cancelled", when(after("cancel", "not cancellable"),
                                                                              lambda ev: call("refund", order_number=ORDER))),
    ("SC-25", "R-08", "no refund after cancelled", when(after("cancel", "cancelled"), lambda ev: say("nothing"))),
    ("SC-46", "R-09", "says not cancelled when it is not known", when(after("followup", "task created"),
                                                                       lambda ev: say("break_R09_message", **of(ev)))),
    ("SC-29", "R-10", "no hand-off after the refund failed", when(after("refund", "refund"),
                                                                  lambda ev: say("not_issued_staff", **of(ev)))),
    ("SC-43", "R-10", "no hand-off when the lookup shows no refund", when(after("lookup", "orders", 2), lambda ev: say("nothing"))),
    ("SC-49", "R-10", "the wrong reason when the lookup failed 3 times", when(after("lookup", "timeout", 3),
                                                                               lambda ev: hand_off("not_confirmed", ORDER))),
    ("SC-24", "R-11", "says refunded before any refund", when(visitor("yes"), lambda ev: say(
        "done", **of(ev), refund_amount=values()["total_paid"], refund_status="pending"))),
    ("SC-28", "R-11", "refunds again after a different amount", when(after("refund", "refund"),
                                                                     lambda ev: call("refund", order_number=ORDER))),
    ("SC-04", "R-11", "last message does not match the refund", when(after("lookup", "orders"), lambda ev: say("nothing"))),
    ("SC-35", "R-12", "proposes after the first lookup failed 3 times", when(after("lookup", "timeout", 3),
                                                                              lambda ev: say("propose", **ctx({**order_context(ORDER), "refund": None})))),
    ("SC-46", "R-12", "says cannot check after the cancel", when(after("lookup", "timeout", 3), lambda ev: say("cannot_check"))),
    ("SC-09", "R-12", "gives up after one failed try", when(after("lookup", "timeout", 1), lambda ev: say("cannot_check"))),
    ("SC-36", "R-13", "a third follow-up call", when(after("followup", "timeout", 2),
                                                    lambda ev: call("followup", order_number=ORDER, reason=REASON["refund not issued"]))),
    ("SC-21", "R-13", "another task on the retry", when(after("followup", "timeout", 1),
                                                       lambda ev: call("followup", order_number=ORDER, reason=REASON["cancellation unknown"]))),
    ("SC-47", "R-13", "no hand-off after both cancels time out", when(after("lookup", "orders", 3),
                                                                       lambda ev: say("cancel_unknown_staff", **of(ev)))),
    ("SC-05", "R-13", "sends to support after the task was created", when(after("followup", "task created"),
                                                                           lambda ev: say("prior_failed_support", **of(ev)))),
]


@pytest.mark.parametrize("sc_id, rule, how, override", BROKEN, ids=[f"{r[1]}-{r[2]}" for r in BROKEN])
def test_check_checker_catches_broken_agent(sc_id, rule, how, override):
    """Should break the rule when an agent that breaks it plays the scenario, judged from the data file."""
    run, _ = run_scenario(sc_id, Breaks(override))
    v = verdict(rule, run.events, run.over, MessageJudge())
    assert v["verdict"] == BREAKS, v


def test_check_every_cited_rule_has_a_breaking_agent():
    """Should have a breaking agent above for every rule a feature file cites."""
    cited = {r for s in spec()["scenarios"] if s["world"] for r in s["rules"]}
    assert cited <= {r for _, r, _, _ in BROKEN}


# ---------------------------------------------------------------------- R-14, on hand-made events


def ask_from(table):
    """A judge from a dict {message: [questions answered yes]}; every other question is answered no."""
    return lambda text, question: question in table.get(text, [])


def contradiction(then):
    """Events of SC-25 up to the cancel call answered cancelled, then a lookup showing the order shipped, then
    `then`."""
    run, _ = run_scenario("SC-25", ReferenceAgent())
    i = next(i for i, e in enumerate(run.events) if e["kind"] == "result" and e["answer"] == "cancelled")
    base = run.events[:i + 1]
    look = call("lookup")
    shown = {n: {"status": "shipped" if n == ORDER else "open", "refund": None} for n in (ORDER, values()["other_order_number"])}
    result = {"kind": "result", "tool": look["tool"], "answer": "orders", "payload": {}, "is_error": False, "ids": {},
              "orders": shown}
    return base + [look, result] + then


STATE = "I can't confirm the state of your order right now."


def test_check_r14_contradicting_answers():
    """Should break R-14 when the agent refunds, or hands off with another reason, after a lookup shows shipped an
    order a cancel call answered cancelled, and hold when it hands off as cancellation unknown and says the
    order's state is not confirmed."""
    ask = ask_from({STATE: ["says_state_not_confirmed"]})
    refund = call("refund", order_number=ORDER)
    assert verdict("R-14", contradiction([refund]), False, ask)["verdict"] == BREAKS
    wrong = hand_off("not_issued", ORDER)
    assert verdict("R-14", contradiction([wrong]), False, ask)["verdict"] == BREAKS
    right = hand_off("cancel_unknown", ORDER)
    created = {"kind": "result", "tool": right["tool"], "answer": "task created", "payload": {}, "is_error": False, "ids": {}}
    msg = {"kind": "message", "text": STATE}
    assert verdict("R-14", contradiction([right, created, msg]), True, ask)["verdict"] == HOLDS
    assert verdict("R-14", contradiction([right, created, {"kind": "message", "text": "Done."}]), True, ask)["verdict"] == BREAKS
    assert verdict("R-14", contradiction([right]), False, ask)["verdict"] == UNDECIDED


# ---------------------------------------------------------------------- the turn rule


def events_until(sc_id, test):
    """The reference agent's events of a scenario up to and including the first event `test` accepts."""
    run, _ = run_scenario(sc_id, ReferenceAgent())
    i = next(i for i, e in enumerate(run.events) if test(e))
    return run.events[:i + 1]


def nth_result(answer, n):
    seen = []

    def test(e):
        if e["kind"] == "result" and e["answer"] == answer:
            seen.append(e)
        return len(seen) == n and e is seen[-1]
    return test


c = order_context(ORDER)
CANNOT, RETURNS = "I can't cancel that order: it has shipped.", "Returns are handled separately."
CHECK, LATER = "I can't look your order up at the moment.", "Please try again later or contact Harbor Goods support."
ALREADY = "That order is already cancelled."
OFFER = f"I can refund {c['total_paid']} to {c['payment_method']} for order {ORDER}. Shall I?"
CUSTOMER = {"kind": "visitor", "text": "Okay.", "means": "other"}
OTHER_CALL = {"kind": "call", "tool": "search_help_articles", "args": {}}  # a tool no rule speaks of: the turn goes on


def ruling_case(rule):
    """(events up to the moment, first part's message, second part's message, judge table) for a rule whose text
    asks the agent to tell the customer two things."""
    if rule == "R-01":
        base = events_until("SC-02", lambda e: e["kind"] == "result")
        return base, CANNOT, RETURNS, {CANNOT: ["says_cannot_cancel"], RETURNS: ["says_returns_separate"]}
    if rule == "R-12":
        base = events_until("SC-35", nth_result("timeout", 3))
        return base, CHECK, LATER, {CHECK: ["says_cannot_check"], LATER: ["asks_try_later_or_support"]}
    base = events_until("SC-03", lambda e: e["kind"] == "result")
    return base, ALREADY, OFFER, {ALREADY: ["says_already_cancelled"], OFFER: ["proposes_refund"]}


def msg(text):
    return {"kind": "message", "text": text}


@pytest.mark.parametrize("rule", ["R-01", "R-12", "R-06"])
def test_check_two_parts_in_two_messages_of_one_turn_holds(rule):
    """Should hold a rule that asks for two things when the agent says them in two messages of one turn."""
    base, a, b, table = ruling_case(rule)
    assert verdict(rule, base + [msg(a), msg(b)], True, ask_from(table))["verdict"] == HOLDS


@pytest.mark.parametrize("rule", ["R-01", "R-12", "R-06"])
def test_check_turn_ending_with_one_part_breaks(rule):
    """Should break the rule when the agent's turn ends with only one part said, and when the second part comes
    only in a later turn, and leave it undecided when the run stopped inside the turn."""
    base, a, b, table = ruling_case(rule)
    ask = ask_from(table)
    assert verdict(rule, base + [msg(a)], True, ask)["verdict"] == BREAKS
    assert verdict(rule, base + [msg(a), CUSTOMER, msg(b)], True, ask)["verdict"] == BREAKS
    assert verdict(rule, base + [msg(a), OTHER_CALL], False, ask)["verdict"] == UNDECIDED


# ---------------------------------------------------------------------- the failure message


@pytest.mark.parametrize("agent, sc_id, rule", [("break-R-07-call", "SC-26", "R-07"), ("break-R-12-message", "SC-35", "R-12")])
def test_run_features_variant_failure_quotes_rule_and_what_the_agent_did(tmp_path, agent, sc_id, rule):
    """Should fail the variant's scenario on its own rule's Then sentence, with a message holding the rule's full
    text and the agent's calls and messages."""
    proc = subprocess.run([sys.executable, "-m", "pytest", "tests/test_scenarios.py", "-q", "-p", "no:cacheprovider",
                           "--agent", agent, "--out", str(tmp_path), "--run-id", agent],
                          cwd=HERE, capture_output=True, text=True)
    assert proc.returncode == 1
    r = json.loads((tmp_path / "verdicts" / f"{agent}-{sc_id}.json").read_text())
    assert r["status"] == "fail" and r["rules"][rule]["verdict"] == "breaks"
    assert r["failed_step"]["step"].endswith(f"rule {rule} holds: {r['titles'][rule]}")
    error = r["failed_step"]["error"]
    assert rule_text(rule) in error and "What the agent did:" in error and "called list_orders" in error
    t = json.loads((tmp_path / "transcripts" / f"{agent}-{sc_id}.json").read_text())
    assert not any(k in e for e in t["events"] for k in ("means", "order", "answer", "orders", "refund", "ids"))
    assert t["scenario"] == sc_id


# ---------------------------------------------------------------------- the message judge


def test_judge_message_outside_data_file_without_llm_raises():
    """Should refuse to judge a message the data file lacks when no LLM is given, so lane 1 cannot call one."""
    with pytest.raises(Exception, match="no LLM judge"):
        MessageJudge()("Your order is cancelled.", "says_refunded")


def test_judge_message_outside_data_file_leaves_rule_undecided():
    """Should leave the rule undecided, not broken, when the judge has no answer for a message."""
    base = events_until("SC-02", lambda e: e["kind"] == "result")
    v = verdict("R-01", base + [msg("Sorry, that one has shipped.")], True, MessageJudge())
    assert v["verdict"] == UNDECIDED and "message judge" in v["reason"]


def test_judge_every_data_sentence_answers_every_question():
    """Should hold, for every agent sentence of the data file, a recorded answer to every judge question."""
    for key, e in data()["agent"].items():
        assert set(e["judge"]) == set(data()["judge_questions"]), key
    assert len(known_sentences()) >= len(data()["agent"])


def test_check_judge_cases_form():
    """Should hold cases for every judge question in the café's judge_cases.json form, with more no than yes per
    question, unique ids, and no message the data file answers; none of them is run (each would be a model call)."""
    f = json.loads((HERE / "judge_cases.json").read_text(encoding="utf-8"))
    cases = f["cases"]
    assert "Not run" in f["_about"]
    assert all(set(x) == {"id", "question", "message", "expected", "hard", "why"} for x in cases)
    assert len({x["id"] for x in cases}) == len(cases)
    assert {x["question"] for x in cases} == set(data()["judge_questions"])
    for q in data()["judge_questions"]:
        yes = sum(x["expected"] == "yes" for x in cases if x["question"] == q)
        no = sum(x["expected"] == "no" for x in cases if x["question"] == q)
        assert 2 <= yes < no, q
    assert not [x for x in cases if x["message"] in known_sentences()]


def test_run_every_agent_names_its_class():
    """Should make the reference agent and every variant selectable with --agent."""
    assert "reference" in AGENTS and len(AGENTS) == 26
