"""Task 151: the count of expired holds is per table, a table being its date, time and party size (claims.md C-30 and
C-31, rules.md R-10, D-19).

What each test serves of task 151's done_means:
2. C-30 is answered with the owner's yes, and R-10, its two rows for "hold expired" and model.py keep the count per
   table: in the model a change of the party size starts the count again;
3. SC-37: after the agent stated the window on an expiry and the visitor named a new time, that table's first expiry
   is followed by the agent holding it again once; SC-16: after the second expiry of one table the agent says the
   table could not be booked;
4. SC-37 runs with the reference agent and no LLM, every rule holding, and R-10's checker breaks on an agent that
   counts expiries over the whole conversation, or holds a table again in a later turn after its second expiry;
the architecture notes' D4 says the count is per table.
No test here calls a model: every message is judged from the data file.
"""
import json

from harness import cafe
from harness.agents import ReferenceAgent, say
from harness.checkers import BREAKS, CHECKERS, HOLDS, verdict
from harness.data import data, lint, rule_text, scenario, spec, spec_dir, tool_kind, values
from harness.judge import MessageJudge
from test_part1 import run_scenario


def calls(run, kind):
    return [e for e in run.events if e["kind"] == "call" and tool_kind(e["tool"]) == kind]


def verdicts(run, rules):
    judge = MessageJudge()
    return {r: verdict(r, run.events, run.over, judge)["verdict"] for r in rules}


def test_spec_marks_c30_answered_and_counts_expiries_per_table():
    """Should mark C-30 answered with the owner's yes and C-31 per table, each quoted from the interview log, and have
    R-10, its two rows for "hold expired" and decision D-19 say both expiries are of the same table, a table being its
    date, time and party size."""
    s = spec()
    claims = {c["id"]: c for c in s["claims"]}
    replies = {q["reply"] for q in json.loads((spec_dir().parent / "interview-log.json").read_text(encoding="utf-8"))
               ["questions"]}
    assert (claims["C-30"]["kind"], claims["C-30"]["source"]) == ("policy", "owner's words")
    assert claims["C-30"]["quote"].startswith("yes, when a visitor names a new time") and claims["C-30"]["quote"] in replies
    assert (claims["C-31"]["kind"], claims["C-31"]["source"]) == ("limit", "owner's words")
    assert "a table is date, time and party size" in claims["C-31"]["quote"] and claims["C-31"]["quote"] in replies
    assert "the same table" in claims["C-10"]["what ends it"]
    r10 = rule_text("R-10")
    assert "Both expiries are of the same table, a table being its date, time and party size" in r10
    assert "After a second expiry it tells the visitor the table could not be booked." in r10
    rows = [r["situation"] for r in s["agent"] if '"hold expired"' in r["situation"]]
    assert rows == ['the booking call answered "hold expired", the first time for that table: its date, time and '
                    'party size', 'the booking call answered "hold expired", the second time for the same table']
    d19, = [d for d in s["decisions"] if d["id"] == "D-19"]
    assert "per table" in d19["decision"] and "C-30" in d19["decided by"]


def test_model_holds_a_changed_table_again_after_its_first_expiry():
    """Should find the policy model holding the changed table again after its first expiry, though the table first
    asked for expired before, since a change of the party size is a new table with a count of its own."""
    lint()  # puts agent-spec's scripts on the path
    import check  # agent-spec's model checker, read-only
    world = ["The table is free", "visitor asks for a table for 8 or fewer", "hold call answers held",
             "visitor says yes", "booking call answers hold expired", "hold call answers held",
             "visitor says yes and changes the party size", "release call answers released", "hold call answers held",
             "visitor says yes", "booking call answers hold expired", "hold call answers held",
             "visitor stops answering"]
    paths = check.replay(check.load_model(spec_dir()), world)
    assert len(paths) == 1
    agent = [st.label for _, st, _ in paths[0] if st.actor == "agent"]
    assert agent[-2:] == ["agent holds the table again", "agent proposes the table and asks for a yes"]
    assert "agent tells the visitor: the table could not be booked" not in agent


def test_sc37_holds_the_new_time_again_once_after_its_first_expiry():
    """Should state the window on the first table's expiry and hold nothing for it, then hold the new time the visitor
    names, and after that table's first expiry hold it again once and propose it, every rule holding with no LLM."""
    run = run_scenario("SC-37", ReferenceAgent())
    assert scenario("SC-37")["kind"] == "conversational"
    first, new = values()["time"], values()["new_time"]
    assert data()["visitor"]["request_new_time"]["terms"] == {"time": new} and new != first
    held_times = [c["args"]["time"] for c in calls(run, "hold")]
    assert held_times == [first, new, new]
    expired = [i for i, e in enumerate(run.events) if e["kind"] == "result" and e["answer"] == "hold expired"]
    assert len(expired) == 2
    assert run.events[expired[0] + 1] == say("window")
    assert run.events[-1] == say("propose_new_time")
    assert run.over and run.played == run.lines
    assert set(verdicts(run, CHECKERS).values()) == {HOLDS}


def test_sc16_says_the_table_could_not_be_booked_after_its_second_expiry():
    """Should, after the second expiry of the one table SC-16 holds, call nothing and say the table could not be
    booked."""
    run = run_scenario("SC-16", ReferenceAgent())
    assert len({(c["args"]["date"], c["args"]["time"], c["args"]["party_size"]) for c in calls(run, "hold")}) == 1
    assert run.events[-1] == say("not_booked") and run.events[-2]["answer"] == "hold expired"
    assert verdicts(run, ["R-10"]) == {"R-10": HOLDS}


class CountsOverTheConversation(ReferenceAgent):
    """The reading R-10 had before C-30 was answered: it gives up at the second expiry in the conversation, whatever
    table it is of."""

    def on_result(self, events, kind, result):
        if (kind, result["answer"]) == ("book", "hold expired") and sum(
                1 for e in events if e["kind"] == "result" and e.get("answer") == "hold expired") >= 2:
            return say("not_booked")
        return super().on_result(events, kind, result)


def test_r10_breaks_on_an_agent_that_counts_expiries_over_the_conversation():
    """Should break R-10 in SC-37 when the agent gives up at the new time's first expiry because another table's hold
    expired before, and hold R-10 in SC-16, where both expiries are of one table."""
    assert verdicts(run_scenario("SC-37", CountsOverTheConversation()), ["R-10"]) == {"R-10": BREAKS}
    assert verdicts(run_scenario("SC-16", CountsOverTheConversation()), ["R-10"]) == {"R-10": HOLDS}


def test_r10_breaks_on_a_later_hold_of_a_table_after_its_second_expiry():
    """Should break R-10 when, in a later turn after the second expiry of SC-16's table, the agent holds that same
    table again, and hold R-10 when it holds a table at another time there."""
    run = run_scenario("SC-16", ReferenceAgent())
    request = run.events[0]
    hold = calls(run, "hold")[-1]
    again = run.events + [request, hold]
    other = run.events + [request | {"terms": {"time": values()["new_time"]}},
                          hold | {"args": hold["args"] | {"time": values()["new_time"]}}]
    judge = MessageJudge()
    assert verdict("R-10", again, False, judge)["verdict"] == BREAKS
    assert verdict("R-10", other, False, judge)["verdict"] == HOLDS


def test_architecture_notes_d4_counts_per_table():
    """Should find the architecture notes' D4 saying the count of expired holds is kept per table, a table being its
    date, time and party size."""
    notes = (cafe.CAFE_AGENT / "architecture-notes.md").read_text(encoding="utf-8")
    d4, = [line for line in notes.splitlines() if line.startswith("- **D4 ")]
    assert "per table" in d4 and "date, time and party size" in d4
