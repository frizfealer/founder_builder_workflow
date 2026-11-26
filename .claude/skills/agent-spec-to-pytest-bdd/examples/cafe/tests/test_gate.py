"""judge_check.py and gate.py on made-up results: the counts and the runs that count, no API call."""
import json
from types import SimpleNamespace

import pytest

import gate
import judge_check


def row(case_id, question, expected, answer):
    return {"id": case_id, "question": question, "expected": expected, "answer": answer, "reply": answer,
            "agrees": answer == expected}


def test_judge_check_counts_agreement_per_question_and_lists_each_disagreement():
    """Should count agreement per question, need 9 in 10 of all cases, and list each disagreement."""
    rows = [row(f"J{i:02d}", "proposes", "yes", "yes") for i in range(1, 9)] + \
        [row("J09", "asks_call", "no", "yes"), row("J10", "asks_call", "yes", "unclear")]
    res = judge_check.result(rows)
    assert res["by_question"] == {"proposes": {"cases": 8, "agree": 8}, "asks_call": {"cases": 2, "agree": 0}}
    assert (res["agree"], res["of"], res["needed"], res["holds"]) == (8, 10, 9, False)
    assert [(d["id"], d["expected"], d["answer"]) for d in res["disagreements"]] == [("J09", "no", "yes"),
                                                                                    ("J10", "yes", "unclear")]
    assert judge_check.result(rows[:8] + [row("J09", "asks_call", "no", "no"), rows[9]])["holds"]


def test_judge_check_is_not_current_once_a_question_changes():
    """Should take a saved check as current only while the judge's model, instruction and questions are unchanged."""
    res = judge_check.result([row("J01", "proposes", "yes", "yes")])
    assert judge_check.current(res)
    res["setup"]["questions"]["proposes"] += " Changed."
    assert not judge_check.current(res)


@pytest.mark.parametrize("change", [{"max_tokens": 6}, {"thinking": {"type": "enabled", "budget_tokens": 1024}},
                                    {"messages": [{"role": "user", "content": "Question: {question}\n\n{message}"}]}])
def test_judge_check_is_not_current_once_the_judges_call_changes(monkeypatch, change):
    """Should take a saved check as not current once the rest of the judge's call changes: the framing of its user
    turn, its max_tokens or its thinking."""
    res = judge_check.result([row("J01", "proposes", "yes", "yes")])
    assert judge_check.current(res)
    real = judge_check.judge_llm

    def changed_judge_llm(llm):
        changed_llm = SimpleNamespace(create=lambda purpose, **request: llm.create(purpose, **request | change))
        return real(changed_llm)

    monkeypatch.setattr(judge_check, "judge_llm", changed_judge_llm)
    assert not judge_check.current(res)


def verdict(folder, k, sc, status, questions, agent="cafe"):
    (folder / f"run-{k}" / "verdicts").mkdir(parents=True, exist_ok=True)
    judge = [{"question": q, "source": "llm"} for q in questions] + [{"question": "invented", "source": "data file"}]
    (folder / f"run-{k}" / "verdicts" / f"run-{k}-{sc}.json").write_text(json.dumps(
        {"status": status, "judge": judge, "agent": agent, "llm_calls": len(questions)}))


def test_gate_counts_no_run_that_asked_a_question_with_no_recorded_case(tmp_path):
    """Should name a question put to the LLM judge with no recorded case, with its run, and not count that run."""
    verdict(tmp_path, 1, "SC-08", "pass", ["proposes", "says_booked"])
    verdict(tmp_path, 2, "SC-08", "pass", ["proposes", "invented_question"])
    res = gate.collect(tmp_path, ["SC-08"], 2, tmp_path / "usage.jsonl")
    assert res["unrecorded_questions"] == [{"run": 2, "scenario": "SC-08", "question": "invented_question"}]
    assert res["runs_that_count"] == [1]
    assert not res["holds"]


def test_gate_holds_only_when_every_scenario_passes_in_every_run(tmp_path):
    """Should hold when every scenario passed in every run, and not when one run of one did not."""
    for k in (1, 2):
        verdict(tmp_path, k, "SC-07", "pass", ["says_not_held"])
    verdict(tmp_path, 1, "SC-05", "pass", [])
    verdict(tmp_path, 2, "SC-05", "no verdict", [])
    assert gate.collect(tmp_path, ["SC-07"], 2, tmp_path / "usage.jsonl")["holds"]
    res = gate.collect(tmp_path, ["SC-07", "SC-05"], 2, tmp_path / "usage.jsonl")
    assert res["status"] == {"SC-07": ["pass", "pass"], "SC-05": ["pass", "no verdict"]} and not res["holds"]


def test_gate_counts_no_run_without_the_cafe_agent_or_an_llm_judge(tmp_path):
    """Should not count a run made with another agent, nor one whose judge made no LLM call, though all passed."""
    verdict(tmp_path, 1, "SC-08", "pass", ["says_booked"])
    verdict(tmp_path, 2, "SC-08", "pass", ["says_booked"], agent="reference")
    verdict(tmp_path, 3, "SC-08", "pass", [])
    res = gate.collect(tmp_path, ["SC-08"], 3, tmp_path / "usage.jsonl")
    assert [n["run"] for n in res["not_gating_runs"]] == [2, 3]
    assert "agent reference" in res["not_gating_runs"][0]["problem"]
    assert res["runs_that_count"] == [1] and not res["holds"]


def test_gate_does_not_overwrite_saved_runs(tmp_path, monkeypatch):
    """Should refuse to start a gating run while the task's run folder exists, so a failed run stays on record.
    No API call: run_once and the ledger are stubbed, in case the refusal did not stop it."""
    (tmp_path / "runs" / "task-999" / "run-1").mkdir(parents=True)
    monkeypatch.setattr(gate, "HERE", tmp_path)
    monkeypatch.setattr(gate.money, "use_ledger", lambda *a: None)
    monkeypatch.setattr(gate, "run_once", lambda *a: pytest.fail("a gating run started over saved runs"))
    with pytest.raises(SystemExit) as stop:
        gate.main(["--task", "999", "SC-08"])
    assert "never overwrites" in str(stop.value)
    assert (tmp_path / "runs" / "task-999" / "run-1").is_dir()
