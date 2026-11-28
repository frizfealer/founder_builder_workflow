"""The booking system on its throwaway Postgres, with no model: the store each test gets, and hold, book and release
answered as claims.md C-01, C-04, C-05, C-14, C-15 and C-18 say (architecture notes, AD-3, AD-4)."""
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

import psycopg
import pytest

from cafe_agent import throwaway_store
from cafe_agent.booking_system import BookingSystem
from cafe_agent.booking_tools import BOOK, HOLD, RELEASE, Answered, SystemCall
from conftest import NOW

HERE = Path(__file__).resolve().parent.parent
DATE, TIME = "2026-11-21", "19:00"
START = datetime(2026, 11, 21, 19, 0)


def hold(party_size, name="Dana Lee", time=TIME):
    return SystemCall(HOLD, {"date": DATE, "time": time, "party_size": party_size, "name": name})


def rows(store, query):
    with psycopg.connect(store) as conn:
        return conn.execute(query).fetchall()


def holds(store):
    return rows(store, "SELECT hold_id, table_number, lower(sitting), upper(sitting), party_size, name, expires_at "
                       "FROM hold ORDER BY hold_id")


def reservations(store):
    return rows(store, "SELECT confirmation_id, table_number, lower(sitting), upper(sitting), party_size, name "
                       "FROM reservation ORDER BY confirmation_id")


# ---------------------------------------------------------------------- the throwaway Postgres


def test_store_starts_with_the_cafes_tables_and_no_holds_or_reservations(store):
    """Should give a test a store holding the café's tables, two for 2, two for 4 and one for 8, and no holds or
    reservations (C-14)."""
    assert rows(store, "SELECT number, seats FROM cafe_table ORDER BY number") == [(1, 2), (2, 2), (3, 4), (4, 4),
                                                                                  (5, 8)]
    assert (holds(store), reservations(store)) == ([], [])


def test_store_of_one_test_shares_nothing_with_another(postgres):
    """Should copy each store from the template, so a hold placed in one store is not in the next one, which again
    issues the first hold id."""
    with postgres.store() as first, postgres.store() as second:
        a, b = BookingSystem(first, clock=lambda: NOW), BookingSystem(second, clock=lambda: NOW)
        try:
            assert a.call(hold(2)).payload["hold_id"] == "H-1001"
            assert holds(second) == []
            assert b.call(hold(2)).payload["hold_id"] == "H-1001"
        finally:
            a.close()
            b.close()


def cafe_server_folders():
    return set(Path(tempfile.gettempdir()).glob("cafe-postgres-*"))


def test_server_runs_in_a_temporary_folder_and_is_gone_at_the_end():
    """Should start a server of its own in a temporary folder, on a port of its own, and once its `with` ends, stop
    it and delete the folder."""
    before = cafe_server_folders()
    with throwaway_store.server() as postgres:
        assert len(cafe_server_folders() - before) == 1
        assert psycopg.connect(postgres.conninfo("postgres")).close() is None
    assert cafe_server_folders() == before
    with pytest.raises(psycopg.OperationalError):
        psycopg.connect(postgres.conninfo("postgres"), connect_timeout=2)


def test_run_without_the_postgres_binaries_fails_and_names_them(tmp_path):
    """Should fail a test run that needs a store when initdb and pg_ctl are not on PATH, naming both."""
    env = os.environ | {"PATH": str(tmp_path)}
    done = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                           "tests/test_booking_system.py::test_store_starts_with_the_cafes_tables_and_no_holds_or_"
                           "reservations"], cwd=HERE, env=env, capture_output=True, text=True)
    assert done.returncode != 0
    assert "MissingBinaries" in done.stdout and "initdb, pg_ctl, not found on PATH" in done.stdout, done.stdout


# ---------------------------------------------------------------------- hold, book and release


def test_hold_is_held_on_the_smallest_free_table_that_seats_the_party(booking_system, store):
    """Should answer "held" with a hold id, on the smallest table that seats the party and is free for the whole
    sitting, 90 minutes from the start time, with an expiry 10 minutes after the clock's time (C-01, C-03, C-15,
    C-18)."""
    assert booking_system.call(hold(3)) == Answered({"answer": "held", "hold_id": "H-1001"})
    assert booking_system.call(hold(2)) == Answered({"answer": "held", "hold_id": "H-1002"})
    assert booking_system.call(hold(2, name="Sam Ito")) == Answered({"answer": "held", "hold_id": "H-1003"})
    assert booking_system.call(hold(8)) == Answered({"answer": "held", "hold_id": "H-1004"})
    end, expiry = START + timedelta(minutes=90), NOW + timedelta(minutes=10)
    assert holds(store) == [("H-1001", 3, START, end, 3, "Dana Lee", expiry),
                            ("H-1002", 1, START, end, 2, "Dana Lee", expiry),
                            ("H-1003", 2, START, end, 2, "Sam Ito", expiry),
                            ("H-1004", 5, START, end, 8, "Dana Lee", expiry)]


def test_book_of_the_hold_is_booked_with_a_confirmation_id(booking_system, store):
    """Should answer a booking of the hold "booked" with a confirmation id, and keep the hold's table and sitting as
    a reservation in its place (C-04)."""
    hold_id = booking_system.call(hold(4)).payload["hold_id"]
    assert booking_system.call(SystemCall(BOOK, {"hold_id": hold_id})) == Answered(
        {"answer": "booked", "confirmation_id": "SUN-4821"})
    assert holds(store) == []
    assert reservations(store) == [("SUN-4821", 3, START, START + timedelta(minutes=90), 4, "Dana Lee")]


def test_release_of_the_hold_is_released_and_frees_its_table(booking_system, store):
    """Should answer a release of the hold "released" and delete it, booking nothing, so its table is the one the
    next hold for the party gets (C-05)."""
    hold_id = booking_system.call(hold(2)).payload["hold_id"]
    assert booking_system.call(SystemCall(RELEASE, {"hold_id": hold_id})) == Answered({"answer": "released"})
    assert (holds(store), reservations(store)) == ([], [])
    booking_system.call(hold(2))
    assert [h[1] for h in holds(store)] == [1]


@pytest.mark.parametrize("tool", [BOOK, RELEASE])
def test_book_or_release_of_a_hold_the_store_lacks_raises(booking_system, tool):
    """Should raise on a booking or release of a hold the store does not have, rather than answer for it: the booking
    tools only book or release the hold they hold."""
    with pytest.raises(LookupError, match="H-9999"):
        booking_system.call(SystemCall(tool, {"hold_id": "H-9999"}))
