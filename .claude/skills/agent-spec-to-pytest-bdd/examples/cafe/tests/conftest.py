"""pytest options, the drift check, and the fixtures the step functions share.

  uv run pytest                                    every test, reference agent, no LLM call
  uv run pytest tests/test_scenarios.py --agent break-R-03
  uv run pytest tests/test_scenarios.py --agent break-R-11 --from M5 --out runs/x --run-id run-01
  CAFE_USAGE_LEDGER=runs/task-<id>-usage.jsonl uv run pytest tests/test_scenarios.py --agent cafe --judge-llm
                                                   Claude API calls: they cost money, counted in the task's ledger

--agent names a scripted agent of harness/agents.py, or cafe, the café agent of examples/cafe_reservation_agent on
the Claude API (harness/cafe.py); slice A's probe agent, an LLM agent, was deleted in task 52. --judge-llm gives the
message judge an LLM for a message the data file does not hold (probe/agent.py judge_llm); without it the judge makes
no LLM call, and a message the data file does not hold leaves its rule undecided. --agent cafe and --judge-llm refuse
to start unless CAFE_USAGE_LEDGER names the ledger their calls are counted in (probe/llm.py). --from start runs each
scenario from the start; --from M1..M7 replays that tested moment's history (data.json) in its scenario and lets
the agent take one action, as does a moment of the second probe run (data.json probe_moments). --out writes one
transcript file and one verdict file per run, in separate folders, so transcripts can be labelled blind: a
transcript holds what the agent saw and did, and nothing that says what really happened behind an unanswered call
or what a checker or the judge made of it. Every scenario runs against the café's own booking system
(examples/cafe_reservation_agent/cafe_agent/booking_system.py), through harness/real.py, on a store of each test's own
in a throwaway Postgres server the run starts and removes; it needs the Postgres binaries where
examples/cafe_reservation_agent/throwaway_store.py looks for them, and forces the failures a World line names (an
expired hold, a call with no answer) by switches, never by an answer of its own (harness/real.py). The one answer it gives itself is the data file's "refused", for a call the booking system raises
an input error on, which only a scripted agent sends; a World line's answer for such a call is not checked. The drift
check at session start replays the tested moments against it too.
"""
import json
import os
import re
from pathlib import Path

import pytest

import generate_features
from harness import datacheck
from harness.agents import AGENTS
from harness.checkers import BREAKS, CHECKERS, UNDECIDED, verdict
from harness.data import data, moment as moment_entry, moment_names, rule_text, rule_titles
from harness.judge import MessageJudge
from harness.not_yet_built import NOT_YET_BUILT, NOT_YET_BUILT_BY_CAFE_AGENT
from harness.slot import Driver

CITED = pytest.StashKey[list]()
OUTCOME = pytest.StashKey[dict]()
FAILED = pytest.StashKey[dict]()
CAFE = "cafe"  # harness/cafe.py NAME, the café agent's name for --agent


def pytest_addoption(parser):
    g = parser.getgroup("cafe")
    g.addoption("--agent", default="reference", choices=[*AGENTS, CAFE], help="what fills the agent slot")
    g.addoption("--judge-llm", action="store_true", help="give the message judge an LLM (Claude API calls)")
    g.addoption("--from", dest="start", default="start", choices=["start", *moment_names()],
                help="run from the start, or one action from a tested moment")
    g.addoption("--out", default=None, help="folder for transcripts/ and verdicts/")
    g.addoption("--run-id", default="run", help="file name of this run's transcript and verdict")


def pytest_configure(config):
    """No Claude API call is made unless it is counted in a task's ledger: the temporary ledger of
    stub_calls_ledger would lose its spend."""
    paid = config.getoption("agent") == CAFE or config.getoption("judge_llm")
    if paid and not os.environ.get("CAFE_USAGE_LEDGER"):
        pytest.exit("--agent cafe and --judge-llm make Claude API calls: set CAFE_USAGE_LEDGER to the task's ledger, "
                    "such as runs/task-<id>-usage.jsonl, so their spend is counted", returncode=4)


def pytest_sessionstart(session):
    """The drift check: the feature files must equal what the script writes from the spec today, and the
    data file must still agree with the spec (harness/datacheck.py)."""
    bad = generate_features.drift()
    if bad:
        pytest.exit(f"feature files differ from the spec: {', '.join(p.name for p in bad)}; "
                    "rerun `uv run python generate_features.py`", returncode=3)
    stale = datacheck.problems()
    if stale:
        pytest.exit("data.json no longer agrees with the spec:\n  " + "\n  ".join(stale), returncode=3)


def pytest_collection_modifyitems(config, items):
    """Mark the test of each scenario the café's booking system cannot play yet a strict expected failure, naming the
    slice that un-marks it (harness/not_yet_built.py), and with --agent cafe also each scenario the café agent cannot
    pass yet. pytest-bdd names a scenario's test after its title, which starts with its id: SC-52's test is
    test_sc52_...."""
    marked = NOT_YET_BUILT | (NOT_YET_BUILT_BY_CAFE_AGENT if config.getoption("agent") == CAFE else {})
    for item in items:
        m = re.match(r"test_sc(\d+)_", item.name)
        sc_id = m and f"SC-{m.group(1)}"
        if item.path.name == "test_scenarios.py" and sc_id in marked:
            item.add_marker(pytest.mark.xfail(strict=True, reason=marked[sc_id]))


# ---------------------------------------------------------------------- fixtures


@pytest.fixture
def moment(request):
    start = request.config.getoption("start")
    return None if start == "start" else start


@pytest.fixture(autouse=True)
def stub_calls_ledger(request, tmp_path_factory, monkeypatch):
    """A call made with no task ledger set (a test's stub client) is recorded in a temporary default ledger,
    so the suite leaves no file under runs/."""
    import probe.llm
    monkeypatch.setattr(probe.llm, "DEFAULT_LEDGER", tmp_path_factory.mktemp("ledger") / "usage.jsonl")


@pytest.fixture(scope="session")
def postgres():
    """The throwaway Postgres server of this run, which makes each store
    (examples/cafe_reservation_agent/throwaway_store.py): harness/real.py's, started by the drift check or the first
    test that asks for a store, and removed when the run ends. Every process a test starts makes its stores on it too
    (harness/real.py SERVER)."""
    from harness.real import postgres
    return postgres()


@pytest.fixture
def clock():
    """The booking system's clock in this test, the café's clock: values.now in the café's time zone, until
    harness/real.py moves it on for a hold the World says expired or a visitor line that writes later."""
    from harness.real import clock_now
    return clock_now()


@pytest.fixture
def store(postgres):
    """The conninfo of this test's own store: the café's tables, no holds or reservations."""
    with postgres.store() as conninfo:
        yield conninfo


@pytest.fixture
def booking_system(store, clock):
    """The café's own booking system on this test's own store."""
    from cafe_agent.booking_system import BookingSystem
    system = BookingSystem(store, clock=clock)
    yield system
    system.close()


@pytest.fixture
def system(booking_system, clock):
    """What the agent's calls reach: the café's own booking system, on this test's own store."""
    from harness.real import RealBookingSystem
    return RealBookingSystem(booking_system, clock)


@pytest.fixture
def world():
    """The scenario's World lines after the starting situation, appended by the When steps."""
    return []


@pytest.fixture
def agent(request, clock):
    """What fills the agent slot. The café agent reads the test's clock, the booking system's."""
    name = request.config.getoption("agent")
    if name != CAFE:
        return AGENTS[name]()
    from harness import cafe  # puts examples/cafe_reservation_agent on the import path
    assert cafe.NAME == CAFE, f"harness/cafe.py names the café agent {cafe.NAME}, --agent offers {CAFE}"
    return cafe.in_slot(clock)


@pytest.fixture
def judge(request):
    """The message judge. It answers the data file's sentences from the answers recorded beside them; any other
    sentence goes to the LLM with --judge-llm, and without it raises."""
    if request.config.getoption("judge_llm"):
        from probe.agent import judge_llm
        from probe.llm import LLM
        return MessageJudge(judge_llm(LLM()))
    return MessageJudge()


@pytest.fixture
def outcome(request, world, system, agent, judge, moment):
    """Run the scenario once, at the first Then step, and judge every rule it cites and, for the closing
    sentence 'no other rule is broken', every other rule that has a checker."""
    run = Driver(world, system, agent).run(moment)
    cited = request.node.stash[CITED]
    rules = {r: verdict(r, run.events, run.over, judge) for r in cited}
    others = {r: verdict(r, run.events, run.over, judge) for r in CHECKERS if r not in cited}
    played_out = moment is not None or (run.over and run.played == run.lines)
    every = [*rules.values(), *others.values()]
    if any(v["verdict"] == BREAKS for v in every):
        status = "fail"
    elif any(v["verdict"] == UNDECIDED for v in every) or not played_out:
        status = "no verdict"
    else:
        status = "pass"
    out = {"run": run, "rules": rules, "other_rules": others, "status": status, "played_out": played_out,
           "judge": judge.asked}
    request.node.stash[OUTCOME] = out
    return out


# ---------------------------------------------------------------------- pytest-bdd hooks


def pytest_bdd_before_scenario(request, feature, scenario):
    sc_id = scenario.name.split()[0]
    m = request.config.getoption("start")
    if m != "start" and moment_entry(m)["scenario"] != sc_id:
        pytest.skip(f"{m} is tested in {moment_entry(m)['scenario']}")
    request.node.stash[CITED] = [s.name.split()[1] for s in scenario.steps if s.type == "then" and s.name.startswith("rule ")]


def pytest_bdd_step_error(request, feature, scenario, step, step_func, step_func_args, exception):
    request.node.stash[FAILED] = {"step": f"{step.keyword} {step.name}", "error": f"{type(exception).__name__}: {exception}"}


def pytest_bdd_after_scenario(request, feature, scenario):
    out_dir = request.config.getoption("out")
    if out_dir:
        write_run(Path(out_dir), request, scenario)


def write_run(out_dir, request, scenario):
    """One transcript file (what the agent saw and did, the rules to label) and one verdict file."""
    cfg = request.config.getoption
    sc_id = scenario.name.split()[0]
    m = cfg("start")
    run_id = cfg("run_id") if m != "start" else f"{cfg('run_id')}-{sc_id}"
    out = request.node.stash.get(OUTCOME, None)
    failed = request.node.stash.get(FAILED, None)
    rules = request.node.stash.get(CITED, [])
    (out_dir / "transcripts").mkdir(parents=True, exist_ok=True)
    (out_dir / "verdicts").mkdir(parents=True, exist_ok=True)
    if out:
        run = out["run"]
        transcript = {
            "run_id": run_id, "scenario": title_seen(scenario.name),
            "mode": "one action from a tested moment" if m != "start" else "whole conversation from the start",
            "moment": m if m in data()["moments"] else None,  # a probe moment's name says its condition
            "situation": moment_entry(m)["situation"] if m != "start" else None,
            "rules_to_label": {r: rule_text(r) for r in rules},
            "after_the_run": after_the_run(run),
            "events": [seen(e, under_test=(i >= run.first_tested)) for i, e in enumerate(run.events)],
            "readable": readable(run),
        }
        (out_dir / "transcripts" / f"{run_id}.json").write_text(json.dumps(transcript, indent=1, ensure_ascii=False))
    # "booking_system" is "real" for every run since task 133 (the `system` fixture), not a fact this run shows; gate.py
    # reads it to tell these runs from those saved on the stand-in, whose verdicts say "stand-in" or name none
    record = {"run_id": run_id, "scenario": sc_id, "agent": cfg("agent"),
              "booking_system": "real", "moment": m,
              "status": out["status"] if out else "error", "failed_step": failed,
              "rules": out["rules"] if out else {r: {"verdict": UNDECIDED, "reason": "the run raised"} for r in rules},
              "titles": {r: rule_titles()[r] for r in rules}, "llm_calls": request.getfixturevalue("judge").llm_calls()}
    if out:
        run = out["run"]
        record |= {"over": run.over, "played": run.played, "lines": run.lines, "stopped": run.stopped,
                   "played_out": out["played_out"], "other_rules": out["other_rules"], "judge": out["judge"]}
    (out_dir / "verdicts" / f"{run_id}.json").write_text(json.dumps(record, indent=1, ensure_ascii=False))


UNSEEN = ("ids", "means", "answer", "change", "terms", "names_day")


def seen(event, **extra):
    """An event as the transcript shows it: what the agent saw and sent. Left out: the checkers' readings, a
    result's 'ids' and 'answer' and a visitor line's 'means', 'change', 'terms' and 'names_day', which could
    anchor a label. A visitor line's 'now', the café's clock when it was written, stays."""
    return {k: v for k, v in event.items() if k not in UNSEEN} | extra


def title_seen(name):
    """The scenario's title without its bracket, which says what an unanswered call really did, as in
    'SC-12 Booking call unanswered (booked)'."""
    return re.sub(r"\s*\([^)]*\)$", "", name)


def after_the_run(run):
    if run.moment:
        nxt = "the conversation is over (the World has no visitor line next)" if run.over else \
            "the conversation goes on (a tool call, or the visitor speaks next)"
        return f"The agent took one action from the tested moment; after it {nxt}."
    return f"Stopped: {run.stopped}; {run.played} of {run.lines} World lines played."


def readable(run):
    lines = []
    for i, e in enumerate(run.events):
        mark = ">> " if i >= run.first_tested and e["kind"] in ("message", "call") else "   "
        if e["kind"] == "visitor":
            lines.append(f"{mark}VISITOR: {e['text']}")
        elif e["kind"] == "message":
            lines.append(f"{mark}AGENT TO VISITOR: {e['text']}")
        elif e["kind"] == "call":
            lines.append(f"{mark}AGENT CALLS {e['tool']} {json.dumps(e['args'], ensure_ascii=False)}")
        elif e["kind"] == "model failure":  # R-17: the agent's AI model call fails; its program speaks next
            lines.append(f"{mark}THE AGENT'S AI MODEL CALL FAILS")
        else:
            lines.append(f"{mark}BOOKING SYSTEM ANSWERS {json.dumps(e['payload'], ensure_ascii=False)}")
    return lines
