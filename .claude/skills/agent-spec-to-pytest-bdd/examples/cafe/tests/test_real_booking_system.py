"""--real-booking-system (task 129): the scenarios against the café's own booking system on a throwaway Postgres,
through harness/real.py, with the reference agent and no LLM call."""
import json
import subprocess
import sys

import pytest

from harness.data import HERE, tool, values
from harness.fake import Outcome
from harness.real import RealBookingSystem

GATING = ["SC-08", "SC-04", "SC-10", "SC-26"]  # task 129's: every call answered, the table free


def test_run_features_against_the_real_booking_system_passes_the_four_without_llm(tmp_path):
    """Should pass SC-08, SC-04, SC-10 and SC-26 with the reference agent against the real booking system, every
    message judged from the data file, the verdicts naming the real booking system and its booked answer carrying
    the data file's first confirmation id in place of its own."""
    proc = subprocess.run([sys.executable, "-m", "pytest", "tests/test_scenarios.py", "-q", "-p", "no:cacheprovider",
                           "--real-booking-system", "-k", " or ".join(f"sc{sc[3:]}_" for sc in GATING),
                           "--out", str(tmp_path), "--run-id", "real"], cwd=HERE, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stdout
    records = {r["scenario"]: r for r in (json.loads(p.read_text()) for p in (tmp_path / "verdicts").glob("*.json"))}
    assert sorted(records) == sorted(GATING)
    for r in records.values():
        assert (r["status"], r["booking_system"], r["llm_calls"]) == ("pass", "real", 0), r
        assert all(q["source"] == "data file" for q in r["judge"])
    events = json.loads((tmp_path / "transcripts" / "real-SC-08.json").read_text())["events"]
    booked = [e["payload"] for e in events if e["kind"] == "result" and e["tool"] == tool("book")["name"]]
    assert booked == [{"answer": "booked", "confirmation_id": values()["confirmation_ids"][0]}]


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


def test_unanswered_call_and_taken_table_are_not_forced_yet(booking_system):
    """Should refuse a World line of a call with no answer and a starting table that is taken, which wait for the
    switches and the test's own tables of slices 131 and 130, instead of answering in the booking system's place."""
    system = RealBookingSystem(booking_system)
    with pytest.raises(NotImplementedError, match="131"):
        system.force_next(Outcome("hold", "no answer", True))
    with pytest.raises(NotImplementedError, match="130"):
        system.start(table_free=False)
