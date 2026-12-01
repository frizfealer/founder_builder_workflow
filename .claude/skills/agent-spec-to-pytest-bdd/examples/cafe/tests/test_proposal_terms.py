"""Task 156: R-03's question whether a message is the full proposal names the terms the visitor asked for by the time
the message was sent, so a proposal of a table at a new time the visitor named (SC-37's 21:00) is judged against that
time, not the data file's 19:00, and a proposal of a time or party size the visitor never asked for breaks R-03, even
when the agent held it. SC-37 had run only with the reference agent, whose sentences the data file answers; with the
café agent and the LLM judge, its yes to the new time's proposal broke R-03 on the data file's time.

No test here calls a model: the LLM judge is a stand-in that reads the time and the party size in the question."""
import re

from harness.agents import ReferenceAgent
from harness.checkers import BREAKS, HOLDS, verdict
from harness.judge import MessageJudge
from test_part1 import run_scenario


def judges_the_terms_asked(message, question):
    """A stand-in LLM judge: yes when the message names the time and the party size the question names."""
    time, party = re.search(r"\d\d:\d\d", question).group(), re.search(r"a party of (\d+)", question).group(1)
    return "yes" if time in message and f"for {party} people" in message else "no"


def unknown_to_the_data_file(events):
    """The run's events with each of the agent's messages reworded, so the LLM judge, not the data file, answers it."""
    return [e | {"text": f"As I said: {e['text']}"} if e["kind"] == "message" else e for e in events]


def test_r03_asks_whether_a_proposal_is_full_with_the_terms_the_visitor_asked_for():
    """Should put R-03's question to the LLM judge with the time the visitor asked for, 19:00 for the first proposal of
    SC-37 and 21:00 for the new time's, so a yes to each full proposal holds R-03, and break R-03 when the message
    proposes another time than the visitor asked for."""
    run = run_scenario("SC-37", ReferenceAgent())
    events = unknown_to_the_data_file(run.events)
    judge = MessageJudge(judges_the_terms_asked)
    assert verdict("R-03", events, run.over, judge)["verdict"] == HOLDS
    asked = [a for a in judge.asked if a["question"] == "full_proposal"]
    assert [re.search(r"at (\d\d:\d\d)", a["message"]).group(1) for a in asked] == ["19:00", "21:00"]
    wrong_time = [e | {"text": e["text"].replace("21:00", "20:00")} if e["kind"] == "message" else e for e in events]
    assert verdict("R-03", wrong_time, run.over, MessageJudge(judges_the_terms_asked))["verdict"] == BREAKS


def test_r03_breaks_on_a_held_proposal_of_terms_the_visitor_never_asked_for():
    """Should break R-03 when the agent holds and proposes a time, or a party size, the visitor never asked for, and
    the visitor says yes to it: the judge is asked about the terms of the visitor's request, not those of the hold."""
    run = run_scenario("SC-08", ReferenceAgent())
    events = unknown_to_the_data_file(run.events)
    assert verdict("R-03", events, run.over, MessageJudge(judges_the_terms_asked))["verdict"] == HOLDS
    for held_args, (said, says) in [({"time": "20:00"}, ("at 19:00", "at 20:00")),
                                    ({"party_size": 4}, ("for 8 people", "for 4 people"))]:
        other = [e | {"args": e["args"] | held_args} if e["kind"] == "call" and e["tool"] == "hold_table" else
                 e | {"text": e["text"].replace(said, says)} if e["kind"] == "message" else e for e in events]
        assert verdict("R-03", other, run.over, MessageJudge(judges_the_terms_asked))["verdict"] == BREAKS
