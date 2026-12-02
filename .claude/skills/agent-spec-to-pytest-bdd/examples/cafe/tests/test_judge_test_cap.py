"""Task 171: probe/judge_test.py keeps within the task's spending cap, as gate.py and judge_check.py do (task 166).

What each test serves of task 171's done_means line 1: the judge test takes the task's cap as a required --cap with no
default, and starts no case whose cost could take the ledger past it, judged through probe/money.py's Cap from the
larger of CASE_BOUND and MARGIN times the most a case of a judge test has cost: a ledger written by the test, a case
refused that could pass the cap and a case started that could not, and the script refusing to start without --cap.
No test here calls a model: the judge's client is stubbed.
"""
import json

import pytest

from probe import judge_test, llm as probe_llm
from probe.money import MARGIN
from stub_api import StubClient
from test_cap_and_stop import ledger_with

# The stub's call costs 1000 tokens in and 100 out, 0.003 USD at the judge's model's rates, and a case makes REPEATS
# of them.
CALL = 0.003


def cases_file(folder, n):
    """A cases file of n made-up cases in folder, none of them answered from data.json."""
    path = folder / "cases.json"
    path.write_text(json.dumps({"cases": [
        {"id": f"J9{k}", "question": "asks_call", "hard": False, "expected": "yes",
         "message": f"Please call the café, visitor {k}."} for k in range(n)]}), encoding="utf-8")
    return path


def judge_test_run(folder, ledger, cap, client):
    return judge_test.run(probe_llm.LLM(client), cases_file(folder, 2), folder / "out.json", 2, ledger, cap)


@pytest.fixture
def ledger(tmp_path, monkeypatch):
    """The ledger the stub's calls are counted in, as probe/llm.py counts them, holding 1 USD already spent."""
    path = tmp_path / "usage.jsonl"
    ledger_with(path, 1.0)
    monkeypatch.setenv("CAFE_USAGE_LEDGER", str(path))
    return path


def test_refuses_a_first_case_that_could_pass_the_cap_from_the_stated_bound(tmp_path, ledger):
    """Should refuse the first case, sending no call and writing no result, when the ledger's spend and CASE_BOUND
    would pass the cap."""
    client = StubClient([("text", "Yes")] * 6)
    with pytest.raises(SystemExit) as stop:
        judge_test_run(tmp_path, ledger, 1.0 + judge_test.CASE_BOUND - 0.0001, client)
    assert client.requests == []
    assert str(stop.value).startswith(f"stopped before J90: 1.0000 USD spent, and J90 could cost "
                                      f"{judge_test.CASE_BOUND:.4f} USD")
    assert not (tmp_path / "out.json").exists()


def test_starts_a_case_that_could_not_pass_the_cap_and_refuses_the_next_that_could(tmp_path, ledger, monkeypatch):
    """Should start the first case when the ledger's spend and CASE_BOUND keep within the cap, putting it to the judge
    3 times; and refuse the second when MARGIN times the first case's cost, as the ledger tags it, would pass the cap,
    though CASE_BOUND would not."""
    monkeypatch.setattr(judge_test, "CASE_BOUND", 2 * CALL)  # under the first case's cost, 3 calls
    client = StubClient([("text", "Yes")] * 6)
    case = judge_test.REPEATS * CALL
    with pytest.raises(SystemExit) as stop:
        judge_test_run(tmp_path, ledger, 1.0 + case + judge_test.CASE_BOUND + 0.0001, client)
    assert len(client.requests) == judge_test.REPEATS
    assert str(stop.value).startswith(f"stopped before J91: {1.0 + case:.4f} USD spent, and J91 could cost "
                                      f"{MARGIN * case:.4f} USD")
    assert not (tmp_path / "out.json").exists()


def test_puts_every_case_that_keeps_within_the_cap(tmp_path, ledger):
    """Should put every case to the judge 3 times and write the result when each case keeps within the cap."""
    client = StubClient([("text", "Yes")] * 6)
    res = judge_test_run(tmp_path, ledger, 1.0 + 0.05, client)
    assert len(client.requests) == 2 * judge_test.REPEATS and res["pass_line"]["holds"]
    assert json.loads((tmp_path / "out.json").read_text()) == res


def test_main_hands_its_cap_and_ledger_to_the_run(tmp_path, ledger, monkeypatch):
    """Should judge the first case, run from the command line, against the --cap and --ledger given: refused, with
    the ledger's 1 USD as the spend, when that spend and CASE_BOUND would pass the cap."""
    monkeypatch.delenv("CAFE_USAGE_SOURCE", raising=False)  # main's use_ledger sets it; restored after the test
    client = StubClient([("text", "Yes")] * 6)
    monkeypatch.setattr(judge_test, "LLM", lambda: probe_llm.LLM(client))
    cap = 1.0 + judge_test.CASE_BOUND - 0.0001
    with pytest.raises(SystemExit) as stop:
        judge_test.main(["--cases", str(cases_file(tmp_path, 2)), "--out", str(tmp_path / "out.json"),
                         "--needed", "2", "--ledger", str(ledger), "--cap", str(cap)])
    assert client.requests == []
    assert str(stop.value) == (f"stopped before J90: 1.0000 USD spent, and J90 could cost {judge_test.CASE_BOUND:.4f} "
                               f"USD, which would take the ledger past the cap of {cap} USD")
    assert not (tmp_path / "out.json").exists()


@pytest.mark.parametrize("args", [[], ["--cases", "judge_cases_b.json", "--out", "runs/judge-test-b.json",
                                       "--needed", "17", "--ledger", "runs/task-999-usage.jsonl"]])
def test_cap_is_required_with_no_default(args, monkeypatch, capsys):
    """Should refuse to start a paid judge test, with the default cases file or another, that is not given the task's
    spending cap."""
    monkeypatch.setattr(judge_test, "run", lambda **kw: pytest.fail("ran without a cap"))
    with pytest.raises(SystemExit) as stop:
        judge_test.main(args)
    assert stop.value.code == 2 and "--cap is required" in capsys.readouterr().err


def test_names_no_stop_at():
    """Should name no --stop-at and no stop_at, its usage text included: the cap replaced them."""
    text = (judge_test.HERE / "probe" / "judge_test.py").read_text(encoding="utf-8")
    assert "stop-at" not in text and "stop_at" not in text
