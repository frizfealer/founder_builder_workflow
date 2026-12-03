"""The booking system on its throwaway Postgres, with no model: the store each test gets, hold, book and release
answered as claims.md C-01, C-03, C-04, C-05, C-14, C-15, C-18 and C-37 to C-39 say, the café's table list as data,
and no two holds or reservations of one table overlapping, even when two connections race (C-19, D8; architecture
notes, AD-3, AD-4)."""
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

import psycopg
import pytest

import throwaway_store
from cafe_agent import booking_system as booking_system_module
from cafe_agent.booking_system import BookingSystem
from cafe_agent.booking_tools import BOOK, HOLD, RELEASE, Answered, SystemCall
from conftest import NOW

DATE, TIME = "2026-11-21", "19:00"
START = datetime(2026, 11, 21, 19, 0)


def hold(party_size, name="Dana Lee", time=TIME, date=DATE, request_key=None):
    """A hold call, with a new request key unless one is given, as the booking tools send each hold (C-39)."""
    return SystemCall(HOLD, {"date": date, "time": time, "party_size": party_size, "name": name,
                             "request_key": request_key or uuid.uuid4().hex})


def rows(store, query):
    with psycopg.connect(store) as conn:
        return conn.execute(query).fetchall()


def holds(store):
    return rows(store, "SELECT hold_id, table_number, lower(sitting), upper(sitting), party_size, name, expires_at "
                       "FROM table_sitting WHERE confirmation_id IS NULL ORDER BY hold_id")


def reservations(store):
    return rows(store, "SELECT confirmation_id, table_number, lower(sitting), upper(sitting), party_size, name "
                       "FROM table_sitting WHERE confirmation_id IS NOT NULL ORDER BY confirmation_id")


def overlapping_pairs(store):
    """Every two holds or reservations of one table whose sittings overlap, by hold id: none, if D8 holds."""
    return rows(store, "SELECT a.hold_id, b.hold_id FROM table_sitting a JOIN table_sitting b "
                       "ON a.table_number = b.table_number AND a.sitting && b.sitting AND a.hold_id < b.hold_id")


def sittings(found):
    """The sittings of holds or reservations as (start, end) times of day, in order."""
    return sorted((r[2].strftime("%H:%M"), r[3].strftime("%H:%M")) for r in found)


# ---------------------------------------------------------------------- the throwaway Postgres


def test_store_starts_with_the_cafes_tables_and_no_holds_or_reservations(store):
    """Should give a test a store holding the café's tables, two for 2, two for 4 and one for 8, and no holds or
    reservations (C-14)."""
    assert rows(store, "SELECT number, seats FROM cafe_table ORDER BY number") == [(1, 2), (2, 2), (3, 4), (4, 4),
                                                                                  (5, 8)]
    assert (holds(store), reservations(store)) == ([], [])


def test_store_of_one_test_shares_nothing_with_another(postgres):
    """Should make each store anew, so a hold placed in one store is not in the next one, which again issues the
    first hold id."""
    with postgres.store() as first, postgres.store() as second:
        a, b = BookingSystem(first, clock=lambda: NOW), BookingSystem(second, clock=lambda: NOW)
        try:
            assert a.call(hold(2)).payload["hold_id"] == "H-1"
            assert holds(second) == []
            assert b.call(hold(2)).payload["hold_id"] == "H-1"
        finally:
            a.close()
            b.close()


def test_store_raises_each_failed_making_of_a_store_its_own_error(postgres, monkeypatch):
    """Should raise, on every store asked for whose making failed, the Postgres error it failed with, however many
    stores made ahead failed before it."""
    create_store = throwaway_store.create_store
    made = []

    def first_only(conninfo):  # the first store, made before the threads start, is made; every later one fails
        if made:
            with psycopg.connect(conninfo) as conn:
                conn.execute("SELECT * FROM no_such_table")
        made.append(conninfo)
        create_store(conninfo)

    monkeypatch.setattr(throwaway_store, "create_store", first_only)
    with throwaway_store.server_at(postgres.sockets) as child:
        with child.store():
            pass
        for _ in range(throwaway_store.AHEAD + 2):
            with pytest.raises(psycopg.errors.UndefinedTable), child.store():
                pass


def test_server_at_leaves_no_store_in_the_server_once_its_with_ends():
    """Should drop, once the `with` of server_at ends, every store it made on the server, the stores it made ahead
    too."""
    with throwaway_store.server() as parent:
        with throwaway_store.server_at(parent.sockets) as child, child.store():
            pass
        schemas = rows(parent.conninfo(throwaway_store.STORES),
                       "SELECT nspname FROM pg_namespace WHERE nspname LIKE 'store%'")
    assert schemas == []


def test_server_runs_in_a_temporary_folder_and_is_gone_at_the_end(server_temp):
    """Should start a server of its own in a temporary folder, listening only on a Unix socket in a folder of its own,
    and once its `with` ends, stop it and delete the folder."""
    # the temporary folder is this test's own, so a server another run starts or stops meanwhile is not counted
    with throwaway_store.server() as postgres:
        assert [p.name.startswith("cafe-postgres-") for p in server_temp.iterdir()] == [True]
        assert psycopg.connect(postgres.conninfo("postgres")).close() is None
    assert list(server_temp.iterdir()) == []
    with pytest.raises(psycopg.OperationalError):
        psycopg.connect(postgres.conninfo("postgres"), connect_timeout=2)


# ---------------------------------------------------------------------- hold, book and release


def test_hold_is_held_on_the_smallest_free_table_that_seats_the_party(booking_system, store):
    """Should answer "held" with a hold id, on the smallest table that seats the party and is free for the whole
    sitting, 90 minutes from the start time, with an expiry 10 minutes after the clock's time (C-01, C-03, C-15,
    C-18)."""
    assert booking_system.call(hold(3)) == Answered({"answer": "held", "hold_id": "H-1"})
    assert booking_system.call(hold(2)) == Answered({"answer": "held", "hold_id": "H-2"})
    assert booking_system.call(hold(2, name="Sam Ito")) == Answered({"answer": "held", "hold_id": "H-3"})
    assert booking_system.call(hold(8)) == Answered({"answer": "held", "hold_id": "H-4"})
    end, expiry = START + timedelta(minutes=90), NOW + timedelta(minutes=10)
    assert holds(store) == [("H-1", 3, START, end, 3, "Dana Lee", expiry),
                            ("H-2", 1, START, end, 2, "Dana Lee", expiry),
                            ("H-3", 2, START, end, 2, "Sam Ito", expiry),
                            ("H-4", 5, START, end, 8, "Dana Lee", expiry)]


def test_hold_goes_by_seats_whatever_the_order_of_the_table_numbers(booking_system, store):
    """Should give the smallest free table that seats the party, the lowest number among equal ones, when the café's
    tables are numbered and listed in another order than their seats, and answer "taken" once none is free (C-14,
    C-18)."""
    with psycopg.connect(store) as conn:  # the café changes its table list (C-14)
        conn.execute("DELETE FROM cafe_table")
        with conn.cursor() as cur:
            cur.executemany("INSERT INTO cafe_table (number, seats) VALUES (%s, %s)",
                            [(4, 4), (1, 8), (5, 2), (2, 4), (3, 2)])
    answers = [booking_system.call(hold(n)).payload["answer"] for n in (2, 2, 3, 4, 2, 2)]
    assert answers == ["held"] * 5 + ["taken"]
    assert [h[1] for h in holds(store)] == [3, 5, 2, 4, 1]


def test_hold_is_taken_when_its_sitting_overlaps_another_and_held_when_they_only_touch(booking_system, store):
    """Should answer "taken" for a hold whose sitting overlaps part of a hold or a reservation of the only table that
    seats the party, and "held" for one that starts as the other ends or ends as it starts (C-15, C-18, C-19)."""
    def answers(*times):
        return [booking_system.call(hold(8, time=t)).payload["answer"] for t in times]

    booking_system.call(SystemCall(BOOK, {"hold_id": booking_system.call(hold(8)).payload["hold_id"]}))
    # table 5 is booked from 19:00 to 20:30
    assert answers("20:00", "18:00", "20:30", "17:30") == ["taken", "taken", "held", "held"]
    # and now held from 17:30 to 19:00 and from 20:30 to 22:00
    assert answers("21:00", "17:00", "22:00", "16:00") == ["taken", "taken", "held", "held"]
    assert sittings(reservations(store)) == [("19:00", "20:30")]
    assert sittings(holds(store)) == [("16:00", "17:30"), ("17:30", "19:00"), ("20:30", "22:00"), ("22:00", "23:30")]
    assert {h[1] for h in holds(store)} == {5}  # all on the booked table, the only one that seats 8


def test_hold_is_taken_when_every_table_that_seats_the_party_has_an_overlapping_hold_or_booking(booking_system,
                                                                                               store):
    """Should answer "taken", holding nothing, for a hold when each table that seats the party has a booking or a
    live hold whose sitting overlaps its own, though a smaller table is free (C-18, C-19)."""
    booking_system.call(SystemCall(BOOK, {"hold_id": booking_system.call(hold(4)).payload["hold_id"]}))  # table 3
    booking_system.call(hold(4))  # table 4, held from 19:00
    booking_system.call(hold(8, time="18:30"))  # table 5, held from 18:30 to 20:00
    before = holds(store)
    assert booking_system.call(hold(4)) == Answered({"answer": "taken"})
    assert holds(store) == before
    assert booking_system.call(hold(2)).payload["answer"] == "held"


def test_hold_for_3_gets_a_table_for_4_while_one_is_free(booking_system, store):
    """Should hold a party of 3 on a table for 4 while one is free, then on the table for 8, the smallest that seats
    them once both tables for 4 are held, and answer "taken" when none is left, never on a table for 2 (C-18)."""
    answers = [booking_system.call(hold(3)).payload["answer"] for _ in range(4)]
    assert answers == ["held", "held", "held", "taken"]
    assert [h[1] for h in holds(store)] == [3, 4, 5]


def test_change_of_the_cafes_table_list_changes_which_table_a_hold_gets(booking_system, store):
    """Should hold on the café's tables as its list in the store stands, so a change of the list, with no change of
    code, changes which table a hold gets: here a new table for 3 is the smallest that seats a party of 3 (C-14)."""
    first = booking_system.call(hold(3)).payload["hold_id"]
    assert [h[1] for h in holds(store)] == [3]  # before the change, a table for 4
    booking_system.call(SystemCall(RELEASE, {"hold_id": first}))
    booking_system.set_tables([(1, 2), (2, 2), (3, 4), (4, 4), (5, 8), (6, 3)])
    booking_system.call(hold(3))
    assert rows(store, "SELECT number, seats FROM cafe_table ORDER BY number") == [(1, 2), (2, 2), (3, 4), (4, 4),
                                                                                  (5, 8), (6, 3)]
    assert [h[1] for h in holds(store)] == [6]


def test_change_of_the_table_list_keeps_a_table_with_a_hold_and_refuses_to_remove_one(booking_system, store):
    """Should give a table in the new list its new seats, keeping its hold, and refuse, changing nothing, a new list
    that leaves out a table a hold is for."""
    booking_system.call(hold(8))  # table 5
    booking_system.set_tables([(5, 10)])
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        booking_system.set_tables([(1, 2)])
    assert rows(store, "SELECT number, seats FROM cafe_table") == [(5, 10)]
    assert [h[1] for h in holds(store)] == [5]


def test_store_refuses_a_second_hold_or_reservation_of_a_table_whose_sitting_overlaps(booking_system, store):
    """Should refuse, in the store itself, a row that puts a hold on a table whose sitting overlaps a hold or a
    reservation of it, whatever program writes it (D8, C-19)."""
    held = booking_system.call(hold(8)).payload["hold_id"]
    booking_system.call(hold(8, time="21:00"))
    booking_system.call(SystemCall(BOOK, {"hold_id": held}))
    for time in ("20:00", "22:00"):  # overlaps the reservation, then the hold
        with pytest.raises(psycopg.errors.ExclusionViolation), psycopg.connect(store) as conn:
            conn.execute("INSERT INTO table_sitting (table_number, sitting, party_size, name, request_key, "
                         "expires_at) VALUES (5, tsrange(%s, %s), 2, 'Sam Ito', %s, now())",
                         (f"{DATE} {time}", f"{DATE} 23:59", uuid.uuid4().hex))


def test_hold_that_loses_the_race_for_its_table_gets_the_next_smallest_one(booking_system, store):
    """Should hold on the next smallest table that seats the party when another connection takes the table the hold
    chose between the hold's read of the store and its insert (D8)."""
    with psycopg.connect(store) as other, psycopg.connect(store, autocommit=True) as watcher, \
            ThreadPoolExecutor(1) as pool:
        # another conversation's hold of table 3, not yet committed: the hold reads table 3 as free and chooses it
        other.execute("INSERT INTO table_sitting (table_number, sitting, party_size, name, request_key, expires_at) "
                      "VALUES (3, tsrange(%s, %s), 4, 'Sam Ito', 'k-other', now())",
                      (START, START + timedelta(minutes=90)))
        answer = pool.submit(booking_system.call, hold(4))
        # the hold's insert of table 3 waits on the exclusion constraint for the other conversation to end
        while not answer.done() and not watcher.execute(
                "SELECT 1 FROM pg_stat_activity WHERE wait_event_type = 'Lock' "
                "AND query LIKE '%INSERT INTO table_sitting%'").fetchone():
            pass
        other.commit()
        # H-1 is the other conversation's, H-2 the insert the constraint refused, H-3 the hold that retried
        assert answer.result() == Answered({"answer": "held", "hold_id": "H-3"})
    assert [(h[0], h[1]) for h in holds(store)] == [("H-1", 3), ("H-3", 4)]


def test_hold_fails_rather_than_retry_forever_a_table_it_can_never_get(booking_system, monkeypatch):
    """Should raise, rather than retry forever, when the hold's check that a table is free passes over a row the
    exclusion constraint counts, so every try chooses a table the constraint refuses."""
    booking_system.call(hold(8))  # table 5, the only one that seats 8
    monkeypatch.setattr(booking_system_module, "HOLD_SQL", booking_system_module.HOLD_SQL.replace(
        "WHERE s.table_number = t.number", "WHERE s.table_number = t.number AND false"))
    with pytest.raises(RuntimeError, match="lost 10 races in a row"):
        booking_system.call(hold(8))


@pytest.mark.parametrize("party_size, tables", [(4, [3, 4]), (8, [5])])
def test_two_conversations_holding_at_the_same_moment_never_share_a_table(store, party_size, tables):
    """Should never leave two holds of one table whose sittings overlap when two connections place a hold for the
    same date, time and party at the same moment, 50 times over: the second gets another table that seats the
    party, or "taken" when there is none (D8, AD-3)."""
    systems = [BookingSystem(store, clock=lambda: NOW) for _ in range(2)]
    together = threading.Barrier(2)

    def place(system, date):
        together.wait()
        return system.call(hold(party_size, date=date)).payload["answer"]

    dates = [(START.date() + timedelta(days=day)).isoformat() for day in range(50)]
    try:
        with ThreadPoolExecutor(2) as pool:
            answers = [sorted(pool.map(place, systems, [date, date])) for date in dates]
    finally:
        for system in systems:
            system.close()
    assert overlapping_pairs(store) == []
    # a hold id the store issued that no row has is an insert the constraint refused: at least one round collided,
    # so the retry ran (about 48 rounds in 50 do on the machine this was written on)
    issued = rows(store, "SELECT last_value FROM hold_number")[0][0]
    assert issued > len(rows(store, "SELECT FROM table_sitting")),"no round of the race collided, so this run did not test the retry"
    held = {d: sorted(n for n, start in rows(store, "SELECT table_number, lower(sitting) FROM table_sitting")
                      if start.date().isoformat() == d) for d in dates}
    assert answers == [sorted(["held"] * len(tables) + ["taken"] * (2 - len(tables)))] * 50
    assert list(held.values()) == [tables] * 50


def test_book_of_the_hold_is_booked_with_a_confirmation_id(booking_system, store):
    """Should answer a booking of the hold "booked" with a confirmation id, and keep the hold's table and sitting as
    a reservation in its place (C-04)."""
    hold_id = booking_system.call(hold(4)).payload["hold_id"]
    assert booking_system.call(SystemCall(BOOK, {"hold_id": hold_id})) == Answered(
        {"answer": "booked", "confirmation_id": "SUN-1"})
    assert holds(store) == []
    assert reservations(store) == [("SUN-1", 3, START, START + timedelta(minutes=90), 4, "Dana Lee")]


def test_release_of_the_hold_is_released_and_frees_its_table(booking_system, store):
    """Should answer a release of the hold "released" and delete it, booking nothing, so its table is the one the
    next hold for the party gets (C-05)."""
    hold_id = booking_system.call(hold(2)).payload["hold_id"]
    assert booking_system.call(SystemCall(RELEASE, {"hold_id": hold_id})) == Answered({"answer": "released"})
    assert (holds(store), reservations(store)) == ([], [])
    booking_system.call(hold(2))
    assert [h[1] for h in holds(store)] == [1]


def test_book_of_a_hold_booked_already_is_booked_with_the_same_confirmation_id_and_books_nothing_more(booking_system,
                                                                                                     store):
    """Should answer a booking of a hold that is already a reservation, as a booking call sent once more after the
    first booked it, "booked" with that reservation's confirmation id, so one hold booked twice is one reservation
    (C-37, AD-5)."""
    hold_id = booking_system.call(hold(4)).payload["hold_id"]
    booked = Answered({"answer": "booked", "confirmation_id": "SUN-1"})
    assert [booking_system.call(SystemCall(BOOK, {"hold_id": hold_id})) for _ in range(2)] == [booked, booked]
    assert holds(store) == []
    assert reservations(store) == [("SUN-1", 3, START, START + timedelta(minutes=90), 4, "Dana Lee")]


def test_release_of_a_hold_released_already_is_released_and_the_table_stays_free(booking_system, store):
    """Should answer a release of a hold already released, as a release call sent once more after the first released
    it, "released", with no hold left and its table free for the next hold (C-38, AD-5)."""
    hold_id = booking_system.call(hold(2)).payload["hold_id"]
    released = Answered({"answer": "released"})
    assert [booking_system.call(SystemCall(RELEASE, {"hold_id": hold_id})) for _ in range(2)] == [released, released]
    assert (holds(store), reservations(store)) == ([], [])
    booking_system.call(hold(2))
    assert [h[1] for h in holds(store)] == [1]


def test_hold_sent_twice_with_one_request_key_is_held_once_with_the_same_hold(booking_system, store):
    """Should store a hold's request key with it, and answer a hold call whose key the store has, as a hold call sent
    once more after the first held the table, "held" with that same hold, placing no second hold: so the café's one
    table for 8 is not answered "taken" for the visitor whose first send took it (C-39, AD-5)."""
    call = hold(8, request_key="key-1")
    held = Answered({"answer": "held", "hold_id": "H-1"})
    assert [booking_system.call(call) for _ in range(2)] == [held, held]
    assert [h[0] for h in holds(store)] == ["H-1"]
    assert rows(store, "SELECT hold_id, request_key FROM table_sitting") == [("H-1", "key-1")]
    assert booking_system.call(hold(8)) == Answered({"answer": "taken"})  # a new key is a new hold


def test_hold_sent_again_with_its_request_key_after_the_booking_is_the_same_hold_and_books_nothing_more(
        booking_system, store, clock):
    """Should answer a hold call whose key placed a hold that is now a reservation "held" with that hold, as the first
    send left it, also once the start is by then outside the allowed window, and place nothing (C-39)."""
    call = hold(2, request_key="key-1")
    hold_id = booking_system.call(call).payload["hold_id"]
    booking_system.call(SystemCall(BOOK, {"hold_id": hold_id}))
    clock.move_on(timedelta(days=61))
    assert booking_system.call(call) == Answered({"answer": "held", "hold_id": hold_id})
    assert (holds(store), [r[0] for r in reservations(store)]) == ([], ["SUN-1"])


@pytest.mark.parametrize("other", [{"date": "2026-11-22"}, {"time": "20:00"}, {"party_size": 4}, {"name": "Sam Ito"}])
def test_hold_with_a_request_key_the_store_has_and_other_terms_is_rejected_as_an_input_error(booking_system, store,
                                                                                            other):
    """Should reject a hold call whose request key the store has, sent with other terms than the hold it placed, as
    an input error, raising ValueError, and store nothing: a safety net, since the booking tools send a new key for
    each hold they ask for (C-39; AD-3, AD-5)."""
    first = hold(2, request_key="key-1")
    booking_system.call(first)
    with pytest.raises(ValueError, match="request key key-1 placed hold H-1 for other terms"):
        booking_system.call(SystemCall(HOLD, first.args | other))
    assert [(h[0], h[4], h[5]) for h in holds(store)] == [("H-1", 2, "Dana Lee")]


@pytest.mark.parametrize("time", ["19:15", "19:45", "19:01"])
def test_hold_at_a_time_in_between_is_rejected_as_an_input_error_and_stores_nothing(booking_system, store, time):
    """Should reject a hold whose start time is neither on the hour nor on the half hour as an input error, raising
    ValueError, so it is answered neither "held" nor "taken" nor left with no answer, and store no hold or
    reservation; a safety net, since the booking tools refuse such a hold before calling (C-16; AD-3). A hold on the
    hour or the half hour is held as before."""
    with pytest.raises(ValueError, match=f"{time} is not on the hour or the half hour"):
        booking_system.call(hold(8, time=time))
    assert (holds(store), reservations(store)) == ([], [])
    assert [booking_system.call(hold(2, time=t)).payload["answer"] for t in ("19:00", "19:30")] == ["held", "held"]


# The test's clock starts at conftest.NOW, 12:00 UTC: 07:00 on 2026-11-20 on the café's clock (America/New_York).
@pytest.mark.parametrize("minutes_on, date, time", [(0, "2026-11-20", "06:30"), (1, "2026-11-20", "07:30"),
                                                    (0, "2027-01-19", "07:30")],
                         ids=["already past", "29 minutes away", "60 days and 30 minutes away"])
def test_hold_outside_the_allowed_window_is_rejected_as_an_input_error_and_stores_nothing(booking_system, store, clock,
                                                                                        minutes_on, date, time):
    """Should reject a hold whose start is already past, less than 30 minutes away or more than 60 days away on the
    café's clock as an input error, raising ValueError, so it is answered neither "held" nor "taken" nor left with no
    answer, and store no hold or reservation; so the window does not rest on the booking tools alone (R-14; AD-3)."""
    clock.move_on(timedelta(minutes=minutes_on))
    with pytest.raises(ValueError, match="at least 30 minutes and at most 60 days from now"):
        booking_system.call(hold(2, date=date, time=time))
    assert (holds(store), reservations(store)) == ([], [])


@pytest.mark.parametrize("date, time", [("2026-11-20", "07:30"), ("2027-01-19", "07:00")],
                         ids=["exactly 30 minutes away", "exactly 60 days away"])
def test_hold_exactly_30_minutes_or_exactly_60_days_away_is_held(booking_system, date, time):
    """Should hold a table whose start is exactly 30 minutes or exactly 60 days after now on the café's clock: both
    limits are inside the window (R-14)."""
    assert booking_system.call(hold(2, date=date, time=time)).payload["answer"] == "held"


# ---------------------------------------------------------------------- a hold lapses on the clock


def test_book_after_the_clock_passes_the_holds_10_minutes_is_hold_expired_and_books_nothing(booking_system, store,
                                                                                            clock):
    """Should answer a booking "hold expired", book nothing and remove the hold, once the clock has reached the hold's
    expiry, 10 minutes after it was placed; and book a hold whose expiry the clock has not reached (C-03, C-04)."""
    expiring, live = (booking_system.call(hold(2)).payload["hold_id"] for _ in range(2))
    clock.move_on(timedelta(minutes=9, seconds=59))
    assert booking_system.call(SystemCall(BOOK, {"hold_id": live})).payload["answer"] == "booked"
    clock.move_on(timedelta(seconds=1))
    assert booking_system.call(SystemCall(BOOK, {"hold_id": expiring})) == Answered({"answer": "hold expired"})
    assert holds(store) == []
    assert [r[0] for r in reservations(store)] == ["SUN-1"]


def test_hold_on_a_table_whose_only_overlapping_hold_expired_gets_it_and_the_expired_hold_is_gone(booking_system,
                                                                                                store, clock):
    """Should hold the table whose only hold of an overlapping sitting has expired, deleting the expired hold, and
    leave the holds that have not expired, the reservations and the expired holds of sittings that do not overlap
    (C-03, C-19; AD-3)."""
    booking_system.call(hold(8))  # H-1, table 5, 19:00 to 20:30
    booking_system.call(hold(8, time="21:00"))  # H-2, table 5, 21:00 to 22:30
    booking_system.call(SystemCall(BOOK, {"hold_id": booking_system.call(hold(4)).payload["hold_id"]}))  # table 3
    clock.move_on(timedelta(minutes=10))  # H-1 and H-2 have expired
    booking_system.call(hold(4, time="19:30"))  # H-4, table 4, 19:30 to 21:00: it lapses H-1, whose sitting overlaps
    # 19:30 to 21:00 overlaps H-4, which has not expired, and the reservation, and only touches H-2, which stays
    assert booking_system.call(hold(8, name="Sam Ito", time="19:30")) == Answered({"answer": "held", "hold_id": "H-5"})
    assert [(h[0], h[1], h[5]) for h in holds(store)] == [("H-2", 5, "Dana Lee"), ("H-4", 4, "Dana Lee"),
                                                         ("H-5", 5, "Sam Ito")]
    assert [r[1] for r in reservations(store)] == [3]


def test_hold_deletes_the_expired_hold_and_places_its_own_in_one_transaction(booking_system, store, clock,
                                                                             monkeypatch):
    """Should delete the expired holds and place the new hold in one transaction, so a hold that fails after the
    deletion leaves the expired hold in the store."""
    booking_system.call(hold(8))
    clock.move_on(timedelta(minutes=10))
    monkeypatch.setattr(booking_system_module, "HOLD_SQL", "SELECT 1 / 0")
    with pytest.raises(psycopg.errors.DivisionByZero):
        booking_system.call(hold(8, name="Sam Ito"))
    assert [h[0] for h in holds(store)] == ["H-1"]


@pytest.mark.parametrize("tool, answer", [(BOOK, "hold expired"), (RELEASE, "released")])
def test_book_or_release_of_an_expired_hold_another_hold_deleted_answers_for_it(booking_system, store, clock, tool,
                                                                                 answer):
    """Should answer a booking of a hold that expired and was deleted when another conversation held its table
    "hold expired", and a release of it "released", as a hold that expired in place is answered, not raise as for a
    hold the store never had (C-04, C-05)."""
    expired = booking_system.call(hold(8)).payload["hold_id"]
    clock.move_on(timedelta(minutes=10))
    booking_system.call(hold(8, name="Sam Ito"))
    assert booking_system.call(SystemCall(tool, {"hold_id": expired})) == Answered({"answer": answer})
    assert [h[5] for h in holds(store)] == ["Sam Ito"]
    assert reservations(store) == []


def test_release_of_an_expired_hold_is_released_and_frees_its_table(booking_system, store, clock):
    """Should answer a release of a hold that expired, still in the store, "released" and delete it (C-05)."""
    hold_id = booking_system.call(hold(8)).payload["hold_id"]
    clock.move_on(timedelta(minutes=10))
    assert booking_system.call(SystemCall(RELEASE, {"hold_id": hold_id})) == Answered({"answer": "released"})
    assert holds(store) == []


@pytest.mark.parametrize("tool", [BOOK, RELEASE])
def test_book_or_release_of_a_hold_the_store_lacks_raises(booking_system, tool):
    """Should raise on a booking or release of a hold the store does not have, rather than answer for it: the booking
    tools only book or release the hold they hold."""
    with pytest.raises(LookupError, match="H-9999"):
        booking_system.call(SystemCall(tool, {"hold_id": "H-9999"}))
