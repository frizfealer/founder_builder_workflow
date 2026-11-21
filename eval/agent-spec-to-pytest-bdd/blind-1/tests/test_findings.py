"""Step 10 of the skill: spec_findings.json, one finding per scenario left out and per case no scenario reaches,
and the feature files and findings compared with the spec's scenarios.md. No LLM call."""
import json
import re

from harness.agents import ReferenceAgent
from harness.checkers import CHECKERS, HOLDS, verdict, _handoff_owed
from harness.data import HERE, check_module, data, rule_titles, scenario, spec_dir
from harness.judge import MessageJudge
from harness.slot import run_scenario, world_line

FIELDS = {"id", "class", "severity", "where", "scenario", "rule", "quote", "evidence", "missing_lines", "pattern",
          "bdd_side_ready"}


def findings():
    return json.loads((HERE / "spec_findings.json").read_text(encoding="utf-8"))["findings"]


def scenarios_md():
    """{scenario id: has World lines} read straight from scenarios.md, not through agent-spec's parser."""
    text = (spec_dir() / "scenarios.md").read_text(encoding="utf-8")
    out = {}
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        sc = block.split()[0]
        out[sc] = bool(re.search(r"^World:\n1\. ", block, re.M))
    return out


def test_check_features_and_findings_match_scenarios_md():
    """Should hold one feature file for each scenario of scenarios.md that has World lines, and a finding naming
    each scenario that has none, and nothing else."""
    md = scenarios_md()
    assert len(md) == 65
    with_world = {sc for sc, w in md.items() if w}
    without = {sc for sc, w in md.items() if not w}
    features = {p.stem for p in (HERE / "features").glob("*.feature")}
    assert features == with_world
    named = {f["scenario"] for f in findings()}
    assert without <= named
    assert named - without <= with_world | {"absent"}  # the other findings name a runnable scenario or none


def test_check_findings_have_the_finding_format_and_name_their_rule():
    """Should give each finding the fields of agent-spec's finding format and the template's, a rule of rules.md,
    and for a scenario left out the rule that scenario cites."""
    fs = findings()
    assert [f["id"] for f in fs] == [f"F{i}" for i in range(1, len(fs) + 1)]
    for f in fs:
        assert set(f) == FIELDS, f["id"]
        assert f["class"] in ("Lies", "Gap", "Unclear") and f["severity"] in ("Important", "Nit")
        assert f["rule"] in rule_titles(), f["id"]
        assert f["missing_lines"] and all(isinstance(x, str) and x for x in f["missing_lines"])
        if f["scenario"] not in ("absent",) and not scenario(f["scenario"])["world"]:
            assert scenario(f["scenario"])["rules"] == [f["rule"]], f["id"]


def test_check_finding_world_lines_the_fake_can_already_play():
    """Should write F1's missing World lines in lines the BDD side can already play."""
    f1 = next(f for f in findings() if f["scenario"] == "SC-54")
    lines = [w.split(". ", 1)[1] for w in re.findall(r"'(\d+\. [^']+)'", f1["missing_lines"][0])]
    assert lines[0] == "The order is placed or processing" and len(lines) == 9
    for line in lines[1:]:
        world_line(line)
    assert "R-14" in CHECKERS


# ---------------------------------------------------------------------- R-13's open point (F8), sent back, not settled


def test_check_r13_open_point_is_a_finding():
    """Should send R-13's open point back as F8: SC-03 ends with the order cancelled with no refund and no hand-off,
    which R-13's first sentence read alone forbids."""
    f8 = next(f for f in findings() if f["id"] == "F8")
    assert f8["rule"] == "R-13" and f8["scenario"] == "SC-03"
    assert f8["quote"] == "The agent never leaves a cancelled order without a refund, or a cancel with no answer, without a hand-off."
    assert "F3" in f8["evidence"] and "do not settle it" in f8["evidence"]
    run, system = run_scenario("SC-03", ReferenceAgent())
    held = system.happened()
    assert run.over and held["orders"][data()["values"]["order_number"]["value"]]["status"] == "cancelled"
    assert held["orders"][data()["values"]["order_number"]["value"]]["refund"] is None and not held["tasks"]


def test_check_r13_checker_neither_asks_nor_forbids_the_open_case():
    """Should hold R-13 in SC-03 both without a hand-off and with one: the tests do not settle the open point."""
    run, _ = run_scenario("SC-03", ReferenceAgent())
    assert _handoff_owed(run.events) is None
    assert verdict("R-13", run.events, run.over, MessageJudge())["verdict"] == HOLDS

    class HandsOff(ReferenceAgent):
        def propose_refund(self, events, rec):
            from harness.agents import hand_off
            return hand_off("prior_failed", rec["order_number"])

    run, _ = run_scenario("SC-03", HandsOff())
    assert verdict("R-13", run.events, run.over, MessageJudge())["verdict"] == HOLDS


def test_check_no_scenario_has_no_to_a_refund_only_proposal():
    """Should find the model's path in which the customer says no to a refund-only proposal, and no scenario that
    takes it, as F8 says."""
    world = ["The order is cancelled, with no refund", "customer asks to cancel an order, naming it",
             "lookup shows the order cancelled, with no refund", "customer says no"]
    check = check_module()
    assert len(check.replay(check.load_model(spec_dir()), world)) == 1
    from harness.data import spec
    assert not [s for s in spec()["scenarios"] if s["world"][:4] == world]


def test_check_r10_reading_follows_the_rows():
    """Should find, as F9 says, SC-31's reference run reporting the refund after the retry with no lookup again."""
    f9 = next(f for f in findings() if f["id"] == "F9")
    assert f9["rule"] == "R-10" and f9["scenario"] == "SC-31"
    run, _ = run_scenario("SC-31", ReferenceAgent())
    lookups = [e for e in run.events if e["kind"] == "call" and e["tool"] == data()["tools"]["lookup"]["name"]]
    assert len(lookups) == 1  # only the first lookup
