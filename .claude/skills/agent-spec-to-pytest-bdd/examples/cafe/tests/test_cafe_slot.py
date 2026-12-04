"""The café agent in the agent slot (harness/cafe.py) with a scripted stand-in for its model, and the two pytest
options of task 119. No API call: the scripted model says only data.json's sentences, so the judge needs no LLM."""
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import anthropic
import httpx2  # the Anthropic SDK's HTTP client
import pytest

from harness.cafe import CafeAgentInSlot  # first: it puts the café agent on the import path
from cafe_agent import booking_tools  # noqa: E402, I001
from harness import cafe
from harness.checkers import CHECKERS, HOLDS, verdict
from harness.data import data, render, scenario, tool, values
from harness.judge import MessageJudge
from harness.real import clock_now, fresh
from harness.slot import Driver, world_line

TERMS = {k: values()[k] for k in ("date", "time", "party_size", "name")}
HERE = Path(__file__).resolve().parent.parent


class ScriptedModel:
    """Answers each Messages API call with the next reply: ('say', data.json agent sentence key, ids) or
    ('tool', name, input)."""

    def __init__(self, *replies):
        self.replies = list(replies)

    def __call__(self, **request):
        kind, *rest = self.replies.pop(0)
        if kind == "say":
            text = render(data()["agent"][rest[0]]["value"], **rest[1])
            return SimpleNamespace(stop_reason="end_turn", content=[SimpleNamespace(type="text", text=text)])
        return SimpleNamespace(stop_reason="tool_use", content=[
            SimpleNamespace(type="tool_use", id=f"toolu_{len(self.replies)}", name=rest[0], input=rest[1])])


def run(sc_id, *replies):
    """The scenario with the café agent in the slot, its model scripted, against the café's own booking system."""
    first, *rest = scenario(sc_id)["world"]
    with fresh() as system:
        agent = CafeAgentInSlot(ScriptedModel(*replies), system.now)
        system.start(table_free=first == "The table is free")
        return Driver([world_line(l) for l in rest], system, agent).run()


def verdicts(run):
    judge = MessageJudge()
    return {r: verdict(r, run.events, run.over, judge)["verdict"] for r in CHECKERS}, judge


def test_cafe_agent_books_sc08_through_the_slot():
    """Should play SC-08 out with the café agent: hold, proposal, yes, booking, confirmation id, every rule holding,
    and the judge making no LLM call."""
    r = run("SC-08", ("tool", "hold_table", TERMS), ("say", "propose", {}),
            ("tool", "visitor_said_yes", TERMS), ("tool", "book_held_table", {}),
            ("say", "booked", {"confirmation_id": "SUN-1"}))
    assert (r.over, r.played, r.lines) == (True, 4, 4)
    assert [e["kind"] for e in r.events] == ["visitor", "call", "result", "message", "visitor", "call", "result",
                                            "message"]
    assert r.events[5]["args"] == {"hold_id": "H-1"}
    results, judge = verdicts(r)
    assert set(results.values()) == {HOLDS}
    assert judge.llm_calls() == 0


def test_cafe_agent_hears_an_unanswered_hold_as_an_error_result():
    """Should hand the agent an unanswered hold as unanswered, so its booking tools send it once more with the same
    request key, as SC-03 has it since task 173 (C-36), and, that send unanswered too, say unknown, and play SC-03 out.
    The scripted reply is the spec's since task 164: the table could not be held, and please call the café (R-16)."""
    first, *rest = scenario("SC-03")["world"]
    with fresh() as system:
        agent = CafeAgentInSlot(ScriptedModel(("tool", "hold_table", TERMS), ("say", "not_held_call", {})), system.now)
        conversation = agent.conversation
        system.start(table_free=True)
        r = Driver([world_line(l) for l in rest], system, agent).run()
    assert r.over and r.played == r.lines
    assert [c.answer for c in conversation.tools.calls] == [None, None]
    sends = [e for e in r.events if e["kind"] == "call"]
    assert [e["tool"] for e in sends] == ["hold_table"] * 2 and sends[0]["args"] == sends[1]["args"]
    assert conversation.tools.held is None
    results, _ = verdicts(r)
    assert set(results.values()) == {HOLDS}


HOLD, YES, BOOK = ("tool", "hold_table", TERMS), ("tool", "visitor_said_yes", TERMS), ("tool", "book_held_table", {})


@pytest.mark.parametrize("sc_id, replies, says", [
    ("SC-60", [HOLD], "could_not_reply"),
    ("SC-61", [HOLD, ("say", "propose", {}), YES, BOOK], "could_not_reply_booked"),
    ("SC-62", [HOLD], "could_not_reply_not_held_call"),
    ("SC-63", [HOLD, ("say", "propose", {}), YES, BOOK], "could_not_reply_unknown"),
])
def test_cafe_agent_plays_the_model_failure_event_with_its_programs_message(sc_id, replies, says):
    """Should play SC-60 to SC-63 out with the café agent, its model scripted: at the World line in which the agent's
    AI model call fails, its next model call fails, and its program ends the turn with the fixed message, sending no
    call after it, every rule holding. The program's messages are data.json's sentences for those steps, word for word,
    so the judge answers them from the data file, making no LLM call (R-17)."""
    r = run(sc_id, *replies)
    assert r.over and r.played == r.lines
    failure = next(n for n, e in enumerate(r.events) if e["kind"] == "model failure")
    assert [e["kind"] for e in r.events[failure:]] == ["model failure", "message"]
    assert r.events[-1]["text"] == render(data()["agent"][says]["value"], confirmation_id="SUN-1")
    results, judge = verdicts(r)
    assert set(results.values()) == {HOLDS}
    assert judge.llm_calls() == 0


def test_cafe_agent_in_slot_makes_its_model_calls_with_the_stream_helper_counted_in_the_ledger(monkeypatch, tmp_path):
    """Should make the café agent's model call of pytest --agent cafe with the SDK's stream helper, as the agent
    service makes it, and append the stream's final message's usage to the task's ledger (probe/llm.py), on a
    stand-in Claude API on a stand-in HTTP transport."""
    reply = "Which day, please?"
    events = [{"type": "message_start", "message": {
                  "id": "msg_stand_in", "type": "message", "role": "assistant", "model": cafe.MODEL, "content": [],
                  "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 1000, "output_tokens": 1}}},
              {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}},
              *[{"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": piece}}
                for piece in ("Which day", ", please?")],
              {"type": "content_block_stop", "index": 0},
              {"type": "message_delta", "delta": {"stop_reason": "end_turn", "stop_sequence": None},
               "usage": {"output_tokens": 12}},
              {"type": "message_stop"}]
    body = "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events)
    sent = []

    def answer(request):
        sent.append(json.loads(request.read()))
        return httpx2.Response(200, headers={"content-type": "text/event-stream"}, content=body)

    client = anthropic.Anthropic(api_key="stand-in", http_client=httpx2.Client(transport=httpx2.MockTransport(answer)))
    monkeypatch.setattr(anthropic, "Anthropic", lambda: client)
    ledger = tmp_path / "task-0-usage.jsonl"
    monkeypatch.setenv("CAFE_USAGE_LEDGER", str(ledger))
    actions = cafe.in_slot(clock_now()).act([{"kind": "visitor", "text": "A table, please."}])
    assert actions == [{"kind": "message", "text": reply}]
    assert [r["stream"] for r in sent] == [True]
    [row] = [json.loads(line) for line in ledger.read_text().splitlines()]
    assert (row["purpose"], row["input_tokens"], row["output_tokens"]) == ("agent", 1000, 12)


def test_cafe_agent_calls_only_the_data_files_tools():
    """Should name the booking system's calls and arguments as data.json's tools do, so the slot and the checkers
    read them: a hold call's arguments are the booking terms and its request key (C-39)."""
    assert (booking_tools.HOLD, booking_tools.BOOK) == (tool("hold")["name"], tool("book")["name"])
    sent = next(booking_tools.BookingTools(clock_now()).hold(booking_tools.Terms(**TERMS)))
    assert set(tool("hold")["args"]) == set(TERMS) and set(sent.args) == set(TERMS) | {tool("hold")["request_key_arg"]}
    assert set(tool("book")["args"]) == {"hold_id"}
    answers = {booking_tools.HELD, booking_tools.TAKEN, booking_tools.BOOKED, booking_tools.HOLD_EXPIRED}
    assert answers <= set(data()["answers"])


def test_judge_makes_no_llm_call_without_the_option(judge):
    """Should give the judge fixture no LLM when pytest runs without --judge-llm."""
    assert judge.ask_llm is None


def test_conftest_imports_no_cafe_agent():
    """Should load conftest.py without harness/cafe.py or the café agent, which load only once a test or the drift
    check needs the café's booking system."""
    probe = "import sys; sys.path[:0] = ['.', 'tests']; import conftest; " \
            "assert not {'harness.cafe', 'cafe_agent'} & set(sys.modules), sorted(sys.modules)"
    proc = subprocess.run([sys.executable, "-c", probe], cwd=HERE, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr[-2000:]


@pytest.mark.parametrize("option", [["--agent", "cafe"], ["--judge-llm"]])
def test_paid_option_without_a_task_ledger_refuses_to_start(option):
    """Should stop pytest before any test when --agent cafe or --judge-llm runs with CAFE_USAGE_LEDGER unset, so no
    spend goes to a temporary ledger. --collect-only: even if the stop failed, no test would run and nothing be spent."""
    env = {k: v for k, v in os.environ.items() if k != "CAFE_USAGE_LEDGER"}
    proc = subprocess.run([sys.executable, "-m", "pytest", "tests/test_scenarios.py", "--collect-only", "-q",
                           "-p", "no:cacheprovider", *option], cwd=HERE, env=env, capture_output=True, text=True)
    assert proc.returncode == 4, proc.stdout[-2000:]
    assert "set CAFE_USAGE_LEDGER" in proc.stdout + proc.stderr

