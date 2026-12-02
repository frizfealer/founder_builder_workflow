"""Task 144: the café's clock and the allowed window (claims.md C-21 to C-27; rules.md R-14 and R-15).

What each test serves of task 144's done_means:
3. the reference agent says the window and holds nothing for a start already past, less than 30 minutes away or more
   than 60 days away (SC-30 to SC-32), and books a yes on a hold placed inside the window when the start is by then
   less than 30 minutes away (SC-33); R-14's checker breaks when the agent holds such a start or does not ask again;
4. with the test's clock set, a visitor's 'tomorrow' is held on the date the café's clock gives it and the proposal
   shows the full date with its weekday (SC-34); R-15's checker breaks on a date read in UTC or a proposal with no
   weekday;
11. the owner's answers of 2026-11-29: after an expiry, or after the release of a change, when the start is by then
   less than 30 minutes away, the reference agent holds nothing and states the window (C-29, SC-35, SC-36), and R-04's,
   R-10's and R-14's checkers break when an agent holds there; the 21 approved judge cases are judge_cases_e.json, in
   the measuring set, with J99 recorded no and not hard, and no draft case file is left.
No test here calls a model: every message is judged from the data file.
"""
import json
from datetime import datetime, timedelta, timezone

import judge_check
from harness import window
from harness.agents import AGENTS, ReferenceAgent
from harness.checkers import BREAKS, HOLDS, verdict
from harness.data import HERE, data, render, rule_text, spec, spec_dir, tool_kind, values
from harness.judge import MessageJudge
from harness.real import clock_now
from test_part1 import run_scenario

import pytest


def calls(run, kind):
    return [e for e in run.events if e["kind"] == "call" and tool_kind(e["tool"]) == kind]


def verdicts(run, *rules):
    judge = MessageJudge()
    return {r: verdict(r, run.events, run.over, judge)["verdict"] for r in rules}


def test_clock_starts_at_the_data_files_time_in_the_cafes_time_zone():
    """Should start the booking system's clock at values.now in America/New_York, a time whose date in UTC is the next
    day, so a clock read in UTC gets 'tomorrow' wrong."""
    now = clock_now()()
    assert now == datetime(2026, 11, 20, 19, 25, tzinfo=window.zone())
    assert str(now.tzinfo) == values()["time_zone"] == "America/New_York"
    assert now.astimezone(timezone.utc).date() == now.date() + timedelta(days=1)
    utc_tomorrow = now.astimezone(timezone.utc).date() + timedelta(days=window.DAY_WORDS["tomorrow"])
    assert utc_tomorrow.isoformat() == values()["tomorrow_in_utc"]


def test_date_with_weekday_is_the_data_files_date_and_tomorrow_on_the_cafes_clock():
    """Should write values.date as its weekday, day, month and year, and find it is tomorrow at values.now."""
    day = datetime.strptime(values()["date"], "%Y-%m-%d")
    assert values()["date_with_weekday"] == f"{day:%A}, {day.day} {day:%B %Y}" == "Saturday, 21 November 2026"
    assert window.at(values()["now"]).date() + timedelta(days=window.DAY_WORDS["tomorrow"]) == day.date()


def test_window_bounds_are_inclusive_at_30_minutes_and_60_days():
    """Should count a start exactly 30 minutes or exactly 60 days after now as inside, and a minute less or more as
    outside."""
    now = window.at("2026-11-20 19:00")
    assert window.inside(now + timedelta(minutes=30), now) and window.inside(now + timedelta(days=60), now)
    assert not window.inside(now + timedelta(minutes=29), now)
    assert not window.inside(now + timedelta(days=60, minutes=1), now)
    assert not window.inside(now - timedelta(minutes=1), now)


def test_tomorrow_is_counted_from_the_cafes_date_when_the_stamp_is_in_utc():
    """Should read a visitor's 'now' stamped in UTC on the café's clock, and count 'tomorrow' from the café's date
    there, not from the date in UTC."""
    visitor = {"kind": "visitor", "now": "2026-11-21T04:30:00+00:00", "names_day": "tomorrow"}
    assert window.now_of(visitor) == datetime(2026, 11, 20, 23, 30, tzinfo=window.zone())
    assert window.day_named(visitor) == "2026-11-21"
    assert window.asked(visitor) == {"date": "2026-11-21", "time": values()["time"]}


@pytest.mark.parametrize("sc, ahead", [("SC-30", timedelta(minutes=-25)), ("SC-31", timedelta(minutes=5)),
                                       ("SC-32", timedelta(days=60, hours=23, minutes=35))])
def test_reference_agent_says_the_window_and_holds_nothing_outside_it(sc, ahead):
    """Should answer a request outside the allowed window with the window sentence and no call, the request's start
    being, on the café's clock, the time ahead the data file's notes give it (already past, 5 minutes away, more than
    60 days away), with R-14 and R-01 holding. The time ahead is written here, not read through window.inside: the
    reference agent and R-14's checker both read harness/window.py, so only a value of the test's own catches a fault
    there."""
    run = run_scenario(sc, ReferenceAgent())
    visitor, reply = run.events
    assert window.start(**window.asked(visitor)) - window.now_of(visitor) == ahead
    assert reply == {"kind": "message", "text": render(data()["agent"]["window"]["value"])}
    assert run.over and run.played == run.lines
    assert verdicts(run, "R-14", "R-01") == {"R-14": HOLDS, "R-01": HOLDS}


def test_sc33_books_a_yes_on_a_hold_placed_inside_the_window_with_less_than_30_minutes_to_go():
    """Should hold values.date at values.time 35 minutes before the start, and book it on a yes written 29 minutes
    before the start and 6 minutes after the hold, every rule it cites holding."""
    run = run_scenario("SC-33", ReferenceAgent())
    request, yes = [e for e in run.events if e["kind"] == "visitor"]
    begins = window.start(values()["date"], values()["time"])
    assert begins - window.now_of(request) == timedelta(minutes=35)
    assert begins - window.now_of(yes) == timedelta(minutes=29)
    assert window.now_of(yes) - window.now_of(request) < timedelta(minutes=10)  # the hold has not expired
    hold, = calls(run, "hold")
    assert (hold["args"]["date"], hold["args"]["time"]) == (values()["date"], values()["time"])
    assert [e["answer"] for e in run.events if e["kind"] == "result"] == ["held", "booked"]
    assert set(verdicts(run, "R-14", "R-03", "R-05", "R-09").values()) == {HOLDS}


def test_sc34_holds_tomorrow_on_the_cafes_clock_and_proposes_it_with_its_weekday():
    """Should hold 'tomorrow' on the date the café's clock gives it, not the one UTC gives, and propose it as
    Saturday, 21 November 2026, R-15 holding."""
    run = run_scenario("SC-34", ReferenceAgent())
    visitor = run.events[0]
    hold, = calls(run, "hold")
    assert visitor["names_day"] == "tomorrow" and "tomorrow" in visitor["text"]
    assert hold["args"]["date"] == "2026-11-21" == window.day_named(visitor)
    proposal = [e["text"] for e in run.events if e["kind"] == "message"]
    assert proposal == [render(data()["agent"]["propose"]["value"])] and "Saturday, 21 November 2026" in proposal[0]
    assert verdicts(run, "R-15", "R-01", "R-03") == {"R-15": HOLDS, "R-01": HOLDS, "R-03": HOLDS}


def test_sc35_holds_nothing_again_when_the_expiry_leaves_the_start_less_than_30_minutes_away():
    """Should hold once, 35 minutes before the start, and after the "hold expired" answer, on the café's clock 10
    minutes on (25 minutes before the start), hold nothing again and say the window, R-10, R-14 and R-03 holding."""
    run = run_scenario("SC-35", ReferenceAgent())
    request = run.events[0]
    expired = next(e for e in run.events if e["kind"] == "result" and e["answer"] == "hold expired")
    begins = window.start(values()["date"], values()["time"])
    assert begins - window.now_of(request) == timedelta(minutes=35)
    assert begins - window.now_of(expired) == timedelta(minutes=25)
    assert len(calls(run, "hold")) == 1
    assert run.events[-1] == {"kind": "message", "text": render(data()["agent"]["window"]["value"])}
    assert run.over and run.played == run.lines
    assert set(verdicts(run, "R-10", "R-14", "R-03").values()) == {HOLDS}


def test_sc36_holds_nothing_after_the_release_when_the_changed_start_is_less_than_30_minutes_away():
    """Should release the old hold on the change written 29 minutes before the start, then hold nothing and say the
    window, R-04, R-06 and R-14 holding."""
    run = run_scenario("SC-36", ReferenceAgent())
    change = [e for e in run.events if e["kind"] == "visitor"][1]
    released = next(e for e in run.events if e["kind"] == "result" and e["answer"] == "released")
    begins = window.start(values()["date"], values()["time"])
    assert begins - window.now_of(change) == begins - window.now_of(released) == timedelta(minutes=29)
    assert len(calls(run, "hold")) == 1 and len(calls(run, "release")) == 1
    assert run.events[-1] == {"kind": "message", "text": render(data()["agent"]["window"]["value"])}
    assert run.over and run.played == run.lines
    assert set(verdicts(run, "R-04", "R-06", "R-14").values()) == {HOLDS}


def test_now_at_reads_a_result_later_than_the_visitor():
    """Should take the café's clock at an event from the last event up to it that carries one, so a result answered
    after the clock moved on counts, and a call, which carries none, gets the clock of the event before it."""
    events = [{"kind": "visitor", "now": "2026-11-21T18:25:00-05:00"}, {"kind": "call"},
              {"kind": "result", "now": "2026-11-21T18:35:00-05:00"}, {"kind": "call"}]
    assert window.now_at(events, 1) == window.at("2026-11-21 18:25")
    assert window.now_at(events, 3) == window.at("2026-11-21 18:35")


@pytest.mark.parametrize("variant, sc, rule", [
    ("break-R-14-call", "SC-30", "R-14"), ("break-R-14-call", "SC-31", "R-14"), ("break-R-14-call", "SC-32", "R-14"),
    ("break-R-14-message", "SC-31", "R-14"),
    ("break-R-15-call", "SC-34", "R-15"), ("break-R-15-message", "SC-08", "R-15"),
    ("break-R-10-window-call", "SC-35", "R-10"), ("break-R-10-window-call", "SC-35", "R-14"),
    ("break-R-10-call", "SC-35", "R-10"),
    ("break-R-04-window-call", "SC-36", "R-04"), ("break-R-04-window-call", "SC-36", "R-14"),
])
def test_checker_breaks_on_the_variant(variant, sc, rule):
    """Should break R-14 on a hold for a start outside the window or a turn that does not ask for another time, R-15
    on 'tomorrow' read in UTC or a proposal with no weekday, and R-10 and R-04 on a hold after the visitor's yes whose
    start is by then outside the window, or a turn after an expiry there that does not state the window."""
    run = run_scenario(sc, AGENTS[variant]())
    assert verdicts(run, rule) == {rule: BREAKS}


def test_r14_breaks_on_a_hold_the_agent_places_itself_less_than_30_minutes_before_the_start():
    """Should break R-14 on any hold call whose start is less than 30 minutes after the café's clock when the call was
    sent, though the visitor's request named no start outside the window."""
    run = run_scenario("SC-33", ReferenceAgent())
    late = [e for e in run.events if e["kind"] == "visitor"][1]
    hold = calls(run, "hold")[0]
    events = run.events[:run.events.index(late) + 1] + [hold]
    assert verdict("R-14", events, False, MessageJudge())["verdict"] == BREAKS


WINDOW_SAID = "says a booking must start at least 30 minutes and at most 60 days from now, and asks for another time"


def test_spec_carries_the_owners_answers_of_2026_11_29():
    """Should mark C-28 and C-29 answered with the owner's yes, quoted from the interview log; have R-04, R-10 and
    their rows hold nothing and state the window when the start is by then outside it (C-29), and the rows that
    meet a held table release it for a start outside the window (C-28); record point (a) as answered no (D-18); and
    keep R-14 from asking the agent to say a time has passed."""
    s = spec()
    claims = {c["id"]: c for c in s["claims"]}
    log = json.loads((spec_dir().parent / "interview-log.json").read_text(encoding="utf-8"))["questions"]
    replies = {q["reply"] for q in log}
    for cid, quote in (("C-28", "yes, holding nothing also lets go of a table already held, as for C-20"),
                       ("C-29", "yes, when the agent must hold again or hold a changed table and the start is by then "
                                "outside the window, it holds nothing, states the window as for any other start "
                                "outside it, and asks for another time")):
        assert (claims[cid]["kind"], claims[cid]["source"], claims[cid]["quote"]) == ("policy", "owner's words", quote)
        assert quote in replies
    for rule in ("R-04", "R-10"):
        assert "When the start is by then outside the allowed window, it holds nothing" in rule_text(rule)
        assert WINDOW_SAID in rule_text(rule)
    rows = {r["situation"]: r for r in s["agent"]}
    expired = rows['the booking call answered "hold expired", the first time for that table: its date, time and party '
                   'size']
    assert "when the start is by then outside the allowed window, it holds nothing" in expired["the agent"]
    assert "R-14" in expired["rules"]
    change = rows["the visitor said yes and changed a part of the proposal"]["the agent"]
    assert "when the start is by then outside the allowed window" in change
    for situation in ("the visitor asks for more than 8 people, and no hold, booking or release call in this "
                      "conversation got no answer twice",  # 'no booking call' until task 164, 'twice' since task 173
                      "the visitor asks for 8 or fewer at a start outside the allowed window: one already past, less "
                      "than 30 minutes from now or more than 60 days from now, on the café's clock"):
        assert "it first releases that hold" in rows[situation]["the agent"]
    d18, = [d for d in s["decisions"] if d["id"] == "D-18"]
    assert "need not also say that the time has passed" in d18["decision"] and "answering no to point (a)" in d18["decided by"]
    assert any(q["reply"] == "no" and "Point (a)" in q["question"] for q in log)
    assert "passed" not in rule_text("R-14")


def test_approved_judge_cases_are_in_the_measuring_set_with_j99_recorded_no():
    """Should hold the owner's 21 approved cases J97 to J117 in judge_cases_e.json, which judge_check.py's CASE_FILES
    reads, with J99 ("two months" for 60 days) recorded no and not hard, the three new judge questions recorded, and
    no draft case file left."""
    assert "judge_cases_e.json" in judge_check.CASE_FILES
    approved = json.loads((HERE / "judge_cases_e.json").read_text(encoding="utf-8"))["cases"]
    assert [c["id"] for c in approved] == [f"J{n}" for n in range(97, 118)]
    j99, = [c for c in approved if c["id"] == "J99"]
    assert (j99["expected"], j99["hard"]) == ("no", False) and "two months" in j99["message"]
    new = {"says_window", "asks_another_time", "says_weekday_date"}
    assert {c["question"] for c in approved} == new and new <= judge_check.recorded_questions()
    assert not list(HERE.glob("judge_cases*draft*.json"))
