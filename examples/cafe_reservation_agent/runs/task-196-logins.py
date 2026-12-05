"""Task 196: the MLflow server's login (architecture notes, AD-8), shown on a local MLflow 3.18 server set up as
render.yaml's MLflow service is set up, and the agent service, serve.py, run as render.yaml's agent service runs.

  PATH=<the bin folder of that version's Postgres>:$PATH \\
      uv run python runs/task-196-logins.py > runs/task-196-logins.txt 2>&1

Run from examples/cafe_reservation_agent, where the initdb and pg_ctl of the Postgres major version render.yaml names
are first on PATH, as for runs/task-195-r9.py. It makes no Claude API call, a stand-in model answers, and needs no
Render account. It
1. starts a throwaway Postgres server holding the database cafe and runs the one-time setup on it, as the owner does
   on Render (setup_database.py);
2. starts the MLflow server as render.yaml's MLflow service builds and starts it (throwaway_mlflow.py), with the
   owner's password as its setting MLFLOW_AUTH_ADMIN_PASSWORD, and sends it requests with no login and with a wrong
   password;
3. makes the agent service's login as DEPLOY.md's step 5 has the owner make it, at the server's /signup page, logged
   in as the owner, and lists the logins in MLflow's database;
4. starts serve.py as a process of its own with the settings render.yaml gives the agent service, the service's
   login among them, a stand-in for the Claude API answering its model calls, and holds and books a table through
   its chat page's HTTP interface; stops it, as a deploy does;
5. reads the conversation's traces through MLflow's client with the owner's login, and with none;
6. stops the MLflow server and starts it again in a new, empty folder, as a deploy or a restart leaves the service on
   Render, and logs in with both logins again.
It exits 1 unless a request with no login or a wrong password is refused, the only logins are the owner's and the
service's, the conversation is recorded with the service's login, the owner reads its traces, and both logins work
after the restart.
"""
import os

os.environ["MLFLOW_DISABLE_TELEMETRY"] = "true"  # before mlflow is imported, as render.yaml sets it for both services
os.environ["MLFLOW_DISABLE_AGENT_HINT"] = "1"  # else importing mlflow logs a hint naming this machine's folders

import base64  # noqa: E402
import http.cookiejar  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
import shutil  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import urllib.error  # noqa: E402
import urllib.parse  # noqa: E402
import urllib.request  # noqa: E402
from pathlib import Path  # noqa: E402

import mlflow  # noqa: E402
import psycopg  # noqa: E402
import yaml  # noqa: E402

HERE = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(HERE), str(HERE / "tests")]
import mlflow_server  # noqa: E402
import setup_database  # noqa: E402
import throwaway_mlflow  # noqa: E402
import throwaway_store  # noqa: E402
from test_serve import CODE, PROPOSAL, StandInClaude, command, streamed_response, tool_then  # noqa: E402
from test_talk import TERMS  # noqa: E402

OWNER = (mlflow_server.OWNER, "the owner's password, made up")
SERVICE = ("cafe-agent", "the agent service's password, made up")
SEARCH = ("/api/2.0/mlflow/experiments/search", {"max_results": 10})
CHECKS = {}  # what this run shows, by name: True when it holds


def main():
    services = {s["name"]: s for s in yaml.safe_load((HERE / "render.yaml").read_text())["services"]}
    print(f"MLflow service of render.yaml: build {services['cafe-mlflow']['buildCommand']!r}, start "
          f"{services['cafe-mlflow']['startCommand']!r}")
    folders = [Path(tempfile.mkdtemp(prefix="task-196-mlflow-")) for _ in range(2)]
    try:
        with throwaway_store.server() as postgres:
            with psycopg.connect(postgres.conninfo("postgres"), autocommit=True) as conn:
                conn.execute("CREATE DATABASE cafe")
            print("\nThe one-time setup on the throwaway server's database cafe:")
            setup_database.setup(postgres.conninfo("cafe"), lambda line: print(f"  {line}"))
            with throwaway_mlflow.server(postgres, folders[0], OWNER[1]) as uri:
                print(f"\nThe MLflow server at {uri}, started in an empty folder; MLflow {mlflow.__version__} client")
                refused(uri)
                make_service_login(uri, postgres)
                recorded = converse(uri, postgres, services["cafe-agent"])
                read_back(uri, recorded)
            with throwaway_mlflow.server(postgres, folders[1], "a password MLflow does not use now") as uri:
                print(f"\nThe MLflow server again, at {uri}, started in a new, empty folder, as after a deploy:")
                print(f"  files in the server's first folder, which a deploy on Render would have emptied: "
                      f"{sorted(str(p.relative_to(folders[0])) for p in folders[0].rglob('*') if p.is_file())}")
                after_restart(uri, postgres, recorded)
    finally:
        for folder in folders:
            shutil.rmtree(folder, ignore_errors=True)
    print("\nWhat this run shows:")
    for name, holds in CHECKS.items():
        print(f"  {'yes' if holds else 'NO '}  {name}")
    return 0 if all(CHECKS.values()) else 1


def request(uri, path, login=None, body=None):
    """The status and the answer of a request to the MLflow server, with the login or none, and body as JSON."""
    sent = urllib.request.Request(uri + path, data=None if body is None else json.dumps(body).encode())
    sent.add_header("Content-Type", "application/json")
    if login:
        sent.add_header("Authorization", "Basic " + base64.b64encode(":".join(login).encode()).decode())
    try:
        with urllib.request.urlopen(sent, timeout=10) as answer:
            return answer.status, answer.read().decode()
    except urllib.error.HTTPError as refused_by:
        return refused_by.code, refused_by.read().decode()


def check(name, holds):
    CHECKS[name] = CHECKS.get(name, True) and bool(holds)


def refused(uri):
    print("\nRequests to the server:")
    statuses = {}
    for what, path, login, body in (("the UI's page, with no login", "/", None, None),
                                    ("Search Experiments, with no login", *SEARCH[:1], None, SEARCH[1]),
                                    ("Search Experiments, the owner's user name with a wrong password", SEARCH[0],
                                     (OWNER[0], "a wrong password"), SEARCH[1]),
                                    ("Search Experiments, with the owner's login, which MLflow made as it started",
                                     SEARCH[0], OWNER, SEARCH[1])):
        status, answer = request(uri, path, login, body)
        statuses[what] = status
        print(f"  {what}: {status} {' '.join(answer.split())[:110]}")
    check("a request with no login, or with a wrong password, is refused (401)",
          list(statuses.values())[:3] == [401, 401, 401])
    check("the owner's login, made by MLflow at its first start from MLFLOW_AUTH_ADMIN_PASSWORD, is let in",
          list(statuses.values())[3] == 200)


def make_service_login(uri, postgres):
    """The agent service's login, made at the /signup page as the owner makes it in a browser: the page, then its
    form sent back with the page's token against forged requests and the cookie that came with it."""
    jar = http.cookiejar.CookieJar()
    browser = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    owner = {"Authorization": "Basic " + base64.b64encode(":".join(OWNER).encode()).decode()}
    with browser.open(urllib.request.Request(f"{uri}/signup", headers=owner), timeout=10) as page:
        html = page.read().decode()
    action = re.search(r'<form action="([^"]+)"', html).group(1)
    token = re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)
    form = urllib.parse.urlencode({"csrf_token": token, "username": SERVICE[0], "password": SERVICE[1]}).encode()
    with browser.open(urllib.request.Request(uri + action, data=form, headers={
            **owner, "Content-Type": "application/x-www-form-urlencoded"}), timeout=10) as answer:
        said = re.search(r'alert\("([^"]+)"\)', answer.read().decode())
    print(f"\nThe owner at {uri}/signup, its form to {action}: the page says {said.group(1) if said else None!r}")
    no_page = request(uri, "/signup")[0]
    print(f"  /signup with no login: {no_page}")
    by_service = request(uri, "/api/2.0/mlflow/users/create", SERVICE, {"username": "a-third", "password": "x" * 12})
    print(f"  the service's login making a login: {by_service[0]} {by_service[1].strip()}")
    users = logins(postgres)
    print(f"  the logins in MLflow's database, user name and whether admin: {users}")
    check("the owner makes the service's login at /signup; the service's login cannot make one (403)",
          said and SERVICE[0] in said.group(1) and no_page == 401 and by_service[0] == 403)
    check("the only logins are the owner's, the admin, and the service's", users == [(OWNER[0], True),
                                                                                     (SERVICE[0], False)])


def logins(postgres):
    with psycopg.connect(postgres.conninfo(mlflow_server.MLFLOW_DATABASE)) as conn:
        return conn.execute("SELECT username, is_admin FROM users ORDER BY is_admin DESC, username").fetchall()


def converse(uri, postgres, agent_service):
    """A conversation with serve.py, run as a process of its own with the settings render.yaml gives the agent
    service: the trace ids MLflow's database holds afterwards."""
    given = {e["key"]: e["value"] for e in agent_service["envVars"] if "value" in e and e["key"] != "PYTHON_VERSION"}
    claude = StandInClaude(*tool_then(*PROPOSAL),
                           streamed_response(("tool", "visitor_said_yes", TERMS), ("tool", "book_held_table", {}),
                                             stop_reason="tool_use"),
                           streamed_response(("text", ["It is booked."])))
    with claude.listening() as api:
        cafe_url = (f"postgresql://{throwaway_store.USER}@/cafe?host={urllib.parse.quote(str(postgres.sockets))}"
                    f"&port={throwaway_store.PORT}")
        settings = {**given, "DATABASE_URL": cafe_url, "CAFE_TRACING_URI": uri,
                    "CAFE_ACCESS_CODES": json.dumps({CODE: "tester 1"}), "ANTHROPIC_API_KEY": "a stand-in key",
                    "MLFLOW_TRACKING_USERNAME": SERVICE[0], "MLFLOW_TRACKING_PASSWORD": SERVICE[1]}
        named = {e["key"] for e in agent_service["envVars"]} - {"PYTHON_VERSION"}
        print(f"\nThe agent service, serve.py, with render.yaml's settings {sorted(named)}, every one given: "
              f"{named <= set(settings)}; the Claude API's address ANTHROPIC_BASE_URL a stand-in's")
        with command({**settings, "ANTHROPIC_BASE_URL": api}) as (shown, page):
            conversation = page.open(CODE)
            for said in ("A table for 4 a week from today at 19:00, for Dana Lee.", "Yes."):
                status, events = page.say(conversation, said)
                print(f"  visitor: {said!r} -> {status}, the agent: "
                      f"{[e[1]['text'] for e in events if e[0] == 'message']}")
    with psycopg.connect(postgres.conninfo(mlflow_server.MLFLOW_DATABASE)) as conn:
        traces = [t for (t,) in conn.execute("SELECT request_id FROM trace_info ORDER BY timestamp_ms")]
        spans = conn.execute("SELECT count(*) FROM spans").fetchone()[0]
    with psycopg.connect(postgres.conninfo("cafe")) as conn:
        booked = conn.execute("SELECT confirmation_id, name FROM table_sitting").fetchall()
    print(f"  stopped. MLflow's database: {len(traces)} traces, {spans} spans; the café's database: {booked}")
    check("a conversation through the agent service is recorded with the service's login and a stand-in model",
          len(traces) == 2 and spans > 0 and booked and booked[0][0])
    return traces


def read_back(uri, recorded):
    """The traces, read through MLflow's client as the owner, and with no login."""
    mlflow.set_tracking_uri(uri)
    os.environ.pop("MLFLOW_TRACKING_USERNAME", None)
    os.environ.pop("MLFLOW_TRACKING_PASSWORD", None)
    try:
        mlflow.search_traces(locations=["0"], return_type="list")
        print("\nMLflow's client with no login read the traces")
        unread = False
    except Exception as e:  # noqa: BLE001  (MLflow's client raises MlflowException for a 401)
        print(f"\nMLflow's client with no login: {str(e).splitlines()[0][:150]}")
        unread = True
    os.environ["MLFLOW_TRACKING_USERNAME"], os.environ["MLFLOW_TRACKING_PASSWORD"] = OWNER
    traces = mlflow.search_traces(locations=["0"], return_type="list", include_spans=True)
    print(f"MLflow's client with the owner's login: {len(traces)} traces")
    for trace in sorted(traces, key=lambda t: t.info.timestamp_ms):
        root = next(s for s in trace.data.spans if s.parent_id is None)
        print(f"  {trace.info.trace_id}, tester {trace.info.trace_metadata.get('cafe.tester')!r}: "
              f"{sorted(s.name for s in trace.data.spans)}; the visitor wrote {root.inputs['visitor']!r}")
    check("with no login MLflow's client reads no trace; the owner's login reads every trace of the conversation",
          unread and sorted(t.info.trace_id for t in traces) == sorted(recorded))


def after_restart(uri, postgres, recorded):
    statuses = {who: request(uri, *SEARCH[:1], login, SEARCH[1])[0] for who, login in
                (("the owner's login", OWNER), ("the service's login", SERVICE), ("no login", None))}
    print(f"  Search Experiments: {statuses}")
    print(f"  the logins in MLflow's database: {logins(postgres)}")
    mlflow.set_tracking_uri(uri)
    traces = mlflow.search_traces(locations=["0"], return_type="list")
    print(f"  MLflow's client with the owner's login: {len(traces)} traces")
    check("after a restart in an empty folder both logins work, none is lost, and the owner reads the traces",
          statuses == {"the owner's login": 200, "the service's login": 200, "no login": 401}
          and logins(postgres) == [(OWNER[0], True), (SERVICE[0], False)]
          and sorted(t.info.trace_id for t in traces) == sorted(recorded))


if __name__ == "__main__":
    sys.exit(main())
