"""The booking tools on the booking system when its database fails, with no model (architecture notes, D9, AD-7):
each failure is forced on the real Postgres server of the test's own store, not by the switch of AD-4. The server
ends a connection, as pg_terminate_backend does, before a call or between a call's first send and its repeat; or
another connection holds a lock that a call's statement waits on past the booking system's time limit. Each test
shows the call answered as no answer, the repeat's answer (AD-5), and the next call answered, on a connection that
replaced a failed one. A call that did its work and lost its answer stays the switch's to force
(tests/test_booking_tools_on_booking_system.py, task 181)."""
import socket
import threading
import time
from contextlib import contextmanager
from datetime import timedelta

import psycopg
import pytest
from psycopg.conninfo import make_conninfo

from cafe_agent import booking_system as booking_system_module
from cafe_agent.booking_system import STATEMENT_TIME_LIMIT, BookingSystem
from cafe_agent.booking_tools import (BOOKING_NO_ANSWER, REFUSED, SUCCEEDED, UNKNOWN, WITHDRAWAL_NO_ANSWER,
                                      BookingTools, Unanswered)
from test_booking_system import hold, holds, reservations
from test_booking_tools import drive
from test_booking_tools_on_booking_system import TERMS, said_yes

SHORT_LIMIT = timedelta(milliseconds=300)  # the time limit of a test that waits it out more than once
# How long the lock holder keeps a lock it was not told to let go of, so a call that waits on it with no time limit
# of its own is answered, and fails its test, rather than wait forever
LOCK_KEPT_AT_MOST = "10s"


@pytest.fixture
def conversations(store, clock):
    """Each conversation's own booking system, as the agent service gives each turn a connection of its own
    (serve.py): conversations(name) is that conversation's, its connection named so on the server, which can then
    end that connection alone."""
    made = {}

    def of(name):
        if name not in made:
            made[name] = BookingSystem(make_conninfo(store, application_name=name), clock=clock)
        return made[name]

    yield of
    for system in made.values():
        system.close()


def connection_to(store, name):
    """A connection to the store that is none of the booking systems', named so on the server."""
    return psycopg.connect(make_conninfo(store, application_name=name), autocommit=True)


def end_connection(store, conversation):
    """The server ends the connection of that conversation's booking system, as a hosted Postgres that drops a
    connection does; returns once the connection is gone."""
    with connection_to(store, "ender") as conn:
        ended = conn.execute("SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE application_name = %s",
                             (conversation,)).fetchall()
        assert ended == [(True,)], f"{conversation} had no connection for the server to end"
        deadline = time.monotonic() + 5
        while conn.execute("SELECT 1 FROM pg_stat_activity WHERE application_name = %s", (conversation,)).fetchone():
            assert time.monotonic() < deadline, f"the server has not ended {conversation}'s connection"
            time.sleep(0.01)


@contextmanager
def row_locked(store, hold_id):
    """Another connection locks the row of the hold in a transaction it keeps open, as a first booking of a hold
    keeps a second one waiting (cafe_agent.booking_system SITTING_SQL); yields what lets go of the lock."""
    with connection_to(store, "lock holder") as conn:
        conn.execute(f"SET idle_in_transaction_session_timeout = '{LOCK_KEPT_AT_MOST}'")
        conn.execute("BEGIN")
        conn.execute("SELECT 1 FROM table_sitting WHERE hold_id = %s FOR UPDATE", (hold_id,))
        yield lambda: conn.execute("ROLLBACK")


def run(gen, booking_system, *before_each):
    """Run one tool call, each SystemCall it sends answered by the booking system once the next of before_each, if
    any, is done: (the answers, None for one that got no answer; its Outcome; the seconds the tool call took)."""
    actions = list(before_each)

    def reply(call):
        if actions:
            actions.pop(0)()
        return booking_system.call(call)

    started = time.monotonic()
    exchanged, outcome = drive(gen, reply)
    assert not actions, "the tool call sent fewer calls than the test has actions for"
    return [getattr(r, "payload", {}).get("answer") for _, r in exchanged], outcome, time.monotonic() - started


def nothing():
    pass


def held(booking_system, clock):
    """A conversation's booking tools with TERMS held, H-1 on a fresh store."""
    tools = BookingTools(clock)
    tools.visitor_message()
    answers, outcome, _ = run(tools.hold(TERMS), booking_system)
    assert (answers, outcome.status, tools.held.hold_id) == (["held"], SUCCEEDED, "H-1")
    return tools


# Each call, as the tools of a conversation that holds TERMS send it after the visitor asks for it: (the tool call,
# its answer, what the store then holds, as (hold ids, confirmation ids)), and the record the conversation keeps when
# the call and its repeat both got no answer (R-16)
def a_hold(tools, booking_system):
    tools.visitor_message()
    assert run(tools.release(), booking_system)[0] == ["released"]  # let go of, so the table may be held again
    return tools.hold(TERMS), "held", (["H-2"], [])


def a_booking(tools, booking_system):
    return said_yes(tools).book(), "booked", ([], ["SUN-1"])


def a_release(tools, booking_system):
    tools.visitor_message()
    return tools.release(), "released", ([], [])


NO_ANSWER_OF = {a_booking: BOOKING_NO_ANSWER, a_release: WITHDRAWAL_NO_ANSWER}


def store_state(store):
    return [h[0] for h in holds(store)], [r[0] for r in reservations(store)]


def another_table(booking_system):
    """The answer to a hold call of another table, as the next call a booking system gets."""
    return booking_system.call(hold(4, name="Sam Ito")).payload["answer"]


@pytest.mark.parametrize("request_of", [a_hold, a_booking, a_release], ids=["hold", "booking", "release"])
def test_call_whose_connection_the_server_ended_before_it_gets_no_answer_and_its_repeat_is_answered(
        conversations, store, clock, request_of):
    """Should answer a hold, booking or release call whose connection the server ended before it as a call that got
    no answer, so the booking tools send it once more, on a connection that replaced the ended one, and give its answer
    as the call's; the conversation's next call is answered, and another conversation's call meets no failure (D9,
    AD-5, AD-7)."""
    system = conversations("conversation 1")
    tools = held(system, clock)
    call, answer, in_store = request_of(tools, system)
    end_connection(store, "conversation 1")
    answers, outcome, _ = run(call, system)
    assert (answers, outcome.status) == ([None, answer], SUCCEEDED)
    assert store_state(store) == in_store
    assert another_table(system) == "held"
    assert conversations("conversation 2").call(hold(2, name="Ann Ek")).payload["answer"] == "held"


def test_booking_whose_statement_a_lock_keeps_past_the_time_limit_gets_no_answer_and_its_repeat_is_answered(
        conversations, store, clock):
    """Should answer a booking call whose statement waits on a lock another connection holds until the booking
    system's time limit, STATEMENT_TIME_LIMIT, ends it, as a call that got no answer and did nothing, so the booking
    tools send it once more; once the lock is let go, the repeat books the table and its answer is the call's, and the
    conversation's next call is answered (D9, AD-5, AD-7)."""
    system = conversations("conversation 1")
    tools = held(system, clock)
    call, answer, in_store = a_booking(tools, system)
    with row_locked(store, "H-1") as let_go:
        answers, outcome, took = run(call, system, nothing, let_go)
    assert (answers, outcome.status, outcome.confirmation_id) == ([None, answer], SUCCEEDED, "SUN-1")
    assert took >= STATEMENT_TIME_LIMIT.total_seconds()
    assert store_state(store) == in_store
    assert another_table(system) == "held"


@pytest.fixture
def short_limit(monkeypatch):
    """A time limit of SHORT_LIMIT for each connection a booking system makes, so a test that waits it out twice is
    quick."""
    monkeypatch.setattr(booking_system_module, "STATEMENT_TIME_LIMIT", SHORT_LIMIT)


@pytest.mark.parametrize("request_of", [a_booking, a_release], ids=["booking", "release"])
def test_call_whose_statement_and_repeat_a_lock_keeps_past_the_time_limit_is_unknown_and_r16_follows(
        conversations, store, clock, short_limit, request_of):
    """Should answer a booking or release call whose statement and whose repeat's both wait on a lock past the time
    limit as a call that got no answer twice: the booking tools report it as unknown, though it did nothing, and refuse
    every further call with what R-16 says is not done or not known; once the lock is let go, the booking system
    answers its next call (D9, AD-7)."""
    system = conversations("conversation 1")
    tools = held(system, clock)
    call, _, _ = request_of(tools, system)
    with row_locked(store, "H-1") as let_go:
        answers, outcome, _ = run(call, system)
        let_go()
    assert (answers, outcome.status) == ([None, None], UNKNOWN)
    assert store_state(store) == (["H-1"], [])
    tools.visitor_message()
    answers, refused, _ = run(tools.hold(TERMS), system)
    assert (answers, refused.status) == ([], REFUSED) and NO_ANSWER_OF[request_of].status in refused.meaning
    assert another_table(system) == "held"


def test_booking_whose_connection_the_server_ended_between_its_first_send_and_its_repeat_is_unknown(
        conversations, store, clock, short_limit):
    """Should answer a booking call whose first send waits on a lock past the time limit, and whose connection the
    server ends before the repeat, as a call that got no answer twice: the repeat meets the ended connection, the
    booking tools report the call as unknown and refuse every further call (R-16), and the booking system answers its
    next call, on a connection that replaced the ended one (D9, AD-7)."""
    system = conversations("conversation 1")
    tools = held(system, clock)
    call, _, _ = a_booking(tools, system)
    with row_locked(store, "H-1") as let_go:
        def end_it_and_let_go():
            end_connection(store, "conversation 1")
            let_go()

        answers, outcome, _ = run(call, system, nothing, end_it_and_let_go)
    assert (answers, outcome.status) == ([None, None], UNKNOWN)
    assert store_state(store) == (["H-1"], [])
    tools.visitor_message()
    answers, refused, _ = run(tools.book(), system)
    assert (answers, refused.status) == ([], REFUSED)
    assert another_table(system) == "held"


def test_booking_system_whose_database_cannot_be_reached_answers_each_call_as_no_answer(clock):
    """Should answer each call as one that got no answer when no connection to the database can be made, as when the
    server is down, rather than raise, also the first call, since it connects at its first call (D9, AD-7)."""
    system = BookingSystem("host=/no-such-folder port=5432 user=postgres dbname=none", clock=clock)  # no server
    try:
        tools = BookingTools(clock)
        tools.visitor_message()
        answers, outcome, _ = run(tools.hold(TERMS), system)
        assert (answers, outcome.status) == ([None, None], UNKNOWN)
    finally:
        system.close()


TEST_CONNECT_LIMIT = 2  # seconds: the shortest connect_timeout libpq and psycopg keep
# How long the silent host below keeps a connection waiting before it lets it fail, longer than TEST_CONNECT_LIMIT,
# so that with no limit of its own a call fails its test, rather than wait psycopg's default of 130 s
SILENT_AT_MOST = 6


@contextmanager
def silent_host():
    """A port of 127.0.0.1 whose host takes a connection and never answers it, as a server's host that cannot be
    reached keeps a connection waiting; yields the port. SILENT_AT_MOST seconds after it starts, it closes, which ends
    each connection still waiting."""
    listener = socket.create_server(("127.0.0.1", 0))  # never accepts: the kernel takes connections into its backlog
    closer = threading.Timer(SILENT_AT_MOST, listener.close)
    closer.start()
    try:
        yield listener.getsockname()[1]
    finally:
        closer.cancel()
        listener.close()


def test_call_whose_connection_the_host_never_answers_gets_no_answer_once_the_connect_time_limit_passes(
        clock, monkeypatch):
    """Should answer a call as one that got no answer once making its connection has taken CONNECT_TIME_LIMIT, when
    the database's host takes the connection and never answers, rather than keep the turn waiting on the network's own
    timeout (D9, AD-7)."""
    monkeypatch.setattr(booking_system_module, "CONNECT_TIME_LIMIT", TEST_CONNECT_LIMIT)
    with silent_host() as port:
        system = BookingSystem(f"host=127.0.0.1 port={port} user=postgres dbname=none", clock=clock)
        started = time.monotonic()
        reply = system.call(hold(4))
        took = time.monotonic() - started
    assert reply == Unanswered()
    assert TEST_CONNECT_LIMIT <= took < TEST_CONNECT_LIMIT + 1
