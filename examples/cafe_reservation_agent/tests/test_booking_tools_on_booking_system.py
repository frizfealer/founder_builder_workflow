"""The booking tools against the real booking system, with no model: each call they send is answered by
cafe_agent.booking_system on the test's own store, through the interface they call now (architecture notes, AD-4).
tests/test_booking_tools.py tests the same tools with scripted answers, which also force the answers the booking
system does not give yet: "taken", "hold expired" and no answer."""
from dataclasses import replace

from cafe_agent.booking_tools import SUCCEEDED, BookingTools, Terms
from test_booking_system import holds, reservations

TERMS = Terms(date="2026-11-21", time="19:00", party_size=8, name="Dana Lee")
CHANGED = replace(TERMS, party_size=4)


def run(gen, booking_system):
    """Run one tool call, each SystemCall it sends answered by the booking system: (the calls' answers, its Outcome)."""
    answers = []
    try:
        call = next(gen)
        while True:
            reply = booking_system.call(call)
            answers.append(reply.payload["answer"])
            call = gen.send(reply)
    except StopIteration as done:
        return answers, done.value


def held(booking_system):
    tools = BookingTools()
    tools.visitor_message()
    _, outcome = run(tools.hold(TERMS), booking_system)
    assert outcome.status == SUCCEEDED
    return tools


def test_hold_then_book_after_a_yes_books_the_table_in_the_store(booking_system, store):
    """Should hold the table, then, after the visitor's yes to its terms, book it with the booking system's
    confirmation id, which the store holds as a reservation."""
    tools = held(booking_system)
    assert (tools.held.hold_id, [h[0] for h in holds(store)]) == ("H-1001", ["H-1001"])
    tools.visitor_message()
    tools.record_yes(TERMS)
    answers, outcome = run(tools.book(), booking_system)
    assert (answers, outcome.status, outcome.confirmation_id) == (["booked"], SUCCEEDED, "SUN-4821")
    assert holds(store) == [] and [r[0] for r in reservations(store)] == ["SUN-4821"]


def test_release_after_a_withdrawal_leaves_nothing_in_the_store(booking_system, store):
    """Should release the held table when the visitor withdraws, leaving no hold and no reservation (R-07)."""
    tools = held(booking_system)
    tools.visitor_message()
    answers, outcome = run(tools.release(), booking_system)
    assert (answers, outcome.status, tools.held) == (["released"], SUCCEEDED, None)
    assert (holds(store), reservations(store)) == ([], [])


def test_change_releases_the_old_hold_then_holds_the_changed_table(booking_system, store):
    """Should release the old hold before it holds the changed table, so the store keeps only the changed one, on
    the smallest table that seats the changed party (R-04, R-06)."""
    tools = held(booking_system)
    tools.visitor_message()
    answers, outcome = run(tools.change(CHANGED), booking_system)
    assert (answers, outcome.status) == (["released", "held"], SUCCEEDED)
    assert [(h[0], h[1], h[4]) for h in holds(store)] == [(tools.held.hold_id, 3, 4)]
