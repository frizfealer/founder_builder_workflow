"""The café's own booking system (examples/cafe_reservation_agent/cafe_agent/booking_system.py) behind the harness's
test-control interface: what every scenario run calls (architecture notes, AD-4; DECISIONS.md, "What a product's tests
run against").

The agent reaches it through `call`, and gets result events, each with the café's clock when it was answered ('now');
every answer, and every id in it, comes from the booking
system itself, on a store of the run's own: a hold id and a confirmation id are the ones the booking system issued,
which a fresh store numbers from 1 (H-1, SUN-1). The harness decides nothing a booking system decides: not whether a
table is free, not when a hold lapses, not which id a hold or a booking gets. Of the test-control interface it has
`start` and `force_next`:
- `start` with the table free leaves the store as it starts, the café's tables and no holds or reservations. With
  the table taken, the café has one table, its table for 8, and another visitor has booked it for the scenario's
  sitting (the data file's date and time);
- `force_next` forces no answer of its own. A World line that says what a call answers is checked against the booking
  system's answer, and the run fails when they differ. The call meets the café as the World has it then:
  - a hold the World says is "taken": just before the hold reaches the booking system, another visitor books every
    table still free that seats the party for that sitting, so the booking system answers "taken" from its own
    tables and reservations. A table can be taken in the middle of a scenario (SC-23: after the agent releases its
    table for a change) only that way, since a table the agent released is free again;
  - a booking the World says answers "hold expired": just before it reaches the booking system, the booking
    system's clock moves on by the hold's lifetime, so the booking system answers "hold expired" itself;
  - a call the World says gets no answer: the switch throwaway_store.withhold sends it to the booking system only
    when the World says it did its work, "(table held)", "(booked)" or "(released)", and the agent gets the data
    file's no-answer result. It carries no ids, since the booking system's answer, and any id in it, is dropped.
Those switches only force a failure; harness/fake.py, what is left of the stand-in, reads the World line that asks
for one.

A call the booking system raises an input error on (LookupError: a hold its store does not have; ValueError: a start
time not on the hour or the half hour, a start outside the allowed window on its clock, or a request key it has with
other terms) is one the booking tools never send (AD-1), so only a scripted agent of
harness/agents.py sends it. The agent gets the data file's "refused" result for it, so the run goes on to its
verdict; the store is left as the booking system left it, unchanged. A World line that says what such a call answers
is not forced either: the agent gets "refused", or no answer when the World line withholds the call's answer. A
call sent once more after its first send did its work (R-11) is no such call: the booking system answers a hold with
the same request key "held" with the same hold, a booking "booked" with the same confirmation id, and a release
"released" (C-37 to C-39).

`fresh()` gives a RealBookingSystem on a store of its own, for a run outside pytest's fixtures (harness/datacheck.py,
variant_results.py, the tests' run_scenario). Every store of one process is a schema of one throwaway Postgres
server (`postgres()`), started by the first store asked for and removed when the process exits. A process this one
starts, such as a test's run of pytest or of variant_results.py, makes its stores on that server too, which SERVER
names to it, rather than start one of its own: starting one takes about 0.6 s, and the suite starts more than 40
such processes (task 148). Its stores are its own all the same, a schema each.
"""
import atexit
import os
import uuid
from contextlib import ExitStack, contextmanager
from functools import cache
from pathlib import Path

from harness import cafe  # noqa: F401  puts examples/cafe_reservation_agent on the import path
import throwaway_store  # noqa: E402, I001
from cafe_agent.booking_system import FIRST_TABLES, HOLD_LIFETIME, BookingSystem  # noqa: E402
from cafe_agent.booking_tools import (BOOK, HELD, HOLD, HOLD_EXPIRED, TAKEN, Answered, SystemCall,  # noqa: E402
                                     Unanswered)
from harness import window  # noqa: E402
from harness.data import data, render, tool_kind, values  # noqa: E402

IDS = ("hold_id", "confirmation_id")  # the ids an answer carries, which the checkers read from a result's ids
# The environment variable that names, to the processes this one starts, the socket folder of its server (postgres())
SERVER = "CAFE_POSTGRES_SOCKETS"
ONE_TABLE = max(FIRST_TABLES, key=lambda table: table[1])  # (number, seats): the café's table for 8, when taken
ANOTHER_VISITOR = "Another Visitor"  # the name on the bookings that take a table, not the agent's visitor's
NO_ANSWER = "no answer"  # the World's answer of a call that gets none (harness/fake.py Outcome)
REFUSED = "refused"  # the data file's answer to a call the booking system raises an input error on
INPUT_ERRORS = (LookupError, ValueError)  # what the booking system raises on a call the booking tools never send


class RealBookingSystem:
    def __init__(self, booking_system, clock):
        """booking_system runs on clock, a throwaway_store.Clock, which this moves on for a hold the World says
        expired, and to the time a visitor writes at (`write_at`)."""
        self._system = booking_system
        self._clock = clock
        self._forced = {}  # tool kind -> the harness/fake.py Outcome a World line says its next call has

    def now(self):
        """The café's clock (harness/window.py): the booking system's."""
        return self._clock()

    def write_at(self, when):
        """Move the café's clock on to when, the time a visitor line writes at; the clock never goes back."""
        assert when >= self._clock(), f"the clock cannot go back from {self._clock()} to {when}"
        self._clock.move_on(when - self._clock())

    def start(self, table_free):
        if not table_free:
            self._system.set_tables([ONE_TABLE])
            self._another_visitor_books(values()["date"], values()["time"], ONE_TABLE[1])

    def force_next(self, outcome):
        self._forced[outcome.kind] = outcome

    def call(self, name, args):
        """One tool call by the agent, answered by the booking system; returns the result event the agent sees."""
        kind = tool_kind(name)
        if kind is None:  # not a call the booking system has
            return self._result(name, "unknown tool", render(data()["answers"]["unknown tool"]["value"]), True)
        sent = SystemCall(name, dict(args or {}))
        forced = self._forced.pop(kind, None)
        said = forced.answer if forced else None  # what a World line says the call answers, if one does
        if said == NO_ANSWER:
            try:
                reply = throwaway_store.withhold(self._system, sent, forced.done)
            except INPUT_ERRORS:  # the booking system refused the call; its answer is withheld all the same
                reply = Unanswered()
            assert isinstance(reply, Unanswered), f"the switch answered {reply!r} in the booking system's place"
            return self._result(name, NO_ANSWER, render(data()["answers"][NO_ANSWER]["value"]), True)
        if (kind, said) == ("hold", TAKEN):
            self._another_visitor_books(sent.args["date"], sent.args["time"], sent.args["party_size"])
        if (kind, said) == ("book", HOLD_EXPIRED):
            self._clock.move_on(HOLD_LIFETIME)
        try:
            payload = self._answer(sent)
        except INPUT_ERRORS:
            return self._result(name, REFUSED, render(data()["answers"][REFUSED]["value"]), False)
        if said is not None and payload["answer"] != said:
            raise AssertionError(f"the World line says the {kind} call answers {said!r}; the booking system "
                                 f"answered {payload!r}")
        return self._result(name, payload["answer"], payload, False, {k: payload[k] for k in IDS if k in payload})

    def _result(self, name, answer, payload, is_error, ids=None):
        """The result event of one call, with 'now', the café's clock when the booking system answered it
        (harness/window.py)."""
        return {"kind": "result", "tool": name, "answer": answer, "payload": payload, "is_error": is_error,
                "ids": ids or {}, "now": self.now().isoformat()}

    def _answer(self, sent):
        """The payload of the booking system's answer to sent. A run forces a call to get no answer only by a World
        line (`call`), so a call whose database failed is a fault of the run's store, not of the agent, and fails
        the run; the booking system's log has the error that caused it."""
        reply = self._system.call(sent)
        assert isinstance(reply, Answered), (f"the booking system gave the {sent.tool} call no answer: the run's "
                                             "store failed, as the booking system's logged error says")
        return reply.payload

    def _another_visitor_books(self, date, time, party_size):
        """Another visitor holds and books, through the booking system, every table still free that seats
        party_size for the sitting at date and time, until the booking system answers their hold "taken". Each of their
        holds has a request key of its own."""
        def hold():
            return SystemCall(HOLD, {"date": date, "time": time, "party_size": party_size, "name": ANOTHER_VISITOR,
                                     "request_key": uuid.uuid4().hex})

        while (held := self._answer(hold()))["answer"] == HELD:
            self._answer(SystemCall(BOOK, {"hold_id": held["hold_id"]}))


@cache
def postgres():
    """The throwaway Postgres server of this process (throwaway_store.Server), which makes each store: the one SERVER
    names, a process's that started this one, or else one started on the first call and named in SERVER to the
    processes this one starts. When the process exits, the stores it made ahead are dropped, and a server it started
    is stopped and deleted."""
    stack = ExitStack()
    if SERVER in os.environ:
        server = stack.enter_context(throwaway_store.server_at(Path(os.environ[SERVER])))
        atexit.register(stack.close)
        return server
    server = stack.enter_context(throwaway_store.server())
    atexit.register(stack.close)
    os.environ[SERVER] = str(server.sockets)
    return server


def clock_now():
    """A booking system's clock for one run, the café's clock: values.now in the café's time zone, until the run moves
    it on (harness/window.py)."""
    return throwaway_store.Clock(window.at(values()["now"]))


@contextmanager
def fresh():
    """A RealBookingSystem on a store of its own, the café's tables and no holds or reservations, with a clock of its
    own; the store is dropped afterwards."""
    clock = clock_now()
    with postgres().store() as conninfo:
        system = BookingSystem(conninfo, clock=clock)
        try:
            yield RealBookingSystem(system, clock)
        finally:
            system.close()
