"""The café's own booking system (examples/cafe_reservation_agent/cafe_agent/booking_system.py) behind the harness's
test-control interface, for pytest --real-booking-system (architecture notes, AD-4).

The agent reaches it through `call`, as it reaches the stand-in (harness/fake.py), and gets the same result events;
every answer comes from the booking system itself, on the test's own store. The ids in them are the data file's
(values hold_ids and confirmation_ids), given out in order, as the stand-in gives them, in place of those the booking
system issues, so the sentences the judge answers from the data file hold them whatever ids the booking system
issues; a call that names an id the agent was given reaches the booking system with its own. Of the test-control
interface it has what a scenario run uses, `start` and `force_next`, and only for what the booking system does today:
- `start` with the table free leaves the store as it starts, the café's tables and no holds or reservations. With
  the table taken, the café has one table, its table for 8, and another visitor has booked it for the scenario's
  sitting (the data file's date and time);
- `force_next` forces no answer. A World line that says what a call answers is checked against the booking system's
  answer, and the run fails when they differ. A hold the World says is "taken" meets the café as the World has it
  then: just before the hold reaches the booking system, another visitor books every table still free that seats
  the party for that sitting, so the booking system answers "taken" from its own tables and reservations. A table
  can be taken in the middle of a scenario (SC-23: after the agent releases its table for a change) only that way,
  since a table the agent released is free again. A call that gets no answer waits for slice 131's switches, which
  only force a failure.
"""
from harness import cafe  # noqa: F401  puts examples/cafe_reservation_agent on the import path
from cafe_agent.booking_system import FIRST_TABLES  # noqa: E402, I001
from cafe_agent.booking_tools import BOOK, HELD, HOLD, SystemCall  # noqa: E402
from harness.data import data, render, tool_kind, values  # noqa: E402

IDS = ("hold_id", "confirmation_id")  # the ids an answer carries, which the checkers read from a result's ids
ONE_TABLE = max(FIRST_TABLES, key=lambda table: table[1])  # (number, seats): the café's table for 8, when taken
ANOTHER_VISITOR = "Another Visitor"  # the name on the bookings that take a table, not the agent's visitor's


class RealBookingSystem:
    def __init__(self, booking_system):
        self._system = booking_system
        self._expected = {}  # tool kind -> the answer a World line says its next call gets
        self._to_give = {k: iter(values()[f"{k}s"]) for k in IDS}  # the data file's ids, in the order given out
        self._own = {}  # an id the agent was given -> the booking system's own id it stands for

    def start(self, table_free):
        if not table_free:
            self._system.set_tables([ONE_TABLE])
            self._another_visitor_books(values()["date"], values()["time"], ONE_TABLE[1])

    def force_next(self, outcome):
        if outcome.answer == "no answer":
            raise NotImplementedError("an unanswered call against the real booking system waits for slice 131's "
                                      "switches")
        self._expected[outcome.kind] = outcome.answer

    def call(self, name, args):
        """One tool call by the agent, answered by the booking system; returns the result event the agent sees."""
        kind = tool_kind(name)
        if kind is None:  # not a call the booking system has: answered as the stand-in answers it
            payload = render(data()["answers"]["unknown tool"]["value"])
            return {"kind": "result", "tool": name, "answer": "unknown tool", "payload": payload, "is_error": True,
                    "ids": {}}
        sent = {k: self._own.get(v, v) if k in IDS else v for k, v in (args or {}).items()}
        expected = self._expected.pop(kind, None)
        if kind == "hold" and expected == "taken":
            self._another_visitor_books(sent["date"], sent["time"], sent["party_size"])
        payload = self._system.call(SystemCall(name, sent)).payload
        if expected is not None and payload["answer"] != expected:
            raise AssertionError(f"the World line says the {kind} call answers {expected!r}; the booking system "
                                 f"answered {payload!r}")
        payload = {k: self._give(k, v) if k in IDS else v for k, v in payload.items()}
        return {"kind": "result", "tool": name, "answer": payload["answer"], "payload": payload, "is_error": False,
                "ids": {k: payload[k] for k in IDS if k in payload}}

    def _another_visitor_books(self, date, time, party_size):
        """Another visitor holds and books, through the booking system, every table still free that seats
        party_size for the sitting at date and time, until the booking system answers their hold "taken"."""
        hold = SystemCall(HOLD, {"date": date, "time": time, "party_size": party_size, "name": ANOTHER_VISITOR})
        while (held := self._system.call(hold).payload)["answer"] == HELD:
            self._system.call(SystemCall(BOOK, {"hold_id": held["hold_id"]}))

    def _give(self, id_kind, own):
        """The data file's next id of id_kind (hold_id or confirmation_id), given to the agent for the booking
        system's own id."""
        given = next(self._to_give[id_kind])
        self._own[given] = own
        return given
