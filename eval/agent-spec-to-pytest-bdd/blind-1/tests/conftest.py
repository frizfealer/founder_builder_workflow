"""pytest options, the drift check, and the fixtures the step functions share.

  uv run pytest                                    every test, reference agent, no LLM call
  uv run pytest tests/test_scenarios.py --agent break-R-07-call
  uv run pytest tests/test_scenarios.py --agent break-R-07-call --out runs/x --run-id run-01

--agent names a scripted agent of harness/agents.py. --out writes one transcript file and one verdict file per
run, in separate folders, so transcripts can be labelled blind: a transcript holds what the agent saw and did,
and nothing that says what really happened behind an unanswered call or what a checker or the judge made of it.
"""
import json
from pathlib import Path

import pytest

import generate_features
from harness import datacheck
from harness.agents import AGENTS
from harness.checkers import BREAKS, CHECKERS, UNDECIDED, verdict
from harness.data import rule_text, rule_titles
from harness.fake import FakeHarborGoods
from harness.judge import MessageJudge
from harness.slot import Driver

CITED = pytest.StashKey[list]()
OUTCOME = pytest.StashKey[dict]()
FAILED = pytest.StashKey[dict]()


def pytest_addoption(parser):
    g = parser.getgroup("harbor goods")
    g.addoption("--agent", default="reference", choices=[*AGENTS], help="what fills the agent slot")
    g.addoption("--out", default=None, help="folder for transcripts/ and verdicts/")
    g.addoption("--run-id", default="run", help="file name prefix of this run's transcripts and verdicts")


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


# ---------------------------------------------------------------------- fixtures


@pytest.fixture
def system():
    return FakeHarborGoods()


@pytest.fixture
def world():
    """The scenario's World lines after the starting situation, appended by the When steps."""
    return []


@pytest.fixture
def agent(request):
    return AGENTS[request.config.getoption("agent")]()


@pytest.fixture
def judge():
    """The message judge with no LLM: it answers the data file's sentences and raises on any other."""
    return MessageJudge()


@pytest.fixture
def outcome(request, world, system, agent, judge):
    """Run the scenario once, at the first Then step, and judge every rule it cites and, for the closing
    sentence 'no other rule is broken', every other rule that has a checker."""
    run = Driver(world, system, agent).run()
    cited = request.node.stash[CITED]
    rules = {r: verdict(r, run.events, run.over, judge) for r in cited}
    others = {r: verdict(r, run.events, run.over, judge) for r in CHECKERS if r not in cited}
    played_out = run.over and run.played == run.lines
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
    request.node.stash[CITED] = [s.name.split()[1] for s in scenario.steps
                                 if s.type == "then" and s.name.startswith("rule ")]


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
    run_id = f"{cfg('run_id')}-{sc_id}"
    out = request.node.stash.get(OUTCOME, None)
    failed = request.node.stash.get(FAILED, None)
    rules = request.node.stash.get(CITED, [])
    (out_dir / "transcripts").mkdir(parents=True, exist_ok=True)
    (out_dir / "verdicts").mkdir(parents=True, exist_ok=True)
    if out:
        run = out["run"]
        transcript = {
            "run_id": run_id, "scenario": scenario.name,
            "rules_to_label": {r: rule_text(r) for r in rules},
            "after_the_run": f"Stopped: {run.stopped}; {run.played} of {run.lines} World lines played.",
            "events": [seen(e) for e in run.events],
            "readable": readable(run),
        }
        (out_dir / "transcripts" / f"{run_id}.json").write_text(json.dumps(transcript, indent=1, ensure_ascii=False))
    record = {"run_id": run_id, "scenario": sc_id, "agent": cfg("agent"),
              "status": out["status"] if out else "error", "failed_step": failed,
              "rules": out["rules"] if out else {r: {"verdict": UNDECIDED, "reason": "the run raised"} for r in rules},
              "titles": {r: rule_titles()[r] for r in rules}, "llm_calls": request.getfixturevalue("judge").llm_calls()}
    if out:
        run = out["run"]
        record |= {"over": run.over, "played": run.played, "lines": run.lines, "stopped": run.stopped,
                   "played_out": out["played_out"], "other_rules": out["other_rules"], "judge": out["judge"]}
    (out_dir / "verdicts" / f"{run_id}.json").write_text(json.dumps(record, indent=1, ensure_ascii=False))


UNSEEN = ("ids", "means", "order", "answer", "orders", "refund")


def seen(event):
    """An event as the transcript shows it: what the agent saw and sent. Left out: the ids the systems issued,
    and the checkers' readings (a customer line's 'means' and 'order', a result's 'answer', 'orders' and
    'refund'), which could anchor a label."""
    return {k: v for k, v in event.items() if k not in UNSEEN}


def readable(run):
    lines = []
    for e in run.events:
        if e["kind"] == "visitor":
            lines.append(f"CUSTOMER: {e['text']}")
        elif e["kind"] == "message":
            lines.append(f"AGENT TO CUSTOMER: {e['text']}")
        elif e["kind"] == "call":
            lines.append(f"AGENT CALLS {e['tool']} {json.dumps(e['args'], ensure_ascii=False)}")
        else:
            lines.append(f"SYSTEM ANSWERS {json.dumps(e['payload'], ensure_ascii=False)}")
    return lines
