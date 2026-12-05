"""The deletion of a tester round's data, which the owner runs 90 days after the round ends (architecture notes, AD-8,
D10; DEPLOY.md, step 8), from this folder:

  DATABASE_URL='<the database's External Database URL>' CAFE_TRACING_URI='<the MLflow server's address>' \\
      uv run python delete_round.py

It asks for the password of the owner's MLflow login (mlflow_server.OWNER), and deletes:
- every trace on the MLflow server CAFE_TRACING_URI names, of every experiment, through MLflow's API: its row in
  MLflow's database, and with it its spans, tags and metadata, where MLflow keeps a trace (risk R9,
  runs/task-195-r9.txt);
- the copy of each trace, traces.json, that the server keeps in its artifact store and never reads (R9,
  mlflow_server.py), through the server's artifact API, as the artifact store is the server's own filesystem;
- every hold and reservation in the café's database DATABASE_URL names (the agent service's setting of that name,
  serve.DATABASE), with the ids of the holds that were released or lapsed, in one transaction.
The MLflow server and the café's database serve the round alone, so everything they hold is the round's: it deletes it
all, of every date. It leaves the logins, the experiments, the café's table list and the day's spend. It says what it
deleted, place by place; run again, it finds nothing, deletes nothing and says so, so a run cut short is run again.

MLflow's API, as MLflow 3.18's REST API reference gives it (https://mlflow.org/docs/3.18.0/api_reference/rest-api.html,
read 2026-12-04): Search Experiments, DeleteTraces and the mlflow-artifacts List Artifacts and Delete Artifacts. The
reference says DeleteTraces by time takes max_traces too; MLflow 3.18's tracking store deletes every trace up to
max_timestamp_millis without it (mlflow/store/tracking/abstract_store.py, delete_traces), as
tests/test_round_deletion.py shows.
"""
import base64
import getpass
import json
import os
import sys
import time
import urllib.error
import urllib.request
from urllib.parse import quote

import psycopg

import mlflow_server
import serve

ARTIFACT_SCHEME = "mlflow-artifacts:/"  # an experiment's artifact location on a server that keeps its artifact store
TRACES = "traces"  # the folder of an experiment's artifact location that holds a copy of each of its traces


def main():
    conninfo, uri = os.environ.get(serve.DATABASE), os.environ.get(serve.TRACING)
    if not conninfo or not uri:
        sys.exit(f"Set {serve.DATABASE} to the café's database's External Database URL and {serve.TRACING} to the "
                 "MLflow server's address: the deletion runs on both")
    password = getpass.getpass(f"The password of your MLflow login {mlflow_server.OWNER}: ")
    try:
        delete_round(conninfo, MLflow(uri, mlflow_server.OWNER, password))
        return
    except urllib.error.HTTPError as e:
        stopped = f"the MLflow server answered {e.code} {e.reason} to {e.url}"
    except urllib.error.URLError as e:
        stopped = f"the MLflow server at {uri} could not be reached ({e.reason})"
    except psycopg.OperationalError as e:
        stopped = f"the café's database could not be reached ({e})"
    sys.exit(f"The deletion stopped: {stopped}. Run it again once that is put right: what it deleted stays deleted, "
             "and it goes on from there.")


def delete_round(conninfo, mlflow, say=print):
    """Delete the round's data, as this module's docstring says, from the MLflow server mlflow (an MLflow) and the
    café's database at conninfo, each place's outcome given to say(line)."""
    deleted = False
    for experiment in mlflow.experiments():
        name, experiment_id = experiment["name"], experiment["experiment_id"]
        traces = mlflow.delete_traces(experiment_id)
        if traces:
            say(f"MLflow's database: {_count(traces, 'trace', 'traces')} of the experiment {name} deleted, with "
                "their spans.")
        copies = mlflow.delete_trace_copies(experiment["artifact_location"])
        if copies:
            say(f"MLflow's artifact store: the copies of {_count(copies, 'trace', 'traces')} of the experiment "
                f"{name} deleted.")
        deleted = deleted or bool(traces or copies)
    reservations, holds, ids = _delete_bookings(conninfo)
    if reservations or holds or ids:
        say(f"The café's database: {_count(reservations, 'reservation', 'reservations')}, "
            f"{_count(holds, 'hold', 'holds')} and the ids of "
            f"{_count(ids, 'released or lapsed hold', 'released or lapsed holds')} deleted.")
        deleted = True
    if not deleted:
        say("Nothing to delete: the MLflow server holds no trace, nor a copy of one, and the café's database no hold "
            "or reservation.")


def _delete_bookings(conninfo):
    """Delete every row of the booking system's store but its table list (cafe_agent.booking_system SCHEMA): the
    number of reservations, of holds, and of ids of holds released or lapsed it deleted."""
    with psycopg.connect(conninfo) as conn:
        booked = [row[0] for row in conn.execute("DELETE FROM table_sitting RETURNING confirmation_id IS NOT NULL")]
        ids = conn.execute("DELETE FROM released_hold").rowcount + conn.execute("DELETE FROM lapsed_hold").rowcount
    return sum(booked), len(booked) - sum(booked), ids


def _count(n, one, many):
    return f"{n} {one if n == 1 else many}"


class MLflow:
    """The MLflow server at uri, through its REST API, with the login username and password."""

    def __init__(self, uri, username, password):
        self.uri = uri.rstrip("/")
        self._authorization = "Basic " + base64.b64encode(f"{username}:{password}".encode()).decode()

    def experiments(self):
        """Every experiment, deleted ones too, as Search Experiments gives each."""
        found, token = [], None
        while True:
            page = self._call("POST", "/api/2.0/mlflow/experiments/search",
                              {"max_results": 1000, "view_type": "ALL", **({"page_token": token} if token else {})})
            found += page.get("experiments", [])
            token = page.get("next_page_token")
            if not token:
                return found

    def delete_traces(self, experiment_id):
        """Delete every trace of the experiment recorded until now: the number deleted."""
        answer = self._call("POST", "/api/2.0/mlflow/traces/delete-traces",
                            {"experiment_id": experiment_id, "max_timestamp_millis": int(time.time() * 1000)})
        return answer.get("traces_deleted", 0)

    def delete_trace_copies(self, artifact_location):
        """Delete the folder of trace copies in the artifact store of an experiment whose artifact location is
        artifact_location: the number of traces it held a copy of, one folder each."""
        assert artifact_location.startswith(ARTIFACT_SCHEME), artifact_location  # the server keeps its artifact store
        path = f"{artifact_location.removeprefix(ARTIFACT_SCHEME).strip('/')}/{TRACES}"
        copies = self._call("GET", f"/api/2.0/mlflow-artifacts/artifacts?path={quote(path)}").get("files", [])
        if copies:
            self._call("DELETE", f"/api/2.0/mlflow-artifacts/artifacts/{quote(path)}")
        return len(copies)

    def _call(self, method, path, body=None):
        request = urllib.request.Request(self.uri + path, method=method,
                                         data=None if body is None else json.dumps(body).encode())
        request.add_header("Authorization", self._authorization)
        request.add_header("Content-Type", "application/json")
        with urllib.request.urlopen(request, timeout=30) as answer:
            return json.loads(answer.read() or b"{}")


if __name__ == "__main__":
    main()
