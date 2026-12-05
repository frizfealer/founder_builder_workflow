"""serve.py, the café agent as one web service, through its HTTP interface: a stand-in Claude API that answers the
Anthropic SDK's stream helper with scripted streamed responses, on a stand-in HTTP transport, and the real booking
system on a throwaway store. No API call."""
import http.client
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from contextlib import contextmanager
from datetime import timedelta
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote

import anthropic
import httpx2  # the Anthropic SDK's HTTP client
import psycopg
import pytest

import serve
import talk
import usage_ledger
from cafe_agent import booking_system as booking_system_module
from cafe_agent.conversation import MODEL
from cafe_agent.spending import Prices
from test_talk import TERMS, servers  # noqa: F401  (servers is a fixture)

HERE = Path(__file__).resolve().parent.parent
PROPOSAL = ["Sunrise Café has a table", " held for you a week from today", " at 19:00. Shall I book it?"]
HELD = "  hold H-1, expires"  # how talk.store_state shows the first hold of a store
CODE, TESTER = "made-up-code-1", "tester 1"  # a made-up access code and its label: the owner chooses the real ones
CODES = {CODE: TESTER}
PRICES_SETTING = {"input": 2, "output": 10, "cache_write": 2.5, "cache_read": 0.2}  # USD per million tokens
PRICES = Prices.parse(json.dumps(PRICES_SETTING))
# The service's settings beside the database, as a host gives them, for a command run as a process of its own
SETTINGS = {"CAFE_ACCESS_CODES": json.dumps(CODES), "CAFE_MODEL_PRICES": json.dumps(PRICES_SETTING)}


def streamed_response(*blocks, stop_reason="end_turn", usage=None):
    """The events of a streamed Messages API response, as the API sends them: each block ('text', [its pieces]) or
    ('tool', name, input). Its usage is 1000 input and 30 output tokens, or the token counts `usage` gives, as the
    API's usage fields name them."""
    usage = {"input_tokens": 1000, "output_tokens": 30, **(usage or {})}
    events = [{"type": "message_start", "message": {
        "id": "msg_stand_in", "type": "message", "role": "assistant", "model": MODEL, "content": [],
        "stop_reason": None, "stop_sequence": None, "usage": {**usage, "output_tokens": 1}}}]
    for i, block in enumerate(blocks):
        if block[0] == "text":
            events.append({"type": "content_block_start", "index": i, "content_block": {"type": "text", "text": ""}})
            events += [{"type": "content_block_delta", "index": i, "delta": {"type": "text_delta", "text": piece}}
                       for piece in block[1]]
        else:
            _, name, args = block
            events.append({"type": "content_block_start", "index": i, "content_block": {
                "type": "tool_use", "id": f"toolu_{name}_{i}", "name": name, "input": {}}})
            events.append({"type": "content_block_delta", "index": i,
                           "delta": {"type": "input_json_delta", "partial_json": json.dumps(args)}})
        events.append({"type": "content_block_stop", "index": i})
    events += [{"type": "message_delta", "delta": {"stop_reason": stop_reason, "stop_sequence": None},
                "usage": {"output_tokens": usage["output_tokens"]}},
               {"type": "message_stop"}]
    return [f"event: {e['type']}\ndata: {json.dumps(e)}\n\n".encode() for e in events]


def tool_then(*pieces, tool=("hold_table", TERMS)):
    """The two responses of a turn that holds a table and then proposes it, in pieces."""
    return [streamed_response(("tool", *tool), stop_reason="tool_use"), streamed_response(("text", list(pieces)))]


class StandInClaude:
    """The Claude API's Messages endpoint, answering each request with the next scripted response: the events of a
    streamed response, or an HTTP status for an error. Each request's body is kept, and its headers."""

    def __init__(self, *responses):
        self.responses, self.requests, self.headers = list(responses), [], []

    def answer(self, body, headers):
        self.requests.append(json.loads(body))
        self.headers.append(headers)
        response = self.responses.pop(0)
        if isinstance(response, int):
            return response, json.dumps({"type": "error", "error": {"type": "invalid_request_error",
                                                                    "message": "refused by the stand-in"}}).encode()
        return 200, response

    def _transport(self, request):
        status, body = self.answer(request.read(), dict(request.headers))
        return httpx2.Response(status, headers={"content-type": "text/event-stream" if status == 200 else
                                                "application/json"}, content=body)

    @property
    def client(self):
        """An Anthropic client whose calls this stand-in answers, on a stand-in HTTP transport."""
        return anthropic.Anthropic(api_key="stand-in", max_retries=0,
                                   http_client=httpx2.Client(transport=httpx2.MockTransport(self._transport)))

    @contextmanager
    def listening(self):
        """This stand-in as an HTTP server on 127.0.0.1, for a process of its own: yields its base URL."""
        stand_in = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                status, body = stand_in.answer(self.rfile.read(int(self.headers["Content-Length"])),
                                               {k.lower(): v for k, v in self.headers.items()})
                self.send_response(status)
                self.send_header("Content-Type", "text/event-stream" if status == 200 else "application/json")
                self.end_headers()
                for chunk in body if status == 200 else [body]:
                    self.wfile.write(chunk)

            def log_message(self, *args):
                pass

        httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        try:
            yield f"http://127.0.0.1:{httpd.server_port}"
        finally:
            httpd.shutdown()
            httpd.server_close()


class Page:
    """The chat page's side of the service's HTTP interface, at host:port."""

    def __init__(self, port):
        self.port = port

    def _request(self, method, path, body=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        conn.request(method, path, body=json.dumps(body) if body is not None else None,
                     headers={"Content-Type": "application/json"} if body is not None else {})
        return conn.getresponse()

    def get(self, path):
        response = self._request("GET", path)
        return response.status, response.getheader("Content-Type"), response.read().decode()

    def opening(self, code):
        """The status and the JSON of the answer to a new conversation asked for with the access code `code`."""
        response = self._request("POST", "/conversations", {"code": code})
        return response.status, json.loads(response.read())

    def open(self, code=CODE):
        """A new conversation's id, asked for with the access code `code`."""
        status, opened = self.opening(code)
        assert status == 201, opened
        return opened["id"]

    def send(self, conversation_id, text):
        """The response to the visitor's message, its event stream not yet read."""
        return self._request("POST", f"/conversations/{conversation_id}/messages", {"text": text})

    def say(self, conversation_id, text):
        """The status and the whole event stream of the turn after the visitor's message."""
        response = self.send(conversation_id, text)
        return response.status, list(events(response))


def events(response):
    """Each server-sent event of the response as (event, data), as it arrives, until the stream ends."""
    event = None
    while line := response.readline():
        line = line.decode().rstrip("\n")
        if line.startswith("event: "):
            event = line[len("event: "):]
        elif line.startswith("data: "):
            yield event, json.loads(line[len("data: "):])


@contextmanager
def running(service):
    """The service's HTTP server on a free port of 127.0.0.1, serving in a thread: yields a Page of it."""
    httpd = serve.http_server(service, "127.0.0.1", 0)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        yield Page(httpd.server_port)
    finally:
        httpd.shutdown()
        httpd.server_close()


def service(conninfo, claude, codes=CODES, prices=PRICES, **options):
    """The service on the café's database at conninfo, its model calls answered by the stand-in claude, with the
    access codes `codes` and the prices `prices`."""
    return serve.Service(conninfo, claude.client.messages.stream, codes, prices, **options)


@pytest.fixture
def claude():
    return StandInClaude()


@pytest.fixture
def page(store, claude):
    with running(service(store, claude)) as page:
        yield page


def messages_sent(request):
    """The visitor's messages and the agent's texts a Messages API request carries, in order: not the program's
    system message with the date and time after each visitor message."""
    said = []
    for m in request["messages"]:
        if m["role"] == "system":
            continue
        content = m["content"] if isinstance(m["content"], list) else [{"type": "text", "text": m["content"]}]
        said += [(m["role"], b["text"]) for b in content if b["type"] == "text"]
    return said


def test_turn_with_a_tool_call_reaches_the_page_as_working_then_each_message_in_pieces_then_its_end(
        page, claude, store):
    """Should send the turn as server-sent events: the sign of work while the model and the booking system's call
    run, each message's text in the pieces the model wrote it in, then the message whole, and the sign of work again
    when the agent works on after a message, then the turn's end; the hold reaching the real booking system."""
    claude.responses += [streamed_response(("text", ["One moment."]), ("tool", "hold_table", TERMS),
                                           stop_reason="tool_use"),
                         streamed_response(("text", PROPOSAL))]
    status, turn = page.say(page.open(), "A table for 4 a week from today at 19:00, for Dana Lee.")
    assert status == 200
    assert turn == [("working", {}), ("text", {"text": "One moment."}), ("message", {"text": "One moment."}),
                    ("working", {}), *[("text", {"text": piece}) for piece in PROPOSAL],
                    ("message", {"text": "".join(PROPOSAL)}), ("end", {})]
    assert json.loads(claude.requests[1]["messages"][-1]["content"][0]["content"])["status"] == "succeeded"
    assert talk.store_state(store).splitlines()[1].startswith(HELD)


def test_each_piece_of_a_message_reaches_the_page_before_the_model_writes_the_next(page, claude):
    """Should pass the sign of work and each piece of the message on as it comes, not once the turn or the message
    is over: the stand-in model writes its next piece only once the page has read the one before."""
    seen = [threading.Event() for _ in PROPOSAL]  # seen[k]: the page has read every event before piece k

    def written_as_read():
        k = 0
        for chunk in streamed_response(("text", PROPOSAL)):
            if b"text_delta" in chunk:
                assert seen[k].wait(5), f"the page had not read the events before piece {k} when the model wrote it"
                k += 1
            yield chunk

    claude.responses.append(written_as_read())
    stream = events(page.send(page.open(), "A table, please."))
    assert next(stream) == ("working", {})
    for k, piece in enumerate(PROPOSAL):
        seen[k].set()
        assert next(stream) == ("text", {"text": piece})
    assert [e for e, _ in stream] == ["message", "end"]


def test_turn_asks_every_proxy_in_between_not_to_compress_or_hold_its_events(page, claude):
    """Should answer a turn's event stream with no-transform, which forbids a proxy to compress it (RFC 9110, 7.7; RFC
    9111, 5.2.2.6), as Render's load balancers compress responses (render.com/docs/web-services), and a compressor
    may hold the events back; beside no-cache and X-Accel-Buffering: no (task 203)."""
    claude.responses.append(streamed_response(("text", PROPOSAL)))
    response = page.send(page.open(), "A table, please.")
    assert response.getheader("Content-Type") == "text/event-stream"
    assert set(response.getheader("Cache-Control").split(", ")) == {"no-cache", "no-transform"}
    assert response.getheader("X-Accel-Buffering") == "no"
    response.read()


def test_two_conversations_are_kept_apart(page, claude, store):
    """Should keep each conversation's messages and booking record its own: the model is sent only that
    conversation's messages, and a yes in the other books nothing, its booking record holding no table."""
    claude.responses += [*tool_then(*PROPOSAL),
                         streamed_response(("text", ["Hello! For which day and time?"])),
                         streamed_response(("tool", "book_held_table", {}), stop_reason="tool_use"),
                         streamed_response(("text", ["Nothing is held to book."]))]
    first, second = page.open(), page.open()
    assert first != second
    page.say(first, "A table for 4 a week from today at 19:00, for Dana Lee.")
    page.say(second, "Hello.")
    page.say(second, "Yes, book it.")
    assert messages_sent(claude.requests[2]) == [("user", "Hello.")]
    assert messages_sent(claude.requests[3]) == [("user", "Hello."), ("assistant", "Hello! For which day and time?"),
                                                 ("user", "Yes, book it.")]
    assert json.loads(claude.requests[4]["messages"][-1]["content"][0]["content"])["status"] == "refused"
    assert "reservation SUN" not in talk.store_state(store)


def test_message_for_a_conversation_the_service_does_not_have_is_answered_that_it_has_ended(store, claude):
    """Should answer a message for a conversation id the service does not have, as one opened before a restart, that
    the conversation has ended, sending nothing to the model."""
    with running(service(store, claude)) as before:
        opened = before.open()
    with running(service(store, claude)) as after:
        assert after.say(opened, "Yes, book it.") == (404, [("ended", {"text": serve.ENDED})])
        assert after.say("no-such-id", "Hello.") == (404, [("ended", {"text": serve.ENDED})])
    assert claude.requests == []


FIXED = "I'm sorry, I could not reply just now. Please try again, or call Sunrise Café."
SHORT_LIMIT = timedelta(milliseconds=300)  # the booking system's statement time limit in a test that waits it out
PARTIAL = ["Your table", " is booked"]  # the pieces a model call that fails wrote before it failed


def cut_off(*chunks):
    """A streamed response whose connection is lost after these chunks of it."""
    yield from chunks
    raise httpx2.ReadError("the connection was lost")


@pytest.mark.parametrize("response, pieces", [
    (500, []),
    (streamed_response(("text", PARTIAL))[:-2] + [
        b'event: error\ndata: {"type": "error", "error": {"type": "overloaded_error", "message": "Overloaded"}}\n\n'],
     PARTIAL),
    (cut_off(*streamed_response(("text", PARTIAL))[:-3]), PARTIAL),
    (streamed_response(("text", PARTIAL), stop_reason="refusal"), PARTIAL),
    (streamed_response(("text", PARTIAL), stop_reason="max_tokens"), PARTIAL),
    (streamed_response(("text", PARTIAL))[:-2], PARTIAL),
    (streamed_response(("text", PARTIAL))[1:], []),
], ids=["failed", "failed partway through its stream", "connection lost partway through its stream",
        "stopped for a refusal", "stopped for max_tokens", "stream ended with no error before its stop reason",
        "stream with no message_start"])
def test_turn_whose_model_call_fails_ends_with_the_programs_message_and_its_conversation_goes_on(
        page, claude, response, pieces):
    """Should end the stream of a turn whose model call fails, or stops with no reply, with the program's fixed message
    as the turn's last message, also after pieces of the failed call reached the page, which that message takes the
    place of, and make no further model call; and keep the conversation open, its next message getting a turn as
    usual (R-17; the owner's answer of 2026-12-04)."""
    claude.responses += [response, streamed_response(("text", ["Which day?"]))]
    conversation = page.open()
    assert page.say(conversation, "A table, please.") == (
        200, [("working", {}), *[("text", {"text": piece}) for piece in pieces], ("message", {"text": FIXED}),
              ("end", {})])
    assert len(claude.requests) == 1
    assert page.say(conversation, "Tomorrow.")[1][-2:] == [("message", {"text": "Which day?"}), ("end", {})]
    assert messages_sent(claude.requests[1]) == [("user", "A table, please."), ("assistant", FIXED),
                                                 ("user", "Tomorrow.")]


def test_turn_whose_model_call_fails_logs_its_error(page, claude, caplog):
    """Should log the error of a model call that fails, with its traceback, so the service's output says why the turn
    could not reply also when no trace records it."""
    claude.responses.append(400)
    assert page.say(page.open(), "A table, please.")[1][-2:] == [("message", {"text": FIXED}), ("end", {})]
    [logged] = [r for r in caplog.records if r.name == "cafe_agent.conversation"]
    assert logged.levelname == "ERROR" and isinstance(logged.exc_info[1], anthropic.BadRequestError)


def test_turn_whose_booking_call_raises_ends_its_conversation(page, claude, store):
    """Should end the conversation of a turn whose call to the booking system raises after the model asked for it, so
    no later turn sends the model a tool call with no result, which the Messages API refuses: its next message is
    answered that it has ended, sending nothing to the model; and go on answering another conversation."""
    claude.responses += [streamed_response(("tool", "hold_table", TERMS), stop_reason="tool_use"),
                         streamed_response(("text", ["Which day?"]))]
    with psycopg.connect(store, autocommit=True) as conn:
        conn.execute("DROP TABLE table_sitting")  # the booking system's hold call raises
    raised = page.open()
    assert page.say(raised, "A table for 4 a week from today at 19:00, for Dana Lee.") == (
        200, [("working", {}), ("end", {})])
    assert page.say(raised, "Yes.") == (404, [("ended", {"text": serve.ENDED})])
    assert len(claude.requests) == 1
    assert page.say(page.open(), "A table, please.")[1][-2:] == [("message", {"text": "Which day?"}), ("end", {})]


def test_turn_whose_booking_call_the_database_fails_tells_the_model_its_call_got_no_answer_and_its_conversation_goes_on(
        page, claude, store, monkeypatch, caplog):
    """Should give the model, for a booking call whose statement the database does not answer within its time limit,
    as when another connection keeps the booking system's table locked, the booking tools' unknown outcome after the
    call and its repeat both got no answer, logging why, rather than end the turn's conversation; its next message
    gets a turn as usual (D9, AD-7)."""
    monkeypatch.setattr(booking_system_module, "STATEMENT_TIME_LIMIT", SHORT_LIMIT)
    claude.responses += [streamed_response(("tool", "hold_table", TERMS), stop_reason="tool_use"),
                         streamed_response(("text", ["Please call the café."])),
                         streamed_response(("text", ["Please call the café."]))]
    with psycopg.connect(store, autocommit=True) as lock_holder:
        lock_holder.execute("BEGIN")
        lock_holder.execute("LOCK TABLE table_sitting IN ACCESS EXCLUSIVE MODE")
        conversation = page.open()
        assert page.say(conversation, "A table for 4 a week from today at 19:00, for Dana Lee.")[1][-2:] == [
            ("message", {"text": "Please call the café."}), ("end", {})]
        assert json.loads(claude.requests[1]["messages"][-1]["content"][0]["content"])["status"] == "unknown"
        assert page.say(conversation, "Thanks.")[1][-2:] == [("message", {"text": "Please call the café."}),
                                                             ("end", {})]
        lock_holder.execute("ROLLBACK")
    assert [r.levelname for r in caplog.records if r.name == "cafe_agent.booking_system"] == ["ERROR", "ERROR"]


def test_turn_whose_database_cannot_be_reached_is_answered_with_the_programs_message_before_any_model_call(
        claude, caplog):
    """Should answer each turn whose day's total of the spend cannot be read, as when the database cannot be reached,
    with the program's fixed message, making no model call while the cap is not known, and logging why; the
    conversation is not ended (AD-9)."""
    with running(service("host=/no-such-folder port=5432 user=postgres dbname=none", claude)) as page:  # no server
        conversation = page.open()
        for text in ("A table for 4 a week from today at 19:00, for Dana Lee.", "Hello?"):
            assert page.say(conversation, text) == (200, [("message", {"text": FIXED}), ("end", {})])
    assert claude.requests == []
    assert [r.levelname for r in caplog.records if r.name == "serve"] == ["ERROR", "ERROR"]


def test_turn_whose_database_has_no_table_of_the_spend_is_answered_with_the_programs_message_and_its_end(
        page, claude, store, caplog):
    """Should answer each turn whose day's total of the spend cannot be read because the database has no table of it,
    as a deployment whose one-time setup has not made it, with the program's fixed message and then end, making no
    model call and logging why; the conversation is not ended (AD-9)."""
    with psycopg.connect(store, autocommit=True) as conn:
        conn.execute("DROP TABLE day_spend")
    conversation = page.open()
    for text in ("A table for 4 a week from today at 19:00, for Dana Lee.", "Hello?"):
        assert page.say(conversation, text) == (200, [("message", {"text": FIXED}), ("end", {})])
    assert claude.requests == []
    assert [r.levelname for r in caplog.records if r.name == "serve"] == ["ERROR", "ERROR"]


def test_turn_that_reaches_the_most_model_calls_ends_with_the_programs_message(page, claude):
    """Should end the stream of a turn that makes the most model calls of a turn (MAX_MODEL_CALLS_PER_TURN) without
    ending with the program's fixed message, as a failed model call ends one (the owner's answer of 2026-12-04)."""
    claude.responses += [streamed_response(("tool", "visitor_said_yes", {**TERMS}), stop_reason="tool_use")] * 8
    status, turn = page.say(page.open(), "Yes.")
    assert (status, turn) == (200, [("working", {}), ("message", {"text": FIXED}), ("end", {})])
    assert len(claude.requests) == 8


def test_empty_message_is_refused(page, claude):
    """Should refuse a message with no text, which the Messages API would refuse, sending nothing to the model."""
    assert page.say(page.open(), "  ")[0] == 400
    assert claude.requests == []


# The chat page's script, run in Node with a stand-in for the few parts of the page's document it uses, given the
# events of a turn in order: prints each message the page then shows, as [its kind, its text]
PAGE_IN_NODE = """
const fs = require("fs"), vm = require("vm");
const [page, events] = process.argv.slice(2);
class Element {
  constructor() { this.children = []; this.textContent = ""; this.className = ""; this.hidden = false; }
  append(child) { child.parent = this; this.children.push(child); }
  replaceChildren() { this.children = []; }
  remove() { this.parent.children = this.parent.children.filter((c) => c !== this); }
  scrollIntoView() {}
  focus() {}
  addEventListener() {}
}
const elements = {};
const context = vm.createContext({
  document: {getElementById: (id) => (elements[id] ||= new Element()), createElement: () => new Element()},
  fetch: () => new Promise(() => {}),  // a request of the page, which these events need no answer to
});
vm.runInContext(fs.readFileSync(page, "utf8").split("<script>")[1].split("</script>")[0], context);
for (const [event, data] of JSON.parse(events)) context.on(event, data);
console.log(JSON.stringify(elements.messages.children.map((li) => [li.className, li.textContent])));
"""

# The chat page's script, run in Node as PAGE_IN_NODE runs it, driven by steps in order: ["answer", status, body]
# gives the page's next request that answer; ["type", id, text] types text in the input id; ["submit", id] and
# ["click", id] submit the form id and click the button id; ["event", name, data] is an event of a turn; ["look"]
# notes what the page shows then. Prints the page's requests, each {url, method, body}, and each look: the parts of
# the page shown, of the access form, its note, the message form and the ended box, with the note's and the box's text.
PAGE_STEPS_IN_NODE = """
const fs = require("fs"), vm = require("vm");
const [page, steps] = process.argv.slice(2);
class Element {
  constructor() {
    this.children = []; this.textContent = ""; this.className = ""; this.hidden = false; this.value = "";
    this.listeners = {};
  }
  append(child) { child.parent = this; this.children.push(child); }
  replaceChildren() { this.children = []; }
  remove() { this.parent.children = this.parent.children.filter((c) => c !== this); }
  scrollIntoView() {}
  focus() {}
  addEventListener(type, listener) { this.listeners[type] = listener; }
}
const elements = {}, element = (id) => (elements[id] ||= new Element());
const requests = [], answers = [], looks = [];
const context = vm.createContext({
  document: {getElementById: element, createElement: () => new Element()},
  fetch: async (url, options) => {
    requests.push({url, method: options.method, body: JSON.parse(options.body)});
    const [status, body] = answers.shift();
    return {status, json: async () => body};
  },
});
vm.runInContext(fs.readFileSync(page, "utf8").split("<script>")[1].split("</script>")[0], context);
const settled = () => new Promise((resolve) => setTimeout(resolve, 0));
(async () => {
  for (const [step, ...args] of JSON.parse(steps)) {
    if (step === "answer") answers.push(args);
    else if (step === "type") element(args[0]).value = args[1];
    else if (step === "submit") element(args[0]).listeners.submit({preventDefault() {}});
    else if (step === "click") element(args[0]).listeners.click();
    else if (step === "event") context.on(args[0], args[1]);
    else if (step === "look") looks.push({
      shown: ["access", "access-note", "form", "ended"].filter((id) => !element(id).hidden),
      note: element("access-note").textContent, ended: element("ended-text").textContent});
    await settled();
  }
  console.log(JSON.stringify({requests, looks}));
})();
"""


def in_node(script, *arguments, tmp_path):
    """What the Node script prints, as JSON, run with the chat page's path and the arguments, each as JSON. Skips the
    test when Node is not on PATH (pyproject.toml)."""
    node = shutil.which("node")
    if node is None:
        pytest.skip("this test runs the chat page's script in Node, which is not on PATH")
    path = tmp_path / "page.js"
    path.write_text(script, encoding="utf-8")
    run = subprocess.run([node, str(path), str(serve.PAGE), *map(json.dumps, arguments)], capture_output=True,
                         text=True, timeout=60)
    assert run.returncode == 0, run.stderr
    return json.loads(run.stdout)


def shown(events, tmp_path):
    """The messages the chat page shows after these events of a turn, each (its kind, its text)."""
    return [tuple(message) for message in in_node(PAGE_IN_NODE, events, tmp_path=tmp_path)]


def driven(steps, tmp_path):
    """The chat page's requests and looks after these steps (PAGE_STEPS_IN_NODE)."""
    return in_node(PAGE_STEPS_IN_NODE, steps, tmp_path=tmp_path)


def test_page_shows_the_programs_message_in_place_of_the_pieces_of_a_model_call_that_failed(tmp_path):
    """Should show, of a turn whose model call failed after some of its pieces reached the page, the program's fixed
    message alone and no piece of the failed call, so no half-written reply stays on the page; a message the agent
    sent before it in the turn staying (the owner's answer of 2026-12-04)."""
    failed = [("working", {}), *[("text", {"text": piece}) for piece in PARTIAL], ("message", {"text": FIXED}),
              ("end", {})]
    assert shown(failed, tmp_path) == [("agent", FIXED)]
    before = [("working", {}), ("text", {"text": "One moment."}), ("message", {"text": "One moment."})]
    assert shown(before + failed, tmp_path) == [("agent", "One moment."), ("agent", FIXED)]


def test_page_tells_the_visitor_before_the_first_message_that_conversations_are_saved_and_read(page):
    """Should serve a text-only chat page that says, above where the first message goes, that conversations are
    saved and read by the café's owner to improve the agent and deleted 90 days after the test ends; its inputs, the
    access code and the message, are typed text, and its buttons only start a conversation with the code, start a
    new one or send a message, so the yes is typed too."""
    status, content_type, html = page.get("/")
    assert (status, content_type) == (200, "text/html; charset=utf-8")
    notice = " ".join(html.split('<p id="notice">')[1].split("</p>")[0].split())
    assert notice == ("Conversations here are saved and read by the café's owner to improve the agent. They are "
                      "deleted 90 days after the test ends.")
    assert html.index('id="notice"') < html.index('id="messages"')
    inputs = [i.split(">")[0] for i in html.split("<input")[1:]]
    assert [i.split('id="')[1].split('"')[0] for i in inputs] == ["code", "text"]
    assert not any("type=" in i for i in inputs)
    buttons = [b.split(">", 1)[1].split("</button>")[0] for b in html.split("<button")[1:]]
    assert buttons == ["Start", "Start a new conversation", "Send"]


def test_page_asks_for_the_access_code_before_it_starts_a_conversation_and_starts_one_with_it(tmp_path):
    """Should show, as the page opens, the access code's form alone and make no request; once a code is typed and
    sent, ask for a new conversation with it, and show the message form (AD-9)."""
    result = driven([["look"], ["answer", 201, {"id": "c1"}], ["type", "code", "  made-up-code-1 "],
                     ["submit", "access"], ["look"]], tmp_path)
    assert result["requests"] == [{"url": "conversations", "method": "POST", "body": {"code": "made-up-code-1"}}]
    assert [look["shown"] for look in result["looks"]] == [["access"], ["form"]]


def test_page_asks_for_the_access_code_again_with_the_services_answer_when_the_service_refuses_it(tmp_path):
    """Should show the access code's form again, with the service's answer to a code it refused, and no message form,
    once with the code typed and once with the code a new conversation is started with, as after a restart that took
    the code out of the setting (AD-9)."""
    refused = ["answer", 403, {"text": serve.UNKNOWN_CODE}]
    typed = driven([refused, ["type", "code", "made-up-code-9"], ["submit", "access"], ["look"]], tmp_path)
    assert typed["looks"] == [{"shown": ["access", "access-note"], "note": serve.UNKNOWN_CODE, "ended": ""}]
    restarted = driven([["answer", 201, {"id": "c1"}], ["type", "code", CODE], ["submit", "access"],
                        ["event", "ended", {"text": serve.ENDED}], refused, ["click", "new"], ["look"]], tmp_path)
    assert [r["body"] for r in restarted["requests"]] == [{"code": CODE}, {"code": CODE}]
    assert restarted["looks"][-1]["shown"] == ["access", "access-note"]


def test_page_offers_a_new_conversation_with_the_same_code_once_a_conversation_reached_its_limit(tmp_path):
    """Should show, after the refusal of a message past the conversation's limit, that it reached its limit and the
    button for a new conversation, without the message form; and start the new one with the code the page was given,
    asking for none (the owner's decision of 2026-12-03)."""
    result = driven([["answer", 201, {"id": "c1"}], ["type", "code", CODE], ["submit", "access"],
                     ["event", "ended", {"text": serve.AT_LIMIT}], ["look"], ["answer", 201, {"id": "c2"}],
                     ["click", "new"], ["look"]], tmp_path)
    assert [r["body"] for r in result["requests"]] == [{"code": CODE}, {"code": CODE}]
    assert [look["shown"] for look in result["looks"]] == [["ended"], ["form"]]
    assert result["looks"][0]["ended"] == serve.AT_LIMIT


def test_page_shows_that_the_agent_is_closed_as_a_note(tmp_path):
    """Should show the refusal of a turn once the day's spend reached its cap as a note, not as the agent's message
    (AD-9)."""
    assert shown([("closed", {"text": serve.CLOSED})], tmp_path) == [("note", serve.CLOSED)]


# The command, run as a process of its own, as a host runs it


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def database_url(conninfo):
    """The connection URL of a throwaway store's conninfo, as a host gives its database."""
    params = psycopg.conninfo.conninfo_to_dict(conninfo)
    return (f"postgresql://{params['user']}@/{params['dbname']}?host={quote(params['host'], safe='')}"
            f"&port={params['port']}&options={quote(params['options'], safe='')}")


@contextmanager
def command(env, folder=HERE):
    """serve.py started from folder, the product's by default, with env as its whole environment, beside PATH and the
    locale settings of this process; yields the line it shows and a Page of it, and stops it by SIGTERM, as a host
    does."""
    port = free_port()
    # The locale, as every other throwaway server of the suite has it: on macOS, Postgres 18 refuses to start with none
    # ("postmaster became multithreaded during startup", task 195's run on Postgres 18)
    locale = {name: value for name, value in os.environ.items() if name == "LANG" or name.startswith("LC_")}
    process = subprocess.Popen([sys.executable, "serve.py"], cwd=folder, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, env={"PATH": os.environ["PATH"], **locale, "PORT": str(port), **env})
    try:
        shown = process.stdout.readline()
        assert shown, process.stderr.read()
        yield shown.strip(), Page(port)
    finally:
        process.terminate()
        process.wait(30)
        assert process.returncode in (0, 128 + 15), process.stderr.read()


@pytest.fixture
def temp_folder():
    """An empty folder for a command's temporary files, its TMPDIR, so the test sees whether it made a server there.
    It is open to every user, as conftest.server_temp says a throwaway server's folder must be."""
    folder = Path(tempfile.mkdtemp(prefix="test-serve-"))
    folder.chmod(0o755)
    yield folder
    for leftover in folder.iterdir():
        leftover.rmdir() if leftover.is_dir() else leftover.unlink()
    folder.rmdir()


def test_command_runs_on_the_database_the_environment_names_with_no_server_of_its_own_and_no_ledger(
        store, temp_folder, tmp_path):
    """Should start, with DATABASE_URL set and no CAFE_USAGE_LEDGER, from what the product ships alone (serve.py,
    chat.html and the cafe_agent package), on that database: listening on every interface on the PORT the environment
    gives, letting in the access code CAFE_ACCESS_CODES lists, calling the Claude API with the key ANTHROPIC_API_KEY
    gives at the address ANTHROPIC_BASE_URL gives, holding the table in that database, and counting the calls' cost
    there at the prices CAFE_MODEL_PRICES gives, with no throwaway server of its own."""
    shipped = tmp_path / "shipped"
    shipped.mkdir()
    for name in ("serve.py", "chat.html"):
        shutil.copy(HERE / name, shipped)
    shutil.copytree(HERE / "cafe_agent", shipped / "cafe_agent", ignore=shutil.ignore_patterns("__pycache__"))
    claude = StandInClaude(*tool_then(*PROPOSAL))
    with claude.listening() as api, command({"DATABASE_URL": database_url(store), "ANTHROPIC_API_KEY": "the-key",
                                             "ANTHROPIC_BASE_URL": api, "TMPDIR": str(temp_folder), **SETTINGS},
                                            shipped) as (shown, page):
        assert shown == f"The café agent's chat page: http://0.0.0.0:{page.port}/"
        assert page.opening("made-up-code-9") == (403, {"text": serve.UNKNOWN_CODE})
        status, turn = page.say(page.open(), "A table for 4 a week from today at 19:00, for Dana Lee.")
        assert list(temp_folder.iterdir()) == []
    assert (status, turn[-2:]) == (200, [("message", {"text": "".join(PROPOSAL)}), ("end", {})])
    # the SDK sends the key as x-api-key or as a bearer token, by its version
    assert [h.get("x-api-key") or h["authorization"].removeprefix("Bearer ") for h in claude.headers] == ["the-key"] * 2
    assert all(r["stream"] is True for r in claude.requests)
    assert talk.store_state(store).splitlines()[1].startswith(HELD)
    with psycopg.connect(store) as conn:  # 2 calls of 1000 input and 30 output tokens, at 2 and 10 USD a million
        assert conn.execute("SELECT sum(usd) FROM day_spend").fetchone()[0] == Decimal("0.0046")


PIECE_GAP = 0.25  # seconds between two pieces the stand-in model writes (task 203: at least 200 ms)


def test_command_passes_each_piece_on_before_the_model_writes_the_next(store, temp_folder):
    """Should give the page each 'text' event of the reply before the model writes the reply's next piece, the pieces
    written PIECE_GAP apart: the command as Render runs it, on the database the environment names, its model calls made
    by the Anthropic SDK over HTTP to a stand-in Claude API, read as the page reads it (task 203)."""
    written = []  # the time each piece of the reply left the stand-in model

    def written_slowly():
        for chunk in streamed_response(("text", PROPOSAL)):
            if b"text_delta" in chunk:
                if written:
                    time.sleep(PIECE_GAP)
                written.append(time.monotonic())
            yield chunk

    claude = StandInClaude(written_slowly())
    with claude.listening() as api, command({"DATABASE_URL": database_url(store), "ANTHROPIC_API_KEY": "the-key",
                                             "ANTHROPIC_BASE_URL": api, "TMPDIR": str(temp_folder), **SETTINGS}) as (
            _, page):
        read = [(event, data, time.monotonic()) for event, data in events(page.send(page.open(), "A table, please."))]
    texts = [(data["text"], at) for event, data, at in read if event == "text"]
    assert [text for text, _ in texts] == PROPOSAL
    for k, (_, at) in enumerate(texts[:-1]):
        assert at < written[k + 1], f"piece {k} reached the page {at - written[k]:.3f} s after the model wrote it, " \
                                    "once the model had written the next"


def test_command_runs_locally_on_a_throwaway_server_counting_its_calls_in_the_ledger(temp_folder, tmp_path):
    """Should start, with no DATABASE_URL, on a throwaway Postgres server of its own, listening on 127.0.0.1 alone,
    with each model call's usage appended to the ledger CAFE_USAGE_LEDGER names, and remove the server when stopped."""
    ledger = tmp_path / "task-0-usage.jsonl"
    claude = StandInClaude(*tool_then(*PROPOSAL))
    with claude.listening() as api, command({"CAFE_USAGE_LEDGER": str(ledger), "ANTHROPIC_API_KEY": "the-key",
                                             "ANTHROPIC_BASE_URL": api, "TMPDIR": str(temp_folder),
                                             **SETTINGS}) as (shown, page):
        assert shown == f"The café agent's chat page: http://127.0.0.1:{page.port}/"
        assert [p.name.startswith("cafe-postgres-") for p in temp_folder.iterdir()] == [True]
        status, turn = page.say(page.open(), "A table for 4 a week from today at 19:00, for Dana Lee.")
    assert (status, turn[-1]) == (200, ("end", {}))
    assert json.loads(claude.requests[1]["messages"][-1]["content"][0]["content"])["status"] == "succeeded"
    rows = [json.loads(line) for line in ledger.read_text().splitlines()]
    assert [(r["purpose"], r["input_tokens"], r["output_tokens"]) for r in rows] == [("agent", 1000, 30)] * 2
    assert list(temp_folder.iterdir()) == []


def test_command_refuses_to_start_locally_without_a_usage_ledger(monkeypatch, servers):  # noqa: F811
    """Should refuse to start with no DATABASE_URL, naming CAFE_USAGE_LEDGER, before it starts a server or makes a
    model client, when no usage ledger is named."""
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("CAFE_USAGE_LEDGER", raising=False)
    for name, value in SETTINGS.items():
        monkeypatch.setenv(name, value)
    monkeypatch.setattr(usage_ledger, "stream", lambda: pytest.fail("made a model client"))
    with pytest.raises(SystemExit) as refused:
        serve.main()
    assert "serve.py makes Claude API calls" in str(refused.value.code)
    assert "CAFE_USAGE_LEDGER" in str(refused.value.code)
    assert servers == []


@pytest.mark.parametrize("name, value", [
    ("CAFE_ACCESS_CODES", None), ("CAFE_ACCESS_CODES", "made-up-code-1"), ("CAFE_ACCESS_CODES", '["made-up-code-1"]'),
    ("CAFE_ACCESS_CODES", '{"made-up-code-1": ""}'), ("CAFE_ACCESS_CODES", '{" ": "tester 1"}'),
    ("CAFE_MODEL_PRICES", None), ("CAFE_MODEL_PRICES", '{"input": 2, "output": 10}'),
    ("CAFE_MODEL_PRICES", '{"input": 2, "output": 10, "cache_write": 2.5, "cache_read": -1}'),
    ("CAFE_MODEL_PRICES", '{"input": "2", "output": 10, "cache_write": 2.5, "cache_read": 0.2}'),
    ("CAFE_MODEL_PRICES", '{"input": 2, "output": 10, "cache_write": 2.5, "cache_read": 0.2, "other": 1}'),
], ids=["codes not set", "codes not JSON", "codes not an object", "a label with no text", "a code with no text",
        "prices not set", "prices missing", "a price below 0", "a price not a number", "a price not known"])
@pytest.mark.parametrize("deployed", [True, False], ids=["on the database the environment names", "locally"])
def test_command_refuses_to_start_without_its_access_codes_and_prices(name, value, deployed, monkeypatch,
                                                                       servers, tmp_path):  # noqa: F811
    """Should refuse to start, naming the setting, before it starts a server or makes a model client, when the access
    codes or the model's prices are not set or not what the service reads from them (AD-9)."""
    for setting, given in SETTINGS.items():
        monkeypatch.setenv(setting, given)
    if value is None:
        monkeypatch.delenv(name)
    else:
        monkeypatch.setenv(name, value)
    if deployed:
        monkeypatch.setenv("DATABASE_URL", "host=/no-such-folder port=5432 user=postgres dbname=none")
    else:
        monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("CAFE_USAGE_LEDGER", str(tmp_path / "task-0-usage.jsonl"))
    monkeypatch.setattr(anthropic, "Anthropic", lambda: pytest.fail("made a model client"))
    monkeypatch.setattr(usage_ledger, "stream", lambda: pytest.fail("made a model client"))
    with pytest.raises(SystemExit) as refused:
        serve.main()
    assert str(refused.value.code).startswith(name)
    assert servers == []
