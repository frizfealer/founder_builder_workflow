"""The café's booking system: a module of the product and the system of record for the café's tables, holds and
reservations, which it keeps in Postgres (architecture notes, AD-3). It is the only part that reads or writes that
store, and it knows nothing of conversations, yeses or re-hold counts: those are the booking tools' (AD-1).

The booking tools reach it by a direct call through the interface they call now: `call` takes one of their
SystemCalls (cafe_agent.booking_tools: HOLD, BOOK or RELEASE, with the arguments the tools send) and returns its
Answered, or Unanswered when its database failed (below), so the tools did not change but by a hold call's request
key (AD-3). Its answers:
- a hold gets the smallest free table that seats the party, for one sitting: from the start time to the start time
  plus SITTING (claims.md C-14, C-15, C-18). It answers {"answer": "held", "hold_id": ...}, or {"answer": "taken"}
  when no table that seats the party is free for the whole sitting. A table is free when no hold or reservation of
  it overlaps the sitting. Each hold stores its expiry, HOLD_LIFETIME after the clock's time when it was placed
  (C-03), and the request key its call carried, a new one for each hold the booking tools ask for (C-39, AD-5). A
  hold call whose key the store has answers "held" with that hold's id and places no second hold, so a hold call the
  booking tools send once more after the first send's answer was lost holds one table once, and is not answered
  "taken" for the table the first send took. It is answered so before the start time is checked against the window,
  as the first send left it: also when the hold has since been booked, or has expired and not yet lapsed. A key the
  store has, sent with other terms, raises ValueError;
- a booking of a hold turns it into a reservation of the same table and sitting, and answers
  {"answer": "booked", "confirmation_id": ...} (C-04); once the clock has reached the hold's expiry, it books
  nothing, the hold lapses, and it answers {"answer": "hold expired"}. A booking of a hold that is already a
  reservation answers "booked" with that reservation's confirmation id and books nothing more (C-37), so a booking
  call the booking tools send once more after the first send's answer was lost books one hold once (AD-5);
- a release deletes the hold and answers {"answer": "released"} (C-05), whether or not the hold has expired or
  lapsed. The store keeps a released hold's id, apart from the holds that keep a table, so a release of a hold
  already released answers "released" too (C-38, AD-5).
A call that names a hold the store does not have, and that neither lapsed nor was released (below), raises
LookupError: the booking tools only book or release the hold they hold, and send no booking of a released hold. A
hold whose start time is not on the hour or the half hour (C-16), whose start is outside the allowed window on the
clock (cafe_agent.window, R-14), or whose request key the store has with other terms, raises ValueError, an input
error that stores nothing, not an answer: the booking tools refuse such a hold before calling, and send a new key for
each hold they ask for, so this is only a safety net, and C-01 keeps its three answers (AD-3). A
booking does not check the window: a hold placed inside it is booked while the hold lasts (C-26).

A call whose database fails gets no answer: `call` returns Unanswered when one of the call's statements runs past
STATEMENT_TIME_LIMIT, or the call's connection or the server fails (psycopg's OperationalError), as on a hosted
Postgres that drops a connection, restarts or cannot be reached (D9, AD-7). It may have done its work before its answer
was lost, so the booking tools send it once more and, when that too gets no answer, report it as not known (AD-5,
R-16): a failure that did nothing is reported as one that may have done its work. A connection that failed is
replaced at the next call, so one failure fails no later call; a connection the server ended is known to have failed
only once a call uses it, so that call gets no answer. Each BookingSystem has a connection of its own, made at its
first call. Any other error, as of a statement the store's schema does not fit, is a fault of the program and raises.
A call also gets no answer when a test's switch withholds it (throwaway_store.withhold; AD-4).

A hold expires with no job to remove it (AD-3): its expiry is compared with the clock, in the call's transaction,
when the hold or its table is used. An expired hold lapses, leaving the store, when a booking of it is asked for, or
when a hold whose sitting overlaps its own is placed: that hold first lapses every such expired hold, then picks its
table and inserts, in one transaction, so the exclusion constraint, which cannot read the clock, counts only live
holds there. The store keeps a lapsed hold's id, so a later booking of it still answers "hold expired" and a release
"released", not LookupError: the conversation that held it may still name it. A hold that lapses or is released
takes its request key with it, so a hold call with that key would hold anew; the booking tools send none, since they
send a hold call once more only in the turn of its first send.

No two holds or reservations of one table have overlapping sittings (D8, C-19): the store itself refuses it, with an
exclusion constraint, so it holds when two conversations, or two programs, share the store. A hold that loses that
race for a table gets the next smallest free table that seats the party, or "taken" when none is left.

The café's tables are data in the store, which set_tables changes with no change of code (C-14).

The ids come from the store's sequences, so a fresh store issues H-1, H-2, ... and SUN-1, SUN-2, ...; a hold that
loses a race uses up a hold id, so the ids can skip one.
"""
import logging
from datetime import datetime, timedelta

import psycopg
from psycopg.conninfo import conninfo_to_dict

from cafe_agent import window
from cafe_agent.booking_tools import (BOOK, BOOKED, HELD, HOLD, HOLD_EXPIRED, RELEASE, RELEASED, TAKEN, Answered,
                                     Unanswered, is_start_time)

log = logging.getLogger(__name__)

SITTING = timedelta(minutes=90)  # how long a hold or a booking keeps its table (claims.md C-15)
HOLD_LIFETIME = timedelta(minutes=10)  # an unconfirmed hold expires this long after it was placed (claims.md C-03)
FIRST_TABLES = ((1, 2), (2, 2), (3, 4), (4, 4), (5, 8))  # (table number, seats): the café's tables (claims.md C-14)
HOLD_TRIES = 10  # a hold that loses this many races for a table in a row fails, rather than retry forever (_hold)
# The longest one statement of a call may run, its waits for locks included, before the server ends it and the call
# gets no answer (D9, AD-7). Long enough for the waits the booking system has by design, each well under it: a second
# booking of one hold waits for the first to commit (SITTING_SQL, FOR UPDATE), a few milliseconds, and a deadlock
# between two holds is ended by Postgres after its deadlock_timeout, 1 s by default, and tried again (_hold), so the
# limit ends neither. Short enough that a call that hangs, sent twice (AD-5), keeps the visitor's turn waiting about
# 10 s, not without end; a statement that ran past it on a busy server costs a visitor "not known" when it did nothing.
STATEMENT_TIME_LIMIT = timedelta(seconds=5)
# The longest making a connection may take before the call gets no answer, so a server that cannot be reached does
# not keep the turn waiting minutes on the network's own timeout. Whole seconds, as libpq takes it; as long as
# STATEMENT_TIME_LIMIT, for the same turn.
CONNECT_TIME_LIMIT = 5
# How a connection that was lost with no reset, as by a network partition or a server's host gone while a statement
# runs, is found out: once a connection has been silent 5 s, the client probes the server's host each second, and
# after 3 probes unanswered the connection fails and the call gets no answer, about 8 s after the host was last heard
# from. The server's own STATEMENT_TIME_LIMIT cannot end such a wait, and the system's keepalive defaults (about 2 hours
# on Linux) would keep the turn waiting. A live host answers the probes however long a statement runs, so they end no
# call a server is still answering. Seconds, as libpq takes them; they apply to TCP, not to a Unix socket.
KEEPALIVES = {"keepalives": 1, "keepalives_idle": 5, "keepalives_interval": 1, "keepalives_count": 3}

# A hold and the reservation it is booked as are one row of table_sitting, so the one exclusion constraint covers
# both: a reservation in a table of its own would leave a moment, while a hold is booked, when a second hold of the
# same table could slip past a constraint on holds alone.
SCHEMA = """
-- lets the exclusion constraint compare table_number with = in its GiST index. It lives in public, so that the stores
-- of one database, each an empty schema create_store fills, share it, created once, and dropping a store's schema
-- leaves it
CREATE EXTENSION IF NOT EXISTS btree_gist SCHEMA public;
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
    request_key text NOT NULL UNIQUE,  -- the key of the hold call that placed it (C-39)
    expires_at timestamptz,  -- a hold's expiry; none once it is booked
    confirmation_id text UNIQUE,  -- a reservation's; none while it is a hold
    CHECK ((expires_at IS NULL) <> (confirmation_id IS NULL)),
    EXCLUDE USING gist (table_number WITH =, sitting WITH &&)  -- D8: one table, no two overlapping sittings
);
CREATE TABLE lapsed_hold (  -- the id of each hold that expired and left table_sitting
    hold_id text PRIMARY KEY
);
CREATE TABLE released_hold (  -- the id of each hold a release deleted from table_sitting
    hold_id text PRIMARY KEY
);
"""

# Lapse the expired holds that LAPSE_SQL's condition names: delete them from table_sitting and keep their ids, in one
# statement. A hold being booked meanwhile has lost its expiry by the time this re-reads its row, so it stays.
LAPSE_SQL = """
WITH lapsed AS (DELETE FROM table_sitting WHERE confirmation_id IS NULL AND expires_at <= %(now)s AND {condition}
                RETURNING hold_id)
INSERT INTO lapsed_hold SELECT hold_id FROM lapsed
"""
LAPSE_OVERLAPPING_SQL = LAPSE_SQL.format(condition="sitting && tsrange(%(start)s, %(end)s)")
LAPSE_HOLD_SQL = LAPSE_SQL.format(condition="hold_id = %(hold_id)s")
LAPSED_SQL = "SELECT 1 FROM lapsed_hold WHERE hold_id = %s"
# A hold's or a reservation's row, for a booking: its confirmation id, None for a hold, and whether a hold has expired.
# FOR UPDATE: a second booking of the hold waits for the first to commit, and then reads the reservation it made.
SITTING_SQL = ("SELECT confirmation_id, expires_at <= %(now)s FROM table_sitting WHERE hold_id = %(hold_id)s "
               "FOR UPDATE")
# Release a hold: delete it from table_sitting and keep its id, in one statement (C-38)
RELEASE_SQL = """
WITH released AS (DELETE FROM table_sitting WHERE hold_id = %s AND confirmation_id IS NULL RETURNING hold_id)
INSERT INTO released_hold SELECT hold_id FROM released
RETURNING hold_id
"""
RELEASED_SQL = "SELECT 1 FROM released_hold WHERE hold_id = %s"

# One statement, so the check that the table is free and the insert are one step; the exclusion constraint refuses
# the insert when another conversation has taken the table since the statement read the store. Smallest table first,
# then the lowest number, so which table a hold gets does not depend on the order Postgres reads the rows in.
HOLD_SQL = """
INSERT INTO table_sitting (table_number, sitting, party_size, name, request_key, expires_at)
SELECT t.number, tsrange(%(start)s, %(end)s), %(party_size)s, %(name)s, %(request_key)s, %(expires_at)s
FROM cafe_table t
WHERE t.seats >= %(party_size)s
  AND NOT EXISTS (SELECT 1 FROM table_sitting s
                  WHERE s.table_number = t.number AND s.sitting && tsrange(%(start)s, %(end)s))
ORDER BY t.seats, t.number
LIMIT 1
RETURNING hold_id
"""
# The hold a request key placed, with the terms it was placed for, booked since or not (C-39)
KEYED_SQL = "SELECT hold_id, lower(sitting), party_size, name FROM table_sitting WHERE request_key = %s"

BOOK_SQL = """
UPDATE table_sitting SET confirmation_id = 'SUN-' || nextval('confirmation_number'), expires_at = NULL
WHERE hold_id = %(hold_id)s AND confirmation_id IS NULL
RETURNING confirmation_id
"""

SET_TABLES_SQL = ("INSERT INTO cafe_table (number, seats) VALUES (%s, %s) "
                  "ON CONFLICT (number) DO UPDATE SET seats = EXCLUDED.seats")


def connect(conninfo):
    """A connection to the café's database at conninfo, in autocommit, with the time limits and KEEPALIVES set as it
    is made, the statement time limit after the options conninfo names, such as the throwaway store's search_path, so
    a database that fails or cannot be reached keeps no visitor's turn waiting long. A connection that cannot be made
    raises psycopg.OperationalError, as a statement that fails or runs past STATEMENT_TIME_LIMIT on it does. The
    booking system's calls use it, and the day's total of the café's spend (cafe_agent.spending)."""
    limit = f"-c statement_timeout={int(STATEMENT_TIME_LIMIT / timedelta(milliseconds=1))}"
    options = f"{conninfo_to_dict(conninfo).get('options', '')} {limit}".strip()
    return psycopg.connect(conninfo, autocommit=True, connect_timeout=CONNECT_TIME_LIMIT, options=options,
                           **KEEPALIVES)


def create_store(conninfo, tables=FIRST_TABLES):
    """Create the café's store in the empty database at conninfo, or in the empty schema its search_path names first:
    the schema, and the café's tables as (number, seats) pairs, with no holds or reservations."""
    with psycopg.connect(conninfo, autocommit=True) as conn:
        conn.execute(SCHEMA)
        with conn.cursor() as cur:
            cur.executemany(SET_TABLES_SQL, tables)


class BookingSystem:
    """The booking system on the store at conninfo (one made by create_store). clock() gives the time now, as a
    datetime with a time zone; it is given, so a test can set it. It connects at its first call, and close() closes
    its connection. For one thread at a time."""

    def __init__(self, conninfo, clock):
        self._conninfo = conninfo
        self._conn = None  # none until the first call
        self._clock = clock

    def close(self):
        if self._conn is not None:
            self._conn.close()

    def call(self, system_call):
        """Answer one call of the booking tools (a cafe_agent.booking_tools.SystemCall) with its Answered, or with
        Unanswered when the database failed (D9, AD-7)."""
        answer = {HOLD: self._hold, BOOK: self._book, RELEASE: self._release}[system_call.tool]
        try:
            self._connect()
            return Answered(answer(**system_call.args))
        except psycopg.OperationalError:
            # Logged, as the service has no other record of why: the trace shows only that the call got no answer
            log.exception("The database failed in a %s call, which gets no answer", system_call.tool)
            return Unanswered()

    def _connect(self):
        """Make the connection the calls use (connect), when there is none yet or the one there is failed (psycopg
        has it closed). A connection that cannot be made raises OperationalError, as a failed call does."""
        if self._conn is not None and not self._conn.closed:
            return
        if self._conn is not None:
            self._conn.close()
        self._conn = connect(self._conninfo)

    def set_tables(self, tables):
        """The café's tables become `tables`, (number, seats) pairs (C-14): a new number adds a table, a number the
        list has gets its new seats, and a table left out is removed. A hold or reservation keeps its table, so a
        list that leaves out a table one is for raises psycopg.errors.ForeignKeyViolation and changes nothing."""
        self._connect()
        with self._conn.transaction():
            self._conn.execute("DELETE FROM cafe_table WHERE number <> ALL(%s)", ([n for n, _ in tables],))
            with self._conn.cursor() as cur:
                cur.executemany(SET_TABLES_SQL, tables)

    def _hold(self, date, time, party_size, name, request_key):
        if not is_start_time(time):
            raise ValueError(f"a hold's start time must be on the hour or the half hour, and {time} is not on the hour "
                             "or the half hour")
        start, now = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M"), self._clock()
        keyed = self._conn.execute(KEYED_SQL, (request_key,)).fetchone()
        if keyed is not None:  # sent before, as by a first send whose answer was lost (C-39)
            hold_id, *terms = keyed
            if terms != [start, party_size, name]:
                raise ValueError(f"the request key {request_key} placed hold {hold_id} for other terms than {date} "
                                 f"{time}, {party_size} people, {name}")
            return {"answer": HELD, "hold_id": hold_id}
        if not window.is_inside(date, time, now):
            raise ValueError(f"a hold's start must be {window.WINDOW} on the café's clock, and {date} {time} is not")
        params = {"start": start, "end": start + SITTING, "party_size": party_size, "name": name,
                  "request_key": request_key, "now": now, "expires_at": now + HOLD_LIFETIME}
        for _ in range(HOLD_TRIES):
            try:
                with self._conn.transaction():
                    self._conn.execute(LAPSE_OVERLAPPING_SQL, params)
                    row = self._conn.execute(HOLD_SQL, params).fetchone()
            except (psycopg.errors.ExclusionViolation, psycopg.errors.DeadlockDetected):
                # Another conversation took the table this statement chose after it read the store: read it again,
                # which now shows that table taken, so the next try chooses the next smallest free one. When two
                # transactions wait for each other, on the constraint for one table and sitting or on expired holds
                # both lapse, Postgres ends that deadlock by aborting one of them, after its deadlock_timeout (1 s by
                # default): the aborted one lost the same race. Either way the try's lapses are undone with it, and
                # made again by the next try.
                continue
            return {"answer": HELD, "hold_id": row[0]} if row else {"answer": TAKEN}
        # Each lost race is a table another conversation took, so a hold that loses HOLD_TRIES in a row is retrying a
        # table it can never get: HOLD_SQL's free-table check passes over a row the exclusion constraint counts.
        raise RuntimeError(f"a hold lost {HOLD_TRIES} races in a row: HOLD_SQL's check that a table is free and "
                           "the exclusion constraint disagree on which holds and reservations keep a table")

    def _book(self, hold_id):
        params = {"hold_id": hold_id, "now": self._clock()}
        with self._conn.transaction():
            # Locks the hold, so no other conversation's hold lapses it between this check and the booking.
            row = self._conn.execute(SITTING_SQL, params).fetchone()
            if row is None:
                self._lapsed_or_raise(hold_id)
                return {"answer": HOLD_EXPIRED}
            confirmation_id, expired = row
            if confirmation_id is not None:  # booked already, as by a first send whose answer was lost (C-37)
                return {"answer": BOOKED, "confirmation_id": confirmation_id}
            if expired:
                self._conn.execute(LAPSE_HOLD_SQL, params)
                return {"answer": HOLD_EXPIRED}
            return {"answer": BOOKED, "confirmation_id": self._conn.execute(BOOK_SQL, params).fetchone()[0]}

    def _release(self, hold_id):
        if (self._conn.execute(RELEASE_SQL, (hold_id,)).fetchone() is None
                and self._conn.execute(RELEASED_SQL, (hold_id,)).fetchone() is None):
            self._lapsed_or_raise(hold_id)
        return {"answer": RELEASED}

    def _lapsed_or_raise(self, hold_id):
        """Return when hold_id, a hold table_sitting lacks, lapsed; else raise LookupError."""
        if self._conn.execute(LAPSED_SQL, (hold_id,)).fetchone() is None:
            raise LookupError(f"no hold {hold_id} in the store")
