"""The booking system's store for the tests that need one (architecture notes, AD-4): one throwaway Postgres server
per test run, started by the first test that asks for a store, and a database of its own for each such test, copied
from the template that holds the café's tables and no holds or reservations, and a clock of its own the test can
move on. Tests that ask for no store start no server."""
from datetime import datetime, timezone

import pytest

import throwaway_store
from cafe_agent.booking_system import BookingSystem

NOW = datetime(2026, 11, 20, 12, 0, tzinfo=timezone.utc)  # the booking system's clock when a test starts


@pytest.fixture(scope="session")
def postgres():
    with throwaway_store.server() as server:
        yield server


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
