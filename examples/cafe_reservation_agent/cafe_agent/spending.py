"""The café's Claude API spend by day, and its cap (architecture notes, AD-9, D11).

After each model call the agent service (serve.py) adds the call's cost, from its token counts and the model's
Prices, a setting of the service, to the day's total in the café's database, so the count survives a restart. Once
the day's total reaches DAILY_CAP, the service refuses a new turn; a turn under way finishes, so the total can pass the
cap by that turn's cost. The day is the café's day, on its clock (cafe_agent.window): a new day's total starts at
midnight there.

The total is the café's data but not the booking system's, which stays the only part that reads or writes holds and
reservations (AD-3). Its table is made by create_table, beside the booking system's store: in each throwaway store
(throwaway_store.py), and in the café's database by the one-time setup of a deployment (AD-6, "Store").
"""
import json
from dataclasses import dataclass, fields
from decimal import Decimal

import psycopg

from cafe_agent.booking_system import connect
from cafe_agent.window import on_cafe_clock

DAILY_CAP = Decimal(10)  # US dollars of Claude API spend a day, on the café's clock (AD-9)
MILLION = 1_000_000  # Prices are per this many tokens

SCHEMA = """
CREATE TABLE day_spend (  -- the café's Claude API spend of each day on its clock, in US dollars (AD-9)
    day date PRIMARY KEY,
    usd numeric NOT NULL CHECK (usd >= 0)
);
"""
# One statement, so two turns that add at once both count
ADD_SQL = ("INSERT INTO day_spend (day, usd) VALUES (%(day)s, %(usd)s) "
           "ON CONFLICT (day) DO UPDATE SET usd = day_spend.usd + EXCLUDED.usd")
SPENT_SQL = "SELECT usd FROM day_spend WHERE day = %s"


@dataclass(frozen=True)
class Prices:
    """The model's prices, in US dollars per MILLION tokens of each kind a Messages API response's usage counts."""
    input: Decimal
    output: Decimal
    cache_write: Decimal
    cache_read: Decimal

    @classmethod
    def parse(cls, text):
        """The Prices a setting's text gives, a JSON object with a number for each field:
        {"input": ..., "output": ..., "cache_write": ..., "cache_read": ...}. Raises ValueError, saying what is wrong,
        for any other text."""
        try:
            given = json.loads(text, parse_float=Decimal, parse_int=Decimal)
        except json.JSONDecodeError as e:
            raise ValueError(f"not JSON: {e}") from None
        names = [f.name for f in fields(cls)]
        if not isinstance(given, dict) or sorted(given) != sorted(names):
            raise ValueError(f"not a JSON object with exactly the prices {', '.join(names)}")
        for name, price in given.items():
            if not isinstance(price, Decimal) or not price.is_finite() or price < 0:
                raise ValueError(f"the price {name} is not a number of 0 or more: {price!r}")
        return cls(**given)

    def cost(self, usage):
        """The US dollars of a model call whose response's usage (the Anthropic SDK's Usage) is `usage`."""
        counted = ((usage.input_tokens, self.input), (usage.output_tokens, self.output),
                   (usage.cache_creation_input_tokens or 0, self.cache_write),
                   (usage.cache_read_input_tokens or 0, self.cache_read))
        return sum(tokens * price for tokens, price in counted) / MILLION


def create_table(conninfo):
    """Create the table of the day's totals in the database at conninfo, or in the schema its search_path names
    first, as booking_system.create_store creates the booking system's store."""
    with psycopg.connect(conninfo, autocommit=True) as conn:
        conn.execute(SCHEMA)


class Spending:
    """The café's spend by day, in the database at conninfo, where create_table made its table, each model call priced
    at `prices`. `now` is a datetime with a time zone, whose day on the café's clock is the day counted. Each method
    makes a connection of its own (booking_system.connect), so it serves any thread, and raises
    psycopg.OperationalError when the database fails or cannot be reached."""

    def __init__(self, conninfo, prices):
        self._conninfo, self._prices = conninfo, prices

    def add(self, now, usage):
        """Add the cost of a model call whose response's usage is `usage` to the total of now's day."""
        with connect(self._conninfo) as conn:
            conn.execute(ADD_SQL, {"day": _day(now), "usd": self._prices.cost(usage)})

    def spent(self, now):
        """The total of now's day, in US dollars: 0 before its first model call."""
        with connect(self._conninfo) as conn:
            row = conn.execute(SPENT_SQL, (_day(now),)).fetchone()
        return row[0] if row else Decimal(0)

    def closed(self, now):
        """Whether the total of now's day has reached DAILY_CAP, so the service refuses a new turn."""
        return self.spent(now) >= DAILY_CAP


def _day(now):
    return on_cafe_clock(now).date()
