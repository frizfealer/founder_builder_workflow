"""The MLflow server's login and the deletion of a round's data (architecture notes, AD-8, D10; delete_round.py), on a
local MLflow server started as render.yaml's MLflow service starts on Render (throwaway_mlflow.py), on a throwaway
Postgres server whose database cafe the one-time setup has set up, as the owner sets up the Render database. A
stand-in answers for the model: no API call, and no Render account. The first run installs the MLflow server's
packages, in an environment of uv's of its own."""
import os

# Importing mlflow otherwise starts fetching MLflow's telemetry configuration from the internet (mlflow.telemetry)
os.environ.setdefault("MLFLOW_DISABLE_TELEMETRY", "true")

import base64  # noqa: E402
import json  # noqa: E402
import shutil  # noqa: E402
import tempfile  # noqa: E402
import urllib.error  # noqa: E402
import urllib.request  # noqa: E402
from pathlib import Path  # noqa: E402

import mlflow  # noqa: E402
import psycopg  # noqa: E402
import pytest  # noqa: E402

import delete_round  # noqa: E402
import mlflow_server  # noqa: E402
import setup_database  # noqa: E402
import throwaway_mlflow  # noqa: E402
import throwaway_store  # noqa: E402
from cafe_agent.booking_system import BookingSystem  # noqa: E402
from cafe_agent.booking_tools import RELEASE, SystemCall  # noqa: E402
from cafe_agent.conversation import Conversation, Say  # noqa: E402
from cafe_agent.tracing import Recorder  # noqa: E402
from test_booking_system import hold  # noqa: E402
from test_conversation import TERMS, at_now  # noqa: E402
from test_tracing import Script, message, text, tool  # noqa: E402

OWNER = (mlflow_server.OWNER, "the owner's password")
SERVICE = ("cafe-agent", "the agent service's password")
VISITOR = "A table for 8 tomorrow at 19:00, for Dana Lee."  # its words, and the name in it, are what is deleted
SEARCH = "/api/2.0/mlflow/experiments/search"
SEARCH_BODY = {"max_results": 10}
COPIES = "mlartifacts/0/traces"  # where the server keeps the copies of the Default experiment's traces, in its folder


@pytest.fixture(scope="module")
def deployed():
    """The café's database cafe, set up, and the MLflow server, its folder and its URI, with the agent service's
    login, which the owner made, as after the owner's steps 3 to 5 of DEPLOY.md."""
    folder = Path(tempfile.mkdtemp(prefix="test-mlflow-server-"))
    try:
        with throwaway_store.server() as postgres:
            with psycopg.connect(postgres.conninfo("postgres"), autocommit=True) as conn:
                conn.execute("CREATE DATABASE cafe")
            assert setup_database.setup(postgres.conninfo("cafe"), lambda line: None)
            with throwaway_mlflow.server(postgres, folder, OWNER[1]) as uri:
                assert call(uri, "/api/2.0/mlflow/users/create", OWNER,
                            {"username": SERVICE[0], "password": SERVICE[1]}) == 200
                yield postgres, folder, uri
    finally:
        shutil.rmtree(folder)


def call(uri, path, login=None, body=None, method=None):
    """The HTTP status of a request to the MLflow server, with the login (user name, password) or none, and body as
    JSON."""
    request = urllib.request.Request(uri + path, data=None if body is None else json.dumps(body).encode(),
                                     method=method)
    request.add_header("Content-Type", "application/json")
    if login:
        request.add_header("Authorization", "Basic " + base64.b64encode(":".join(login).encode()).decode())
    try:
        with urllib.request.urlopen(request, timeout=10) as answer:
            return answer.status
    except urllib.error.HTTPError as refused:
        return refused.code


def test_mlflow_server_refuses_a_request_without_the_owners_or_the_services_login(deployed):
    """Should refuse a request with no login or a wrong password, and let the owner's and the service's logins in,
    the service's unable to make a login."""
    _, _, uri = deployed
    assert call(uri, SEARCH, body=SEARCH_BODY) == 401
    assert call(uri, SEARCH, (OWNER[0], "a wrong password"), SEARCH_BODY) == 401
    assert call(uri, SEARCH, OWNER, SEARCH_BODY) == 200
    assert call(uri, SEARCH, SERVICE, SEARCH_BODY) == 200
    assert call(uri, "/api/2.0/mlflow/users/create", SERVICE, {"username": "another", "password": "x" * 12}) == 403


def tables_holding(conninfo, words):
    """The tables of the database at conninfo with a row that holds words."""
    with psycopg.connect(conninfo) as conn:
        tables = [t for (t,) in conn.execute("SELECT tablename FROM pg_tables WHERE schemaname = 'public'")]
        return sorted(t for t in tables if conn.execute(f'SELECT 1 FROM "{t}" r WHERE r::text LIKE %s LIMIT 1',
                                                        (f"%{words}%",)).fetchone())


def files(folder):
    return sorted(str(p.relative_to(folder)) for p in folder.rglob("*") if p.is_file())


def rows(conninfo):
    """The number of rows of each table of the café's store and of the day's spend."""
    with psycopg.connect(conninfo) as conn:
        return {t: conn.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
                for t in ("cafe_table", "table_sitting", "released_hold", "lapsed_hold", "day_spend")}


def test_deletion_deletes_every_trace_its_copy_and_every_booking_and_a_second_run_deletes_nothing(
        deployed, monkeypatch):
    """Should delete, from a server that recorded a conversation through the service's login and a store that holds
    its reservation, a hold and a released hold's id: every trace in MLflow's database, the copy of each in its
    artifact store and every booking, so the visitor's words are in no table and no file; say what it deleted; and,
    run again, delete nothing and say so."""
    postgres, folder, uri = deployed
    cafe, mlflow_database = postgres.conninfo("cafe"), postgres.conninfo(mlflow_server.MLFLOW_DATABASE)
    monkeypatch.setenv("MLFLOW_TRACKING_USERNAME", SERVICE[0])  # the agent service's settings (render.yaml)
    monkeypatch.setenv("MLFLOW_TRACKING_PASSWORD", SERVICE[1])
    monkeypatch.delenv("MLFLOW_TRACKING_URI", raising=False)  # mlflow.set_tracking_uri sets it; monkeypatch restores it
    system = BookingSystem(cafe, clock=at_now)
    try:
        model = Script(message(tool("hold_table", TERMS, 1), stop_reason="tool_use"), message(text("Shall I book it?")),
                       message(tool("visitor_said_yes", TERMS, 2), tool("book_held_table", {}, 3),
                               stop_reason="tool_use"),
                       message(text("It is booked.")))
        recorder = Recorder(uri, tester="tester 1")
        conversation = Conversation(model, at_now, recorder)
        for line in (VISITOR, "Yes."):
            answer_each_call(conversation.reply(line), system)
        mlflow.flush_trace_async_logging()
        write_missing_copies(uri, folder, recorder.trace_ids)
        system.call(hold(2, name="Sam Hill", time="12:00"))
        released = system.call(hold(2, name="Sam Hill", time="13:00")).payload["hold_id"]
        system.call(SystemCall(RELEASE, {"hold_id": released}))
    finally:
        system.close()
        mlflow.set_tracking_uri(None)
    assert len(recorder.trace_ids) == 2
    assert {"spans", "trace_info"} <= set(tables_holding(mlflow_database, VISITOR))
    assert files(folder) == sorted(f"{COPIES}/{trace_id}/artifacts/traces.json" for trace_id in recorder.trace_ids)
    before = rows(cafe)
    assert (before["table_sitting"], before["released_hold"]) == (2, 1)

    said = []
    delete_round.delete_round(cafe, delete_round.MLflow(uri, *OWNER), said.append)
    assert said == [
        "MLflow's database: 2 traces of the experiment Default deleted, with their spans.",
        "MLflow's artifact store: the copies of 2 traces of the experiment Default deleted.",
        "The café's database: 1 reservation, 1 hold and the ids of 1 released or lapsed hold deleted."]
    assert tables_holding(mlflow_database, VISITOR) == []
    assert tables_holding(mlflow_database, recorder.conversation_id) == []
    assert files(folder) == []
    assert tables_holding(cafe, "Dana Lee") == [] and tables_holding(cafe, "Sam Hill") == []
    after = rows(cafe)
    assert after == {**before, "table_sitting": 0, "released_hold": 0, "lapsed_hold": 0}

    said.clear()
    delete_round.delete_round(cafe, delete_round.MLflow(uri, *OWNER), said.append)
    assert said == ["Nothing to delete: the MLflow server holds no trace, nor a copy of one, and the café's database "
                    "no hold or reservation."]
    assert rows(cafe) == after
    assert call(uri, SEARCH, OWNER, SEARCH_BODY) == 200  # the logins stay


def write_missing_copies(uri, folder, trace_ids):
    """Write each trace's copy, traces.json, that MLflow's client did not write, as the client writes one: through the
    server's artifact API, with the service's login. The client writes it only when the server answers the trace's
    start before its spans have reached it (MLflow 3.18, mlflow/tracing/export/mlflow_v3.py, _log_trace), as the
    client's threads happen to send them, so a conversation's traces have a copy each, some of them, or none."""
    for trace_id in trace_ids:
        copy = f"{trace_id}/artifacts/traces.json"
        if not (folder / COPIES / copy).exists():
            data = mlflow.get_trace(trace_id).data.to_dict()
            assert call(uri, f"/api/2.0/mlflow-artifacts/artifacts/0/traces/{copy}", SERVICE, data, "PUT") == 200


def answer_each_call(turn, system):
    """Run the agent's turn, the generator Conversation.reply, carrying each of its calls to the booking system."""
    reply = None
    try:
        while True:
            step = turn.send(reply)
            reply = None if isinstance(step, Say) else system.call(step)
    except StopIteration:
        pass


def test_deletion_refuses_to_start_without_both_its_settings(monkeypatch):
    """Should exit, naming the café's database's setting and the MLflow server's, when either is missing, before it
    asks for a password."""
    monkeypatch.setenv("DATABASE_URL", "postgresql://cafe@cafe-db/cafe")
    monkeypatch.delenv("CAFE_TRACING_URI", raising=False)
    monkeypatch.setattr(delete_round.getpass, "getpass", lambda prompt: pytest.fail("asked for a password"))
    with pytest.raises(SystemExit) as refused:
        delete_round.main()
    assert "DATABASE_URL" in str(refused.value) and "CAFE_TRACING_URI" in str(refused.value)


NOWHERE = "127.0.0.1:9"  # an address where nothing listens


def test_deletion_stops_saying_to_run_it_again_when_the_mlflow_server_cannot_be_reached(monkeypatch):
    """Should exit, naming the MLflow server it could not reach and saying to run it again, when CAFE_TRACING_URI is
    mistyped."""
    monkeypatch.setenv("DATABASE_URL", "postgresql://cafe@cafe-db/cafe")
    monkeypatch.setenv("CAFE_TRACING_URI", f"http://{NOWHERE}")
    monkeypatch.setattr(delete_round.getpass, "getpass", lambda prompt: OWNER[1])
    with pytest.raises(SystemExit) as stopped:
        delete_round.main()
    assert f"the MLflow server at http://{NOWHERE} could not be reached" in str(stopped.value)
    assert "Run it again once that is put right" in str(stopped.value)


def test_deletion_stops_saying_to_run_it_again_when_the_cafes_database_cannot_be_reached(deployed, monkeypatch):
    """Should exit, naming the café's database it could not reach and saying to run it again, when DATABASE_URL is
    wrong."""
    _, _, uri = deployed
    monkeypatch.setenv("DATABASE_URL", f"postgresql://cafe@{NOWHERE}/cafe")
    monkeypatch.setenv("CAFE_TRACING_URI", uri)
    monkeypatch.setattr(delete_round.getpass, "getpass", lambda prompt: OWNER[1])
    with pytest.raises(SystemExit) as stopped:
        delete_round.main()
    assert "the café's database could not be reached" in str(stopped.value)
    assert "Run it again once that is put right" in str(stopped.value)
