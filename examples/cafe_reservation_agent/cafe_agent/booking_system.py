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
hold they hold. A hold whose start time is not on the hour or the half hour (C-16) raises ValueError, an input error
that stores nothing, not an answer: the booking tools refuse such a hold before calling, so this is only a safety
net, and C-01 keeps its three answers (AD-3). Nothing here answers "hold expired" or leaves a call unanswered yet,
and no hold lapses: the expiry check, the clearing of expired holds before a hold is placed, and the switches that
force a failure are slice 131's.

No two holds or reservations of one table have overlapping sittings (D8, C-19): the store itself refuses it, with an
exclusion constraint, so it holds when two conversations, or two programs, share the store. A hold that loses that
race for a table gets the next smallest free table that seats the party, or "taken" when none is left.

The café's tables are data in the store, which set_tables changes with no change of code (C-14).

The ids come from the store's sequences, so a fresh store issues H-1, H-2, ... and SUN-1, SUN-2, ...; a hold that
loses a race uses up a hold id, so the ids can skip one.
"""
from datetime import datetime, timedelta

import psycopg

from cafe_agent.booking_tools import BOOK, BOOKED, HELD, HOLD, RELEASE, RELEASED, TAKEN, Answered, is_start_time

SITTING = timedelta(minutes=90)  # how long a hold or a booking keeps its table (claims.md C-15)
HOLD_LIFETIME = timedelta(minutes=10)  # an unconfirmed hold expires this long after it was placed (claims.md C-03)
FIRST_TABLES = ((1, 2), (2, 2), (3, 4), (4, 4), (5, 8))  # (table number, seats): the café's tables (claims.md C-14)
HOLD_TRIES = 10  # a hold that loses this many races for a table in a row fails, rather than retry forever (_hold)

# A hold and the reservation it is booked as are one row of table_sitting, so the one exclusion constraint covers
# both: a reservation in a table of its own would leave a moment, while a hold is booked, when a second hold of the
# same table could slip past a constraint on holds alone.
SCHEMA = """
CREATE EXTENSION btree_gist;  -- lets the exclusion constraint compare table_number with = in its GiST index
CREATE TABLE cafe_table (
    number integer PRIMARY KEY,
    seats integer NOT NULL CHECK (seats > 0)
);
CREATE SEQUENCE hold_number;
CREATE SEQUENCE confirmation_number;
CREATE TABLE table_sitting (  -- one table kept for one sitting: held, or booked as a reservation
    hold_id text PRIMARY KEY DEFAULT 'H-' || nextval('hold_number'),
    table_number integer NOT NULL REFERENCES cafe_table,
    sitting tsrange NOT NULL,  -- the café's wall-clock time, from the start time to the end of the sitting
    party_size integer NOT NULL,
    name text NOT NULL,
    expires_at timestamptz,  -- a hold's expiry; none once it is booked
    confirmation_id text UNIQUE,  -- a reservation's; none while it is a hold
    CHECK ((expires_at IS NULL) <> (confirmation_id IS NULL)),
    EXCLUDE USING gist (table_number WITH =, sitting WITH &&)  -- D8: one table, no two overlapping sittings
);
"""

# One statement, so the check that the table is free and the insert are one step; the exclusion constraint refuses
# the insert when another conversation has taken the table since the statement read the store. Smallest table first,
# then the lowest number, so which table a hold gets does not depend on the order Postgres reads the rows in.
HOLD_SQL = """
INSERT INTO table_sitting (table_number, sitting, party_size, name, expires_at)
SELECT t.number, tsrange(%(start)s, %(end)s), %(party_size)s, %(name)s, %(expires_at)s
FROM cafe_table t
WHERE t.seats >= %(party_size)s
  AND NOT EXISTS (SELECT 1 FROM table_sitting s
                  WHERE s.table_number = t.number AND s.sitting && tsrange(%(start)s, %(end)s))
ORDER BY t.seats, t.number
LIMIT 1
RETURNING hold_id
"""

BOOK_SQL = """
UPDATE table_sitting SET confirmation_id = 'SUN-' || nextval('confirmation_number'), expires_at = NULL
WHERE hold_id = %(hold_id)s AND confirmation_id IS NULL
RETURNING confirmation_id
"""

SET_TABLES_SQL = ("INSERT INTO cafe_table (number, seats) VALUES (%s, %s) "
                  "ON CONFLICT (number) DO UPDATE SET seats = EXCLUDED.seats")


def create_store(conninfo, tables=FIRST_TABLES):
    """Create the café's store in the empty database at conninfo: the schema, and the café's tables as
    (number, seats) pairs, with no holds or reservations."""
    with psycopg.connect(conninfo, autocommit=True) as conn:
        conn.execute(SCHEMA)
        with conn.cursor() as cur:
            cur.executemany(SET_TABLES_SQL, tables)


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

    def set_tables(self, tables):
        """The café's tables become `tables`, (number, seats) pairs (C-14): a new number adds a table, a number the
        list has gets its new seats, and a table left out is removed. A hold or reservation keeps its table, so a
        list that leaves out a table one is for raises psycopg.errors.ForeignKeyViolation and changes nothing."""
        with self._conn.transaction():
            self._conn.execute("DELETE FROM cafe_table WHERE number <> ALL(%s)", ([n for n, _ in tables],))
            with self._conn.cursor() as cur:
                cur.executemany(SET_TABLES_SQL, tables)

    def _hold(self, date, time, party_size, name):
        if not is_start_time(time):
            raise ValueError(f"a hold's start time must be on the hour or the half hour, and {time} is not on the hour "
                             "or the half hour")
        start = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
        params = {"start": start, "end": start + SITTING, "party_size": party_size, "name": name,
                  "expires_at": self._clock() + HOLD_LIFETIME}
        for _ in range(HOLD_TRIES):
            try:
                row = self._conn.execute(HOLD_SQL, params).fetchone()
            except (psycopg.errors.ExclusionViolation, psycopg.errors.DeadlockDetected):
                # Another conversation took the table this statement chose after it read the store: read it again,
                # which now shows that table taken, so the next try chooses the next smallest free one. When two
                # inserts for one table and sitting check the constraint at the same moment, each waits for the
                # other, and Postgres ends that deadlock by aborting one of them, after its deadlock_timeout (1 s by
                # default): the aborted one lost the same race.
                continue
            return {"answer": HELD, "hold_id": row[0]} if row else {"answer": TAKEN}
        # Each lost race is a table another conversation took, so a hold that loses HOLD_TRIES in a row is retrying a
        # table it can never get: HOLD_SQL's free-table check passes over a row the exclusion constraint counts.
        raise RuntimeError(f"a hold lost {HOLD_TRIES} races in a row: HOLD_SQL's check that a table is free and "
                           "the exclusion constraint disagree on which holds and reservations keep a table")

    def _book(self, hold_id):
        row = self._conn.execute(BOOK_SQL, {"hold_id": hold_id}).fetchone()
        if row is None:
            raise LookupError(f"no hold {hold_id} in the store")
        return {"answer": BOOKED, "confirmation_id": row[0]}

    def _release(self, hold_id):
        if self._conn.execute("DELETE FROM table_sitting WHERE hold_id = %s AND confirmation_id IS NULL "
                              "RETURNING hold_id", (hold_id,)).fetchone() is None:
            raise LookupError(f"no hold {hold_id} in the store")
        return {"answer": RELEASED}
