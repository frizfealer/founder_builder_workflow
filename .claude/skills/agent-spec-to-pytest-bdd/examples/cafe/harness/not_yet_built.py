"""The scenarios the café's booking system cannot play until a slice of AD-5 is built
(examples/cafe_reservation_agent/architecture-notes.md, AD-5's build order: slice 1, book and release; slice 2, hold).
Each needs the booking system's answer to a call sent once more after its first send did its work (claims.md C-37 to
C-39), which it does not give yet (harness/real.py).

On the owner's answer of 2026-12-02 to task 173's park, the spec merged with these scenarios' tests marked as strict
expected failures, each mark naming the slice that un-marks it (tests/conftest.py marks them). A strict mark fails the
run once its scenario passes, so the slice that makes it pass removes it here. Until then the tests that play every
scenario outside the feature files leave these out (`playable`), and come back to them when it is removed.
"""

NOT_YET_BUILT = {
    "SC-52": "AD-5 slice 2 (hold) un-marks it: a hold call sent once more after the first held the table answers "
             "'held' with that hold (C-39); until then the repeat places a second hold, or answers 'taken'",
    "SC-55": "AD-5 slice 1 (book and release) un-marks it: a booking call sent once more after the first booked the "
             "table answers 'booked' with the same confirmation id (C-37); until then the booking system refuses it",
    "SC-58": "AD-5 slice 1 (book and release) un-marks it: a release call sent once more after the first released the "
             "hold answers 'released' (C-38); until then the booking system refuses it",
}


def playable(scenario_ids):
    """The scenarios of scenario_ids, in their order, that the café's booking system can play today."""
    return [sc for sc in scenario_ids if sc not in NOT_YET_BUILT]
