"""What is left of the stand-in for the café's booking system: the outcome a system World line asks for.

The scenarios run against the café's own booking system (harness/real.py; DECISIONS.md, "What a product's tests run
against"), so nothing here answers a call: no code here decides whether a table is free, when a hold lapses or which
id a hold or a booking gets (task 133). A World line such as 'booking call gets no answer (booked)' names an
Outcome, which the slot hands to harness/real.py's force_next for the next call of its tool. There it only forces a
failure, by a switch, or arranges the café so that the booking system itself gives the answer the line names; the
run fails when the booking system answers otherwise. A call the booking system raises an input error on, which only
a scripted agent sends, is answered "refused" whatever the line says, and the line is not checked (harness/real.py).
"""
import re
from dataclasses import dataclass

# A line for the call sent once more after a first send that got no answer (R-11), such as 'booking call sent once more
# answers booked', names the Outcome of that repeat, the next call of its tool, in the same form.
WORLD_SYSTEM_STEP = re.compile(r"^(hold|booking|release) call (?:sent once more )?(?:answers (.+)|gets no answer \((.+)\))$")
DONE = {"table held", "booked", "released"}  # the parenthesis of a no-answer step when the call did its work
NOT_DONE = {"nothing held", "nothing booked", "still held"}


@dataclass(frozen=True)
class Outcome:
    """What one call does and answers, as a World line of scenarios.md states it."""
    kind: str  # hold | book | release
    answer: str  # held | taken | booked | hold expired | released | no answer
    done: bool  # the call did its work (always true for an answer other than "taken" and "hold expired")


def outcome_of(world_step):
    """The Outcome of a system World line such as 'booking call gets no answer (booked)' or 'booking call sent once more
    answers booked'; None for other lines."""
    m = WORLD_SYSTEM_STEP.match(world_step)
    if not m:
        return None
    kind = {"hold": "hold", "booking": "book", "release": "release"}[m.group(1)]
    if m.group(2):
        return Outcome(kind, m.group(2), m.group(2) in ("held", "booked", "released"))
    assert m.group(3) in DONE | NOT_DONE, f"unknown no-answer case {m.group(3)!r}"
    return Outcome(kind, "no answer", m.group(3) in DONE)
