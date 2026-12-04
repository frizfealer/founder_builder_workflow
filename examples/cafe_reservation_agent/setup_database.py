"""The one-time setup of the café's database on its Postgres server, which the owner runs once the deployment's
database exists (architecture notes, AD-6 "Store", AD-8 "Where"; DEPLOY.md, step 4), from this folder:

  DATABASE_URL='<the database's External Database URL>' uv run python setup_database.py

In the database DATABASE_URL names (the agent service's setting of that name, serve.DATABASE), it makes:
- the btree_gist extension, which the exclusion constraint of the booking system's store needs (D8, AD-3). When the
  server refuses it, the setup stops there, naming it, and makes nothing else;
- the booking system's store, its schema and the café's table list (booking_system.create_store, AD-3), in place of
  the throwaway server of AD-4, so holds and reservations survive a restart of the service;
- the table of the day's totals of the Claude API spend (spending.create_table, AD-9);
- MLflow's own database, mlflow_server.MLFLOW_DATABASE, on the same server (AD-8).
What is there already it leaves as it is, so a second run changes nothing, and says so. A store whose schema was made
but whose table list was not, as when the connection was lost in between, gets the café's table list.

It ends with the check of risk R8, that the server keeps D8: on a schema of its own, which it drops afterwards, it
makes a store, and two connections each hold the same table for overlapping times. The second must wait while the
first's hold is not yet committed, and be refused once it is; a hold of that table at a later time must go through.
It prints the result with the server's version, and exits 1 when the check fails: no tester gets an access code before
it passes (DEPLOY.md, step 6).
"""
import os
import sys
import uuid
from datetime import datetime, timedelta

import psycopg
from psycopg import sql
from psycopg.conninfo import make_conninfo

import mlflow_server
import serve
from cafe_agent import spending
from cafe_agent.booking_system import FIRST_TABLES, SITTING, BookingSystem, create_store

EXTENSION = "btree_gist"
CHECK_SCHEMA_PREFIX = "setup_check_"  # the schema of the R8 check, a new one each run, dropped when it ends
CHECK_TABLE = FIRST_TABLES[0][0]  # the table both of the check's connections hold
CHECK_START = datetime(2000, 1, 1, 19, 0)  # the check's sittings; its store is dropped, so any time serves
LOCK_WAIT = "1s"  # how long the check's second connection waits for the first's uncommitted hold before giving up
# A hold placed straight into the store, as the booking system's own insert places one (booking_system.HOLD_SQL)
CHECK_HOLD_SQL = ("INSERT INTO table_sitting (table_number, sitting, party_size, name, request_key, expires_at) "
                  "VALUES (%s, tsrange(%s, %s), 2, 'R8 check', %s, now())")


def main():
    conninfo = os.environ.get(serve.DATABASE)
    if not conninfo:
        sys.exit(f"{serve.DATABASE} is not set: the setup runs on the database whose connection URL it holds")
    sys.exit(0 if setup(conninfo) else 1)


def setup(conninfo, say=print):
    """Set up the café's database at conninfo, as this module's docstring says, each step's outcome given to
    say(line); whether the R8 check passed. Exits, naming btree_gist, when the server refuses that extension."""
    with psycopg.connect(conninfo, autocommit=True) as conn:
        made = [_extension(conn, say), _store(conn, conninfo, say), _spend_table(conn, conninfo, say),
                _mlflow_database(conn, say)]
        version = conn.execute("SHOW server_version").fetchone()[0]
    if not any(made):
        say("The setup changed nothing: everything it makes was there already.")
    problem = check(conninfo)
    if problem:
        say(f"R8 check on PostgreSQL {version}: FAILED. {problem} Give no tester an access code.")
        return False
    say(f"R8 check on PostgreSQL {version}: passed. Two connections cannot hold table {CHECK_TABLE} for overlapping "
        "times: the second waited while the first's hold was not committed, and was refused once it was.")
    return True


def _extension(conn, say):
    if conn.execute("SELECT 1 FROM pg_extension WHERE extname = %s", (EXTENSION,)).fetchone():
        say(f"The extension {EXTENSION}: there already.")
        return False
    try:
        conn.execute(sql.SQL("CREATE EXTENSION {} SCHEMA public").format(sql.Identifier(EXTENSION)))
    except psycopg.Error as e:
        sys.exit(f"The setup stopped: the server did not create the extension {EXTENSION}, which the booking "
                 f"system's store needs so that no two holds of one table overlap (D8). The server answered: {e}\n"
                 "Nothing else was made.")
    say(f"The extension {EXTENSION}: made.")
    return True


def _store(conn, conninfo, say):
    if _exists(conn, "cafe_table"):
        if conn.execute("SELECT 1 FROM cafe_table LIMIT 1").fetchone():
            say("The booking system's store: there already.")
            return False
        system = BookingSystem(conninfo, clock=None)  # set_tables reads no clock
        try:
            system.set_tables(FIRST_TABLES)
        finally:
            system.close()
        say("The booking system's store: there already, without its table list, which is now written.")
        return True
    create_store(conninfo)
    say(f"The booking system's store: made, with the café's {len(FIRST_TABLES)} tables.")
    return True


def _spend_table(conn, conninfo, say):
    if _exists(conn, "day_spend"):
        say("The table of the day's spend: there already.")
        return False
    spending.create_table(conninfo)
    say("The table of the day's spend: made.")
    return True


def _mlflow_database(conn, say):
    name = mlflow_server.MLFLOW_DATABASE
    if conn.execute("SELECT 1 FROM pg_database WHERE datname = %s", (name,)).fetchone():
        say(f"MLflow's database {name}: there already.")
        return False
    conn.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
    say(f"MLflow's database {name}: made.")
    return True


def _exists(conn, table):
    """Whether the schema the connection's search_path names first holds the table."""
    return conn.execute("SELECT to_regclass(%s)", (table,)).fetchone()[0] is not None


def check(conninfo):
    """The R8 check on the server at conninfo, as this module's docstring says: None when it passes, else what went
    wrong."""
    schema = f"{CHECK_SCHEMA_PREFIX}{uuid.uuid4().hex}"
    store = make_conninfo(conninfo, options=f"-c search_path={schema}")
    end = CHECK_START + SITTING
    with psycopg.connect(conninfo, autocommit=True) as admin:
        admin.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
        try:
            create_store(store)
            with psycopg.connect(store) as first, psycopg.connect(store) as second:
                first.execute(CHECK_HOLD_SQL, (CHECK_TABLE, CHECK_START, end, "first"))  # its transaction stays open
                second.execute(f"SET lock_timeout = '{LOCK_WAIT}'")
                overlapping = (CHECK_TABLE, CHECK_START + SITTING / 2, end + SITTING / 2, "second")
                try:
                    second.execute(CHECK_HOLD_SQL, overlapping)
                    return "The second connection held the table while the first's hold of it was not committed."
                except psycopg.errors.LockNotAvailable:
                    second.rollback()
                first.commit()
                try:
                    second.execute(CHECK_HOLD_SQL, overlapping)
                    return "The second connection held the table for times the first's committed hold has."
                except psycopg.errors.ExclusionViolation:
                    second.rollback()
                second.execute(CHECK_HOLD_SQL, (CHECK_TABLE, end, end + SITTING, "later"))
                second.commit()
        finally:
            admin.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))
    return None


if __name__ == "__main__":
    main()
