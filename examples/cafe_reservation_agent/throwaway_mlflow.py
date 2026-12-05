"""A local MLflow server started as render.yaml's MLflow service starts on Render, thrown away afterwards, for the
tests and the checks in runs/ (architecture notes, AD-8):

    with throwaway_mlflow.server(postgres, folder, OWNER_PASSWORD) as uri:
        ...

postgres is a throwaway_store.Server whose database `cafe` the one-time setup (setup_database.py) has set up, as the
owner sets up the Render database; folder is the folder the server runs in, where it keeps its artifact store
(mlartifacts), as on Render the service's own filesystem. The server is mlflow_server.py, run with the packages
render.yaml's build command installs and the Python its PYTHON_VERSION names, in an environment of uv's of its own,
and with the settings render.yaml gives the service: CAFE_DATABASE_URL, the owner's password MLFLOW_AUTH_ADMIN_PASSWORD
and MLFLOW_DISABLE_TELEMETRY, and Render's PORT and RENDER_EXTERNAL_HOSTNAME. The first start installs the packages,
which needs uv and, once, the network.

Like throwaway_store.py, it sits beside the cafe_agent package, not in it: the product does not ship it.
"""
import os
import shlex
import signal
import socket
import subprocess
import tempfile
import time
import urllib.request
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import quote

import yaml

import mlflow_server
import throwaway_store

HERE = Path(__file__).resolve().parent
SERVICE = "cafe-mlflow"  # render.yaml's MLflow service
START_LIMIT = 180  # seconds; the first start installs the packages
ADMIN_PASSWORD = "MLFLOW_AUTH_ADMIN_PASSWORD"


@contextmanager
def server(postgres, folder, owner_password):
    """The URI of an MLflow server started as this module's docstring says, stopped when the `with` ends."""
    service = next(s for s in yaml.safe_load((HERE / "render.yaml").read_text(encoding="utf-8"))["services"]
                   if s["name"] == SERVICE)
    packages = shlex.split(service["buildCommand"])[2:]  # pip install <package>...
    given = {e["key"]: e.get("value") for e in service["envVars"]}
    cafe_url = (f"postgresql://{throwaway_store.USER}@/cafe?host={quote(str(postgres.sockets))}"
                f"&port={throwaway_store.PORT}")
    port = _free_port()
    command = ["uv", "run", "--isolated", "--no-project", "--python", given["PYTHON_VERSION"],
               *[option for package in packages for option in ("--with", package)],
               "python", str(HERE / "mlflow_server.py")]
    # Outside folder, so its files are only MLflow's: the server's log, and its temporary files, the configuration of
    # its login among them (mlflow_server.environment), removed with it
    with tempfile.TemporaryDirectory(prefix="mlflow-server-") as own:
        log = Path(own) / "server.log"
        environ = {**os.environ, "MLFLOW_DISABLE_TELEMETRY": given["MLFLOW_DISABLE_TELEMETRY"],
                   mlflow_server.CAFE_DATABASE: cafe_url, ADMIN_PASSWORD: owner_password,
                   mlflow_server.PORT: str(port), mlflow_server.HOST_NAME: f"127.0.0.1:{port}", "TMPDIR": own}
        with log.open("w") as written:
            process = subprocess.Popen(command, cwd=folder, env=environ, start_new_session=True, stdout=written,
                                       stderr=subprocess.STDOUT)
        try:
            uri = f"http://127.0.0.1:{port}"
            _wait_for(uri, process, log)
            yield uri
        finally:
            _stop(process)


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _wait_for(uri, process, log):
    """Wait until the server answers its health check, which needs no login."""
    deadline = time.monotonic() + START_LIMIT
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"the MLflow server stopped with code {process.returncode}:\n{log.read_text()}")
        try:
            urllib.request.urlopen(f"{uri}/health", timeout=2).close()
            return
        except OSError:
            time.sleep(1)
    raise RuntimeError(f"the MLflow server did not answer within {START_LIMIT} s:\n{log.read_text()}")


def _stop(process):
    """Stop the server and every process of its group, MLflow's own server process included, which can outlast the uv
    process that started it: SIGTERM, then SIGKILL to what is left 10 s on."""
    deadline = time.monotonic() + 10
    try:
        os.killpg(process.pid, signal.SIGTERM)
        while time.monotonic() < deadline:
            process.poll()  # reaps uv's process once it ends, so the group can end
            os.killpg(process.pid, 0)  # raises once no running process of the group is left
            time.sleep(0.2)
        os.killpg(process.pid, signal.SIGKILL)
    # The group has ended: ESRCH once none of its processes is left, and on macOS EPERM while those left have ended
    # but are not yet reaped, as uv's process is between its end and process.poll(). A running process of this user
    # can always be signalled, so EPERM never hides one.
    except (ProcessLookupError, PermissionError):
        pass
    process.wait()
