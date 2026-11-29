"""A Postgres server of its own holding the café's booking store, thrown away afterwards (architecture notes, AD-4).

    with server() as postgres:          # a new server, with the café's store in its template database
        with postgres.store() as conninfo:   # a database copied from the template, dropped afterwards
            BookingSystem(conninfo, clock)

`server()` makes the server in a temporary folder from the installed binaries (BINARIES), on a free port of
127.0.0.1 and no Unix socket, so it shares nothing with another Postgres on the machine, such as one on port 5432,
and needs no daemon. It puts booking_system.create_store's store in the template database: the schema and the
café's tables, no holds or reservations. When its `with` ends it stops the server and deletes the folder. It runs
the binaries from PATH when they are there, else from where a Debian or Ubuntu package puts them, off PATH (task
149), and raises MissingBinaries, naming every place it looked, when they are in none. When this process runs as
root, as in a Claude Code cloud session, it runs them as SERVER_USER, since both refuse root. Starting takes about 1
to 2 seconds; a copy of the template is quick, so a test run starts one server and gives each test its own store.

It also holds the two switches the tests force a failure with (AD-4). They only force a failure; every answer still
comes from the booking system:
- `Clock`, the booking system's clock in a test, which says one time until the test moves it on, so a hold expires
  when the test moves the clock past its 10 minutes;
- `withhold`, which sends a call or not, as the scenario's World line says the call did its work or not, and gives
  back Unanswered either way, dropping the booking system's answer.

It serves the tests only, the café agent's and every scenario run of the café BDD harness, so it sits beside the
cafe_agent package, not in it: the product does not ship it. gate.py records it with the agent's code, since every
gating run uses it.
"""
import os
import pwd
import re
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
from cafe_agent.booking_tools import Unanswered

BINARIES = ("initdb", "pg_ctl")  # pg_ctl starts the postgres binary installed beside it
PACKAGED = Path("/usr/lib/postgresql")  # a Debian or Ubuntu package puts each version's binaries in <version>/bin
TEMPLATE = "cafe_template"
USER = "postgres"  # the database's superuser, the one every conninfo connects as
# The machine's user initdb and pg_ctl run as when this process runs as root, which both refuse: the user a Debian or
# Ubuntu Postgres package makes to run the server.
SERVER_USER = "postgres"
SBIN = ("/usr/sbin", "/sbin")  # where util-linux puts runuser, folders root's PATH may lack


class MissingBinaries(RuntimeError):
    """The Postgres binaries the throwaway server needs are not on PATH, nor where a package puts them."""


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
    initdb, pg_ctl = _binaries()
    folder = Path(tempfile.mkdtemp(prefix="cafe-postgres-"))
    data, log = folder / "data", folder / "server.log"
    try:
        as_user = _unprivileged(folder)
        _run([*as_user, initdb, "-D", str(data), "-U", USER, "-A", "trust", "-E", "UTF8", "--no-locale"])
        port = _free_port()
        _run([*as_user, pg_ctl, "-D", str(data), "-l", str(log), "-w", "-o",
              f"-p {port} -c listen_addresses=127.0.0.1 -c unix_socket_directories=''", "start"], log)
        try:
            postgres = Server(port)
            postgres._admin(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(TEMPLATE)))
            create_store(postgres.conninfo(TEMPLATE))
            yield postgres
        finally:
            _run([*as_user, pg_ctl, "-D", str(data), "-m", "immediate", "-w", "stop"])
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def _binaries():
    """What to run each of BINARIES by, in order: its name, when all are on PATH; else its path in the first folder
    holding them all, of pg_config --bindir, when pg_config is on PATH, and the newest PACKAGED/<version>/bin."""
    if all(shutil.which(b) for b in BINARIES):
        return BINARIES
    folders = []
    if shutil.which("pg_config"):
        bindir = subprocess.run(["pg_config", "--bindir"], capture_output=True, text=True, check=True).stdout
        folders.append(Path(bindir.strip()))
    def version(bin_folder):  # by number, so 16 is newer than 9.6
        return [int(n) for n in re.findall(r"\d+", bin_folder.parent.name)]
    versions = sorted(PACKAGED.glob("*/bin"), key=version)
    folders.append(versions[-1] if versions else PACKAGED / "*" / "bin")
    for folder in folders:
        if all(os.access(folder / b, os.X_OK) for b in BINARIES):
            return tuple(str(folder / b) for b in BINARIES)
    raise MissingBinaries(f"the throwaway Postgres server needs {', '.join(BINARIES)}, not found together on PATH, "
                          f"in {', '.join(map(str, folders))}: install Postgres or put its bin folder on PATH")


def _unprivileged(folder):
    """The words to put before initdb's and pg_ctl's commands: none, unless this process runs as root, which both
    refuse; then folder is given to SERVER_USER and they run as that user, by runuser (util-linux, on every Debian
    and Ubuntu), found on PATH or in SBIN, so folder's parents must let that user through, as /tmp does."""
    if os.getuid() != 0:
        return []
    try:
        user = pwd.getpwnam(SERVER_USER)
    except KeyError:
        raise RuntimeError(f"running as root, the throwaway Postgres server runs initdb and pg_ctl as the user "
                           f"{SERVER_USER}, which this machine does not have") from None
    runuser = shutil.which("runuser", path=os.pathsep.join([os.environ.get("PATH", os.defpath), *SBIN]))
    if not runuser:
        raise RuntimeError(f"running as root, the throwaway Postgres server runs initdb and pg_ctl by runuser, not "
                           f"found on PATH nor in {', '.join(SBIN)}")
    os.chown(folder, user.pw_uid, user.pw_gid)
    return [runuser, "-u", SERVER_USER, "--"]


class Clock:
    """A booking system's clock (BookingSystem's `clock`) that says `now`, a datetime with a time zone, until
    move_on moves it."""

    def __init__(self, now):
        self.now = now

    def __call__(self):
        return self.now

    def move_on(self, by):
        """Move the clock on by `by`, a timedelta."""
        self.now += by


def withhold(booking_system, system_call, did_work):
    """The call with its answer withheld: sent to booking_system only when did_work, so the store shows the work done
    or not, and Unanswered either way, in place of the booking system's answer."""
    if did_work:
        booking_system.call(system_call)
    return Unanswered()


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
