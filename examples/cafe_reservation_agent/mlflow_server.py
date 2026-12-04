"""The MLflow tracking server of the café's deployment (architecture notes, AD-8), as render.yaml's MLflow service
starts it:

  python mlflow_server.py

It runs MLflow 3.18's `mlflow server` with one worker, on every interface and the port PORT names, as Render reaches a
web service. Its backend store is MLflow's own database, MLFLOW_DATABASE, on the Postgres server of the café's
database, whose connection URL CAFE_DATABASE_URL holds: the same URL with that database's name in its place, as
Render connects to a second database of one instance (https://render.com/docs/postgresql-creating-connecting, "Adding
multiple databases to a single instance"). setup_database.py makes that database; until it exists, the server stops
as it starts.

MLflow keeps every span of a trace in that database and reads them from there (risk R9, runs/task-195-r9.txt), as
MLflow's documentation says of every version since 3.3.0: each span a row of the table spans, and only a trace's
attachments, which the café's traces have none of, in the artifact store
(https://mlflow.org/docs/3.18.0/genai/concepts/trace/, "Storage Layout";
https://mlflow.org/docs/3.18.0/genai/tracing/faq/, "Where are my traces stored?"; read 2026-12-04). So the service
has no disk. MLflow's client also sends the server a copy of each trace, traces.json, which the server keeps in its
artifact store, the folder mlartifacts where it runs, and never reads. On Render that folder is the
service's own filesystem, which a deploy or a restart empties (https://render.com/docs/disks): until then the copies
hold what testers wrote, so the deletion of a round's traces (AD-8, task 196) must clear them too, as a restart does.

It answers only requests for the host name RENDER_EXTERNAL_HOSTNAME, which Render sets to the
service's onrender.com host name: MLflow refuses any other Host header once it listens beyond localhost
(https://mlflow.org/docs/3.18.0/self-hosting/security/network).

It runs where render.yaml's build command installs the mlflow package and psycopg, the Postgres driver MLflow 3.18
uses, not in this folder's environment, so it imports only the standard library.
"""
import os
import sys
from urllib.parse import urlsplit, urlunsplit

MLFLOW_DATABASE = "mlflow"  # MLflow's own database, beside the café's on one Postgres server (AD-8)
CAFE_DATABASE = "CAFE_DATABASE_URL"  # the café's database's connection URL, postgresql://user:password@host/database
PORT = "PORT"  # set by Render
HOST_NAME = "RENDER_EXTERNAL_HOSTNAME"  # set by Render: the service's onrender.com host name


def backend_store_uri(cafe_database_url):
    """MLflow's database on the server of the café's database at cafe_database_url: that URL with MLFLOW_DATABASE as
    its database."""
    return urlunsplit(urlsplit(cafe_database_url)._replace(path=f"/{MLFLOW_DATABASE}"))


def command(environ):
    """The command that starts the MLflow server, from the settings environ holds."""
    return [sys.executable, "-m", "mlflow", "server", "--host", "0.0.0.0", "--port", environ[PORT], "--workers", "1",
            "--backend-store-uri", backend_store_uri(environ[CAFE_DATABASE]), "--allowed-hosts", environ[HOST_NAME]]


if __name__ == "__main__":
    server = command(os.environ)
    os.execv(server[0], server)
