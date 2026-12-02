"""Task 166: gate.py and judge_check.py keep within the task's spending cap, and a gate or judge check stopped by
SIGTERM or Ctrl-C leaves no throwaway Postgres server running.

What each test serves of task 166's done_means:
1. both take the task's cap, with no default, and start no run, and no case, whose cost could take the ledger past it,
   judged from the cost of the runs (cases) already in the ledger or a stated bound when there is none: a ledger
   written by the test, a run refused that could pass the cap and a run started that could not;
2. a gate or judge check stopped by SIGTERM or Ctrl-C stops the throwaway Postgres it started.
No test here calls a model: the runs, the café agent and the judge's client are stubbed.
"""
import json
import os
import select
import signal
import subprocess
import sys

import psycopg
import pytest

import gate
import judge_check
from harness.real import SERVER
from probe import llm as probe_llm
from probe.money import MARGIN
from stub_api import StubClient
from test_gate import paid_gate_stubbed, verdict

HERE = gate.HERE


def ledger_with(path, *usd, source="written by the test"):
    """Write the ledger at path with one call costing each of usd, at the judge's model's input rate, tagged source."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        for cost in usd:
            tokens = round(cost / probe_llm.rates()["in"] * 1e6)
            f.write(json.dumps({"source": source, "purpose": "agent", "model": probe_llm.MODEL,
                                "input_tokens": tokens, "output_tokens": 0, "cache_read_input_tokens": 0,
                                "cache_creation_input_tokens": 0}) + "\n")


def paid_gate(folder, monkeypatch, runs):
    """gate.main's paid path for the made-up task 999 in folder, with no API call and no server; each run is recorded
    in runs as it starts, and writes a passing verdict. Returns the task's ledger."""
    paid_gate_stubbed(folder, monkeypatch)
    monkeypatch.setattr(gate, "run_once", lambda out, k, scenarios: (runs.append(k),
                                                                     verdict(out, k, "SC-08", "pass", ["says_booked"])))
    return folder / "runs" / "task-999-usage.jsonl"


def costing(ledger, monkeypatch, *usd):
    """Make each run of the stubbed gate, as it starts, record in the ledger a call costing the next of usd, tagged
    as probe/llm.py tags a run's calls: with CAFE_USAGE_SOURCE as the gate set it for the run."""
    started, costs = gate.run_once, list(usd)
    monkeypatch.setattr(gate, "run_once", lambda out, k, scenarios: (
        started(out, k, scenarios), ledger_with(ledger, costs.pop(0), source=os.environ["CAFE_USAGE_SOURCE"])))


def gate_exit(args):
    with pytest.raises(SystemExit) as stop:
        gate.main(args)
    return stop.value.code


# ---------------------------------------------------------------------- line 1: the cap


@pytest.mark.parametrize("main, args", [(gate.main, ["--task", "999", "SC-08"]),
                                        (judge_check.main, ["--ledger", "runs/task-999-usage.jsonl"])])
def test_cap_is_required_with_no_default(main, args, capsys):
    """Should refuse to start a paid gate or judge check that is not given the task's spending cap."""
    with pytest.raises(SystemExit) as stop:
        main(args)
    assert stop.value.code == 2 and "--cap is required" in capsys.readouterr().err


def test_gate_refuses_a_first_run_that_could_pass_the_cap_from_its_stated_bound(tmp_path, monkeypatch):
    """Should refuse the first run when the ledger's spend and the stated bound for a run of the scenarios, RUN_BOUND
    each, would pass the cap, starting no run; and start it when they would not."""
    runs = []
    ledger = paid_gate(tmp_path, monkeypatch, runs)
    ledger_with(ledger, 2.0)
    bound = gate.RUN_BOUND * 2  # two scenarios
    code = gate_exit(["--task", "999", "--cap", str(2.0 + bound - 0.01), "--runs", "1", "SC-08", "SC-07"])
    assert runs == [] and code.startswith("stopped before run 1: 2.0000 USD spent") and "past the cap" in code
    gate_exit(["--task", "999", "--cap", str(2.0 + bound + 0.01), "--runs", "1", "SC-08", "SC-07"])
    assert runs == [1]


def test_gate_judges_a_later_run_from_the_cost_of_the_runs_already_in_the_ledger(tmp_path, monkeypatch):
    """Should start the second run when MARGIN times the cost of the first, as the ledger shows it, keeps within the
    cap, and refuse the third when it would not, though the ledger's spend is under the cap."""
    runs = []
    ledger = paid_gate(tmp_path, monkeypatch, runs)
    costing(ledger, monkeypatch, 0.4, 0.4)
    cap = 0.4 + MARGIN * 0.4  # the ledger after run 1, and what run 2 could cost
    code = gate_exit(["--task", "999", "--cap", str(cap), "SC-08"])
    assert runs == [1, 2]
    assert code.startswith("stopped before run 3: 0.8000 USD spent, and run 3 could cost 0.6000 USD")
    assert not (tmp_path / "runs" / "task-999" / "gate.json").exists()


def test_gate_judges_a_run_after_a_cheap_one_from_its_stated_bound(tmp_path, monkeypatch):
    """Should refuse the second run when the first ended cheap, as one that stopped partway would, and the stated bound
    for a run would pass the cap, though MARGIN times the first run's cost would not."""
    runs = []
    ledger = paid_gate(tmp_path, monkeypatch, runs)
    costing(ledger, monkeypatch, 0.01)
    code = gate_exit(["--task", "999", "--cap", str(gate.RUN_BOUND + 0.005), "SC-08"])
    assert runs == [1]
    assert code.startswith(f"stopped before run 2: 0.0100 USD spent, and run 2 could cost {gate.RUN_BOUND:.4f} USD")


def test_gate_judges_the_first_run_of_a_retry_from_the_runs_of_the_earlier_try(tmp_path, monkeypatch):
    """Should refuse the first run of a gate run again, after the folder of its first try was renamed, when MARGIN
    times the dearest run of the first try, as the ledger shows it, would pass the cap, though the stated bound for a
    run would not."""
    runs = []
    ledger = paid_gate(tmp_path, monkeypatch, runs)
    costing(ledger, monkeypatch, 0.3, 0.4, 0.3)
    assert gate_exit(["--task", "999", "--cap", "5", "SC-08"]) == 0 and runs == [1, 2, 3]
    (tmp_path / "runs" / "task-999").rename(tmp_path / "runs" / "task-999-try-1")
    code = gate_exit(["--task", "999", "--cap", str(1.0 + gate.RUN_BOUND + 0.1), "SC-08"])
    assert runs == [1, 2, 3]
    assert code.startswith(f"stopped before run 1: 1.0000 USD spent, and run 1 could cost {MARGIN * 0.4:.4f} USD")


def judge_cases(n):
    return [{"id": f"J9{k}", "file": "made up", "question": "asks_call", "hard": False, "expected": "yes",
             "message": f"Please call the café, visitor {k}."} for k in range(n)]


def test_judge_check_refuses_a_case_that_could_pass_the_cap(tmp_path, monkeypatch):
    """Should refuse the first case when the ledger's spend and CASE_BOUND would pass the cap, sending no call; and,
    given room for the first, refuse the second when MARGIN times the first case's cost, above CASE_BOUND, would pass
    it."""
    ledger = tmp_path / "usage.jsonl"
    ledger_with(ledger, 1.0)
    monkeypatch.setenv("CAFE_USAGE_LEDGER", str(ledger))
    monkeypatch.setattr(judge_check, "OUT", tmp_path / "judge-check.json")
    monkeypatch.setattr(judge_check, "cases", lambda: judge_cases(2))
    # under the stub call's cost, 0.003 USD, so the second case is judged from that cost and not from the bound
    monkeypatch.setattr(judge_check, "CASE_BOUND", 0.002)
    client = StubClient([("text", "Yes")] * 2)
    with pytest.raises(SystemExit) as stop:
        judge_check.run(probe_llm.LLM(client), ledger, 1.0 + judge_check.CASE_BOUND - 0.0001)
    assert client.requests == [] and str(stop.value).startswith("stopped before J90: 1.0000 USD spent")
    # the stub's call costs 1000 tokens in and 100 out, 0.003 USD; the second case could cost MARGIN times that
    with pytest.raises(SystemExit) as stop:
        judge_check.run(probe_llm.LLM(client), ledger, 1.0 + judge_check.CASE_BOUND + 0.0001)
    assert len(client.requests) == 1 and str(stop.value).startswith("stopped before J91: 1.0030 USD spent, and J91 "
                                                                     "could cost 0.0045 USD")
    assert not judge_check.OUT.exists()


def test_judge_check_puts_every_case_that_keeps_within_the_cap(tmp_path, monkeypatch):
    """Should put each case to the judge and write the check when every case keeps within the cap."""
    ledger = tmp_path / "usage.jsonl"
    monkeypatch.setenv("CAFE_USAGE_LEDGER", str(ledger))
    monkeypatch.setattr(judge_check, "OUT", tmp_path / "judge-check.json")
    monkeypatch.setattr(judge_check, "cases", lambda: judge_cases(3))
    client = StubClient([("text", "Yes")] * 3)
    res = judge_check.run(probe_llm.LLM(client), ledger, 0.02)
    assert len(client.requests) == 3 and res["agree"] == 3 and judge_check.OUT.exists()


# ---------------------------------------------------------------------- line 2: stopped by SIGTERM or Ctrl-C


# A run's pytest in small: it makes a store on the server harness/real.py gives it, the gate's when the gate named one
# in SERVER, says the server's socket folder, and waits to be stopped. On Ctrl-C it takes its time to end, as pytest
# does ending its session, longer than the 0.25 s subprocess.run gives a process it started before killing it.
RUN = """
import os, time
from harness.real import SERVER, postgres
with postgres().store():
    print(os.environ[SERVER], flush=True)
    try:
        time.sleep(600)
    except KeyboardInterrupt:
        time.sleep(5)
"""

# gate.py's paid path for the made-up task 999 in the folder argv[1], with no API call: the judge check is taken as
# holding and current, and each run is RUN, started as run_once starts pytest, its output passed on.
GATE = f"""
import json, subprocess, sys
from pathlib import Path
import gate
folder = Path(sys.argv[1])
gate.judge_check.OUT = folder / "judge-check.json"
gate.judge_check.OUT.write_text(json.dumps({{"holds": True}}))
gate.judge_check.current = lambda check: True
cafe = gate.HERE
gate.run_once = lambda out, k, scenarios: subprocess.run([sys.executable, "-c", {RUN!r}], cwd=cafe)
gate.HERE = folder
gate.main(["--task", "999", "--cap", "1", "SC-08"])
"""

# judge_check.py's paid path with a client that never answers, in place of the Claude API: on the first case it says
# the socket folder of the throwaway Postgres server this process uses, if any, and waits to be stopped.
JUDGE_CHECK = f"""
import os, sys, time
from pathlib import Path
import judge_check
class NeverAnswers:
    def create(self, purpose, **request):
        print(os.environ.get({SERVER!r}, "no server"), flush=True)
        time.sleep(600)
judge_check.probe_llm.LLM = NeverAnswers
judge_check.OUT = Path(sys.argv[1]) / "judge-check.json"
judge_check.main(["--ledger", str(Path(sys.argv[1]) / "usage.jsonl"), "--cap", "1"])
"""


def serving(sockets):
    """Whether a Postgres server answers on its socket in the folder sockets."""
    try:
        with psycopg.connect(host=sockets, port=5432, user="postgres", dbname="postgres", connect_timeout=5):
            return True
    except psycopg.OperationalError:
        return False


def started(driver, folder):
    """driver started as a command of its own is, in a session of its own, so Ctrl-C reaches it alone, with no server
    named in SERVER, as from a shell; and the line it says first, within 60 s."""
    env = {k: v for k, v in os.environ.items() if k != SERVER}
    proc = subprocess.Popen([sys.executable, "-c", driver, str(folder)], cwd=HERE, env=env, stdout=subprocess.PIPE,
                            text=True, start_new_session=True)
    ready, _, _ = select.select([proc.stdout], [], [], 60)
    return proc, proc.stdout.readline().strip() if ready else ""


def stop(proc, how):
    """Stop proc as `kill` does (SIGTERM, to it alone) or as Ctrl-C does (SIGINT, to its process group)."""
    if how == "SIGTERM":
        os.kill(proc.pid, signal.SIGTERM)
    else:
        os.killpg(proc.pid, signal.SIGINT)
    proc.wait(timeout=60)


def clean_up(proc, sockets):
    """Kill what a failed test leaves: the driver's process group and a server still on sockets."""
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    if sockets:
        subprocess.run(["pkill", "-QUIT", "-f", f"unix_socket_directories={sockets}"])


@pytest.mark.parametrize("how", ["SIGTERM", "Ctrl-C"])
def test_gate_stopped_leaves_no_postgres_server_running(tmp_path, how):
    """Should stop the throwaway Postgres server the runs make their stores on when the gate is stopped in the middle
    of a run, by SIGTERM to the gate alone or by Ctrl-C."""
    proc, sockets = started(GATE, tmp_path)
    try:
        assert sockets.startswith("/") and serving(sockets), "the run did not make a store on a running server"
        stop(proc, how)
        assert proc.returncode != 0
        assert not serving(sockets), f"a server is left running on {sockets}"
    finally:
        clean_up(proc, sockets)


@pytest.mark.parametrize("how", ["SIGTERM", "Ctrl-C"])
def test_judge_check_stopped_leaves_no_postgres_server_running(tmp_path, how):
    """Should have started no throwaway Postgres server when stopped in the middle of a case, by SIGTERM or by Ctrl-C,
    so none is left running."""
    proc, said = started(JUDGE_CHECK, tmp_path)
    try:
        assert said == "no server"
        stop(proc, how)
        assert proc.returncode != 0
    finally:
        clean_up(proc, None)
