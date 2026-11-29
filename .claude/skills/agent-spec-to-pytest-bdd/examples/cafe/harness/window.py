"""The café's clock and the allowed window, as the reference agent and the rule checkers read them (claims.md C-21 to
C-27; rules.md R-14 and R-15).

Today and now come from the café's own clock, in the café's time zone (values.time_zone). In a test that clock is the
booking system's, which starts at values.now (harness/real.py) and moves on only where the scenario says so: when a
visitor line writes at a later time (its writes_at), or for a hold the World says expired, by the hold's lifetime. The
slot stamps each visitor event with the clock's time when the visitor wrote it ("now", harness/slot.py), and the
booking system each result event with the clock's time when it answered (harness/real.py). The clock when the agent
acts is that of the last event before it (`now_at`): after a hold the World says expired, the result's, 10 minutes on
from the visitor's yes, which is what tells a hold again inside the window from one outside it (R-10, SC-35).

The reference agent (harness/agents.py) and the rule checkers (harness/checkers.py r04, r10, r14, r15) both read this
module, so a fault here makes them agree and no scenario run or broken variant catches it. tests/test_window.py pins it
with times and dates of its own.

A start is inside the allowed window when it is at least values.earliest_minutes and at most values.latest_days after
now. A visitor's request asks for values.date at values.time unless its entry says otherwise: its terms, or a day
named by a word (names_day), which counts days from today on the café's clock (DAY_WORDS).
"""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from harness.data import values

DAY_WORDS = {"tomorrow": 1}  # a day named by a word: how many days after today on the café's clock


def zone():
    return ZoneInfo(values()["time_zone"])


def at(text):
    """'YYYY-MM-DD HH:MM' on the café's clock, as a datetime in its time zone."""
    return datetime.strptime(text, "%Y-%m-%d %H:%M").replace(tzinfo=zone())


def start(date, time):
    """The start of a booking on date (YYYY-MM-DD) at time (HH:MM), on the café's clock."""
    return at(f"{date} {time}")


def now_of(event):
    """The café's clock when the visitor wrote this message, or when the booking system answered this call."""
    return datetime.fromisoformat(event["now"]).astimezone(zone())


def now_at(events, i):
    """The café's clock at event i: that of the last event up to i that carries one, a visitor's message or a
    result."""
    return now_of(next(e for e in reversed(events[:i + 1]) if "now" in e))


def inside(begins, now):
    """Whether a booking that begins then may be held now: inside the allowed window (R-14)."""
    v = values()
    return now + timedelta(minutes=v["earliest_minutes"]) <= begins <= now + timedelta(days=v["latest_days"])


def day_named(visitor_event):
    """The date (YYYY-MM-DD) the visitor's word for the day gives on the café's clock, or None when they named none."""
    word = visitor_event.get("names_day")
    if word is None:
        return None
    return (now_of(visitor_event).date() + timedelta(days=DAY_WORDS[word])).isoformat()


def asked(visitor_event):
    """{'date', 'time'} the visitor's request asks for."""
    terms = {"date": values()["date"], "time": values()["time"]} | visitor_event.get("terms", {})
    return terms | ({"date": day} if (day := day_named(visitor_event)) else {})
