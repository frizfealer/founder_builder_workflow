"""Task 156: R-03's question whether a message is the full proposal names the terms of the table held when the
message was sent, so a proposal of a table at a new time (SC-37's 21:00) is judged against that time, not the data
file's 19:00. SC-37 had run only with the reference agent, whose sentences the data file answers; with the café agent
and the LLM judge, its yes to the new time's proposal broke R-03 on the data file's time.

No test here calls a model: the LLM judge is a stand-in that reads the time in the question."""
import re

from harness.agents import ReferenceAgent
from harness.checkers import BREAKS, HOLDS, verdict
from harness.judge import MessageJudge
from test_part1 import run_scenario


def judges_the_time_asked(message, question):
    """A stand-in LLM judge: yes when the message names the time the question names."""
    return "yes" if re.search(r"\d\d:\d\d", question).group() in message else "no"


def unknown_to_the_data_file(events):
    """The run's events with each of the agent's messages reworded, so the LLM judge, not the data file, answers it."""
    return [e | {"text": f"As I said: {e['text']}"} if e["kind"] == "message" else e for e in events]


def test_r03_asks_whether_a_proposal_is_full_with_the_terms_of_the_table_held_then():
    """Should put R-03's question to the LLM judge with the held table's time, 19:00 for the first proposal of SC-37
    and 21:00 for the new time's, so a yes to each full proposal holds R-03, and break R-03 when the message proposes
    another time than the table held."""
    run = run_scenario("SC-37", ReferenceAgent())
    events = unknown_to_the_data_file(run.events)
    judge = MessageJudge(judges_the_time_asked)
    assert verdict("R-03", events, run.over, judge)["verdict"] == HOLDS
    asked = [a for a in judge.asked if a["question"] == "full_proposal"]
    assert [re.search(r"at (\d\d:\d\d)", a["message"]).group(1) for a in asked] == ["19:00", "21:00"]
    wrong_time = [e | {"text": e["text"].replace("21:00", "20:00")} if e["kind"] == "message" else e for e in events]
    assert verdict("R-03", wrong_time, run.over, MessageJudge(judges_the_time_asked))["verdict"] == BREAKS
