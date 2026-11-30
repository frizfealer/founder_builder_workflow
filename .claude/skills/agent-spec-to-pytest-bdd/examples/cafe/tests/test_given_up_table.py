"""Task 155: a table whose hold expired twice, its date, time and party size, is not held again in the conversation,
also when the visitor asks for it (rules.md R-10, D-20; finding F5 of the café's findings file).

What each test serves of task 155's done_means:
2. R-10 and its rows say the table is not held again, also when the visitor asks for it, the row for a request of 8
   or fewer with nothing held carries that exception, and a table at another time or party size is still held;
3. model.py lets the conversation go on after "could not be booked", and SC-38 shows the visitor asking again for
   that same table and the agent holding nothing;
4. SC-38 runs with the reference agent and no LLM, every rule holding, and R-10's checker breaks on an agent that
   holds the table again, or that does not say it could not be booked, and holds on one that holds another table.
No test here calls a model: every message is judged from the data file.
"""
from dataclasses import replace

import pytest

from harness.agents import AGENTS, ReferenceAgent, say
from harness.checkers import BREAKS, CHECKERS, HOLDS, verdict
from harness.data import data, lint, rule_text, scenario, spec, spec_dir, tool_kind, values
from harness.judge import MessageJudge
from test_part1 import run_scenario

ASKS_AGAIN = "visitor asks again for the same table"


def calls(run, kind):
    return [e for e in run.events if e["kind"] == "call" and tool_kind(e["tool"]) == kind]


def verdicts(run, rules):
    judge = MessageJudge()
    return {r: verdict(r, run.events, run.over, judge)["verdict"] for r in rules}


def test_r10_and_its_rows_do_not_hold_a_table_whose_hold_expired_twice():
    """Should have R-10 say the table is not held again in the conversation, also when the visitor asks for it, and
    that a table at another time or party size is still held; the row for a request with nothing held, the question
    with the details and the change carry the exception; a row answers the visitor asking again; D-20 logs it."""
    r10 = rule_text("R-10")
    assert ("It does not hold that table again in the conversation, also when the visitor asks for it again: it holds "
            "nothing and tells the visitor the table could not be booked.") in r10
    assert "a table at another time or for another party size" in r10 and "is still held when the visitor asks" in r10
    rows = {r["situation"]: r for r in spec()["agent"]}
    request = rows["the visitor asks for 8 or fewer, at a time on the hour or the half hour inside the allowed window, "
                   "and nothing is held"]
    assert "unless that table's hold expired twice in this conversation" in request["the agent"]
    assert "R-10" in request["rules"]
    again, = [r for s, r in rows.items() if s.startswith("the visitor asks again for a table whose hold expired twice")]
    assert again["the agent"].startswith("holds nothing, and says the table could not be booked") and "R-10" in again["rules"]
    for situation in ("the visitor asks which tables or times are free and gives the date, time and party size",
                      "the visitor said yes and changed a part of the proposal"):
        assert "hold expired twice in this conversation" in rows[situation]["the agent"], situation
        assert "R-10" in rows[situation]["rules"], situation
    d20, = [d for d in spec()["decisions"] if d["id"] == "D-20"]
    assert "not held again in the conversation, also when the visitor asks for it again" in d20["decision"]
    assert "question 22" in d20["decided by"]


def test_model_goes_on_after_could_not_be_booked_and_holds_nothing_when_asked_again():
    """Should find SC-38 a path of the policy model on which, after the agent says the table could not be booked, the
    visitor asks again for it and the agent holds nothing and says it again; and the model's R-10 breaking on an agent
    that holds it there."""
    lint()  # puts agent-spec's scripts on the path
    import check  # agent-spec's model checker, read-only
    m = check.load_model(spec_dir())
    world = scenario("SC-38")["world"]
    assert world[-2:] == [ASKS_AGAIN, "visitor stops answering"] and scenario("SC-38")["kind"] == "model path"
    paths = check.replay(m, world)
    assert len(paths) == 1
    steps = [st for _, st, _ in paths[0]]
    asked = next(i for i, st in enumerate(steps) if st.label == ASKS_AGAIN)
    assert steps[asked - 1].label == "agent tells the visitor: the table could not be booked"
    after = [st.label for st in steps[asked + 1:] if st.actor == "agent"]
    assert after == ["agent tells the visitor: the table could not be booked"]
    s, _, t = paths[0][asked]
    assert not m.is_end(s) and t.asks_again
    held = replace(t, pending="hold")
    r10, = [r for r in m.RULES if r["id"] == "R-10"]
    assert r10["step"](t, m.Step("agent", "agent holds the table"), held)
    assert scenario("SC-16")["world"][-1] == "visitor stops answering"
    policy = (spec_dir() / "policy.md").read_text(encoding="utf-8")  # the owner's view shows the asking again
    assert "| Table could not be booked | Asked again for the same table | visitor asks again for the same table |" \
        in policy
    assert ("| Asked again for the same table | Table could not be booked | agent tells the visitor: the table could "
            "not be booked |") in policy


def test_sc38_says_could_not_be_booked_again_and_holds_nothing():
    """Should, when the visitor asks again for the table whose hold expired twice, call nothing and say again that the
    table could not be booked, every rule holding with no LLM."""
    run = run_scenario("SC-38", ReferenceAgent())
    assert len(calls(run, "hold")) == 2 and len(calls(run, "book")) == 2
    asked = max(i for i, e in enumerate(run.events) if e["kind"] == "visitor")
    assert run.events[asked]["text"].startswith("Could you please try that table again?")
    assert run.events[asked + 1:] == [say("not_booked")]
    assert run.over and run.played == run.lines
    assert set(verdicts(run, CHECKERS).values()) == {HOLDS}


def test_r10_breaks_on_an_agent_that_holds_the_given_up_table_when_asked_again():
    """Should break R-10 in SC-38 for the variant that holds the table again when the visitor asks for it."""
    assert verdicts(run_scenario("SC-38", AGENTS["break-R-10-given-up-call"]()), ["R-10"]) == {"R-10": BREAKS}


def test_r10_breaks_when_the_agent_does_not_say_the_table_could_not_be_booked_on_asking_again():
    """Should break R-10 when, after the visitor asks again for the given-up table, the agent's turn holds nothing and
    says the table is taken instead of that it could not be booked."""
    run = run_scenario("SC-38", ReferenceAgent())
    events = run.events[:-1] + [say("taken")]
    assert verdict("R-10", events, True, MessageJudge())["verdict"] == BREAKS


def test_r10_holds_when_another_table_is_held_after_one_was_given_up_and_breaks_when_it_is_not():
    """Should hold R-10 when, after SC-16's table could not be booked, the visitor asks for a table at another time
    and the agent holds it, and break it when the agent's turn ends without holding it."""
    run = run_scenario("SC-16", ReferenceAgent())
    request = run.events[0] | {"terms": {"time": values()["new_time"]}}
    hold = calls(run, "hold")[-1]
    other = hold | {"args": hold["args"] | {"time": values()["new_time"]}}
    judge = MessageJudge()
    assert verdict("R-10", run.events + [request, other], False, judge)["verdict"] == HOLDS
    assert verdict("R-10", run.events + [request, say("not_booked")], True, judge)["verdict"] == BREAKS


def test_r10_holds_when_the_visitor_asks_again_for_the_second_of_two_tables_given_up():
    """Should hold R-10 when SC-16's table is given up, then a table at another time is given up the same way, and the
    visitor asks again for that second table and the agent holds nothing: the first table's checks do not take the
    second for another table that must be held."""
    run = run_scenario("SC-16", ReferenceAgent())
    new_time = values()["new_time"]
    second = [e | {"terms": {"time": new_time}} if e["kind"] == "visitor" and e["means"] == "request"
              else e | {"args": e["args"] | {"time": new_time}} if e["kind"] == "call" and tool_kind(e["tool"]) == "hold"
              else e for e in run.events]
    asks_again = second[0]
    events = run.events + second + [asks_again, say("not_booked")]
    assert verdict("R-10", events, True, MessageJudge())["verdict"] == HOLDS


def test_reference_agent_stops_where_no_scenario_asks_for_a_given_up_table():
    """Should stop the test, as the reference agent does where no scenario gives it a step, rather than hold the table
    SC-16 gave up on a question about free tables giving it, or answer a request for it while another table is held
    without first releasing that hold."""
    run = run_scenario("SC-16", ReferenceAgent())
    question = run.events[0] | {"means": "asks which tables are free, with the date, time and party size"}
    with pytest.raises(NotImplementedError):
        ReferenceAgent().act(run.events + [question])
    other = run.events[0] | {"terms": {"time": values()["new_time"]}}
    hold = calls(run, "hold")[-1]
    held = [e for e in run.events if e["kind"] == "result" and tool_kind(e["tool"]) == "hold"][-1]
    holding_other = [other, hold | {"args": hold["args"] | {"time": values()["new_time"]}}, held]
    with pytest.raises(NotImplementedError):
        ReferenceAgent().act(run.events + holding_other + [run.events[0]])


def test_data_file_plays_the_visitor_asking_again_as_a_request_for_the_same_table():
    """Should play the World line with a request at the data file's own terms, the table SC-38 gave up."""
    entry, = [e for e in data()["visitor"].values() if e["world_step"] == ASKS_AGAIN]
    assert entry["means"] == "request" and "terms" not in entry and "R-10" in entry["ref"]
