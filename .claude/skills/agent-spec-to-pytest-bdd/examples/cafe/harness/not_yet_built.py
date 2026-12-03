"""The scenarios the café's booking system cannot play until a slice of AD-5 is built
(examples/cafe_reservation_agent/architecture-notes.md, AD-5's build order: slice 1, book and release; slice 2, hold).
Each needs the booking system's answer to a call sent once more after its first send did its work (claims.md C-37 to
C-39), which it does not give yet (harness/real.py). Slice 1 (task 181) built the answers to a booking and a release
sent once more (C-37, C-38) and removed SC-55 and SC-58 here; SC-52 waits for slice 2.

On the owner's answer of 2026-12-02 to task 173's park, the spec merged with these scenarios' tests marked as strict
expected failures, each mark naming the slice that un-marks it (tests/conftest.py marks them). A strict mark fails the
run once its scenario passes, so the slice that makes it pass removes it here. That holds only in a run of this
folder's suite (`cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run pytest -q`), which is also the run
of tests/test_expected_failures_name_a_slice.py. checks.py verify does not run it for a branch that changes only
examples/cafe_reservation_agent/, as the slices do: this skill's reads.txt does not list that folder. Until a task
lists it, a slice runs that command itself, and its done_means names it.

Until a slice removes a scenario here, the tests that play every scenario outside the feature files leave it out
(`playable`), and come back to it when it is removed. Those cases are not collected, so the run's summary counts the
two marked tests ("2 xfailed"), this scenario's and tests/test_cafe_slot.py's of an unanswered hold, and not them: per
scenario here, one case per agent (40 today) of tests/test_slice_b.py's
test_check_run_values_all_from_data_file_every_scenario, one of its model replay, and one of
tests/test_real_booking_system.py's gating test, 42 for the one; and variant_results.py leaves them out of every
variant's comparison.
"""

NOT_YET_BUILT = {
    "SC-52": "AD-5 slice 2 (hold) un-marks it: a hold call sent once more after the first held the table answers "
             "'held' with that hold (C-39); until then the repeat places a second hold, or answers 'taken'",
}


def playable(scenario_ids):
    """The scenarios of scenario_ids, in their order, that the café's booking system can play today."""
    return [sc for sc in scenario_ids if sc not in NOT_YET_BUILT]
