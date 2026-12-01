"""The café's clock and the allowed window: the time zone the café's clock is read in, and the starts a booking may
have, from LEAST_NOTICE to FURTHEST_START after now on that clock (claims.md C-21, C-22, C-24, C-25; rules.md R-14,
R-15). Each is a setting of the café, held here and nowhere else in the café agent.

The booking tools refuse a hold whose start is outside the window before they call the booking system, and the booking
system rejects one as an input error (architecture notes, AD-1, AD-3); the conversation agent is told today and now on
the café's clock, and states the window in WINDOW's words.
"""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

TIME_ZONE = ZoneInfo("America/New_York")  # the café's clock is read in this time zone (claims.md C-22)
LEAST_NOTICE = timedelta(minutes=30)  # a booking starts at least this long after now (claims.md C-25)
FURTHEST_START = timedelta(days=60)  # a booking starts at most this long after now (claims.md C-24)

# The window as the agent states it to the visitor (R-14): "at least 30 minutes and at most 60 days from now"
WINDOW = f"at least {LEAST_NOTICE // timedelta(minutes=1)} minutes and at most {FURTHEST_START.days} days from now"


def on_cafe_clock(now):
    """now, a datetime with a time zone, as the café's clock shows it."""
    return now.astimezone(TIME_ZONE)


def is_inside(date, time, now):
    """Whether a booking on date (YYYY-MM-DD) at time (HH:MM on a 24-hour clock), on the café's clock, may be held at
    now, a datetime with a time zone: whether it starts inside the allowed window (R-14). Raises ValueError when date
    or time is not written so. The limits are counted on the café's wall clock, as the visitor reads them: 60 days
    after 19:25 is 19:25, also across a change to or from daylight saving time."""
    start = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M").replace(tzinfo=TIME_ZONE)
    now = on_cafe_clock(now)
    # Both carry TIME_ZONE, so Python compares and adds their wall-clock times.
    return now + LEAST_NOTICE <= start <= now + FURTHEST_START
