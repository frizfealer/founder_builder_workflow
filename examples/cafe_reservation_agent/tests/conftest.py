"""The booking system's store for the tests that need one (architecture notes, AD-4): one throwaway Postgres server
per test run, started by the first test that asks for a store, and a store of its own for each such test, a schema
that holds the café's tables and no holds or reservations (throwaway_store.Server.store), and a clock of its own the
test can move on. Tests that ask for no store start no server."""
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import pytest

import throwaway_store
from cafe_agent.booking_system import BookingSystem

NOW = datetime(2026, 11, 20, 12, 0, tzinfo=timezone.utc)  # the booking system's clock when a test starts


@pytest.fixture(scope="session")
def postgres():
    with throwaway_store.server() as server:
        yield server


@pytest.fixture
def server_temp(monkeypatch, tmp_path_factory):
    """A temporary folder of this test's own, set as tempfile's, so it holds every server the test starts and no
    other run's. It is made in the machine's temporary folder and open to every user, and not under pytest's
    tmp_path, which only this process's user may enter: run as root, a server runs as throwaway_store.SERVER_USER,
    who must reach its folder (task 149)."""
    tmp_path_factory.getbasetemp()  # pytest places tmp_path in tempfile's folder when first asked: not in this one
    folder = Path(tempfile.mkdtemp(prefix="test-server-"))
    folder.chmod(0o755)
    monkeypatch.setattr(tempfile, "tempdir", str(folder))
    yield folder
    shutil.rmtree(folder)


@pytest.fixture
def store(postgres):
    """The conninfo of this test's own store."""
    with postgres.store() as conninfo:
        yield conninfo


@pytest.fixture
def clock():
    """The booking system's clock in this test: NOW until the test moves it on."""
    return throwaway_store.Clock(NOW)


@pytest.fixture
def booking_system(store, clock):
    system = BookingSystem(store, clock=clock)
    yield system
    system.close()
