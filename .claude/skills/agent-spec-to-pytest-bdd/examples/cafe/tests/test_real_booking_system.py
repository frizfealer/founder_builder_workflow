"""--real-booking-system (tasks 129 and 130): the scenarios against the café's own booking system on a throwaway
Postgres, through harness/real.py, with the reference agent and no LLM call."""
import json
import subprocess
import sys

import pytest

from harness.data import HERE, tool, values
from harness.fake import Outcome
from harness.real import RealBookingSystem

GATING = ["SC-08", "SC-04", "SC-10", "SC-26"]  # task 129's: every call answered, the table free
TAKEN = ["SC-07", "SC-02", "SC-23"]  # task 130's: a table taken, from the café's own tables and reservations


def run_real(scenarios, out):
    """Run the scenarios with --real-booking-system into out; returns their verdict records and the results of their
    calls, by scenario."""
    proc = subprocess.run([sys.executable, "-m", "pytest", "tests/test_scenarios.py", "-q", "-p", "no:cacheprovider",
                           "--real-booking-system", "-k", " or ".join(f"sc{sc[3:]}_" for sc in scenarios),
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
    the data file's first confirmation id in place of its own."""
    _, results = run_real(GATING, tmp_path)
    booked = [e["payload"] for e in results["SC-08"] if e["tool"] == tool("book")["name"]]
    assert booked == [{"answer": "booked", "confirmation_id": values()["confirmation_ids"][0]}]


def test_run_features_whose_table_is_taken_against_the_real_booking_system_passes_without_llm(tmp_path):
    """Should pass SC-07, SC-02 and SC-23 with the reference agent against the real booking system, every message
    judged from the data file, each hold answered as the World says: "taken" in SC-07, held then "taken" after the
    change in SC-23, and none placed for the party of more than 8 in SC-02."""
    _, results = run_real(TAKEN, tmp_path)
    holds = {sc: [e["payload"]["answer"] for e in r if e["tool"] == tool("hold")["name"]] for sc, r in results.items()}
    assert holds == {"SC-07": ["taken"], "SC-02": [], "SC-23": ["held", "taken"]}


def hold_args():
    """The scenarios' hold call: the data file's date, time, party size and name."""
    return {a: values()[key] for a, key in tool("hold")["args"].items()}


def test_call_gives_the_agent_the_data_files_ids_for_the_booking_systems_own(booking_system):
    """Should give the agent the data file's hold ids and confirmation ids, in order, in place of those the booking
    system issues, in the payload and in the result's ids, so the sentences the judge answers from the data file
    hold them; and send the booking system its own hold id when the agent books with the one it was given."""
    system = RealBookingSystem(booking_system)
    held = [system.call(tool("hold")["name"], hold_args() | {"party_size": n}) for n in (2, 2)]
    booked = [system.call(tool("book")["name"], {"hold_id": h["ids"]["hold_id"]}) for h in held]
    assert [h["payload"]["hold_id"] for h in held] == [h["ids"]["hold_id"] for h in held] == values()["hold_ids"][:2]
    assert [b["payload"] for b in booked] == [{"answer": "booked", "confirmation_id": c}
                                              for c in values()["confirmation_ids"][:2]]
    assert [b["ids"]["confirmation_id"] for b in booked] == values()["confirmation_ids"][:2]


def test_world_line_answer_the_booking_system_does_not_give_fails_the_run(booking_system):
    """Should fail the run when a World line says a call answers what the booking system did not answer, rather than
    force that answer: here a booking the World says expired, of a hold the booking system books."""
    system = RealBookingSystem(booking_system)
    system.start(table_free=True)
    held = system.call(tool("hold")["name"], hold_args())
    system.force_next(Outcome("book", "hold expired", False))
    with pytest.raises(AssertionError, match="hold expired"):
        system.call(tool("book")["name"], {"hold_id": held["ids"]["hold_id"]})


def test_unanswered_call_is_not_forced_yet(booking_system):
    """Should refuse a World line of a call with no answer, which waits for slice 131's switches, instead of
    answering in the booking system's place."""
    system = RealBookingSystem(booking_system)
    with pytest.raises(NotImplementedError, match="131"):
        system.force_next(Outcome("hold", "no answer", True))


def hold(system, **args):
    return system.call(tool("hold")["name"], hold_args() | args)["payload"]["answer"]


def test_table_taken_at_the_start_is_a_cafe_of_one_table_already_booked(booking_system):
    """Should start 'The table is taken' as a café whose one table, its table for 8, is booked for the scenario's
    sitting, so the booking system itself answers a hold for that sitting "taken", whatever the party, and holds
    the table for a sitting after it, with no World line forcing either answer."""
    system = RealBookingSystem(booking_system)
    system.start(table_free=False)
    assert [hold(system), hold(system, party_size=2), hold(system, time="20:30")] == ["taken", "taken", "held"]


def test_hold_the_world_says_is_taken_meets_another_visitors_bookings(booking_system):
    """Should, for a World line that says a hold answers "taken" while a table that seats the party is free, have
    another visitor book every such table for that sitting before the hold reaches the booking system, which then
    answers "taken" itself; the tables too small for the party stay free."""
    system = RealBookingSystem(booking_system)
    system.start(table_free=True)
    held = system.call(tool("hold")["name"], hold_args())
    system.call(tool("release")["name"], {"hold_id": held["ids"]["hold_id"]})
    system.force_next(Outcome("hold", "taken", False))
    assert hold(system, party_size=6) == "taken"
    assert [hold(system, party_size=6), hold(system, party_size=4)] == ["taken", "held"]
