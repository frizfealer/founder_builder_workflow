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
hold what testers wrote, so delete_round.py, the deletion of a round's traces (AD-8), clears them too.

It runs MLflow's built-in login, the basic-auth app (AD-8), so every request but the health check must carry a login
(https://mlflow.org/docs/3.18.0/self-hosting/security/basic-http-auth, read 2026-12-04). There are two logins:
- the owner's, OWNER, MLflow's admin, which MLflow makes the first time the server starts, with the password the
  setting MLFLOW_AUTH_ADMIN_PASSWORD holds, and which alone makes logins;
- the agent service's, which the owner makes (DEPLOY.md, step 5), and with which the service records its traces. Its
  permission is SERVICE_PERMISSION, MLflow's default for every login but the admin's.
MLflow keeps the logins in the database its login's configuration names, here MLFLOW_DATABASE too, where a deploy or
a restart leaves them; MLflow's own default, a file basic_auth.db where the server starts, would go at each deploy
(https://render.com/docs/disks). MLflow's documentation says its login and its tracking data can share one database,
each with its own table of migrations (same page, "Connecting to a Centralized Database"). That configuration is a
file, auth_config's text, which this module writes where only this process's user reads it, as it holds the
database's password, and names in MLFLOW_AUTH_CONFIG_PATH. MLflow's login also needs a secret key for the signup
page's protection against forged requests, the same in every worker (MLFLOW_FLASK_SERVER_SECRET_KEY, same page): the
server runs one worker, so a new key at each start serves, and none is a setting.

It answers only requests for the host name RENDER_EXTERNAL_HOSTNAME, which Render sets to the
service's onrender.com host name: MLflow refuses any other Host header once it listens beyond localhost
(https://mlflow.org/docs/3.18.0/self-hosting/security/network).

It runs where render.yaml's build command installs the mlflow package with its login's extra and psycopg, the
Postgres driver MLflow 3.18 uses, not in this folder's environment, so it imports only the standard library.
"""
import os
import secrets
import sys
import tempfile
from urllib.parse import urlsplit, urlunsplit

MLFLOW_DATABASE = "mlflow"  # MLflow's own database, beside the café's on one Postgres server (AD-8)
CAFE_DATABASE = "CAFE_DATABASE_URL"  # the café's database's connection URL, postgresql://user:password@host/database
PORT = "PORT"  # set by Render
HOST_NAME = "RENDER_EXTERNAL_HOSTNAME"  # set by Render: the service's onrender.com host name
OWNER = "owner"  # the user name of the owner's login, MLflow's admin (AD-8)
# The permission of every login but the owner's, which is the agent service's alone: EDIT, the least of MLflow's
# permissions that can update (the table of permissions on MLflow's page above), as recording a trace needs: with READ
# or with USE in its place, MLflow refused the service's traces (403) when task 196's builder tried each. It reads
# every trace too: MLflow has no permission that writes without reading (AD-8).
SERVICE_PERMISSION = "EDIT"
AUTH_CONFIG_PATH = "MLFLOW_AUTH_CONFIG_PATH"  # read by MLflow's login: the file of its configuration
SECRET_KEY = "MLFLOW_FLASK_SERVER_SECRET_KEY"  # read by MLflow's login


def backend_store_uri(cafe_database_url):
    """MLflow's database on the server of the café's database at cafe_database_url: that URL with MLFLOW_DATABASE as
    its database."""
    return urlunsplit(urlsplit(cafe_database_url)._replace(path=f"/{MLFLOW_DATABASE}"))


def command(environ):
    """The command that starts the MLflow server, from the settings environ holds."""
    return [sys.executable, "-m", "mlflow", "server", "--host", "0.0.0.0", "--port", environ[PORT], "--workers", "1",
            "--backend-store-uri", backend_store_uri(environ[CAFE_DATABASE]), "--allowed-hosts", environ[HOST_NAME],
            "--app-name", "basic-auth"]


def auth_config(cafe_database_url):
    """The text of the configuration file of MLflow's login: its logins kept in MLflow's database, the owner's login
    MLflow's admin, and SERVICE_PERMISSION every other login's. It holds that database's password. A % is doubled, as
    MLflow reads the file with Python's configparser, to which a lone % starts a reference to another value."""
    database_uri = backend_store_uri(cafe_database_url).replace("%", "%%")
    return (f"[mlflow]\ndefault_permission = {SERVICE_PERMISSION}\ndatabase_uri = {database_uri}\n"
            f"admin_username = {OWNER}\n")


def environment(environ):
    """environ, with the settings of MLflow's login that this module gives it: the path of its configuration, written
    into a new file only this process's user reads, and a new secret key."""
    descriptor, path = tempfile.mkstemp(prefix="mlflow-auth-", suffix=".ini")  # its mode is 0600
    with os.fdopen(descriptor, "w", encoding="utf-8") as written:
        written.write(auth_config(environ[CAFE_DATABASE]))
    return {**environ, AUTH_CONFIG_PATH: path, SECRET_KEY: secrets.token_hex(32)}


if __name__ == "__main__":
    server = command(os.environ)
    os.execve(server[0], server, environment(os.environ))
