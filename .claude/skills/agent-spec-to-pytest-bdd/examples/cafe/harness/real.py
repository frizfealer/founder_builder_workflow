"""The café's own booking system (examples/cafe_reservation_agent/cafe_agent/booking_system.py) behind the harness's
test-control interface, for pytest --real-booking-system (architecture notes, AD-4).

The agent reaches it through `call`, as it reaches the stand-in (harness/fake.py), and gets the same result events;
every answer comes from the booking system itself, on the test's own store. The ids in them are the data file's
(values hold_ids and confirmation_ids), given out in order, as the stand-in gives them, in place of those the booking
system issues, so the sentences the judge answers from the data file hold them whatever ids the booking system
issues; a call that names an id the agent was given reaches the booking system with its own. Of the test-control
interface it has
what a scenario run uses, `start` and `force_next`, and only for what the booking system does today:
- `start` takes the table free, the store's starting state. "The table is taken" waits for slice 130, in which a test
  sets its own tables and reservations;
- `force_next` forces nothing. A World line that says what a call answers is checked against the booking system's
  answer, and the run fails when they differ. A call that gets no answer waits for slice 131's switches, which only
  force a failure.
"""
from harness import cafe  # noqa: F401  puts examples/cafe_reservation_agent on the import path
from cafe_agent.booking_tools import SystemCall  # noqa: E402, I001
from harness.data import data, render, tool_kind, values  # noqa: E402

IDS = ("hold_id", "confirmation_id")  # the ids an answer carries, which the checkers read from a result's ids


class RealBookingSystem:
    def __init__(self, booking_system):
        self._system = booking_system
        self._expected = {}  # tool kind -> the answer a World line says its next call gets
        self._to_give = {k: iter(values()[f"{k}s"]) for k in IDS}  # the data file's ids, in the order given out
        self._own = {}  # an id the agent was given -> the booking system's own id it stands for

    def start(self, table_free):
        if not table_free:
            raise NotImplementedError("'The table is taken' against the real booking system waits for slice 130, in "
                                      "which a test sets the café's tables and reservations")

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
        payload = self._system.call(SystemCall(name, sent)).payload
        expected = self._expected.pop(kind, None)
        if expected is not None and payload["answer"] != expected:
            raise AssertionError(f"the World line says the {kind} call answers {expected!r}; the booking system "
                                 f"answered {payload!r}")
        payload = {k: self._give(k, v) if k in IDS else v for k, v in payload.items()}
        return {"kind": "result", "tool": name, "answer": payload["answer"], "payload": payload, "is_error": False,
                "ids": {k: payload[k] for k in IDS if k in payload}}

    def _give(self, id_kind, own):
        """The data file's next id of id_kind (hold_id or confirmation_id), given to the agent for the booking
        system's own id."""
        given = next(self._to_give[id_kind])
        self._own[given] = own
        return given
