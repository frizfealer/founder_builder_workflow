"""The café agent as one web service with a text-only chat page (architecture notes, AD-6), started by

  CAFE_USAGE_LEDGER=runs/task-<id>-usage.jsonl uv run python serve.py

and seen in a browser at the address it shows. It reads every setting from the environment:
- DATABASE_URL, the café's database. When set, the service runs on it, as deployed on Render, where the booking
  system's store is made beforehand by a setup step (AD-6, "Store"), so holds and reservations survive a restart.
  It then listens on every interface, as a host such as Render reaches it, and needs no ledger: the deployed
  service's spend is counted by its spending guard and capped by the owner's Anthropic account (AD-9). When not set,
  the service runs locally on a throwaway Postgres server of its own (throwaway_store.py, AD-4), removed when it
  stops, and listens on 127.0.0.1 alone; its Claude API calls are a task's spend, so, like talk.py, it refuses to
  start unless CAFE_USAGE_LEDGER names the ledger they are counted in, through the café harness's probe/llm.py.
- PORT, the port it listens on, DEFAULT_PORT when not set (Render sets it).
- CAFE_TRACING_URI, the MLflow tracking server every conversation is recorded to, one trace for each turn, as
  talk.py records (task 177, AD-8); when not set, nothing is recorded. Locally, start the server as talk.py says.
- ANTHROPIC_API_KEY, the Claude API key, which the Anthropic SDK reads itself; locally, the SDK also reads the
  owner's `ant auth login`.

The service keeps each open conversation, its messages and its booking record, in this process's memory, keyed by a
conversation id the page holds: a restart ends every open conversation (AD-6: 3 to 5 testers, and the owner deploys
only when none is open), and a turn that raises ends its own, as talk.py ends then, since the turn may leave the
conversation's messages in a state the Messages API refuses, such as a tool call with no result. Nothing else removes
one. Its HTTP interface, which the page (chat.html) uses:
- GET /: the chat page.
- POST /conversations: a new conversation; answers 201 with JSON {"id": <conversation id>}.
- POST /conversations/<id>/messages, with JSON {"text": <the visitor's message>}: the agent's turn, answered as it
  happens, as server-sent events (text/event-stream), each `event: <name>` with `data: <JSON>`:
    working {}               the agent is working: a model call or a call to the booking system is under way; sent
                             once until another event comes between
    text {"text": <piece>}   a piece of the agent's message, as the model writes it; pieces no message follows
                             before the next working or end, as when the turn raised, are not one the agent sent
    message {"text": <it>}   the agent's message is whole: its text, as the visitor is to read it, in place of the
                             pieces before it. When a model call fails, or stops with no reply, the turn's last
                             message is the agent's program's fixed message (cafe_agent.conversation, R-17), in place
                             of the pieces that call wrote, so the visitor reads no half-written reply (the owner's
                             answer of 2026-12-04); the conversation goes on
    end {}                   the turn is over, also when it raised, so the page never waits on it; what the visitor
                             is told of a turn that raised is not this slice's (task 191's notes)
  A conversation id the service does not have, as after a restart or a turn of it that raised, is answered 404 with
  one event, ended {"text": ENDED}, and the page offers a new conversation. A message with no text is answered 400.
Each conversation's turns run one at a time; another conversation's run beside it.

The agent's model calls are made with the Anthropic SDK's stream helper (cafe_agent.conversation.streamed), and each
turn's calls to the booking system go through a connection of the turn's own, made at its first call, so no two
turns share one and a connection that failed fails no other conversation's call; a database that fails or cannot be
reached gives the turn's call no answer, not a raise (cafe_agent.booking_system, D9, AD-7). The
booking system's clock, and the agent's, is the time the visitor's message arrived, read once a turn, as in talk.py.

Like talk.py, the command sits beside the cafe_agent package, not in it, but unlike talk.py the product ships it: it
is the service a deployment runs, from serve.py, chat.html and the cafe_agent package alone. A local run also uses
throwaway_store.py and usage_ledger.py, which the product does not ship, so it imports them only then.
"""
import json
import os
import re
import signal
import sys
import threading
import traceback
import urllib.request
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import anthropic

from cafe_agent.booking_system import BookingSystem
from cafe_agent.conversation import Conversation, Say, streamed

DATABASE = "DATABASE_URL"  # the café's database, as Render's and most hosts' Postgres connection URL is named
TRACING = "CAFE_TRACING_URI"  # the MLflow tracking server conversations are recorded to; absent: not recorded
PORT = "PORT"
DEFAULT_PORT = 8000
EVERY_INTERFACE, LOCAL = "0.0.0.0", "127.0.0.1"
PAGE = Path(__file__).resolve().parent / "chat.html"
ENDED = "This conversation has ended. Start a new conversation to go on."
MESSAGES = re.compile(r"/conversations/([^/]+)/messages")


def main():
    # Stops as sys.exit does, so a throwaway server is removed also when a host or a test stops the service by SIGTERM
    signal.signal(signal.SIGTERM, lambda signum, frame: sys.exit(128 + signum))
    port = int(os.environ.get(PORT, DEFAULT_PORT))
    database = os.environ.get(DATABASE)
    if database:
        serve(Service(database, anthropic.Anthropic().messages.stream, recorders()), EVERY_INTERFACE, port)
        return
    # A local run's alone: the product does not ship them
    import throwaway_store
    import usage_ledger
    usage_ledger.require("serve.py")
    conversation_recorder, stream = recorders(), usage_ledger.stream()
    with throwaway_store.server() as postgres, postgres.store() as conninfo:
        serve(Service(conninfo, stream, conversation_recorder), LOCAL, port)


def serve(service, host, port):
    """Serve service's chat page and its HTTP interface on host and port until the process is stopped."""
    httpd = http_server(service, host, port)
    print(f"The café agent's chat page: http://{host}:{httpd.server_port}/", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


def http_server(service, host, port):
    """The HTTP server of service on host and port (0: a free one, its server_port), not yet serving."""
    httpd = _Server((host, port), _Handler)
    httpd.service, httpd.page = service, PAGE.read_bytes()
    return httpd


def recorders():
    """What makes each conversation's recorder, which talk.py uses too: a cafe_agent.tracing.Recorder of the MLflow
    tracking server CAFE_TRACING_URI names, or None when it is not set. Without the setting, MLflow is not imported,
    so nothing reaches an MLflow server, nor MLflow's telemetry, which importing it starts. A server that does not
    answer is refused, by exiting, before any paid call, rather than the conversations going unrecorded and the
    command then waiting minutes at its end on MLflow's retries."""
    uri = os.environ.get(TRACING)
    if not uri:
        return lambda: None
    try:
        urllib.request.urlopen(f"{uri.rstrip('/')}/health", timeout=5).close()
    except (OSError, ValueError) as e:
        sys.exit(f"{TRACING} names {uri}, where no MLflow server answers ({e}): start one as talk.py's usage says, "
                 f"or unset {TRACING} to talk unrecorded")
    from cafe_agent.tracing import Recorder
    return lambda: Recorder(uri)


class Service:
    """The open conversations, in this process's memory, on the booking system's store at conninfo. stream is the
    Anthropic SDK's stream helper (client.messages.stream) the agent's model calls are made with; recorders() makes
    the recorder of each new conversation (cafe_agent.tracing.Recorder), or None to record nothing."""

    def __init__(self, conninfo, stream, recorders=lambda: None):
        self._conninfo, self._stream, self._recorders = conninfo, stream, recorders
        self._open = {}  # conversation id: _Open

    def open(self):
        """A new conversation's id: random, so one visitor cannot guess another's."""
        conversation_id = uuid.uuid4().hex
        self._open[conversation_id] = _Open(self._conninfo, self._stream, self._recorders(),
                                            ended=lambda: self._open.pop(conversation_id, None))
        return conversation_id

    def conversation(self, conversation_id):
        """The open conversation of that id, or None when the service has none, as after a restart or a turn of it
        that raised."""
        return self._open.get(conversation_id)


class _Open:
    """One open conversation: the café agent's Conversation, with its messages and its booking record. ended() takes
    it out of the service's open conversations."""

    def __init__(self, conninfo, stream, recorder, ended):
        self._conninfo, self._stream, self._ended = conninfo, stream, ended
        self._lock = threading.Lock()
        self._now = None  # the time the visitor's message of the turn arrived
        self._send = None  # the event sink of the turn under way
        self._conversation = Conversation(self._create, lambda: self._now, recorder)

    def turn(self, text, send):
        """The agent's turn after the visitor's message text, each of its events given to send(event, **data) as it
        happens, ending with end, also when the turn raises, which ends the conversation."""
        with self._lock:
            self._now, self._send = datetime.now(timezone.utc), send
            try:
                system = BookingSystem(self._conninfo, clock=lambda: self._now)
                try:
                    self._steps(text, system)
                finally:
                    system.close()
            except Exception:  # the turn's stream ends, so the page never waits on it, and the service goes on
                traceback.print_exc()
                self._ended()  # its messages may be ones the Messages API refuses, as a tool call with no result
            finally:
                send("end")

    def _steps(self, text, system):
        steps, reply = self._conversation.reply(text), None
        while True:
            try:
                step = steps.send(reply)
            except StopIteration:
                return
            if isinstance(step, Say):
                self._send("message", text=step.text)
                reply = None
            else:
                self._send("working")
                reply = system.call(step)

    def _create(self, **request):
        """The Conversation's model call: the sign of work, then each piece of text as the model writes it."""
        self._send("working")
        return streamed(self._stream, lambda piece: self._send("text", text=piece))(**request)


class _Server(ThreadingHTTPServer):
    daemon_threads = True  # a turn under way does not keep a stopped service running


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        self._answer(200, "text/html; charset=utf-8", self.server.page)

    def do_POST(self):
        if self.path == "/conversations":
            self._answer(201, "application/json", json.dumps({"id": self.server.service.open()}).encode())
            return
        found = MESSAGES.fullmatch(self.path)
        if not found:
            self.send_error(404)
            return
        text = self._text()
        if not text:  # the Messages API refuses an empty message
            self.send_error(400, 'a message is JSON {"text": <the message>}, with some text')
            return
        conversation = self.server.service.conversation(found[1])
        events = self._events(200 if conversation else 404)
        if conversation is None:
            events.send("ended", text=ENDED)
            return
        conversation.turn(text, events.send)

    def _text(self):
        """The text of the message the request carries, stripped, or None when it carries none."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        except ValueError:
            return None
        text = body.get("text") if isinstance(body, dict) else None
        return text.strip() if isinstance(text, str) else None

    def _answer(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _events(self, status):
        """An event stream answering the request, its headers sent."""
        self.send_response(status)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Accel-Buffering", "no")  # asks a proxy in between to pass each event on as it comes
        self.end_headers()
        return _EventStream(self.wfile)


class _EventStream:
    """Server-sent events written to a response as they happen. A page that has gone, as when the visitor closed it,
    stops the writing and not the turn, so the booking record stays as the turn's calls leave it."""

    def __init__(self, wfile):
        self._wfile = wfile
        self._last = None
        self._gone = False

    def send(self, event, **data):
        if self._gone or (event == "working" and self._last == "working"):
            return
        self._last = event
        try:
            self._wfile.write(f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n".encode())
            self._wfile.flush()
        except ConnectionError:
            self._gone = True


if __name__ == "__main__":
    main()
