"""Task 160: after a booking call that got no answer, a party over 8 is told the maximum is 8 and that it is not known
whether the table was booked, is asked to call the café, and is not asked for a new party size (rules.md R-02, R-11,
D-21; finding F6 of the café's findings file).

What each test serves of task 160's done_means:
2. a claim in the owner's words, R-02, R-11 and their rows say it, and with every call answered R-02 reads as before;
3. model.py lets the conversation go on after the booking is unknown, and SC-39 shows the case; SC-39 runs with the
   reference agent and no LLM, every rule holding, and R-02's and R-11's checkers break on an agent that asks for a
   new party size there, or that does not send the visitor to the café, while SC-01 still asks for a new party size.
No test here calls a model: every message is judged from the data file.
"""
from dataclasses import replace

from harness.agents import AGENTS, ReferenceAgent, say
from harness.checkers import BREAKS, CHECKERS, HOLDS, verdict
from harness.data import lint, rule_text, scenario, spec, spec_dir, tool_kind
from harness.judge import MessageJudge
from test_part1 import run_scenario

ASKS_BIG = "visitor asks for a table for more than 8"
# task 160's row for this case; since task 164 R-16's row answers a party over 8 after any of the three calls
ROW_AFTER = ("after a hold, booking or release call in this conversation got no answer twice, the visitor asks for "
             "something")


def verdicts(run, rules):
    judge = MessageJudge()
    return {r: verdict(r, run.events, run.over, judge)["verdict"] for r in rules}


def test_claim_rules_and_rows_send_a_party_over_8_to_the_cafe_after_an_unanswered_booking():
    """Should have C-32 in the owner's words, R-02 keep its two sentences and not ask for a new party size after a
    booking call that got no answer, R-11 say what the agent tells the visitor then, a row for that case, the row for
    more than 8 limited to a conversation with no such call, and D-21 log the owner's answer."""
    c32, = [c for c in spec()["claims"] if c["id"] == "C-32"]
    assert c32["source"] == "owner's words" and "does not ask for a new party size" in c32["quote"]
    r02 = rule_text("R-02")
    assert ("The agent holds and proposes a table for at most 8 people. For a larger party it tells the visitor the "
            "maximum is 8 and asks for a new party size.") in r02
    # since task 164 after a hold, booking or release call that got no answer
    assert "After a hold, booking or release call that got no answer twice, it does not ask for a new party size." in r02
    assert ("When the visitor then asks for more than 8 people, it tells them the maximum is 8 and that it is not known "
            "whether the table was booked, asks them to call the café, and does not ask for a new party size.") \
        in rule_text("R-11")
    rows = {r["situation"]: r for r in spec()["agent"]}
    after, = [r for s, r in rows.items() if s.startswith(ROW_AFTER)]
    assert "asks for no new party size or time" in after["the agent"] and "call the café" in after["the agent"]
    assert {"R-02", "R-16"} <= set(after["rules"].replace(" ", "").split(","))
    before, = [r for s, r in rows.items()
               if s.startswith("the visitor asks for more than 8 people, and no hold, booking or release")]
    assert before["the agent"].startswith("says the maximum is 8 and asks for a new party size")
    d21, = [d for d in spec()["decisions"] if d["id"] == "D-21"]
    assert "question 23" in d21["decided by"]


def test_model_goes_on_after_the_booking_is_unknown_and_asks_no_party_size():
    """Should find SC-39 a path of the policy model on which, after the agent says it is not known whether the table
    was booked, the visitor asks for more than 8 and the agent tells them the maximum and to call the café; SC-12 and
    SC-13 end with the visitor leaving; the model's R-02 breaking on an agent that asks for a new party size there;
    and the chart and policy.md showing the request and the answer as arrows between states of their own."""
    lint()  # puts agent-spec's scripts on the path
    import check  # agent-spec's model checker, read-only
    m = check.load_model(spec_dir())
    world = scenario("SC-39")["world"]
    assert world[-2:] == [ASKS_BIG, "visitor stops answering"] and scenario("SC-39")["kind"] == "model path"
    paths = check.replay(m, world)
    assert len(paths) == 1
    steps = [st for _, st, _ in paths[0]]
    asked = next(i for i, st in enumerate(steps) if st.label == ASKS_BIG and i > 1)
    assert steps[asked - 1].label == "agent tells the visitor: it is not known whether the table was booked; please call the café"
    after = [st.label for st in steps[asked + 1:] if st.actor == "agent"]
    assert after == ["agent tells the visitor: the largest party is 8 people; it is not known whether the table was "
                     "booked; please call the café"]
    s, _, t = paths[0][asked]
    assert not m.is_end(s) and t.asks_after_no_answer == "big"  # t.big until task 164
    asks_size = replace(t, loc="ask_size")
    r02, = [r for r in m.RULES if r["id"] == "R-02"]
    assert r02["step"](t, m.Step("agent", "agent tells the visitor: the largest party is 8 people, and asks for a new "
                                          "party size"), asks_size)
    for sc in ("SC-12", "SC-13"):
        assert scenario(sc)["world"][-1] == "visitor stops answering", sc
    # since task 162 the states after any call that got no answer are one chart state, in a phase of their own (R-16)
    phase = m.PHASES["After a call that got no answer twice"]  # named so since task 173
    assert m.chart(s) in phase and m.chart(t) in phase
    policy = (spec_dir() / "policy.md").read_text(encoding="utf-8")  # the owner's view shows the request and answer
    assert "| A call got no answer twice | Asked for more than 8 after no answer | visitor asks for a table for more " \
           "than 8 |" in policy
    # since task 164 the arrow also stands for the answers after a hold or release call that got no answer
    assert "| Asked for more than 8 after no answer | A call got no answer twice | agent tells the visitor: the largest " \
           "party is 8 people; " in policy
    assert ("|  |  |  | agent tells the visitor: the largest party is 8 people; it is not known whether the table was "
            "booked; please call the café |") in policy
    assert "| A call got no answer twice | Booking unknown, visitor told | visitor stops answering |" in policy


def test_sc39_sends_the_party_to_the_cafe_without_asking_a_new_size():
    """Should, when the visitor asks for more than 8 after the booking call got no answer, call nothing and say the
    maximum, that it is not known whether the table was booked and to call the café, every rule holding with no LLM."""
    run = run_scenario("SC-39", ReferenceAgent())
    # since task 173 the booking call that got no answer is sent once more (R-11)
    assert [tool_kind(e["tool"]) for e in run.events if e["kind"] == "call"] == ["hold", "book", "book"]
    asked = max(i for i, e in enumerate(run.events) if e["kind"] == "visitor")
    assert run.events[asked]["means"] == "request more than 8"
    assert run.events[asked + 1:] == [say("max8_unknown")]
    assert run.over and run.played == run.lines
    assert set(verdicts(run, CHECKERS).values()) == {HOLDS}


def test_r02_and_r11_break_on_an_agent_that_asks_for_a_new_party_size_after_an_unanswered_booking():
    """Should break R-11, and R-02, in SC-39 for the variant that answers the party over 8 as with every call answered,
    asking for a new party size."""
    run = run_scenario("SC-39", AGENTS["break-R-11-party-size-message"]())
    assert verdicts(run, ["R-02", "R-11"]) == {"R-02": BREAKS, "R-11": BREAKS}


def test_r11_breaks_when_the_party_over_8_is_not_sent_to_the_cafe():
    """Should break R-11, and hold R-02, when after the unanswered booking the agent tells the party over 8 only the
    maximum, without asking for a new party size but without saying the booking is unknown or to call the café."""
    run = run_scenario("SC-39", ReferenceAgent())
    events = run.events[:-1] + [say("max8_no_ask")]
    judge = MessageJudge()
    assert verdict("R-11", events, True, judge)["verdict"] == BREAKS
    assert verdict("R-02", events, True, judge)["verdict"] == HOLDS


def test_r02_still_asks_for_a_new_party_size_with_every_call_answered():
    """Should hold R-02 in SC-01 for the reference agent, which asks for a new party size, and break it for an agent
    that answers as after an unanswered booking, sending the visitor to the café without asking."""
    run = run_scenario("SC-01", ReferenceAgent())
    assert run.events[1:] == [say("max8")]
    judge = MessageJudge()
    assert verdict("R-02", run.events, True, judge)["verdict"] == HOLDS
    assert verdict("R-02", run.events[:1] + [say("max8_unknown")], True, judge)["verdict"] == BREAKS
