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
- CAFE_ACCESS_CODES, the testers' access codes (AD-9): a JSON object of each code and its tester's label, such as
  {"<a code>": "tester 1", "<another code>": "tester 2"}. A conversation starts only with a code it lists, and carries
  that code's label, in its traces too. The service reads it as it starts, so a change takes effect when the service
  starts again, which ends every open conversation (AD-6): a code taken out lets no new turn in, also in a
  conversation it started.
- CAFE_MODEL_PRICES, the prices of the café agent's model in US dollars per million tokens, a JSON object
  {"input": ..., "output": ..., "cache_write": ..., "cache_read": ...} (cafe_agent.spending.Prices): after each model
  call, the call's cost, from its token counts and these prices, is added to the day's total in the café's database,
  and once that total reaches cafe_agent.spending.DAILY_CAP, 10 US dollars, a new turn is refused (AD-9).
  The service refuses to start without either of these two, or with one that does not parse.
- PORT, the port it listens on, DEFAULT_PORT when not set (Render sets it).
- CAFE_TRACING_URI, the MLflow tracking server every conversation is recorded to, one trace for each turn, as
  talk.py records (task 177, AD-8); when not set, nothing is recorded. Locally, start the server as talk.py says.
- MLFLOW_TRACKING_USERNAME and MLFLOW_TRACKING_PASSWORD, the service's login to that server, which MLflow's client
  reads itself, for a server that asks for one, as the deployed server does (mlflow_server.py, AD-8).
- ANTHROPIC_API_KEY, the Claude API key, which the Anthropic SDK reads itself; locally, the SDK also reads the
  owner's `ant auth login`.

The service keeps each open conversation, its messages and its booking record, in this process's memory, keyed by a
conversation id the page holds: a restart ends every open conversation (AD-6: 3 to 5 testers, and the owner deploys
only when none is open), and a turn that raises ends its own, as talk.py ends then, since the turn may leave the
conversation's messages in a state the Messages API refuses, such as a tool call with no result. Nothing else removes
one. Its HTTP interface, which the page (chat.html) uses:
- GET /: the chat page.
- POST /conversations, with JSON {"code": <the visitor's access code>}: a new conversation, for a code
  CAFE_ACCESS_CODES lists; answers 201 with JSON {"id": <conversation id>}, or 403 with JSON {"text": UNKNOWN_CODE}
  for any other code, and the page asks for the code again. The page asks for the code before the first
  conversation, and starts each new one with the code that started the one before.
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
  A turn is refused before any model call, answered 200 with one event:
    ended {"text": AT_LIMIT}  the conversation has taken MAX_VISITOR_MESSAGES visitor messages: this one and each
                              after it are refused, and the page offers a new conversation (the owner's decision of
                              2026-12-03)
    closed {"text": CLOSED}   the day's total has reached its cap (cafe_agent.spending): the visitor may write again
                              the next day, on the café's clock. A turn under way when the total reaches it finishes.
  When the day's total cannot be read, as when the database fails or has no table of it, the turn is answered with the
  agent's program's fixed message (R-17's, cafe_agent.conversation.COULD_NOT_REPLY), as message then end, so no model
  call is made while the cap is not known. A refused message is not the conversation's: the model never reads it, and
  it is not counted toward the limit; the conversation goes on. A model call's cost that cannot be added, as when the
  database fails, is logged and missing from the total, and the turn goes on: the call is paid for already.
Each conversation's turns run one at a time; another conversation's run beside it.

The agent's model calls are made with the Anthropic SDK's stream helper (cafe_agent.conversation.streamed), and each
turn's calls to the booking system go through a connection of the turn's own, made at its first call, so no two
turns share one and a connection that failed fails no other conversation's call; a database that fails or cannot be
reached gives the turn's call no answer, not a raise (cafe_agent.booking_system, D9, AD-7). The
booking system's clock, and the agent's, is the time the visitor's message arrived, read once a turn, as in talk.py;
the turn's model calls are counted in the total of that time's day.

Like talk.py, the command sits beside the cafe_agent package, not in it, but unlike talk.py the product ships it: it
is the service a deployment runs, from serve.py, chat.html and the cafe_agent package alone. A local run also uses
throwaway_store.py and usage_ledger.py, which the product does not ship, so it imports them only then.
"""
import json
import logging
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
import psycopg

from cafe_agent.booking_system import BookingSystem
from cafe_agent.conversation import COULD_NOT_REPLY, Conversation, Say, streamed
from cafe_agent.spending import Prices, Spending

log = logging.getLogger(__name__)

DATABASE = "DATABASE_URL"  # the café's database, as Render's and most hosts' Postgres connection URL is named
TRACING = "CAFE_TRACING_URI"  # the MLflow tracking server conversations are recorded to; absent: not recorded
ACCESS_CODES = "CAFE_ACCESS_CODES"  # each tester's access code and label
PRICES = "CAFE_MODEL_PRICES"  # the model's prices, by which each model call's cost is counted
PORT = "PORT"
DEFAULT_PORT = 8000
EVERY_INTERFACE, LOCAL = "0.0.0.0", "127.0.0.1"
PAGE = Path(__file__).resolve().parent / "chat.html"
MAX_VISITOR_MESSAGES = 30  # the visitor messages one conversation takes (the owner's decision of 2026-12-03)
ENDED = "This conversation has ended. Start a new conversation to go on."
UNKNOWN_CODE = "That access code is not one the agent knows. Check it and try again."
AT_LIMIT = (f"This conversation has reached its limit of {MAX_VISITOR_MESSAGES} messages. Start a new conversation "
            "to go on.")
CLOSED = "The agent is closed until tomorrow. Please come back then."
MESSAGES = re.compile(r"/conversations/([^/]+)/messages")


def main():
    # Stops as sys.exit does, so a throwaway server is removed also when a host or a test stops the service by SIGTERM
    signal.signal(signal.SIGTERM, lambda signum, frame: sys.exit(128 + signum))
    port = int(os.environ.get(PORT, DEFAULT_PORT))
    codes, prices = _setting(ACCESS_CODES, access_codes), _setting(PRICES, Prices.parse)
    database = os.environ.get(DATABASE)
    if database:
        serve(Service(database, anthropic.Anthropic().messages.stream, codes, prices, recorders()), EVERY_INTERFACE,
              port)
        return
    # A local run's alone: the product does not ship them
    import throwaway_store
    import usage_ledger
    usage_ledger.require("serve.py")
    conversation_recorder, stream = recorders(), usage_ledger.stream()
    with throwaway_store.server() as postgres, postgres.store() as conninfo:
        serve(Service(conninfo, stream, codes, prices, conversation_recorder), LOCAL, port)


def _setting(name, parse):
    """The setting the environment variable name holds, as parse(its text) gives it; exits, naming the setting, when
    it is not set or parse raises ValueError."""
    text = os.environ.get(name)
    if text is None:
        sys.exit(f"{name} is not set: the service starts only with it (serve.py's docstring says what it holds)")
    try:
        return parse(text)
    except ValueError as e:
        sys.exit(f"{name} does not hold what the service reads from it: {e}")


def access_codes(text):
    """The access codes a CAFE_ACCESS_CODES setting's text gives, {code: its tester's label}, from a JSON object whose
    every key and value is text with something besides spaces; each code without the spaces around it, as the page
    sends it. Raises ValueError for any other text."""
    try:
        codes = json.loads(text)
    except json.JSONDecodeError as e:
        raise ValueError(f"not JSON: {e}") from None
    if not isinstance(codes, dict) or not all(isinstance(s, str) and s.strip() for c in codes.items() for s in c):
        raise ValueError("not a JSON object of each access code and its tester's label, each some text")
    return {code.strip(): label for code, label in codes.items()}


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
    """What makes each conversation's recorder, given the label of its tester, None for talk.py's, which uses it too:
    a cafe_agent.tracing.Recorder of the MLflow tracking server CAFE_TRACING_URI names, recording that label, or None
    when the setting is not set. Without the setting, MLflow is not imported,
    so nothing reaches an MLflow server, nor MLflow's telemetry, which importing it starts. A server that does not
    answer is refused, by exiting, before any paid call, rather than the conversations going unrecorded and the
    command then waiting minutes at its end on MLflow's retries."""
    uri = os.environ.get(TRACING)
    if not uri:
        return lambda tester=None: None
    try:
        urllib.request.urlopen(f"{uri.rstrip('/')}/health", timeout=5).close()
    except (OSError, ValueError) as e:
        sys.exit(f"{TRACING} names {uri}, where no MLflow server answers ({e}): start one as talk.py's usage says, "
                 f"or unset {TRACING} to talk unrecorded")
    from cafe_agent.tracing import Recorder
    return lambda tester=None: Recorder(uri, tester)


def _utc_now():
    return datetime.now(timezone.utc)


class Service:
    """The open conversations, in this process's memory, on the café's database at conninfo: the booking system's
    store and the day's totals of the spend (cafe_agent.spending). stream is the Anthropic SDK's stream helper
    (client.messages.stream) the agent's model calls are made with; codes, {access code: its tester's label}, the
    codes a conversation starts with; prices, the model's cafe_agent.spending.Prices. recorders(tester) makes the
    recorder of each new conversation (cafe_agent.tracing.Recorder), given its tester's label, or None to record
    nothing. clock() gives the time now, as a datetime with a time zone, read once a turn."""

    def __init__(self, conninfo, stream, codes, prices, recorders=lambda tester: None, clock=_utc_now):
        self._conninfo, self._stream, self._codes, self._recorders = conninfo, stream, codes, recorders
        self._spending, self._clock = Spending(conninfo, prices), clock
        self._open = {}  # conversation id: _Open

    def open(self, code):
        """A new conversation's id, for a visitor with the access code `code`: random, so one visitor cannot guess
        another's. None, and no conversation, when code is not one of the codes."""
        tester = self._codes.get(code)
        if tester is None:
            return None
        conversation_id = uuid.uuid4().hex
        self._open[conversation_id] = _Open(self._conninfo, self._stream, self._recorders(tester), self._spending,
                                            self._clock, ended=lambda: self._open.pop(conversation_id, None))
        return conversation_id

    def conversation(self, conversation_id):
        """The open conversation of that id, or None when the service has none, as after a restart or a turn of it
        that raised."""
        return self._open.get(conversation_id)


class _Open:
    """One open conversation: the café agent's Conversation, with its messages and its booking record, and the count
    of the visitor messages it took. Each model call's cost is added to `spending`'s day's total; ended() takes the
    conversation out of the service's open conversations."""

    def __init__(self, conninfo, stream, recorder, spending, clock, ended):
        self._conninfo, self._stream, self._spending, self._clock = conninfo, stream, spending, clock
        self._ended = ended
        self._lock = threading.Lock()
        self._taken = 0  # the visitor messages the conversation took, each with a turn of the agent
        self._now = None  # the time the visitor's message of the turn arrived
        self._send = None  # the event sink of the turn under way
        self._conversation = Conversation(self._create, lambda: self._now, recorder)

    def turn(self, text, send):
        """The agent's turn after the visitor's message text, each of its events given to send(event, **data) as it
        happens, ending with end, also when the turn raises, which ends the conversation; or the message's refusal,
        before any model call, as serve.py's docstring lists them."""
        with self._lock:
            if self._taken == MAX_VISITOR_MESSAGES:
                send("ended", text=AT_LIMIT)
                return
            self._now, self._send = self._clock(), send
            try:
                closed = self._spending.closed(self._now)
            except psycopg.Error:  # as OperationalError, or UndefinedTable before a deployment's setup made the table
                log.exception("The day's total of the spend could not be read; the turn is refused")
                send("message", text=COULD_NOT_REPLY)
                send("end")
                return
            if closed:
                send("closed", text=CLOSED)
                return
            self._taken += 1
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
        """The Conversation's model call: the sign of work, then each piece of text as the model writes it; then its
        cost is added to the day's total. A call that raises has no response to count, as the usage ledger of a local
        run counts none (usage_ledger.py)."""
        self._send("working")
        response = streamed(self._stream, lambda piece: self._send("text", text=piece))(**request)
        try:
            self._spending.add(self._now, response.usage)
        except psycopg.OperationalError:
            log.exception("The model call's cost could not be added to the day's total; the turn goes on")
        return response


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
            conversation_id = self.server.service.open(self._field("code"))
            if conversation_id is None:
                self._answer(403, "application/json", json.dumps({"text": UNKNOWN_CODE}).encode())
                return
            self._answer(201, "application/json", json.dumps({"id": conversation_id}).encode())
            return
        found = MESSAGES.fullmatch(self.path)
        if not found:
            self.send_error(404)
            return
        text = self._field("text")
        if not text:  # the Messages API refuses an empty message
            self.send_error(400, 'a message is JSON {"text": <the message>}, with some text')
            return
        conversation = self.server.service.conversation(found[1])
        events = self._events(200 if conversation else 404)
        if conversation is None:
            events.send("ended", text=ENDED)
            return
        conversation.turn(text, events.send)

    def _field(self, name):
        """The text of the field name of the JSON object the request carries, stripped, or None when it carries
        none."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        except ValueError:
            return None
        text = body.get(name) if isinstance(body, dict) else None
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
        # no-transform forbids a proxy to compress the stream (RFC 9110, 7.7; RFC 9111, 5.2.2.6): Render's load
        # balancers compress responses with Brotli and gzip (https://render.com/docs/web-services, read 2026-12-05),
        # and a compressor may hold events back until it has enough to compress (task 203)
        self.send_header("Cache-Control", "no-cache, no-transform")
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
