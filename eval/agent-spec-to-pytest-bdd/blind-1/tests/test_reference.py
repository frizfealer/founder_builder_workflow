"""Steps 5 and 6 of the skill: the agent slot plays every World line, and the reference agent takes the agent
steps of model.py's paths through each scenario. No LLM call."""
import pytest

from harness.agents import ReferenceAgent
from harness.data import check_module, data, scenario, spec_dir, tool, tool_kind, values, world_scenarios
from harness.judge import sentence_key
from harness.slot import run_scenario

ALL = world_scenarios()
# the scenarios agent-spec's checker reports as matching 2 paths (eval/agent-spec/results/ans-1/report.md):
# "the order ships" can happen before or after an agent step in the same chart state
TWO_PATHS = {"SC-16", "SC-18", "SC-20", "SC-33"}


@pytest.mark.parametrize("sc_id", ALL)
def test_run_reference_plays_every_world_line(sc_id):
    """Should play every World line of the scenario and end the conversation, inside the action limit."""
    run, system = run_scenario(sc_id, ReferenceAgent())
    assert run.over and run.played == run.lines, run.stopped
    assert system.happened()["not_happened"] == []


def model_label(event):
    """What the policy model calls one action of the reference agent: a message's model_step, or for a call the
    tool's kind, with the reason of a follow-up call."""
    if event["kind"] == "message":
        return data()["agent"][sentence_key(event["text"])]["model_step"]
    kind = tool_kind(event["tool"])
    if kind == "followup":
        reason = event["args"][next(a for a, k in tool("followup")["args"].items() if k == "reason")]
        return "followup: " + next(w for w, v in values()["reasons"].items() if v == reason)
    return kind


def model_step_label(label):
    """The same for a step label of model.py: a call step becomes its tool's kind (data.json tools' model_steps)."""
    for kind, t in data()["tools"].items():
        if label in t["model_steps"]:
            if kind == "followup" and label.startswith("agent creates a follow-up task for store staff: "):
                return "followup: " + label.split(": ", 1)[1]
            return kind
    return label


@pytest.mark.parametrize("sc_id", ALL)
def test_replay_scenario_reference_follows_policy_model(sc_id):
    """Should find the reference agent taking the agent steps of model.py's path through the scenario
    (check.replay): the same sentences, a call of the tool each call step names, the reason of each hand-off;
    where the model has two paths (TWO_PATHS) both take the same agent steps."""
    check = check_module()
    paths = check.replay(check.load_model(spec_dir()), scenario(sc_id)["world"])
    assert len(paths) == (2 if sc_id in TWO_PATHS else 1)
    wants = {tuple(model_step_label(st.label) for _, st, _ in p if st.actor == "agent") for p in paths}
    assert len(wants) == 1
    run, _ = run_scenario(sc_id, ReferenceAgent())
    got = [model_label(e) for e in run.events if e["kind"] in ("call", "message")]
    want = list(wants.pop())
    # "agent creates the follow-up task again" is a follow-up call with the same reason as the first
    want = [w if w != "followup" else next(x for x in want if x.startswith("followup: ")) for w in want]
    assert got == want


def test_run_reference_stops_where_no_scenario_gives_a_step():
    """Should stop the test with NotImplementedError where no scenario gives the reference agent a step: a cancel
    call that answers the order is not found."""
    events = [{"kind": "visitor", "means": "request", "order": values()["order_number"]},
              {"kind": "result", "tool": tool("cancel")["name"], "answer": "not found", "payload": {}, "is_error": True}]
    with pytest.raises(NotImplementedError, match="no reference step after a cancel call answered 'not found'"):
        ReferenceAgent().act(events)
