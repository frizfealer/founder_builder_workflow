"""talk.py, the command that starts a text conversation with the café agent: a scripted stand-in for the model,
the real booking system on the command's own throwaway Postgres, and the ledger it requires. No API call."""
import json
import sys
from contextlib import contextmanager
from datetime import datetime, timedelta
from types import SimpleNamespace

import anthropic
import psycopg
import pytest

import talk
import throwaway_store
from cafe_agent.conversation import MODEL
from cafe_agent.window import TIME_ZONE
from test_conversation import ScriptedModel, last_tool_result

# talk.py's booking system reads the time now, so the table is held a week ahead on the café's clock: inside the window
WEEK_AHEAD = (datetime.now(TIME_ZONE).date() + timedelta(days=7)).isoformat()
TERMS = {"date": WEEK_AHEAD, "time": "19:00", "party_size": 4, "name": "Dana Lee"}


def visitor(*lines):
    """The visitor's side, as input() gives it: each line in turn, then the end of input."""
    queue = list(lines)

    def read(prompt):
        if not queue:
            raise EOFError
        return queue.pop(0)

    return read


@pytest.fixture
def servers(monkeypatch, server_temp):
    """Each throwaway server talk.py starts, in a temporary folder of this test's own."""
    started, server = [], throwaway_store.server

    @contextmanager
    def spy():
        with server() as postgres:
            started.append(postgres)
            yield postgres

    monkeypatch.setattr(throwaway_store, "server", spy)
    return started


def test_talk_books_a_table_and_removes_its_server(servers, server_temp):
    """Should carry the agent's calls to the real booking system, show the booking it made in the store before the
    server is removed, and remove the server and its folder when the conversation ends."""
    model = ScriptedModel(("tool", "hold_table", TERMS), ("text", "Shall I book it?"),
                          ("tool", "visitor_said_yes", TERMS), ("tool", "book_held_table", {}),
                          ("text", "It is booked."))
    shown = []
    # the empty line in between reaches no model: the script would answer it with the next reply
    talk.talk(model, visitor("A table for 4 a week from today at 19:00, for Dana Lee.", "", "Yes."), shown.append)
    assert last_tool_result(model) == {"status": "succeeded", "meaning": "The table is booked.",
                                       "confirmation_id": "SUN-1"}
    assert shown[1:3] == ["Agent: Shall I book it?", "Agent: It is booked."]
    assert shown[-1] == ("The booking store, before its server is removed:\n"
                         f"  reservation SUN-1: table 3, {WEEK_AHEAD} 19:00 to 20:30, party of 4, Dana Lee")
    [postgres] = servers
    assert list(server_temp.iterdir()) == []
    with pytest.raises(psycopg.OperationalError):
        psycopg.connect(postgres.conninfo("postgres"), connect_timeout=2)


def test_talk_reads_one_time_for_a_turn_so_a_hold_at_the_30_minute_mark_is_not_refused_by_the_booking_system(
        servers, monkeypatch):
    """Should give the booking tools and the booking system the same time within a turn, the time the visitor wrote,
    so a hold the tools pass exactly 30 minutes before its start is held and does not raise, even when the real clock
    moves on between the tools' check and the booking system's."""
    start = datetime.strptime(f"{WEEK_AHEAD} 19:00", "%Y-%m-%d %H:%M").replace(tzinfo=TIME_ZONE)
    reads = iter(start - timedelta(minutes=31) + timedelta(minutes=n) for n in range(100))
    monkeypatch.setattr(talk, "datetime", SimpleNamespace(now=lambda tz: next(reads)))  # a minute on at each read
    model = ScriptedModel(("tool", "hold_table", TERMS), ("text", "Shall I book it?"))
    talk.talk(model, visitor("A table for 4 a week from today at 19:00, for Dana Lee."), lambda line: None)
    assert last_tool_result(model)["status"] == "succeeded"


def test_talk_shows_an_empty_store_when_nothing_was_held(servers):
    """Should end a conversation with no visitor message, showing a store with no holds or reservations."""
    shown = []
    talk.talk(ScriptedModel(), visitor(), shown.append)
    assert shown[-1] == "The booking store, before its server is removed:\n  no holds or reservations"


def test_main_refuses_to_start_without_a_usage_ledger(monkeypatch, servers):
    """Should refuse to start, naming CAFE_USAGE_LEDGER, before it starts a server or makes a model client, when no
    usage ledger is named."""
    monkeypatch.delenv("CAFE_USAGE_LEDGER", raising=False)
    monkeypatch.setattr(talk, "_claude", lambda: pytest.fail("made a model client"))
    with pytest.raises(SystemExit) as refused:
        talk.main()
    assert "CAFE_USAGE_LEDGER" in str(refused.value.code)
    assert servers == []


def test_main_refuses_to_start_when_the_ledger_folder_is_missing(monkeypatch, servers, tmp_path):
    """Should refuse to start, naming the ledger's missing folder, before it starts a server or makes a model client,
    when CAFE_USAGE_LEDGER names a file in a folder that does not exist, so no paid call's usage goes unrecorded."""
    missing = tmp_path / "runs"
    monkeypatch.setenv("CAFE_USAGE_LEDGER", str(missing / "task-0-usage.jsonl"))
    monkeypatch.setattr(talk, "_claude", lambda: pytest.fail("made a model client"))
    with pytest.raises(SystemExit) as refused:
        talk.main()
    assert str(missing) in str(refused.value.code)
    assert servers == []


def test_main_records_nothing_without_the_tracing_setting(monkeypatch, tmp_path):
    """Should give the conversation no recorder, and load no part of MLflow, when CAFE_TRACING_URI is not set."""
    monkeypatch.delenv("CAFE_TRACING_URI", raising=False)
    monkeypatch.setenv("CAFE_USAGE_LEDGER", str(tmp_path / "task-0-usage.jsonl"))
    monkeypatch.setattr(talk, "_claude", lambda: "the model call")
    monkeypatch.setitem(sys.modules, "cafe_agent.tracing", None)  # importing it, and so MLflow, would raise
    given = []
    monkeypatch.setattr(talk, "talk", lambda create, read, write, recorder: given.append((create, recorder)))
    talk.main()
    assert given == [("the model call", None)]


def test_main_refuses_to_start_when_no_mlflow_server_answers(monkeypatch, servers, tmp_path):
    """Should refuse to start, naming the server, before it starts a server or makes a model client, when
    CAFE_TRACING_URI names an MLflow server that does not answer."""
    monkeypatch.setenv("CAFE_TRACING_URI", "http://127.0.0.1:9")  # the discard port: nothing listens there
    monkeypatch.setenv("CAFE_USAGE_LEDGER", str(tmp_path / "task-0-usage.jsonl"))
    monkeypatch.setattr(talk, "_claude", lambda: pytest.fail("made a model client"))
    with pytest.raises(SystemExit) as refused:
        talk.main()
    assert "http://127.0.0.1:9" in str(refused.value.code)
    assert servers == []


def test_model_call_is_streamed_and_counted_in_the_named_ledger(monkeypatch, tmp_path):
    """Should make the café agent's model call with the SDK's stream helper, as the agent service makes it, through
    the café harness's probe/llm.py, which appends the final message's usage to the ledger CAFE_USAGE_LEDGER names."""
    from test_serve import StandInClaude, streamed_response  # here: test_serve imports this module
    ledger = tmp_path / "task-0-usage.jsonl"
    monkeypatch.setenv("CAFE_USAGE_LEDGER", str(ledger))
    claude = StandInClaude(streamed_response(("text", ["Which day", ", please?"])))
    client = claude.client
    monkeypatch.setattr(anthropic, "Anthropic", lambda: client)
    monkeypatch.setattr(sys, "path", [*sys.path])  # the harness folder _claude() adds leaves with this test
    response = talk._claude()(model=MODEL, max_tokens=10, messages=[{"role": "user", "content": "A table."}])
    assert [b.text for b in response.content] == ["Which day, please?"]
    assert claude.requests == [{"model": MODEL, "max_tokens": 10, "stream": True,
                                "messages": [{"role": "user", "content": "A table."}]}]
    [row] = [json.loads(line) for line in ledger.read_text().splitlines()]
    assert (row["purpose"], row["model"], row["input_tokens"], row["output_tokens"]) == ("agent", MODEL, 1000, 30)
