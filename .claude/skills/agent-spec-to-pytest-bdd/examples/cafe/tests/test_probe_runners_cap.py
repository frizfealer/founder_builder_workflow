"""Task 175: probe/run_probe2.py and probe/run_part2.py keep within the task's spending cap, as gate.py, judge_check.py
and probe/judge_test.py do (tasks 166 and 171).

What each test serves of task 175's done_means:
1. each runner takes the task's cap as a required --cap with no default, and starts no run whose cost could take the
   ledger past it, judged through probe/money.py's Cap from the larger of RUN_BOUND and MARGIN times the most a run
   has cost: a ledger written by the test, a run refused that could pass the cap and a run started that could not,
   and the script refusing to start without --cap;
2. neither runner, nor probe/money.py, keeps a fixed stop amount;
3. judge_check.py's docstring says a case is judged from MARGIN times the dearest case.
The summary tests serve a finding of task 175's review: each runner's summary records the cap its runs were given.
No test here calls a model: each run's pytest and the preflight's client are stubbed.
"""
import json
import os
import re
from types import SimpleNamespace

import pytest

import judge_check
import probe.llm
from probe import money, run_part2, run_probe2
from probe.llm import LLM, cost
from probe.money import MARGIN
from stub_api import StubClient
from test_cap_and_stop import ledger_with
from test_probe2 import fake_runs


def costing(run, ledger, usd, started):
    """subprocess.run in place of a run's pytest: run(cmd), then record in the ledger a call costing usd, tagged as
    probe/llm.py tags a run's calls, with CAFE_USAGE_SOURCE as the runner set it for the run; each run id is appended
    to started as it starts."""
    def fake(cmd, **kw):
        started.append(cmd[cmd.index("--run-id") + 1])
        out = run(cmd, **kw)
        ledger_with(ledger, usd, source=os.environ["CAFE_USAGE_SOURCE"])
        return out
    return fake


@pytest.fixture
def ledger(tmp_path, monkeypatch):
    """The task's ledger in a temporary file, holding 1 USD already spent, and the environment variables the runners
    set put back after."""
    path = tmp_path / "usage.jsonl"
    ledger_with(path, 1.0)
    monkeypatch.setattr(money, "LEDGER", path)
    monkeypatch.setenv("CAFE_USAGE_LEDGER", str(path))
    monkeypatch.setenv("CAFE_USAGE_SOURCE", "")
    return path


# ---------------------------------------------------------------------- probe/run_probe2.py


def test_run_probe2_refuses_a_first_run_that_could_pass_the_cap_from_its_stated_bound(tmp_path, monkeypatch, ledger):
    """Should refuse the first run, starting no pytest, when the ledger's spend and RUN_BOUND would pass the cap."""
    started = []
    monkeypatch.setattr(run_probe2.subprocess, "run", costing(fake_runs(tmp_path, set()), ledger, 0.05, started))
    with pytest.raises(SystemExit) as stop:
        run_probe2.run_all(1.0 + run_probe2.RUN_BOUND - 0.0001, tmp_path)
    assert started == []
    assert str(stop.value).startswith(f"stopped before run-01: 1.0000 USD spent, and run-01 could cost "
                                      f"{run_probe2.RUN_BOUND:.4f} USD")
    assert not list((tmp_path / "verdicts").glob("run-*.json"))


def test_run_probe2_starts_a_run_that_could_not_pass_the_cap_and_refuses_the_next_that_could(tmp_path, monkeypatch,
                                                                                              ledger):
    """Should start the first run when the ledger's spend and RUN_BOUND keep within the cap; and refuse the second when
    MARGIN times the first run's cost, as the ledger tags it, would pass the cap, though RUN_BOUND would not."""
    started, run_cost = [], 2 * run_probe2.RUN_BOUND
    monkeypatch.setattr(run_probe2.subprocess, "run", costing(fake_runs(tmp_path, set()), ledger, run_cost, started))
    cap = 1.0 + run_cost + run_probe2.RUN_BOUND + 0.0001  # room for the first run and the second's stated bound
    with pytest.raises(SystemExit) as stop:
        run_probe2.run_all(cap, tmp_path)
    assert started == ["run-01"]
    assert str(stop.value).startswith(f"stopped before run-02: {1.0 + run_cost:.4f} USD spent, and run-02 could cost "
                                      f"{MARGIN * run_cost:.4f} USD")
    assert [p.name for p in (tmp_path / "verdicts").glob("run-*.json")] == ["run-01.json"]


def test_run_probe2_main_hands_its_cap_to_the_runs(tmp_path, monkeypatch, ledger):
    """Should judge the first run, started from the command line, against the --cap given and task 56's ledger."""
    started = []
    monkeypatch.setattr(run_probe2, "OUT", tmp_path)
    monkeypatch.setattr(money, "SUMMARY", tmp_path / "money.json")  # main writes it after the runs
    monkeypatch.setattr(run_probe2.subprocess, "run", costing(fake_runs(tmp_path, set()), ledger, 0.05, started))
    cap = 1.0 + run_probe2.RUN_BOUND - 0.0001
    with pytest.raises(SystemExit) as stop:
        run_probe2.main(["--cap", str(cap)])
    assert started == []
    assert str(stop.value) == (f"stopped before run-01: 1.0000 USD spent, and run-01 could cost "
                               f"{run_probe2.RUN_BOUND:.4f} USD, which would take the ledger past the cap of {cap} USD")


def test_run_probe2_summary_records_the_cap_the_runs_were_given(tmp_path, monkeypatch, ledger):
    """Should record in the summary the --cap the runs were given; with --summary alone, the cap the saved summary
    records, and none when no summary was saved."""
    monkeypatch.setattr(run_probe2, "OUT", tmp_path)
    monkeypatch.setattr(money, "SUMMARY", tmp_path / "money.json")
    monkeypatch.setattr(run_probe2.subprocess, "run", fake_runs(tmp_path, set()))
    saved = tmp_path / "verdicts" / "summary.json"
    run_probe2.main(["--cap", "3.5"])
    assert json.loads(saved.read_text())["money"]["task_56_cap_usd"] == 3.5
    run_probe2.main(["--summary", "--cap", "4.5"])
    assert json.loads(saved.read_text())["money"]["task_56_cap_usd"] == 3.5
    saved.unlink()
    run_probe2.main(["--summary"])
    assert json.loads(saved.read_text())["money"]["task_56_cap_usd"] is None


def test_run_probe2_cap_is_required_with_no_default(monkeypatch, capsys):
    """Should refuse to start the runs when not given the task's spending cap."""
    monkeypatch.setattr(run_probe2, "run_all", lambda *a, **kw: pytest.fail("ran without a cap"))
    with pytest.raises(SystemExit) as stop:
        run_probe2.main([])
    assert stop.value.code == 2 and "--cap is required" in capsys.readouterr().err


# ---------------------------------------------------------------------- probe/run_part2.py


def part2_run(cmd, **kw):
    """A run's pytest in place: its verdict file only, passing."""
    rid = cmd[cmd.index("--run-id") + 1]
    (run_part2.OUT / "verdicts" / f"{rid}.json").write_text(json.dumps({"run_id": rid, "status": "pass", "usage": []}))
    return SimpleNamespace(stdout="")


@pytest.fixture
def part2(tmp_path, monkeypatch):
    """run_part2 writing to a temporary folder, its preflight's client stubbed; returns that client."""
    client = StubClient([("text", "ok")])
    monkeypatch.setattr(run_part2, "OUT", tmp_path / "part2")
    monkeypatch.setattr(probe.llm, "LLM", lambda: LLM(client))
    return client


def preflight_cost():
    """What the stubbed preflight call costs: the stub's usage, 1000 tokens in and 100 out."""
    return cost([{"input_tokens": 1000, "output_tokens": 100, "cache_read_input_tokens": 0,
                  "cache_creation_input_tokens": 0}])


def test_run_part2_refuses_the_preflight_when_it_could_pass_the_cap(tmp_path, monkeypatch, ledger, part2):
    """Should refuse the preflight, sending no call, when the ledger's spend and RUN_BOUND would pass the cap."""
    started = []
    monkeypatch.setattr(run_part2.subprocess, "run", costing(part2_run, ledger, 0.5, started))
    with pytest.raises(SystemExit) as stop:
        run_part2.run_all(ledger, 1.0 + run_part2.RUN_BOUND - 0.0001)
    assert part2.requests == [] and started == []
    assert str(stop.value).startswith(f"stopped before preflight: 1.0000 USD spent, and preflight could cost "
                                      f"{run_part2.RUN_BOUND:.4f} USD")
    assert not (run_part2.OUT / "verdicts" / "preflight-usage.json").exists()


def test_run_part2_refuses_a_first_run_that_could_pass_the_cap_from_its_stated_bound(tmp_path, monkeypatch, ledger,
                                                                                       part2):
    """Should make the preflight call and then refuse the first run, starting no pytest, when the ledger's spend, the
    preflight's included, and RUN_BOUND would pass the cap."""
    started = []
    monkeypatch.setattr(run_part2.subprocess, "run", costing(part2_run, ledger, 0.5, started))
    with pytest.raises(SystemExit) as stop:
        run_part2.run_all(ledger, 1.0 + run_part2.RUN_BOUND + preflight_cost() / 2)
    assert len(part2.requests) == 1 and started == []
    assert str(stop.value).startswith(f"stopped before run-01: {1.0 + preflight_cost():.4f} USD spent, and run-01 "
                                      f"could cost {run_part2.RUN_BOUND:.4f} USD")


def test_run_part2_starts_a_run_that_could_not_pass_the_cap_and_refuses_the_next_that_could(tmp_path, monkeypatch,
                                                                                             ledger, part2):
    """Should start the first run when the ledger's spend and RUN_BOUND keep within the cap; and refuse the second when
    MARGIN times the first run's cost, as the ledger tags it, would pass the cap, though RUN_BOUND would not."""
    started, run_cost = [], 2 * run_part2.RUN_BOUND
    monkeypatch.setattr(run_part2.subprocess, "run", costing(part2_run, ledger, run_cost, started))
    spent = 1.0 + preflight_cost() + run_cost
    with pytest.raises(SystemExit) as stop:
        run_part2.run_all(ledger, spent + run_part2.RUN_BOUND + 0.0001)
    assert started == ["run-01"]
    assert str(stop.value).startswith(f"stopped before run-02: {spent:.4f} USD spent, and run-02 could cost "
                                      f"{MARGIN * run_cost:.4f} USD")


def test_run_part2_main_hands_its_cap_and_ledger_to_the_runs(tmp_path, monkeypatch, ledger, part2):
    """Should judge the preflight, started from the command line, against the --cap and --ledger given."""
    monkeypatch.setattr(run_part2.subprocess, "run", lambda *a, **kw: pytest.fail("started a run"))
    cap = 1.0 + run_part2.RUN_BOUND - 0.0001
    with pytest.raises(SystemExit) as stop:
        run_part2.main(["--ledger", str(ledger), "--cap", str(cap)])
    assert part2.requests == []
    assert str(stop.value) == (f"stopped before preflight: 1.0000 USD spent, and preflight could cost "
                               f"{run_part2.RUN_BOUND:.4f} USD, which would take the ledger past the cap of {cap} USD")


def test_run_part2_summary_records_the_cap_the_runs_were_given(tmp_path, monkeypatch, ledger):
    """Should record in the summary the --cap the runs were given; with --summary alone, the cap the saved summary
    records, and none when no summary was saved."""
    monkeypatch.setattr(run_part2, "OUT", tmp_path / "part2")
    monkeypatch.setattr(run_part2, "run_all", lambda *a: None)  # the summary of no run
    (tmp_path / "part2" / "verdicts").mkdir(parents=True)
    saved = tmp_path / "part2" / "verdicts" / "summary.json"
    run_part2.main(["--ledger", str(ledger), "--cap", "3.5"])
    assert json.loads(saved.read_text())["money"]["cap_usd"] == 3.5
    run_part2.main(["--summary", "--cap", "4.5"])
    assert json.loads(saved.read_text())["money"]["cap_usd"] == 3.5
    saved.unlink()
    run_part2.main(["--summary"])
    assert json.loads(saved.read_text())["money"]["cap_usd"] is None


@pytest.mark.parametrize("args", [[], ["--ledger", "runs/task-999-usage.jsonl"]])
def test_run_part2_cap_is_required_with_no_default(args, monkeypatch, capsys):
    """Should refuse to start the preflight and the runs when not given the task's spending cap."""
    monkeypatch.setattr(run_part2, "run_all", lambda *a, **kw: pytest.fail("ran without a cap"))
    with pytest.raises(SystemExit) as stop:
        run_part2.main(args)
    assert stop.value.code == 2 and "--cap is required" in capsys.readouterr().err


# ---------------------------------------------------------------------- lines 2 and 3


@pytest.mark.parametrize("module", [run_probe2, run_part2, money])
def test_keeps_no_fixed_stop_amount(module):
    """Should keep no fixed stop amount, its usage text included: the task's cap replaced it."""
    assert not re.search(r"stop[_-]at", open(module.__file__, encoding="utf-8").read(), re.IGNORECASE)


def test_judge_check_docstring_says_margin_times_the_dearest_case():
    """Should say, as probe/money.py's Cap does, that a case could cost MARGIN times the dearest case."""
    assert "the larger of CASE_BOUND and MARGIN times the\nmost a case of a judge check has cost" in judge_check.__doc__
