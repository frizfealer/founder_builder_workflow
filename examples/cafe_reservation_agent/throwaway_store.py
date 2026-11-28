"""A Postgres server of its own holding the café's booking store, thrown away afterwards (architecture notes, AD-4).

    with server() as postgres:          # a new server, with the café's store in its template database
        with postgres.store() as conninfo:   # a database copied from the template, dropped afterwards
            BookingSystem(conninfo, clock)

`server()` makes the server in a temporary folder from the installed binaries (BINARIES), on a free port of
127.0.0.1 and no Unix socket, so it shares nothing with another Postgres on the machine, such as one on port 5432,
and needs no daemon. It puts booking_system.create_store's store in the template database: the schema and the
café's tables, no holds or reservations. When its `with` ends it stops the server and deletes the folder. It raises
MissingBinaries, naming them, when a binary is not on PATH. Starting takes about 1 to 2 seconds; a copy of the
template is quick, so a test run starts one server and gives each test its own store.

It serves the tests only, the café agent's and the café BDD harness's --real-booking-system run, so it sits beside
the cafe_agent package, not in it: the product does not ship it, and gate.py's record of the agent's code leaves it
out.
"""
import shutil
import socket
import subprocess
import tempfile
import uuid
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

import psycopg
from psycopg import sql

from cafe_agent.booking_system import create_store

BINARIES = ("initdb", "pg_ctl")  # pg_ctl starts the postgres binary installed beside it
TEMPLATE = "cafe_template"
USER = "postgres"


class MissingBinaries(RuntimeError):
    """A Postgres binary the throwaway server needs is not on PATH."""


@dataclass(frozen=True)
class Server:
    port: int

    def conninfo(self, dbname):
        return f"host=127.0.0.1 port={self.port} user={USER} dbname={dbname}"

    @contextmanager
    def store(self):
        """A new database copied from the template, so it holds the café's tables and no holds or reservations;
        yields its conninfo, and drops it afterwards, closing any connection still open to it."""
        name = f"store_{uuid.uuid4().hex}"
        self._admin(sql.SQL("CREATE DATABASE {} TEMPLATE {}").format(sql.Identifier(name), sql.Identifier(TEMPLATE)))
        try:
            yield self.conninfo(name)
        finally:
            self._admin(sql.SQL("DROP DATABASE {} WITH (FORCE)").format(sql.Identifier(name)))

    def _admin(self, statement):
        with psycopg.connect(self.conninfo("postgres"), autocommit=True) as conn:
            conn.execute(statement)


@contextmanager
def server():
    missing = [b for b in BINARIES if shutil.which(b) is None]
    if missing:
        raise MissingBinaries(f"the throwaway Postgres server needs {', '.join(missing)}, not found on PATH: "
                              "install Postgres and put its bin folder on PATH")
    folder = Path(tempfile.mkdtemp(prefix="cafe-postgres-"))
    data, log = folder / "data", folder / "server.log"
    try:
        _run(["initdb", "-D", str(data), "-U", USER, "-A", "trust", "-E", "UTF8", "--no-locale"])
        port = _free_port()
        _run(["pg_ctl", "-D", str(data), "-l", str(log), "-w", "-o",
              f"-p {port} -c listen_addresses=127.0.0.1 -c unix_socket_directories=''", "start"], log)
        try:
            postgres = Server(port)
            postgres._admin(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(TEMPLATE)))
            create_store(postgres.conninfo(TEMPLATE))
            yield postgres
        finally:
            _run(["pg_ctl", "-D", str(data), "-m", "immediate", "-w", "stop"])
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def _free_port():
    """A port of 127.0.0.1 that is free now. Another program could take it before the server does; the start then
    fails, naming the port in the server's log."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _run(command, log=None):
    done = subprocess.run(command, capture_output=True, text=True)
    if done.returncode:
        detail = log.read_text(encoding="utf-8") if log and log.exists() else ""
        raise RuntimeError(f"{' '.join(command)} failed:\n{done.stdout}{done.stderr}{detail}")
