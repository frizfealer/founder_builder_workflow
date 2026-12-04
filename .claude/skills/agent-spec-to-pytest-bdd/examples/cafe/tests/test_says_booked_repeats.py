"""Task 187: runs/task-187/says_booked_repeats.py puts each message to the judge the gate uses, asked says_booked, in
separate calls, counts the answers, and keeps within the task's cap. No test here calls a model: the judge's client is
stubbed."""
import importlib.util
import json

import pytest

import judge_check
from harness.judge import question_text
from probe import llm as probe_llm
from stub_api import StubClient
from test_cap_and_stop import ledger_with

SCRIPT = judge_check.HERE / "runs" / "task-187" / "says_booked_repeats.py"
spec = importlib.util.spec_from_file_location("says_booked_repeats", SCRIPT)
repeats = importlib.util.module_from_spec(spec)
spec.loader.exec_module(repeats)


def test_measure_counts_each_messages_answers_over_separate_gate_judge_calls(tmp_path, monkeypatch):
    """Should send REPEATS separate calls per message, each the request the gate's judge sends for says_booked, and
    count yes, no and unclear per message."""
    ledger = tmp_path / "usage.jsonl"
    monkeypatch.setenv("CAFE_USAGE_LEDGER", str(ledger))
    n = repeats.REPEATS
    replies = [("text", "Yes")] * 2 + [("text", "No")] * (n - 3) + [("text", "Maybe")] \
        + [("text", "No")] * n + [("text", "no.")] * n
    client = StubClient(replies)
    rows = repeats.measure(probe_llm.LLM(client), ledger, 1.0)
    assert [(r["yes"], r["no"], r["unclear"]) for r in rows] == [(2, n - 3, 1), (0, n, 0), (0, n, 0)]
    assert [r["text"] for r in rows] == [m["text"] for m in repeats.messages()]
    assert len(client.requests) == 3 * n
    setup = judge_check.judge_setup()
    for k, request in enumerate(client.requests):
        text = rows[k // n]["text"]
        assert request["system"] == setup["instruction"]
        assert request["messages"] == [{"role": "user", "content": f"<message>\n{text}\n</message>\n\n"
                                                                   f"Question: {question_text('says_booked')}"}]
        assert {key: request[key] for key in setup["call"] if key != "messages"} == \
            {key: v for key, v in setup["call"].items() if key != "messages"}


def test_first_message_is_task_186s_failed_reply_word_for_word():
    """Should take the first message from the says_booked question of the saved verdict of task 186's failed run."""
    assert repeats.messages()[0]["text"] == ("I'm sorry, but that table is taken. It was for 8 people on Saturday, "
                                             "21 November 2026 at 19:00. Nothing is held. You can ask me to try "
                                             "another date or time.")


def test_first_message_is_a_recorded_says_booked_case_expected_no():
    """Should hold the first message as case NEW_CASE of the judge check's cases, asked says_booked, expected no."""
    [case] = [c for c in judge_check.cases() if c["id"] == repeats.NEW_CASE]
    assert (case["question"], case["expected"], case["message"]) == ("says_booked", "no", repeats.failed_message())


def test_measure_stops_before_a_message_that_could_pass_the_cap(tmp_path, monkeypatch):
    """Should send no call for a message whose stated bound would take the ledger past the cap."""
    ledger = tmp_path / "usage.jsonl"
    ledger_with(ledger, 1.0)
    monkeypatch.setenv("CAFE_USAGE_LEDGER", str(ledger))
    client = StubClient([])
    with pytest.raises(SystemExit) as stop:
        repeats.measure(probe_llm.LLM(client), ledger, 1.0 + repeats.MESSAGE_BOUND - 0.0001)
    assert client.requests == [] and str(stop.value).startswith("stopped before ")


def test_report_compares_judge_check_only_while_judge_setup_stands(tmp_path, monkeypatch):
    """Should flag a runs/judge-check.json other than the recorded one while the judge's setup is as the report
    measured it, and not once the setup has changed, since a changed setup makes the judge check run again."""
    check = {"holds": True, "agree": 1, "of": 1, "needed": 1, "disagreements": [],
             "cases": [{"id": repeats.NEW_CASE, "question": "says_booked", "expected": "no", "answer": "no",
                        "reply": "No", "agrees": True}]}
    out = tmp_path / "judge-check.json"
    out.write_text(json.dumps(check), encoding="utf-8")
    monkeypatch.setattr(judge_check, "OUT", out)
    monkeypatch.setattr(judge_check, "current", lambda res: True)
    saved = json.loads(repeats.OUT.read_text(encoding="utf-8")) | {"judge_check": {"recorded": "another check"}}
    flag = "runs/judge-check.json is not the judge check this report recorded"
    assert flag in repeats.problems(saved | {"setup": judge_check.judge_setup()})
    assert flag not in repeats.problems(saved | {"setup": {"an": "earlier setup"}})
