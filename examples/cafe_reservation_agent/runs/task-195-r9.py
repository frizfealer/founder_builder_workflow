"""Task 195, risk R9 of the architecture notes: where MLflow 3.18 keeps a trace's spans, in its database or in an
artifact store, shown by a trace sent through cafe_agent/tracing.py to a local MLflow 3.18 server whose backend store
is a Postgres database, as render.yaml's MLflow service has it.

  PATH=<the bin folder of that version's Postgres>:$PATH \\
      uv run python runs/task-195-r9.py > runs/task-195-r9.txt 2>&1

Run from examples/cafe_reservation_agent, where the initdb and pg_ctl of the Postgres major version render.yaml names
are first on PATH, as for runs/task-195-r8.py; the saved output names the server's version. It makes no Claude API
call, a stand-in model answers, and needs no Render account. It
1. starts a throwaway Postgres server (throwaway_store.py) holding the database cafe, and runs the one-time setup
   (setup_database.py) on it, as the owner does on Render, which makes MLflow's database beside the café's;
2. starts the MLflow server as render.yaml's MLflow service builds and starts it: the packages its build command
   installs and the Python its PYTHON_VERSION names, in an environment of uv's, running mlflow_server.py in a folder of
   its own, where MLflow puts its artifacts when it writes any;
3. records one turn of a conversation through talk.talk with a cafe_agent.tracing.Recorder: the stand-in model holds a
   table, then replies;
4. reads the trace back through MLflow, then the spans and the trace's tags in MLflow's database, lists every file
   in the server's folder and removes it, and reads the trace back again; then stops the MLflow server and removes
   the Postgres server.
It exits 1 unless every span of the trace is in MLflow's database, MLflow records them there (its trace tag
mlflow.trace.spansLocation is TRACKING_STORE), and MLflow reads them back with no file left in its artifact store.
"""
import os

os.environ["MLFLOW_DISABLE_TELEMETRY"] = "true"  # before mlflow is imported, as render.yaml sets it for both services

import shutil  # noqa: E402
import signal  # noqa: E402
import socket  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
import urllib.request  # noqa: E402
from datetime import datetime, timedelta  # noqa: E402
from pathlib import Path  # noqa: E402
from urllib.parse import quote  # noqa: E402

import mlflow  # noqa: E402
import psycopg  # noqa: E402
import yaml  # noqa: E402
from anthropic.types import Message  # noqa: E402

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import mlflow_server  # noqa: E402
import setup_database  # noqa: E402
import talk  # noqa: E402
import throwaway_store  # noqa: E402
from cafe_agent.conversation import MODEL  # noqa: E402
from cafe_agent.tracing import Recorder  # noqa: E402
from cafe_agent.window import TIME_ZONE  # noqa: E402

SPANS_LOCATION = "mlflow.trace.spansLocation"  # the trace tag in which MLflow records where the trace's spans are
WEEK_AHEAD = (datetime.now(TIME_ZONE).date() + timedelta(days=7)).isoformat()
TERMS = {"date": WEEK_AHEAD, "time": "19:00", "party_size": 4, "name": "Dana Lee"}


def main():
    mlflow_service = next(s for s in yaml.safe_load((HERE / "render.yaml").read_text())["services"]
                          if s["name"] == "cafe-mlflow")
    packages = mlflow_service["buildCommand"].split()[2:]  # pip install <package>...
    python = next(e["value"] for e in mlflow_service["envVars"] if e["key"] == "PYTHON_VERSION")
    print(f"MLflow service of render.yaml: packages {' '.join(packages)}, Python {python}, "
          f"start command {mlflow_service['startCommand']!r}")
    folder = Path(tempfile.mkdtemp(prefix="task-195-mlflow-"))
    with throwaway_store.server() as postgres:
        with psycopg.connect(postgres.conninfo("postgres"), autocommit=True) as conn:
            conn.execute("CREATE DATABASE cafe")
        print("\nThe one-time setup on the throwaway server's database cafe:")
        setup_database.setup(postgres.conninfo("cafe"), lambda line: print(f"  {line}"))
        cafe_url = f"postgresql://{throwaway_store.USER}@/cafe?host={quote(str(postgres.sockets))}&port={throwaway_store.PORT}"
        port = _free_port()
        environ = {**os.environ, mlflow_server.CAFE_DATABASE: cafe_url, mlflow_server.PORT: str(port),
                   mlflow_server.HOST_NAME: f"127.0.0.1:{port}"}
        command = ["uv", "run", "--isolated", "--no-project", "--python", python,
                   *[option for package in packages for option in ("--with", package)],
                   "python", str(HERE / "mlflow_server.py")]
        log = folder.parent / f"{folder.name}.log"  # beside the server's folder, so its files are only MLflow's
        with log.open("w") as written:
            server = subprocess.Popen(command, cwd=folder, env=environ, start_new_session=True,
                                      stdout=written, stderr=subprocess.STDOUT)
        try:
            uri = f"http://127.0.0.1:{port}"
            _wait_for(uri, server, log)
            print(f"\nMLflow {mlflow.__version__} client; the server at {uri}, its backend store "
                  f"{mlflow_server.backend_store_uri(cafe_url)}")
            return _record_and_look(uri, postgres, folder)
        finally:
            _stop(server)
            shutil.rmtree(folder, ignore_errors=True)
            log.unlink(missing_ok=True)


def _record_and_look(uri, postgres, folder):
    recorder = Recorder(uri, tester="tester 0")
    model = StandInModel([tool_use("hold_table", TERMS), text("I have held a table for 4. Shall I book it?")])
    lines = iter(["A table for 4 a week from today at 19:00, for Dana Lee."])

    def read(prompt):
        try:
            return next(lines)
        except StopIteration:
            raise EOFError from None

    talk.talk(model, read, lambda line: None, recorder)
    mlflow.flush_trace_async_logging()
    [trace_id] = recorder.trace_ids
    trace = mlflow.get_trace(trace_id)
    read_back = sorted(span.name for span in trace.data.spans)
    print(f"\nThe trace {trace_id}, read back through MLflow: {len(read_back)} spans: {', '.join(read_back)}")
    print(f"  its tag {SPANS_LOCATION}: {trace.info.tags.get(SPANS_LOCATION)}")
    print(f"  its artifact location: {trace.info.tags.get('mlflow.artifactLocation')}")

    with psycopg.connect(postgres.conninfo(mlflow_server.MLFLOW_DATABASE)) as conn:
        in_database = conn.execute("SELECT name, length(content) FROM spans WHERE trace_id = %s ORDER BY name",
                                   (trace_id,)).fetchall()
        location = conn.execute("SELECT value FROM trace_tags WHERE request_id = %s AND key = %s",
                                (trace_id, SPANS_LOCATION)).fetchone()
    print(f"\nMLflow's database {mlflow_server.MLFLOW_DATABASE}, table spans: {len(in_database)} rows of the trace")
    for name, size in in_database:
        print(f"  {name}: {size} characters of span content")
    print(f"  table trace_tags, {SPANS_LOCATION}: {location[0] if location else None}")

    files = sorted(p for p in folder.rglob("*") if p.is_file())
    print(f"\nFiles in the MLflow server's folder, where it keeps artifacts: "
          f"{[str(p.relative_to(folder)) for p in files] or 'none'}")
    for file in files:
        print(f"  {file.name}: {file.stat().st_size} bytes, removed now")
        file.unlink()
    whole = mlflow.MlflowClient(uri).get_trace(trace_id)
    read_again = sorted(span.name for span in whole.data.spans if span.inputs is not None)
    print(f"The trace read back again, with no file in the artifact store: {len(read_again)} spans with their "
          f"inputs: {', '.join(read_again)}")
    spans_in_database = sorted(name for name, size in in_database if size) == read_back == read_again
    print(f"\nR9: MLflow keeps the trace's spans in its database, and reads them from there: "
          f"{'yes' if spans_in_database and location == ('TRACKING_STORE',) else 'NO'}. A copy written to the "
          f"artifact store: {'yes, which MLflow does not read' if files else 'none'}.")
    return 0 if spans_in_database and location == ("TRACKING_STORE",) else 1


class StandInModel:
    """Answers each Messages API call with the next of its responses, as the Anthropic SDK gives one."""

    def __init__(self, contents):
        self.contents = list(contents)

    def __call__(self, **request):
        content = self.contents.pop(0)
        return Message.model_validate({
            "id": "msg_stand_in", "type": "message", "role": "assistant", "model": MODEL, "content": [content],
            "stop_reason": "tool_use" if content["type"] == "tool_use" else "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": 1000, "output_tokens": 40}})


def tool_use(name, args):
    return {"type": "tool_use", "id": "toolu_1", "name": name, "input": args}


def text(said):
    return {"type": "text", "text": said}


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _stop(server):
    """Stop the MLflow server and every process of its group: SIGTERM, then, 10 s on, SIGKILL to what is left, as
    MLflow's own server process, which can outlast the uv process that started it."""
    for stop, wait in ((signal.SIGTERM, 10), (signal.SIGKILL, None)):
        try:
            os.killpg(server.pid, stop)
        except ProcessLookupError:  # the group has ended
            break
        try:
            server.wait(timeout=wait)
        except subprocess.TimeoutExpired:
            pass
        time.sleep(wait or 0)


def _wait_for(uri, server, log, limit=180):
    """Wait until the MLflow server answers its health check; the first start installs its packages."""
    deadline = time.monotonic() + limit
    while time.monotonic() < deadline:
        if server.poll() is not None:
            raise RuntimeError(f"the MLflow server stopped with code {server.returncode}:\n{log.read_text()}")
        try:
            urllib.request.urlopen(f"{uri}/health", timeout=2).close()
            return
        except OSError:
            time.sleep(1)
    raise RuntimeError(f"the MLflow server did not answer within {limit} s")


if __name__ == "__main__":
    sys.exit(main())
