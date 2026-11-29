"""Task 144: the café's clock and the allowed window (claims.md C-21 to C-27; rules.md R-14 and R-15).

What each test serves of task 144's done_means:
3. the reference agent says the window and holds nothing for a start already past, less than 30 minutes away or more
   than 60 days away (SC-30 to SC-32), and books a yes on a hold placed inside the window when the start is by then
   less than 30 minutes away (SC-33); R-14's checker breaks when the agent holds such a start or does not ask again;
4. with the test's clock set, a visitor's 'tomorrow' is held on the date the café's clock gives it and the proposal
   shows the full date with its weekday (SC-34); R-15's checker breaks on a date read in UTC or a proposal with no
   weekday;
7. the drafted judge cases stay out of the measuring set until the owner approves them.
No test here calls a model: every message is judged from the data file.
"""
import json
from datetime import datetime, timedelta, timezone

import judge_check
from harness import window
from harness.agents import AGENTS, ReferenceAgent
from harness.checkers import BREAKS, HOLDS, verdict
from harness.data import HERE, data, render, tool_kind, values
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


@pytest.mark.parametrize("variant, sc, rule", [
    ("break-R-14-call", "SC-30", "R-14"), ("break-R-14-call", "SC-31", "R-14"), ("break-R-14-call", "SC-32", "R-14"),
    ("break-R-14-message", "SC-31", "R-14"),
    ("break-R-15-call", "SC-34", "R-15"), ("break-R-15-message", "SC-08", "R-15"),
])
def test_checker_breaks_on_the_variant(variant, sc, rule):
    """Should break R-14 on a hold for a start outside the window or a turn that does not ask for another time, and
    R-15 on 'tomorrow' read in UTC or a proposal with no weekday."""
    run = run_scenario(sc, AGENTS[variant]())
    assert verdicts(run, rule) == {rule: BREAKS}


def test_r14_breaks_on_a_hold_the_agent_places_itself_less_than_30_minutes_before_the_start():
    """Should break R-14 on any hold call whose start is less than 30 minutes after the café's clock when the visitor
    last wrote, though the visitor's request named no start outside the window."""
    run = run_scenario("SC-33", ReferenceAgent())
    late = [e for e in run.events if e["kind"] == "visitor"][1]
    hold = calls(run, "hold")[0]
    events = run.events[:run.events.index(late) + 1] + [hold]
    assert verdict("R-14", events, False, MessageJudge())["verdict"] == BREAKS


def test_drafted_judge_cases_are_not_in_the_measuring_set():
    """Should keep judge_cases_e_draft.json out of judge_check.py's CASE_FILES, with a case for each of the three new
    judge questions and none of them recorded in a case file judge_check.py reads."""
    assert "judge_cases_e_draft.json" not in judge_check.CASE_FILES
    drafted = json.loads((HERE / "judge_cases_e_draft.json").read_text(encoding="utf-8"))["cases"]
    new = {"says_window", "asks_another_time", "says_weekday_date"}
    assert {c["question"] for c in drafted} == new and new <= set(data()["judge_questions"])
    assert not new & judge_check.recorded_questions()
