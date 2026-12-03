"""The booking tools against the real booking system, with no model: each call they send is answered by
cafe_agent.booking_system on the test's own store, through the interface they call now (architecture notes, AD-4),
or gets no answer when the test's switch withholds it (throwaway_store.withhold). tests/test_booking_tools.py tests
the same tools on the booking system too, call by call."""
from dataclasses import replace

import pytest

import throwaway_store
from cafe_agent.booking_system import HOLD_LIFETIME
from cafe_agent.booking_tools import BOOK, FAILED, HOLD, RELEASE, SUCCEEDED, UNKNOWN, Answered, BookingTools, Terms
from test_booking_system import holds, reservations
from test_booking_tools import drive

TERMS = Terms(date="2026-11-21", time="19:00", party_size=8, name="Dana Lee")
CHANGED = replace(TERMS, party_size=4)


def run(gen, booking_system, withheld=None):
    """Run one tool call, each SystemCall it sends answered by the booking system, except that each call of the tool
    `withheld` names, if any, gets no answer: (tool, did_work), as throwaway_store.withhold takes it. Returns (the
    calls' answers, None for one that got no answer; its Outcome)."""
    def reply(call):
        if withheld and call.tool == withheld[0]:
            return throwaway_store.withhold(booking_system, call, withheld[1])
        return booking_system.call(call)

    exchanged, outcome = drive(gen, reply)
    return [r.payload["answer"] if isinstance(r, Answered) else None for _, r in exchanged], outcome


def held(booking_system, clock):
    tools = BookingTools(clock)
    tools.visitor_message()
    _, outcome = run(tools.hold(TERMS), booking_system)
    assert outcome.status == SUCCEEDED
    return tools


def said_yes(tools):
    tools.visitor_message()
    tools.record_yes(TERMS)
    return tools


def test_hold_then_book_after_a_yes_books_the_table_in_the_store(booking_system, store, clock):
    """Should hold the table, then, after the visitor's yes to its terms, book it with the booking system's
    confirmation id, which the store holds as a reservation."""
    tools = held(booking_system, clock)
    assert (tools.held.hold_id, [h[0] for h in holds(store)]) == ("H-1", ["H-1"])
    answers, outcome = run(said_yes(tools).book(), booking_system)
    assert (answers, outcome.status, outcome.confirmation_id) == (["booked"], SUCCEEDED, "SUN-1")
    assert holds(store) == [] and [r[0] for r in reservations(store)] == ["SUN-1"]


def test_release_after_a_withdrawal_leaves_nothing_in_the_store(booking_system, store, clock):
    """Should release the held table when the visitor withdraws, leaving no hold and no reservation (R-07)."""
    tools = held(booking_system, clock)
    tools.visitor_message()
    answers, outcome = run(tools.release(), booking_system)
    assert (answers, outcome.status, tools.held) == (["released"], SUCCEEDED, None)
    assert (holds(store), reservations(store)) == ([], [])


def test_change_releases_the_old_hold_then_holds_the_changed_table(booking_system, store, clock):
    """Should release the old hold before it holds the changed table, so the store keeps only the changed one, on
    the smallest table that seats the changed party (R-04, R-06)."""
    tools = held(booking_system, clock)
    tools.visitor_message()
    answers, outcome = run(tools.change(CHANGED), booking_system)
    assert (answers, outcome.status) == (["released", "held"], SUCCEEDED)
    assert [(h[0], h[1], h[4]) for h in holds(store)] == [(tools.held.hold_id, 3, 4)]


def test_book_after_the_hold_expired_is_hold_expired_from_the_booking_system(booking_system, store, clock):
    """Should tell the agent the hold expired and nothing is booked or held, from the booking system's own "hold
    expired" once the clock has passed the hold's 10 minutes, and hold the table again (C-03, R-10)."""
    tools = said_yes(held(booking_system, clock))
    clock.move_on(HOLD_LIFETIME)
    answers, outcome = run(tools.book(), booking_system)
    assert (answers, outcome.status, tools.held) == (["hold expired"], FAILED, None)
    assert (holds(store), reservations(store)) == ([], [])
    answers, outcome = run(tools.hold(TERMS), booking_system)
    assert (answers, outcome.status) == (["held"], SUCCEEDED)
    assert [h[0] for h in holds(store)] == [tools.held.hold_id]


def store_state(store):
    """The holds and reservations in the store, by hold id or confirmation id."""
    return [h[0] for h in holds(store)], [r[0] for r in reservations(store)]


@pytest.mark.parametrize("did_work, in_store", [(True, (["H-1"], [])), (False, ([], []))])
def test_hold_whose_answer_is_withheld_is_unknown_and_the_store_shows_whether_it_held(booking_system, store,
                                                                                     clock, did_work, in_store):
    """Should give the booking tools no answer for a withheld hold, when sent and when sent once more with the same
    request key, which they report as unknown, holding nothing in their record and never sending again, while the
    store holds the one table only when the call did its work (C-02, C-39, R-11)."""
    tools = BookingTools(clock)
    tools.visitor_message()
    answers, outcome = run(tools.hold(TERMS), booking_system, withheld=(HOLD, did_work))
    assert (answers, outcome.status, tools.held) == ([None, None], UNKNOWN, None)
    assert store_state(store) == in_store
    assert run(tools.hold(TERMS), booking_system)[0] == []


@pytest.mark.parametrize("did_work, in_store", [(True, ([], ["SUN-1"])), (False, (["H-1"], []))])
def test_booking_whose_answer_is_withheld_is_unknown_and_the_store_shows_whether_it_booked(booking_system, store,
                                                                                          clock, did_work, in_store):
    """Should give the booking tools no answer for a withheld booking, when sent and when sent once more, which they
    report as unknown and never send again, while the store holds the one reservation only when the call did its work
    (C-04, C-37, R-11)."""
    tools = said_yes(held(booking_system, clock))
    answers, outcome = run(tools.book(), booking_system, withheld=(BOOK, did_work))
    assert (answers, outcome.status) == ([None, None], UNKNOWN)
    assert store_state(store) == in_store
    assert run(tools.book(), booking_system)[0] == []


@pytest.mark.parametrize("did_work, in_store", [(True, ([], [])), (False, (["H-1"], []))])
def test_release_whose_answer_is_withheld_is_unknown_and_the_store_shows_whether_it_released(booking_system, store,
                                                                                            clock, did_work, in_store):
    """Should give the booking tools no answer for a withheld release, when sent and when sent once more, which they
    report as unknown and after which they hold nothing again, while the store keeps the hold only when the call did
    not do its work (C-05, C-38, D2)."""
    tools = held(booking_system, clock)
    tools.visitor_message()
    answers, outcome = run(tools.release(), booking_system, withheld=(RELEASE, did_work))
    assert (answers, outcome.status) == ([None, None], UNKNOWN)
    assert store_state(store) == in_store
    assert run(tools.hold(TERMS), booking_system)[0] == []
