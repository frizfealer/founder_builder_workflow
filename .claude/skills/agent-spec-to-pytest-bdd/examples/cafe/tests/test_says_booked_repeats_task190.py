"""Task 190: runs/task-190/says_booked_repeats.py puts task 187's three messages and the recorded says_booked cases J13
to J17 to the judge the gate uses, in separate calls, and its --report holds only when the saved counts are those of
the replies and of the ledger's calls, within the task's 1 USD. No test here calls a model: the judge's client is
stubbed."""
import importlib.util

import judge_check
from harness.judge import question_text
from probe import llm as probe_llm
from stub_api import StubClient
from test_cap_and_stop import ledger_with

SCRIPT = judge_check.HERE / "runs" / "task-190" / "says_booked_repeats.py"
spec = importlib.util.spec_from_file_location("says_booked_repeats_task190", SCRIPT)
repeats = importlib.util.module_from_spec(spec)
spec.loader.exec_module(repeats)


def test_messages_are_task_187s_three_and_cases_j13_to_j17_with_their_expected_answers():
    """Should measure task 187's three messages, expected no, then J13 and J14 expected yes and J15 to J17 expected
    no, as line (3) of task 190's done_means names them."""
    assert [(m["name"], m["expected"]) for m in repeats.messages()] == \
        [("task 186's reply", "no"), ("rewording 1", "no"), ("rewording 2", "no"), ("J13", "yes"), ("J14", "yes"),
         ("J15", "no"), ("J16", "no"), ("J17", "no")]


def test_measure_counts_each_messages_answers_over_separate_gate_judge_calls(tmp_path, monkeypatch):
    """Should send REPEATS separate calls per message, each the request the gate's judge sends for says_booked in the
    new wording, and count yes, no and unclear per message."""
    ledger = tmp_path / "usage.jsonl"
    monkeypatch.setenv("CAFE_USAGE_LEDGER", str(ledger))
    n, k = repeats.REPEATS, len(repeats.messages())
    client = StubClient([("text", "Yes")] * 2 + [("text", "No")] * (n - 3) + [("text", "Maybe")]
                        + [("text", "No.")] * (n * (k - 1)))
    rows = repeats.measure(probe_llm.LLM(client), ledger, 1.0)
    assert [(r["yes"], r["no"], r["unclear"]) for r in rows] == [(2, n - 3, 1)] + [(0, n, 0)] * (k - 1)
    assert len(client.requests) == k * n
    setup = judge_check.judge_setup()
    for j, request in enumerate(client.requests):
        assert request["system"] == setup["instruction"]
        assert request["messages"] == [{"role": "user", "content": f"<message>\n{rows[j // n]['text']}\n</message>\n\n"
                                                                   f"Question: {question_text('says_booked')}"}]


def measured(tmp_path, monkeypatch, usd_per_call=0.0001):
    """A saved report of the eight messages, each answered as expected in all REPEATS calls, with no judge check yet,
    and its ledger: REPEATS calls per message, tagged as money.Cap tags them."""
    ledger = tmp_path / "usage.jsonl"
    monkeypatch.setattr(repeats, "LEDGER", ledger)
    messages = []
    for m in repeats.messages():
        ledger_with(ledger, *[usd_per_call] * repeats.REPEATS, source=f"{repeats.SOURCE}, {m['name']}, 2026-12-03")
        counts = {w: repeats.REPEATS if w == m["expected"] else 0 for w in ("yes", "no", "unclear")}
        messages.append(m | counts | {"replies": [m["expected"].capitalize()] * repeats.REPEATS})
    return {"setup": judge_check.judge_setup(), "cap_usd": repeats.TASK_CAP_USD, "messages": messages}, ledger


def test_report_holds_when_counts_match_replies_and_ledger(tmp_path, monkeypatch):
    """Should find nothing but the missing judge check when the counts are those of the replies and of the ledger."""
    saved, _ = measured(tmp_path, monkeypatch)
    assert repeats.problems(saved) == ["the report holds no judge check"]


def test_report_flags_counts_that_are_not_those_of_the_replies(tmp_path, monkeypatch):
    """Should name a message whose yes, no and unclear counts are not what its replies read."""
    saved, _ = measured(tmp_path, monkeypatch)
    saved["messages"][3]["replies"][0] = "No"
    assert any(p.startswith("J13: counts ") for p in repeats.problems(saved))


def test_report_flags_counts_not_backed_by_the_ledger(tmp_path, monkeypatch):
    """Should name a message with fewer than REPEATS calls in the ledger, and a ledger holding more measurement calls
    than the report counts."""
    saved, ledger = measured(tmp_path, monkeypatch)
    rows = ledger.read_text(encoding="utf-8").splitlines()
    ledger.write_text("\n".join(rows[:-1]) + "\n", encoding="utf-8")
    assert f"J17: {repeats.REPEATS - 1} calls in the ledger, not {repeats.REPEATS}" in repeats.problems(saved)
    ledger.write_text("\n".join(rows + rows[:1]) + "\n", encoding="utf-8")
    assert any(p.startswith("the ledger holds ") for p in repeats.problems(saved))


def test_report_flags_spend_past_1_usd_whatever_cap_was_saved(tmp_path, monkeypatch):
    """Should flag a ledger spend past line (5)'s 1 USD even when the report saved a higher cap."""
    saved, _ = measured(tmp_path, monkeypatch, usd_per_call=0.01)
    saved["cap_usd"] = 3.0
    assert any(p.startswith("the ledger's spend") for p in repeats.problems(saved))
