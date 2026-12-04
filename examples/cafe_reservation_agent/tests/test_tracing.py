"""The record of a café conversation in MLflow Tracing (cafe_agent.tracing), with a scripted stand-in for the model
that answers with the Anthropic SDK's own Message objects, against a local MLflow store the tests create and remove,
a SQLite file in a temporary folder. No API call, and no MLflow server."""
import os

# Importing mlflow otherwise starts fetching MLflow's telemetry configuration from the internet (mlflow.telemetry)
os.environ.setdefault("MLFLOW_DISABLE_TELEMETRY", "true")

import json  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import threading  # noqa: E402
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer  # noqa: E402
from pathlib import Path  # noqa: E402

import anthropic  # noqa: E402
import httpx2  # noqa: E402  (the Anthropic SDK's HTTP client)
import mlflow  # noqa: E402
import pytest  # noqa: E402
from anthropic.types import Message  # noqa: E402
from mlflow.entities import SpanType  # noqa: E402
from mlflow.store.tracking.sqlalchemy_store import SqlAlchemyStore  # noqa: E402

from cafe_agent.booking_tools import Answered, Unanswered  # noqa: E402
from cafe_agent.conversation import MODEL, Conversation, Say  # noqa: E402
from cafe_agent.tracing import TESTER as TESTER_KEY, Recorder  # noqa: E402
import serve  # noqa: E402
import talk  # noqa: E402
import usage_ledger  # noqa: E402
from test_conversation import TERMS, at_now, turn  # noqa: E402
from test_serve import (CODE, PROPOSAL, SETTINGS, TESTER, StandInClaude, running, service,  # noqa: E402
                        streamed_response, tool_then)
from test_talk import servers, visitor  # noqa: E402, F401  (servers is a fixture)

CHANGED = {**TERMS, "time": "19:30"}


def message(*content, stop_reason="end_turn", input_tokens=1000, output_tokens=40):
    """A Messages API response, as the Anthropic SDK gives it."""
    return Message.model_validate({
        "id": "msg_stand_in", "type": "message", "role": "assistant", "model": MODEL, "content": list(content),
        "stop_reason": stop_reason, "stop_sequence": None,
        "usage": {"input_tokens": input_tokens, "output_tokens": output_tokens}})


def text(said):
    return {"type": "text", "text": said}


def tool(name, args, n):
    return {"type": "tool_use", "id": f"toolu_{n}", "name": name, "input": args}


class Script:
    """Answers each Messages API call with the next scripted response, or raises it when it is an error."""

    def __init__(self, *responses):
        self.responses = list(responses)

    def __call__(self, **request):
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


@pytest.fixture(scope="module")
def store():
    """The tracking URI of a local MLflow store of these tests' own, removed when they end. It is created here with
    its artifact folder inside its own: by default MLflow would put the artifacts, where a trace's spans are sometimes
    written, in mlruns/ in the folder the tests run from."""
    folder = tempfile.mkdtemp(prefix="test-mlflow-")
    uri = f"sqlite:///{folder}/mlflow.db"
    SqlAlchemyStore(uri, default_artifact_root=f"{folder}/artifacts").engine.dispose()
    yield uri
    shutil.rmtree(folder)


@pytest.fixture
def tracking_uri(monkeypatch):
    """Undoes the process-wide tracking URI a Recorder sets, once the test's traces are exported."""
    monkeypatch.delenv("MLFLOW_TRACKING_URI", raising=False)  # mlflow.set_tracking_uri sets it; monkeypatch restores it
    yield
    mlflow.flush_trace_async_logging()
    mlflow.set_tracking_uri(None)


def recorded(recorder):
    """The conversation's traces in the store, listed in the order of its turns."""
    mlflow.flush_trace_async_logging()
    traces = mlflow.search_traces(locations=["0"], include_spans=True, return_type="list",
                                  filter_string=f"metadata.`mlflow.trace.session` = '{recorder.conversation_id}'")
    return sorted(traces, key=lambda trace: int(trace.info.trace_metadata["cafe.turn"]))


def spans(trace, span_type):
    """The trace's spans of this type, in the order they started."""
    return sorted((s for s in trace.data.spans if s.span_type == span_type), key=lambda s: s.start_time_ns)


def test_conversation_is_recorded_as_one_trace_per_turn_with_its_model_calls_and_booking_tool_calls(
        store, tracking_uri):
    """Should record each turn as a trace of the conversation, listed in order, holding each model call with its
    request, its response with its tool-use blocks, its token counts and its duration, and each booking tool call with
    its arguments and the outcome the model was told, as one span also when the tool sent its call once more: the
    hold and the change whose hold and release got no answer when first sent, and the booking the booking system did
    not answer when sent and when sent once more."""
    model = Script(message(tool("hold_table", TERMS, 1), stop_reason="tool_use", input_tokens=1000, output_tokens=40),
                   message(text("Shall I book it?"), input_tokens=1100, output_tokens=30),
                   message(tool("change_proposal", CHANGED, 2), stop_reason="tool_use"),
                   message(text("Shall I book it for 19:30?")),
                   message(tool("visitor_said_yes", CHANGED, 3), tool("book_held_table", {}, 4),
                           stop_reason="tool_use"),
                   message(text("It is not known whether the table was booked. Please call Sunrise Café.")),
                   message(tool("release_hold", {}, 5), stop_reason="tool_use"),
                   message(text("It is not known whether the table was booked. Please call Sunrise Café.")))
    recorder = Recorder(store)
    conversation = Conversation(model, at_now, recorder)
    turn(conversation, "A table for 8 tomorrow at 19:00, for Dana Lee.",
         Unanswered(), Answered({"answer": "held", "hold_id": "H-1001"}))
    turn(conversation, "Make it 19:30.", Unanswered(), Answered({"answer": "released"}),
         Unanswered(), Answered({"answer": "held", "hold_id": "H-1002"}))
    turn(conversation, "Yes.", Unanswered(), Unanswered())
    turn(conversation, "Then cancel it.")

    traces = recorded(recorder)
    assert [t.info.trace_id for t in traces] == recorder.trace_ids
    assert [t.info.trace_metadata["cafe.turn"] for t in traces] == ["1", "2", "3", "4"]
    assert {t.info.trace_metadata["mlflow.trace.session"] for t in traces} == {recorder.conversation_id}
    assert [t.info.timestamp_ms for t in traces] == sorted(t.info.timestamp_ms for t in traces)
    [root] = spans(traces[0], SpanType.AGENT)
    assert (root.inputs, root.outputs) == ({"visitor": "A table for 8 tomorrow at 19:00, for Dana Lee."},
                                           {"agent": ["Shall I book it?"]})

    model_calls = [spans(t, SpanType.CHAT_MODEL) for t in traces]
    assert [len(calls) for calls in model_calls] == [2, 2, 2, 2]
    first, second = model_calls[0]
    assert first.inputs["model"] == MODEL and first.inputs["system"].startswith("You are the reservation assistant")
    assert first.inputs["messages"] == [
        {"role": "user", "content": "A table for 8 tomorrow at 19:00, for Dana Lee."},
        {"role": "system",
         "content": "Today is Friday, 20 November 2026, and the time now is 07:00, on the café's clock."}]
    assert [{k: v for k, v in b.items() if v is not None} for b in first.outputs["content"]] == [
        tool("hold_table", TERMS, 1)]  # the SDK's block, less the fields it leaves empty
    assert first.outputs["stop_reason"] == "tool_use"
    assert first.attributes["mlflow.chat.tokenUsage"] == {"input_tokens": 1000, "output_tokens": 40,
                                                          "total_tokens": 1040}
    assert second.attributes["mlflow.chat.tokenUsage"]["input_tokens"] == 1100
    assert all(c.start_time_ns <= c.end_time_ns for calls in model_calls for c in calls)

    tool_calls = [s for t in traces for s in spans(t, SpanType.TOOL)]
    assert [(s.name, s.inputs) for s in tool_calls] == [
        ("hold_table", TERMS), ("change_proposal", CHANGED), ("visitor_said_yes", CHANGED), ("book_held_table", {}),
        ("release_hold", {})]
    assert [s.outputs["status"] for s in tool_calls] == ["succeeded", "succeeded", "succeeded", "unknown", "refused"]
    # each outcome is the one the model was told, in the tool result of the turn's next model call
    told = [json.loads(block["content"])
            for calls in model_calls for block in calls[1].inputs["messages"][-1]["content"]]
    assert [{k: v for k, v in s.outputs.items() if v is not None} for s in tool_calls] == told


FIXED = "I'm sorry, I could not reply just now. Please try again, or call Sunrise Café."


def test_turn_whose_model_call_fails_is_recorded_with_the_error_and_the_programs_message(store, tracking_uri):
    """Should record a turn whose model call failed after a booking as a trace like any other: its booking tool calls,
    the failed model call with its error, and the program's fixed message, with the table booked and its confirmation
    id, as what the agent sent; and a turn whose model call stopped for a refusal with that response (R-17)."""
    failed = anthropic.APIConnectionError(request=httpx2.Request("POST", "https://api.anthropic.com/v1/messages"))
    model = Script(message(tool("hold_table", TERMS, 1), stop_reason="tool_use"), message(text("Shall I book it?")),
                   message(tool("visitor_said_yes", TERMS, 2), tool("book_held_table", {}, 3), stop_reason="tool_use"),
                   failed, message(text("I can't"), stop_reason="refusal"))
    recorder = Recorder(store)
    conversation = Conversation(model, at_now, recorder)
    turn(conversation, "A table for 8 tomorrow at 19:00, for Dana Lee.", Answered({"answer": "held", "hold_id": "H-1"}))
    turn(conversation, "Yes.", Answered({"answer": "booked", "confirmation_id": "SUN-1"}))
    turn(conversation, "Thank you.")

    _, booked, refused = recorded(recorder)
    assert spans(booked, SpanType.AGENT)[0].outputs == {
        "agent": [f"{FIXED} Your table is booked. Your confirmation id is SUN-1."]}
    assert [(s.name, s.outputs["status"]) for s in spans(booked, SpanType.TOOL)] == [
        ("visitor_said_yes", "succeeded"), ("book_held_table", "succeeded")]
    answered, failed_call = spans(booked, SpanType.CHAT_MODEL)
    assert (answered.status.status_code, failed_call.status.status_code) == ("OK", "ERROR")
    assert [e.name for e in failed_call.events] == ["exception"]
    assert "APIConnectionError" in failed_call.events[0].attributes["exception.type"]
    assert spans(refused, SpanType.AGENT)[0].outputs == {"agent": [FIXED]}
    [stopped] = spans(refused, SpanType.CHAT_MODEL)
    assert stopped.outputs["stop_reason"] == "refusal"


def test_streamed_model_call_is_recorded_as_one_trace_with_the_complete_final_response(store, tracking_uri):
    """Should record a model call made by streaming, through the Anthropic SDK's stream helper on a stand-in HTTP
    transport, as one trace whose model call holds the whole response the stream's events build, and its tokens."""
    events = [
        {"type": "message_start", "message": {"id": "msg_streamed", "type": "message", "role": "assistant",
                                              "model": MODEL, "content": [], "stop_reason": None, "stop_sequence": None,
                                              "usage": {"input_tokens": 1200, "output_tokens": 1}}},
        {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}},
        {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": "Which day"}},
        {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": " and time"}},
        {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": ", please?"}},
        {"type": "content_block_stop", "index": 0},
        {"type": "message_delta", "delta": {"stop_reason": "end_turn", "stop_sequence": None},
         "usage": {"output_tokens": 12}},
        {"type": "message_stop"}]
    body = "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events)
    client = anthropic.Anthropic(api_key="stand-in", http_client=httpx2.Client(transport=httpx2.MockTransport(
        lambda request: httpx2.Response(200, headers={"content-type": "text/event-stream"}, content=body))))

    def streamed(**request):
        with client.messages.stream(**request) as stream:
            return stream.get_final_message()

    recorder = Recorder(store)
    steps = turn(Conversation(streamed, at_now, recorder), "I'd like a table.")
    assert steps == [Say("Which day and time, please?")]

    [trace] = recorded(recorder)
    [call] = spans(trace, SpanType.CHAT_MODEL)
    assert [(b["type"], b["text"]) for b in call.outputs["content"]] == [("text", "Which day and time, please?")]
    assert call.outputs["stop_reason"] == "end_turn"
    assert call.attributes["mlflow.chat.tokenUsage"] == {"input_tokens": 1200, "output_tokens": 12,
                                                         "total_tokens": 1212}


def test_every_conversation_of_the_agent_service_is_recorded_one_trace_per_turn_with_its_testers_label(
        store, tracking_uri, postgres):
    """Should record each conversation of the agent service (serve.py), with tracing on, as a session of its own
    with one trace for each of its turns, each model call holding the final message of its stream, and each trace
    holding the label of the tester whose access code started the conversation (AD-8, AD-9)."""
    claude = StandInClaude(*tool_then(*PROPOSAL), streamed_response(("text", ["Which day, please?"])),
                           streamed_response(("text", ["It is booked", "."])))
    made = []

    def recorder(tester):
        made.append(Recorder(store, tester))
        return made[-1]

    codes = {CODE: TESTER, "made-up-code-2": "tester 2"}
    with postgres.store() as conninfo, running(service(conninfo, claude, codes, recorders=recorder)) as page:
        first, second = page.open(CODE), page.open("made-up-code-2")
        page.say(first, "A table for 4 a week from today at 19:00, for Dana Lee.")
        page.say(second, "A table, please.")
        page.say(first, "Yes.")

    traces = [recorded(r) for r in made]
    assert [[t.info.trace_id for t in ts] for ts in traces] == [r.trace_ids for r in made]
    assert [len(ts) for ts in traces] == [2, 1]
    assert [[t.info.trace_metadata[TESTER_KEY] for t in ts] for ts in traces] == [[TESTER, TESTER], ["tester 2"]]
    assert made[0].conversation_id != made[1].conversation_id
    assert [spans(t, SpanType.AGENT)[0].outputs for ts in traces for t in ts] == [
        {"agent": ["".join(PROPOSAL)]}, {"agent": ["It is booked."]}, {"agent": ["Which day, please?"]}]
    hold, proposal = spans(traces[0][0], SpanType.CHAT_MODEL)
    assert [b["name"] for b in hold.outputs["content"]] == ["hold_table"]
    assert [b["text"] for b in proposal.outputs["content"]] == ["".join(PROPOSAL)]
    assert proposal.attributes["mlflow.chat.tokenUsage"] == {"input_tokens": 1000, "output_tokens": 30,
                                                             "total_tokens": 1030}
    assert [s.name for s in spans(traces[0][0], SpanType.TOOL)] == ["hold_table"]


def test_agent_service_records_to_the_server_cafe_tracing_uri_names(tracking_uri, monkeypatch):
    """Should give each new conversation of the agent service a recorder of its own, recording to the MLflow server
    CAFE_TRACING_URI names, once that server answers."""
    class Health(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200 if self.path == "/health" else 404)
            self.end_headers()

        def log_message(self, *args):
            pass

    httpd = ThreadingHTTPServer(("127.0.0.1", 0), Health)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    uri = f"http://127.0.0.1:{httpd.server_port}"
    monkeypatch.setenv("CAFE_TRACING_URI", uri)
    try:
        recorders = serve.recorders()
        first, second = recorders(TESTER), recorders()
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert first.conversation_id != second.conversation_id
    assert (first.tester, second.tester) == (TESTER, None)
    assert mlflow.get_tracking_uri() == uri


def test_agent_service_records_nothing_without_the_tracing_setting(monkeypatch):
    """Should give the agent service's conversations no recorder, and load no part of MLflow, when CAFE_TRACING_URI
    is not set."""
    monkeypatch.delenv("CAFE_TRACING_URI", raising=False)
    monkeypatch.setitem(sys.modules, "cafe_agent.tracing", None)  # importing it, and so MLflow, would raise
    assert serve.recorders()(TESTER) is None


@pytest.mark.parametrize("deployed", [True, False], ids=["on the database the environment names", "locally"])
def test_agent_service_command_records_each_conversation_with_the_recorder_the_tracing_setting_makes(
        deployed, store, tracking_uri, postgres, servers, monkeypatch, tmp_path):  # noqa: F811
    """Should start the agent service, on a database the environment names and locally, with each new conversation
    recorded by a recorder the tracing setting makes (serve.recorders), given the label of the conversation's access
    code."""
    claude = StandInClaude(streamed_response(("text", ["Which day, please?"])))
    client = claude.client
    made = []

    def recorder(tester):
        made.append(Recorder(store, tester))
        return made[-1]

    def serve_one_turn(service, host, port):
        with running(service) as page:
            page.say(page.open(), "A table, please.")

    for setting, given in SETTINGS.items():
        monkeypatch.setenv(setting, given)
    monkeypatch.setattr(serve, "recorders", lambda: recorder)
    monkeypatch.setattr(serve, "serve", serve_one_turn)
    with postgres.store() as conninfo:
        if deployed:
            monkeypatch.setenv("DATABASE_URL", conninfo)
            monkeypatch.setattr(anthropic, "Anthropic", lambda: client)
        else:
            monkeypatch.delenv("DATABASE_URL", raising=False)
            monkeypatch.setenv("CAFE_USAGE_LEDGER", str(tmp_path / "task-0-usage.jsonl"))
            monkeypatch.setattr(usage_ledger, "stream", lambda: client.messages.stream)
        serve.main()
    [conversation] = made
    [trace] = recorded(conversation)
    assert spans(trace, SpanType.AGENT)[0].outputs == {"agent": ["Which day, please?"]}
    assert trace.info.trace_metadata[TESTER_KEY] == TESTER


def test_thinking_block_of_a_response_is_recorded(store, tracking_uri):
    """Should keep a thinking block of the model's response in the model call's recorded response."""
    thinking = {"type": "thinking", "thinking": "The visitor gave no date.", "signature": "sig"}
    recorder = Recorder(store)
    turn(Conversation(Script(message(thinking, text("Which day, please?"))), at_now, recorder), "A table, please.")
    [trace] = recorded(recorder)
    [call] = spans(trace, SpanType.CHAT_MODEL)
    assert call.outputs["content"][0] == thinking


def test_talk_records_its_conversation_and_shows_where(store, tracking_uri, servers):  # noqa: F811
    """Should record the terminal demo's conversation with the recorder it is given, with no tester's label, as no
    access code started it, and end by showing the conversation's id and its traces."""
    recorder = Recorder(store)
    shown = []
    talk.talk(Script(message(text("Which day, please?"))), visitor("A table, please."), shown.append, recorder)
    [trace] = recorded(recorder)
    assert TESTER_KEY not in trace.info.trace_metadata
    assert shown[-1] == (f"Recorded in MLflow as conversation {recorder.conversation_id}, one trace for each turn: "
                         f"{trace.info.trace_id}")


def test_unreachable_store_does_not_stop_the_reply(tracking_uri, monkeypatch):
    """Should give the visitor the agent's reply when the MLflow server it records to does not answer."""
    monkeypatch.setenv("MLFLOW_HTTP_REQUEST_MAX_RETRIES", "0")  # so the failed export ends within this test
    recorder = Recorder("http://127.0.0.1:9")  # the discard port: nothing listens there
    steps = turn(Conversation(Script(message(text("Which day, please?"))), at_now, recorder), "A table, please.")
    assert steps == [Say("Which day, please?")]
    mlflow.flush_trace_async_logging()


TRACING_ONLY = """
import mlflow
from types import SimpleNamespace
from mlflow.entities.span import NoOpSpan
from mlflow.version import IS_TRACING_SDK_ONLY
from cafe_agent.tracing import Recorder

assert IS_TRACING_SDK_ONLY, "mlflow or mlflow-skinny is installed"
started = []  # every span cafe_agent.tracing starts: MLflow gives a NoOpSpan for one it failed to start
start = mlflow.start_span_no_context
mlflow.start_span_no_context = lambda *a, **k: started.append(start(*a, **k)) or started[-1]


def hold():
    return {"status": "succeeded"}
    yield


recorder = Recorder("http://127.0.0.1:9")  # the discard port: nothing listens there
with recorder.turn("A table, please.") as turn:
    turn.model_call(lambda **request: SimpleNamespace(usage=SimpleNamespace(input_tokens=1, output_tokens=1)))
    list(turn.tool_call("hold_table", {"party_size": 2}, hold()))
mlflow.flush_trace_async_logging()
assert [s.name for s in started if not isinstance(s, NoOpSpan)] == ["turn", "model call", "hold_table"], started
print(recorder.trace_ids[0])
"""


def test_recorder_records_with_only_the_products_mlflow_package():
    """Should start a turn's spans, with its trace metadata, in an environment of the product's dependencies only,
    where mlflow-tracing is MLflow's one package: the tests' own environment has mlflow-skinny over it, which changes
    what importing mlflow loads."""
    env = {**os.environ, "MLFLOW_DISABLE_TELEMETRY": "true", "MLFLOW_HTTP_REQUEST_MAX_RETRIES": "0"}
    run = subprocess.run(["uv", "run", "--isolated", "--no-dev", "--frozen", "python", "-c", TRACING_ONLY],
                         cwd=Path(__file__).parent.parent, env=env, capture_output=True, text=True, timeout=300)
    assert run.returncode == 0, run.stderr
    assert run.stdout.strip().startswith("tr-")


def test_conversation_without_a_recorder_makes_no_mlflow_call(monkeypatch):
    """Should record nothing, and call no part of MLflow, when the conversation is given no recorder."""
    for name in ("set_tracking_uri", "start_span_no_context", "start_span"):
        monkeypatch.setattr(mlflow, name, lambda *a, **k: pytest.fail("called MLflow"))
    steps = turn(Conversation(Script(message(text("Which day, please?"))), at_now), "A table, please.")
    assert steps == [Say("Which day, please?")]
