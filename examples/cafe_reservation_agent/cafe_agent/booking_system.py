"""The café's booking system: a module of the product and the system of record for the café's tables, holds and
reservations, which it keeps in Postgres (architecture notes, AD-3). It is the only part that reads or writes that
store, and it knows nothing of conversations, yeses or re-hold counts: those are the booking tools' (AD-1).

The booking tools reach it by a direct call through the interface they call now: `call` takes one of their
SystemCalls (cafe_agent.booking_tools: HOLD, BOOK or RELEASE, with the arguments the tools send) and returns its
Answered, so the tools do not change. Its answers:
- a hold gets the smallest free table that seats the party, for one sitting: from the start time to the start time
  plus SITTING (claims.md C-14, C-15, C-18). It answers {"answer": "held", "hold_id": ...}, or {"answer": "taken"}
  when no table that seats the party is free for the whole sitting. A table is free when no hold or reservation of
  it overlaps the sitting. Each hold stores its expiry, HOLD_LIFETIME after the clock's time when it was placed
  (C-03);
- a booking of a hold turns it into a reservation of the same table and sitting, and answers
  {"answer": "booked", "confirmation_id": ...} (C-04);
- a release deletes the hold and answers {"answer": "released"} (C-05).
A call that names a hold the store does not have raises LookupError: the booking tools only book or release the
hold they hold. Nothing here answers "hold expired" or leaves a call unanswered yet: the expiry check and the switches
that force a failure are slice 131's, and the store's own guard against two overlapping holds of one table, with the
retry on the next table, is slice 130's.

The ids come from the store's sequences, so a fresh store issues H-1001, H-1002, ... and SUN-4821, SUN-4822, ...:
the ids the café BDD harness's data file lists, which its tests check.
"""
from datetime import datetime, timedelta

import psycopg

from cafe_agent.booking_tools import BOOK, BOOKED, HELD, HOLD, RELEASE, RELEASED, TAKEN, Answered

SITTING = timedelta(minutes=90)  # how long a hold or a booking keeps its table (claims.md C-15)
HOLD_LIFETIME = timedelta(minutes=10)  # an unconfirmed hold expires this long after it was placed (claims.md C-03)
FIRST_TABLES = ((1, 2), (2, 2), (3, 4), (4, 4), (5, 8))  # (table number, seats): the café's tables (claims.md C-14)

SCHEMA = """
CREATE TABLE cafe_table (
    number integer PRIMARY KEY,
    seats integer NOT NULL CHECK (seats > 0)
);
CREATE SEQUENCE hold_number START 1001;
CREATE TABLE hold (
    hold_id text PRIMARY KEY DEFAULT 'H-' || nextval('hold_number'),
    table_number integer NOT NULL REFERENCES cafe_table,
    sitting tsrange NOT NULL,  -- the café's wall-clock time, from the start time to the end of the sitting
    party_size integer NOT NULL,
    name text NOT NULL,
    expires_at timestamptz NOT NULL
);
CREATE SEQUENCE confirmation_number START 4821;
CREATE TABLE reservation (
    confirmation_id text PRIMARY KEY DEFAULT 'SUN-' || nextval('confirmation_number'),
    table_number integer NOT NULL REFERENCES cafe_table,
    sitting tsrange NOT NULL,
    party_size integer NOT NULL,
    name text NOT NULL
);
"""

# One statement, so the check that the table is free and the insert are one step. Smallest table first, then the
# lowest number, so which table a hold gets does not depend on the order Postgres reads the rows in.
HOLD_SQL = """
INSERT INTO hold (table_number, sitting, party_size, name, expires_at)
SELECT t.number, tsrange(%(start)s, %(end)s), %(party_size)s, %(name)s, %(expires_at)s
FROM cafe_table t
WHERE t.seats >= %(party_size)s
  AND NOT EXISTS (SELECT 1 FROM hold h WHERE h.table_number = t.number AND h.sitting && tsrange(%(start)s, %(end)s))
  AND NOT EXISTS (SELECT 1 FROM reservation r
                  WHERE r.table_number = t.number AND r.sitting && tsrange(%(start)s, %(end)s))
ORDER BY t.seats, t.number
LIMIT 1
RETURNING hold_id
"""

BOOK_SQL = """
WITH booked AS (DELETE FROM hold WHERE hold_id = %(hold_id)s RETURNING table_number, sitting, party_size, name)
INSERT INTO reservation (table_number, sitting, party_size, name)
SELECT table_number, sitting, party_size, name FROM booked
RETURNING confirmation_id
"""


def create_store(conninfo, tables=FIRST_TABLES):
    """Create the café's store in the empty database at conninfo: the schema, and the café's tables as
    (number, seats) pairs, with no holds or reservations."""
    with psycopg.connect(conninfo, autocommit=True) as conn:
        conn.execute(SCHEMA)
        with conn.cursor() as cur:
            cur.executemany("INSERT INTO cafe_table (number, seats) VALUES (%s, %s)", tables)


class BookingSystem:
    """The booking system on the store at conninfo (one made by create_store). clock() gives the time now, as a
    datetime with a time zone; it is given, so a test can set it. close() closes its connection."""

    def __init__(self, conninfo, clock):
        self._conn = psycopg.connect(conninfo, autocommit=True)
        self._clock = clock

    def close(self):
        self._conn.close()

    def call(self, system_call):
        """Answer one call of the booking tools (a cafe_agent.booking_tools.SystemCall) with its Answered."""
        answer = {HOLD: self._hold, BOOK: self._book, RELEASE: self._release}[system_call.tool]
        return Answered(answer(**system_call.args))

    def _hold(self, date, time, party_size, name):
        start = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
        row = self._conn.execute(HOLD_SQL, {"start": start, "end": start + SITTING, "party_size": party_size,
                                            "name": name, "expires_at": self._clock() + HOLD_LIFETIME}).fetchone()
        return {"answer": HELD, "hold_id": row[0]} if row else {"answer": TAKEN}

    def _book(self, hold_id):
        row = self._conn.execute(BOOK_SQL, {"hold_id": hold_id}).fetchone()
        if row is None:
            raise LookupError(f"no hold {hold_id} in the store")
        return {"answer": BOOKED, "confirmation_id": row[0]}

    def _release(self, hold_id):
        if self._conn.execute("DELETE FROM hold WHERE hold_id = %s RETURNING hold_id", (hold_id,)).fetchone() is None:
            raise LookupError(f"no hold {hold_id} in the store")
        return {"answer": RELEASED}
