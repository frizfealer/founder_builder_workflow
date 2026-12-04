"""The scenarios against the café's own booking system on a throwaway Postgres, through harness/real.py, with the
reference agent and no LLM call: every scenario run does so (tasks 129 to 131 ran them so behind an option, which task
133 made the only way)."""
import json
import subprocess
import sys
import uuid
from contextlib import closing
from datetime import timedelta

import psycopg
import pytest

from harness.agents import AGENTS
from harness.data import HERE, data, render, scenario, tool, tool_kind, values, world_scenarios
from harness.fake import Outcome
from harness.not_yet_built import playable
from harness.real import ANOTHER_VISITOR, NO_ANSWER, RealBookingSystem, clock_now
from harness.slot import Driver, world_line
from cafe_agent.booking_system import BookingSystem  # noqa: I001  importable once harness.real is imported
from cafe_agent.booking_tools import Answered  # noqa: I001  importable once harness.real is imported

GATING = ["SC-08", "SC-04", "SC-10", "SC-26"]  # task 129's: every call answered, the table free
TAKEN = ["SC-07", "SC-02", "SC-23"]  # task 130's: a table taken, from the café's own tables and reservations
# task 131's: a hold that expired or a call that gets no answer, forced by the switches of throwaway_store.py
EXPIRED_OR_UNANSWERED = ["SC-03", "SC-05", "SC-06", "SC-09", "SC-11", "SC-12", "SC-13", "SC-14", "SC-15", "SC-16",
                         "SC-18", "SC-20", "SC-22", "SC-24"]
ANSWERS = ("held", "taken", "booked", "released", "hold expired")  # what only the booking system answers


def run_real(scenarios, out):
    """Run the scenarios into out, as a plain pytest runs them; returns their verdict records and the results of their
    calls, by scenario."""
    proc = subprocess.run([sys.executable, "-m", "pytest", "tests/test_scenarios.py", "-q", "-p", "no:cacheprovider",
                           "-k", " or ".join(f"sc{sc[3:]}_" for sc in scenarios),
                           "--out", str(out), "--run-id", "real"], cwd=HERE, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stdout
    records = {r["scenario"]: r for r in (json.loads(p.read_text()) for p in (out / "verdicts").glob("*.json"))}
    assert sorted(records) == sorted(scenarios)
    for r in records.values():
        assert (r["status"], r["booking_system"], r["llm_calls"]) == ("pass", "real", 0), r
        assert all(q["source"] == "data file" for q in r["judge"])
    results = {sc: [e for e in json.loads((out / "transcripts" / f"real-{sc}.json").read_text())["events"]
                    if e["kind"] == "result"] for sc in scenarios}
    return records, results


def test_run_features_against_the_real_booking_system_passes_the_four_without_llm(tmp_path):
    """Should pass SC-08, SC-04, SC-10 and SC-26 with the reference agent against the real booking system, every
    message judged from the data file, the verdicts naming the real booking system and its booked answer carrying
    the booking system's own first confirmation id, SUN-1."""
    _, results = run_real(GATING, tmp_path)
    booked = [e["payload"] for e in results["SC-08"] if e["tool"] == tool("book")["name"]]
    assert booked == [{"answer": "booked", "confirmation_id": "SUN-1"}]


def test_run_features_whose_table_is_taken_against_the_real_booking_system_passes_without_llm(tmp_path):
    """Should pass SC-07, SC-02 and SC-23 with the reference agent against the real booking system, every message
    judged from the data file, each hold answered as the World says: "taken" in SC-07, held then "taken" after the
    change in SC-23, and none placed for the party of more than 8 in SC-02."""
    _, results = run_real(TAKEN, tmp_path)
    holds = {sc: [e["payload"]["answer"] for e in r if e["tool"] == tool("hold")["name"]] for sc, r in results.items()}
    assert holds == {"SC-07": ["taken"], "SC-02": [], "SC-23": ["held", "taken"]}


def test_run_features_with_an_expired_hold_or_an_unanswered_call_against_the_real_booking_system_passes(tmp_path):
    """Should pass the fourteen scenarios of an expired hold or a call with no answer with the reference agent
    against the real booking system, every message judged from the data file, each "hold expired" the booking
    system's own and each call the World says gets no answer reaching the agent as data.json's no-answer error."""
    _, results = run_real(EXPIRED_OR_UNANSWERED, tmp_path)
    no_answer = render(data()["answers"][NO_ANSWER]["value"])
    for sc in EXPIRED_OR_UNANSWERED:
        said = [o.answer for o in (world_line(label).outcome for label in scenario(sc)["world"][1:]) if o]
        seen = [NO_ANSWER if e["is_error"] else e["payload"]["answer"] for e in results[sc]]
        assert seen == said, (sc, seen, said)
        assert all(e["payload"] == no_answer for e in results[sc] if e["is_error"])


class Marked:
    """The booking system, each answer it gives marked with a number of its own, so an answer in a result event can
    be traced to the booking system."""

    def __init__(self, booking_system):
        self._system, self._marks = booking_system, 0

    def call(self, system_call):
        reply = self._system.call(system_call)
        self._marks += 1
        return Answered(reply.payload | {"mark": self._marks})

    def set_tables(self, tables):
        self._system.set_tables(tables)


def in_store(store):
    """The agent's visitor's holds and reservations in the store: (hold count, reservation count)."""
    with psycopg.connect(store) as conn:
        found = conn.execute("SELECT confirmation_id IS NULL FROM table_sitting WHERE name <> %s",
                             (ANOTHER_VISITOR,)).fetchall()
    return sum(held for held, in found), sum(not held for held, in found)


WORK = {"hold": (1, 0), "book": (-1, 1), "release": (-1, 0)}  # what a call that did its work changes in in_store


class Watched(RealBookingSystem):
    """RealBookingSystem that records, for each call that got no answer, its kind and in_store before and after it."""

    def __init__(self, booking_system, clock, store):
        super().__init__(booking_system, clock)
        self._store, self.withheld = store, []

    def call(self, name, args):
        before = in_store(self._store)
        result = super().call(name, args)
        if result["answer"] == NO_ANSWER:
            self.withheld.append((tool_kind(name), before, in_store(self._store)))
        return result


@pytest.mark.parametrize("sc", playable(world_scenarios()))
def test_gating_run_answers_come_from_the_booking_system_and_a_withheld_call_did_what_the_world_says(sc, booking_system,
                                                                                                   clock, store):
    """Should, in every scenario's run with the reference agent against the real booking system, give the agent every
    "held", "taken", "booked", "released" and "hold expired" as an answer the booking system itself gave, none twice,
    with its ids as the booking system issued them;
    and leave the store, after each call whose answer is withheld, changed by that call's work when the World line
    says it did its work, "(table held)", "(booked)" or "(released)", and unchanged when it says it did not."""
    system = Watched(Marked(booking_system), clock, store)
    first, *rest = scenario(sc)["world"]
    world = [world_line(label) for label in rest]
    system.start(table_free=first == "The table is free")
    run = Driver(world, system, AGENTS["reference"]()).run()
    assert run.played == run.lines, run.stopped
    answered = [e for e in run.events if e["kind"] == "result" and e["answer"] in ANSWERS]
    marks = [e["payload"].get("mark") for e in answered]
    assert None not in marks and len(set(marks)) == len(marks), marks
    assert all(e["ids"] == {k: e["payload"][k] for k in ("hold_id", "confirmation_id") if k in e["payload"]}
               for e in answered)
    said = [line for line in world if line.outcome and line.outcome.answer == NO_ANSWER]
    assert [kind for kind, _, _ in system.withheld] == [line.outcome.kind for line in said]
    done_before = False  # whether the first send of the call sent once more did its work (R-11)
    for (kind, before, after), line in zip(system.withheld, said):
        # since task 173 a call sent once more after its first send did its work does that work no second time
        repeat = " sent once more " in line.label
        work = WORK[kind] if line.outcome.done and not (repeat and done_before) else (0, 0)
        done_before = line.outcome.done
        assert (after[0] - before[0], after[1] - before[1]) == work, (kind, line.label, before, after)


def hold_args():
    """The scenarios' hold call: the data file's date, time, party size and name, with a request key of its own, as
    each hold asked for has (C-39)."""
    terms = {a: values()[key] for a, key in tool("hold")["args"].items()}
    return terms | {tool("hold")["request_key_arg"]: uuid.uuid4().hex}


def test_call_gives_the_agent_the_booking_systems_own_ids(booking_system, clock, store):
    """Should give the agent the hold ids and confirmation ids the booking system issues, in the payload and in the
    result's ids, the ones the store holds; and book the hold the agent names with the id it was given."""
    system = RealBookingSystem(booking_system, clock)
    held = [system.call(tool("hold")["name"], hold_args() | {"party_size": n}) for n in (2, 2)]
    booked = [system.call(tool("book")["name"], {"hold_id": h["ids"]["hold_id"]}) for h in held]
    assert [h["payload"]["hold_id"] for h in held] == [h["ids"]["hold_id"] for h in held] == ["H-1", "H-2"]
    assert [b["payload"] for b in booked] == [{"answer": "booked", "confirmation_id": c} for c in ("SUN-1", "SUN-2")]
    assert [b["ids"]["confirmation_id"] for b in booked] == ["SUN-1", "SUN-2"]
    with psycopg.connect(store) as conn:
        assert conn.execute("SELECT hold_id, confirmation_id FROM table_sitting ORDER BY hold_id").fetchall() == [
            ("H-1", "SUN-1"), ("H-2", "SUN-2")]
    assert values()["hold_ids"][:2] == ["H-1", "H-2"] and values()["confirmation_ids"][:2] == ["SUN-1", "SUN-2"]


def test_call_the_booking_system_raises_an_input_error_on_is_refused_and_changes_nothing(booking_system, clock, store):
    """Should give the agent data.json's refused result, with no ids, for a booking or a release of a hold the store
    does not have, and for a release of a hold booked already, which the booking tools never send and the booking
    system raises an input error on, leaving the store as it was. A booking of a hold booked already is no such call:
    the booking system answers it "booked" with the same confirmation id (C-37)."""
    system = RealBookingSystem(booking_system, clock)
    held = system.call(tool("hold")["name"], hold_args())["ids"]["hold_id"]
    booked = system.call(tool("book")["name"], {"hold_id": held})
    assert booked["answer"] == "booked"
    assert system.call(tool("book")["name"], {"hold_id": held})["ids"] == booked["ids"]
    refused = render(data()["answers"]["refused"]["value"])
    for kind, hold_id in (("release", held), ("book", "H-9"), ("release", "H-9")):  # H-9: a hold never placed
        result = system.call(tool(kind)["name"], {"hold_id": hold_id})
        assert (result["answer"], result["payload"], result["ids"], result["is_error"]) == (
            "refused", refused, {}, False), (kind, hold_id)
    assert in_store(store) == (0, 1)


def test_world_line_answer_the_booking_system_does_not_give_fails_the_run(booking_system, clock):
    """Should fail the run when a World line says a call answers what the booking system did not answer, rather than
    force that answer: here a hold the World says is held, in a café whose one table is booked."""
    system = RealBookingSystem(booking_system, clock)
    system.start(table_free=False)
    system.force_next(Outcome("hold", "held", True))
    with pytest.raises(AssertionError, match="answers 'held'; the booking system answered {'answer': 'taken'}"):
        system.call(tool("hold")["name"], hold_args())


@pytest.mark.parametrize("forced", [None, Outcome("hold", NO_ANSWER, True)],
                         ids=["answered", "withheld after its work"])
def test_call_whose_database_fails_fails_the_run_naming_the_call(clock, forced):
    """Should fail the run, naming the call that got no answer, when the booking system's database fails on a call
    the run sends it, rather than fail on its missing payload or leave the store without the work a World line says
    was done: a call the booking system answers, and one whose answer a World line withholds after it did its work."""
    system = RealBookingSystem(BookingSystem("host=/no-such-folder port=5432 user=postgres dbname=none",  # no server
                                             clock=clock), clock)
    if forced:
        system.force_next(forced)
    with pytest.raises(AssertionError, match=f"gave the (withheld )?{tool('hold')['name']} call no answer"):
        system.call(tool("hold")["name"], hold_args())


def test_booking_the_world_says_expired_is_hold_expired_from_the_booking_system_once_its_clock_moves_on(
        booking_system, clock, store):
    """Should, for a World line that says a booking answers "hold expired", move the booking system's clock on by
    the hold's 10 minutes before the booking reaches it, so the booking system answers "hold expired" itself and
    books nothing; and leave the clock as it is for a booking the World does not say expired."""
    system = RealBookingSystem(booking_system, clock)
    system.start(table_free=True)
    started = clock()
    held = system.call(tool("hold")["name"], hold_args())
    system.force_next(Outcome("book", "hold expired", False))
    assert system.call(tool("book")["name"], {"hold_id": held["ids"]["hold_id"]})["payload"] == {
        "answer": "hold expired"}
    assert (clock() - started, in_store(store)) == (timedelta(minutes=10), (0, 0))
    held = system.call(tool("hold")["name"], hold_args())
    assert system.call(tool("book")["name"], {"hold_id": held["ids"]["hold_id"]})["answer"] == "booked"
    assert clock() - started == timedelta(minutes=10)


def hold(system, **args):
    return system.call(tool("hold")["name"], hold_args() | args)["payload"]["answer"]


def test_table_taken_at_the_start_is_a_cafe_of_one_table_already_booked(booking_system, clock):
    """Should start 'The table is taken' as a café whose one table, its table for 8, is booked for the scenario's
    sitting, so the booking system itself answers a hold for that sitting "taken", whatever the party, and holds
    the table for a sitting after it, with no World line forcing either answer."""
    system = RealBookingSystem(booking_system, clock)
    system.start(table_free=False)
    assert [hold(system), hold(system, party_size=2), hold(system, time="20:30")] == ["taken", "taken", "held"]


def test_hold_the_world_says_is_taken_meets_another_visitors_bookings(booking_system, clock):
    """Should, for a World line that says a hold answers "taken" while a table that seats the party is free, have
    another visitor book every such table for that sitting before the hold reaches the booking system, which then
    answers "taken" itself; the tables too small for the party stay free."""
    system = RealBookingSystem(booking_system, clock)
    system.start(table_free=True)
    held = system.call(tool("hold")["name"], hold_args())
    system.call(tool("release")["name"], {"hold_id": held["ids"]["hold_id"]})
    system.force_next(Outcome("hold", "taken", False))
    assert hold(system, party_size=6) == "taken"
    assert [hold(system, party_size=6), hold(system, party_size=4)] == ["taken", "held"]


# ---------------------------------------------------------------------- each test's own store (task 148)


def book_as(system, name):
    """Hold and book the scenarios' sitting for name through system, a RealBookingSystem; returns the confirmation id
    the booking system gave."""
    held = system.call(tool("hold")["name"], hold_args() | {"name": name})
    assert held["answer"] == "held", f"{name}'s hold, in a store that should start empty: {held['payload']}"
    return system.call(tool("book")["name"], {"hold_id": held["ids"]["hold_id"]})["ids"]["confirmation_id"]


def bookings(store):
    """Every hold and reservation in the store, as (name, confirmation id)."""
    with psycopg.connect(store) as conn:
        return conn.execute("SELECT name, confirmation_id FROM table_sitting ORDER BY hold_id").fetchall()


@pytest.mark.parametrize("name", ["First Visitor", "Second Visitor"])
def test_booking_of_one_test_is_the_only_record_in_its_store(name, system, store):
    """Should find only this test's booking in its store, numbered SUN-1, when two tests, one for each name, each
    make a booking: neither sees the other's, whichever of them runs first."""
    assert book_as(system, name) == "SUN-1"
    assert bookings(store) == [(name, "SUN-1")]


def test_two_stores_open_at_once_do_not_see_each_others_bookings(postgres):
    """Should keep the bookings in two stores of one server apart while both are open, a closer case than two tests
    that run in turn: each store holds only its own booking, both numbered SUN-1, and once one store is dropped its
    tables are gone and the other's booking is still there."""
    first_clock, second_clock = clock_now(), clock_now()
    with postgres.store() as first, closing(BookingSystem(first, clock=first_clock)) as first_system:
        with postgres.store() as second, closing(BookingSystem(second, clock=second_clock)) as second_system:
            assert book_as(RealBookingSystem(first_system, first_clock), "First Visitor") == "SUN-1"
            assert book_as(RealBookingSystem(second_system, second_clock), "Second Visitor") == "SUN-1"
            assert (bookings(first), bookings(second)) == ([("First Visitor", "SUN-1")], [("Second Visitor", "SUN-1")])
        with pytest.raises(psycopg.errors.UndefinedTable):
            bookings(second)
        assert bookings(first) == [("First Visitor", "SUN-1")]
