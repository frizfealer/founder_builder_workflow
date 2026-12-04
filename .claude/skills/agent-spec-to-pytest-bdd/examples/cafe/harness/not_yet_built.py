"""The scenarios the café's booking system cannot play until a slice of AD-5 is built
(examples/cafe_reservation_agent/architecture-notes.md, AD-5's build order: slice 1, book and release; slice 2, hold).
Each needs the booking system's answer to a call sent once more after its first send did its work (claims.md C-37 to
C-39). Slice 1 (task 181) built the answers to a booking and a release sent once more (C-37, C-38) and removed SC-55
and SC-58 here; slice 2 (task 182) built the request key of a hold (C-39) and removed SC-52, so none is left.

On the owner's answer of 2026-12-02 to task 173's park, the spec merged with these scenarios' tests marked as strict
expected failures, each mark naming the slice that un-marks it (tests/conftest.py marks them). A strict mark fails the
run once its scenario passes, so the slice that makes it pass removes it here. That holds only in a run of this
folder's suite (`cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run pytest -q`), which is also the run
of tests/test_expected_failures_name_a_slice.py.

Until a slice removes a scenario here, the tests that play every scenario outside the feature files leave it out
(`playable`), and come back to it when it is removed; variant_results.py leaves it out of every variant's comparison.
"""

NOT_YET_BUILT = {}

# The scenarios the café agent (pytest --agent cafe, harness/cafe.py) cannot pass until the deployment slice that builds
# AD-7's model-failure reply is built: when an AI model call of a turn fails, the agent's program, not the model, ends
# the turn with R-17's fixed message (task 188; the slice has no number yet, as task 189 cuts the deployment's slices).
# The reference agent and its variants play them today, so they are marked only in a run with --agent cafe
# (tests/conftest.py), and every other test plays them. Their strict marks fail only in that run, which makes Claude API
# calls and is paid, so the default run of this folder's suite never finds them stale: it keeps requiring them
# (tests/test_expected_failures_name_a_slice.py, test_check_cafe_agent_run_marks_the_scenarios_it_cannot_pass_yet).
# The slice that builds the reply therefore, in one change, removes the four entries here, changes that test, which
# names SC-60 to SC-63, and teaches harness/cafe.py the "model failure" event, which CafeAgentInSlot.act refuses today.
DEPLOYMENT_SLICE = "the deployment slice that builds AD-7's model-failure reply un-marks it (R-17)"
NOT_YET_BUILT_BY_CAFE_AGENT = {sc: DEPLOYMENT_SLICE for sc in ("SC-60", "SC-61", "SC-62", "SC-63")}


def playable(scenario_ids):
    """The scenarios of scenario_ids, in their order, that the café's booking system can play today."""
    return [sc for sc in scenario_ids if sc not in NOT_YET_BUILT]
