"""A Postgres server of its own holding the café's booking store, thrown away afterwards (architecture notes, AD-4).

    with server() as postgres:          # a new server, with the database STORES
        with postgres.store() as conninfo:   # a schema of STORES holding a new store, dropped afterwards
            BookingSystem(conninfo, clock)

`server()` makes the server in a temporary folder from the installed binaries (BINARIES). It listens on no TCP port,
only on a Unix socket in a second folder of its own under SOCKETS, so it shares nothing with another Postgres on the
machine, such as one on port 5432, and needs no daemon. A socket, not a port of 127.0.0.1: every TCP connection a
process closes keeps its local port for about 30 seconds on macOS (TIME_WAIT), and at a few milliseconds a store,
with connections of its own, runs of the café's suite side by side use up the ports a connection can be made from
("Can't assign requested address": task 148 saw it on a run on 4 workers).

It makes the database STORES, which holds each store as a schema of its own: a store is booking_system.create_store's,
the schema and the café's tables, no holds or reservations, with spending.create_table's table of the day's totals
of the café's spend beside it, none counted (AD-9), and its conninfo's search_path is that schema alone, so
what connects by it sees no other store's tables or ids. A schema, not a database copied from a template: on Postgres
14 copying and dropping a database takes about 45 ms, a schema a few ms, and a test run of the café's suite makes
thousands of stores (task 148). When its `with` ends it stops the server and deletes both folders. A process that
server()'s process starts makes its stores on that server by `server_at(sockets)`, sockets being the server's
Server.sockets, which drops the stores it made ahead when its `with` ends and leaves the server running. It runs the
binaries from PATH when they are there, else from where a Debian or Ubuntu package puts them, off PATH (task
149), and raises MissingBinaries, naming every place it looked, when they are in none. When this process runs as
root, as in a Claude Code cloud session, it runs them as SERVER_USER, since both refuse root. Starting takes about 1
to 2 seconds; a store is quick, so a test run starts one server and gives each test its own store.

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
import subprocess
import tempfile
import uuid
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path

import psycopg
from psycopg import sql
from psycopg.conninfo import make_conninfo

from cafe_agent import spending
from cafe_agent.booking_system import create_store
from cafe_agent.booking_tools import Answered, Unanswered

BINARIES = ("initdb", "pg_ctl")  # pg_ctl starts the postgres binary installed beside it
PACKAGED = Path("/usr/lib/postgresql")  # a Debian or Ubuntu package puts each version's binaries in <version>/bin
STORES = "cafe_stores"  # the database that holds every store of the server, each a schema of its own
# Where the folder of the server's socket is made: a short path, since a Unix socket's path must fit in 103 bytes on
# macOS, where tempfile's folder takes 48 of them before the folders a test makes in it (tests/conftest.py
# server_temp).
SOCKETS = Path("/tmp")
PORT = 5432  # names the server's socket file, in a folder of the server's own, so no other server has it
AHEAD = 2  # the stores Server.store makes ahead of the tests that ask for one, each on a thread of its own
USER = "postgres"  # the database's superuser, the one every conninfo connects as
# The machine's user initdb and pg_ctl run as when this process runs as root, which both refuse: the user a Debian or
# Ubuntu Postgres package makes to run the server.
SERVER_USER = "postgres"
SBIN = ("/usr/sbin", "/sbin")  # where util-linux puts runuser, folders root's PATH may lack


class MissingBinaries(RuntimeError):
    """The Postgres binaries the throwaway server needs are not on PATH, nor where a package puts them."""


class Server:
    """A server server() started, as server() or server_at() gives it: conninfo names one of its databases, store
    makes a store."""

    def __init__(self, sockets):
        self.sockets = sockets  # the folder of the server's Unix socket
        # Started by the first store and stopped when the `with` of server() or server_at() ends: the threads that make
        # stores ahead (_make), the stores they are making, the next one first, and the connection to STORES that
        # drops each store. Making a store takes the server about 5 ms, and a run of the café's suite makes thousands;
        # the threads make them while the tests run, so a test waits for none of it (task 148).
        self._makers = None
        self._ahead = deque()
        self._stores = None

    def conninfo(self, dbname):
        return f"host={self.sockets} port={PORT} user={USER} dbname={dbname}"

    @contextmanager
    def store(self):
        """A new schema of STORES holding the café's store, its tables and no holds or reservations, made for this
        call alone; yields a conninfo whose search_path is that schema alone, and drops the schema afterwards, closing
        any connection still open by that conninfo, which it names as its application_name. For one thread at a
        time."""
        if self._makers is None:
            # The first store is made before the threads start: it makes the btree_gist of STORES, which two stores
            # made at once would both try to make
            name = self._make()
            self._makers = ThreadPoolExecutor(AHEAD, thread_name_prefix="store-maker")
            self._ahead.extend(self._makers.submit(self._make) for _ in range(AHEAD))
            self._stores = psycopg.connect(self.conninfo(STORES), autocommit=True)
        else:
            # the next one is submitted before this one's result, which raises when its making failed, so every call
            # finds AHEAD stores being made and a failed one raises its own error
            made = self._ahead.popleft()
            self._ahead.append(self._makers.submit(self._make))
            name = made.result()
        try:
            yield self._store_conninfo(name)
        finally:
            self._drop(name)

    def _drop(self, name):
        """Drop the store of schema name, closing any connection still open by its conninfo."""
        # DROP SCHEMA waits for a terminated connection's locks, which it lets go of as it ends
        self._stores.execute("SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE application_name = %s",
                             (name,))
        self._stores.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(name)))

    def _make(self):
        """The name of a new schema of STORES that holds a new store."""
        name = f"store_{uuid.uuid4().hex}"
        with psycopg.connect(self.conninfo(STORES), autocommit=True) as conn:
            conn.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(name)))
        create_store(self._store_conninfo(name))
        spending.create_table(self._store_conninfo(name))
        return name

    def _store_conninfo(self, name):
        return make_conninfo(self.conninfo(STORES), options=f"-c search_path={name}", application_name=name)

    def _admin(self, statement):
        with psycopg.connect(self.conninfo("postgres"), autocommit=True) as conn:
            conn.execute(statement)

    def _close(self):
        """Stop the threads, once each has made its store, and drop the stores they made ahead, which no test asked
        for, so none stays in a server that goes on running (server_at)."""
        if self._makers is not None:
            self._makers.shutdown()
            for made in self._ahead:
                if made.exception() is None:
                    self._drop(made.result())
            self._stores.close()


@contextmanager
def server_at(sockets):
    """The Server of a server already running, which server() started, in this process or another, with its socket in
    the folder sockets (Server.sockets). When its `with` ends, it drops the stores it made ahead and leaves the server
    running."""
    postgres = Server(sockets)
    try:
        yield postgres
    finally:
        postgres._close()


@contextmanager
def server():
    initdb, pg_ctl = _binaries()
    folder = Path(tempfile.mkdtemp(prefix="cafe-postgres-"))
    sockets = Path(tempfile.mkdtemp(prefix="cafe-pg-", dir=SOCKETS))
    data, log = folder / "data", folder / "server.log"
    try:
        as_user = _unprivileged(folder, sockets)
        _run([*as_user, initdb, "-D", str(data), "-U", USER, "-A", "trust", "-E", "UTF8", "--no-locale"])
        _run([*as_user, pg_ctl, "-D", str(data), "-l", str(log), "-w", "-o",
              f"-p {PORT} -c listen_addresses='' -c unix_socket_directories={sockets}", "start"], log)
        try:
            with server_at(sockets) as postgres:
                postgres._admin(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(STORES)))
                yield postgres
        finally:
            _run([*as_user, pg_ctl, "-D", str(data), "-m", "immediate", "-w", "stop"])
    finally:
        shutil.rmtree(folder, ignore_errors=True)
        shutil.rmtree(sockets, ignore_errors=True)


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


def _unprivileged(*folders):
    """The words to put before initdb's and pg_ctl's commands: none, unless this process runs as root, which both
    refuse; then each of folders is given to SERVER_USER and they run as that user, by runuser (util-linux, on every
    Debian and Ubuntu), found on PATH or in SBIN, so the folders' parents must let that user through, as /tmp does."""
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
    for folder in folders:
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
    or not, and Unanswered either way, in place of the booking system's answer. A call it sends whose database fails,
    which the booking system answers Unanswered itself, fails here, since the store may then lack the work did_work
    says was done; the booking system's log has the error that caused it."""
    if did_work:
        reply = booking_system.call(system_call)
        assert isinstance(reply, Answered), (f"the booking system gave the withheld {system_call.tool} call no answer "
                                             "of its own: its store failed, as its logged error says, and may lack "
                                             "the work the call was to do")
    return Unanswered()


def _run(command, log=None):
    done = subprocess.run(command, capture_output=True, text=True)
    if done.returncode:
        detail = log.read_text(encoding="utf-8") if log and log.exists() else ""
        raise RuntimeError(f"{' '.join(command)} failed:\n{done.stdout}{done.stderr}{detail}")
