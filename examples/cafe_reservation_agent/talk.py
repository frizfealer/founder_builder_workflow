"""Talk with the café agent in the terminal, as a visitor would on the text channel, against the café's own booking
system (architecture notes, AD-2 and AD-3).

  CAFE_USAGE_LEDGER=runs/task-<id>-usage.jsonl uv run python talk.py

Each line you type is a visitor message; Ctrl-D (or Ctrl-C) ends the conversation. The agent's booking tools call
the booking system (cafe_agent.booking_system) by a direct call, on a Postgres server of the command's own that it
starts from the installed binaries and removes when the conversation ends (throwaway_store.py, as the tests do,
AD-4), so nothing booked outlasts the conversation. Before the server is removed, the command shows the holds and
reservations the store then holds. The booking system's clock is the time the visitor wrote their last line.

The agent's model calls are Claude API calls, which cost money: like the café harness's paid test options
(--agent cafe, --judge-llm), the command refuses to start unless CAFE_USAGE_LEDGER names the ledger they are counted
in. Each call goes through the café harness's one doorway to the Claude API, probe/llm.py, which appends its usage to
that ledger; the harness's probe/money.py prices a ledger.

Like throwaway_store.py, the command sits beside the cafe_agent package, not in it: the product does not ship it.
"""
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import psycopg

import throwaway_store
from cafe_agent.booking_system import BookingSystem
from cafe_agent.conversation import MODEL, Conversation, Say

LEDGER = "CAFE_USAGE_LEDGER"  # the variable the café harness's probe/llm.py reads the ledger's path from
HARNESS = Path(__file__).resolve().parents[2] / ".claude" / "skills" / "agent-spec-to-pytest-bdd" / "examples" / "cafe"


def main():
    if not os.environ.get(LEDGER):
        sys.exit(f"talk.py makes Claude API calls: set {LEDGER} to the task's ledger, such as "
                 "runs/task-<id>-usage.jsonl, so their spend is counted")
    # probe/llm.py appends to the ledger only after a call is paid for, and cannot create its folder
    folder = Path(os.environ[LEDGER]).resolve().parent
    if not folder.is_dir():
        sys.exit(f"{LEDGER} names a ledger in {folder}, which is not a folder: a call's spend could not be counted")
    talk(_claude(), input, print)


def talk(create, read, write):
    """One conversation with the café agent, on a throwaway Postgres server of its own, removed when the conversation
    ends. `create` is the Messages API call (cafe_agent.conversation.Conversation); read(prompt) gives the visitor's
    next line, and raises EOFError, or KeyboardInterrupt, when the conversation ends; write(text) shows a line."""
    with throwaway_store.server() as postgres, postgres.store() as conninfo:
        # The one clock the agent and the booking system read: the time the visitor wrote their last line, as in the
        # scenario tests. Read once a turn, so the booking tools' window check and the booking system's see the same
        # now and cannot disagree on a start at the 30-minute mark.
        now = datetime.now(timezone.utc)
        clock = lambda: now  # noqa: E731
        system = BookingSystem(conninfo, clock=clock)
        try:
            write("Sunrise Café's reservation agent. Type as the visitor; Ctrl-D ends the conversation.")
            conversation = Conversation(create, clock)
            while True:
                try:
                    text = read("Visitor: ").strip()
                except (EOFError, KeyboardInterrupt):
                    break
                if text:  # the Messages API refuses an empty message
                    now = datetime.now(timezone.utc)
                    _turn(conversation, system, text, write)
            write("")
            write(store_state(conninfo))
        finally:
            system.close()


def _turn(conversation, system, text, write):
    """The agent's turn after the visitor's message: its messages written, its calls carried to the booking system."""
    turn, reply = conversation.reply(text), None
    try:
        while True:
            step = turn.send(reply)
            if isinstance(step, Say):
                write(f"Agent: {step.text}")
                reply = None
            else:
                reply = system.call(step)
    except StopIteration:
        pass


def store_state(conninfo):
    """The holds and reservations in the store, as lines to show. It reads the booking system's table_sitting
    (cafe_agent.booking_system SCHEMA) straight from the store, so a hold whose expiry has passed is shown as a hold,
    with its expiry."""
    with psycopg.connect(conninfo) as conn:
        rows = conn.execute("SELECT hold_id, confirmation_id, table_number, lower(sitting), upper(sitting), party_size, "
                            "name, expires_at FROM table_sitting ORDER BY lower(sitting), table_number").fetchall()
    lines = ["The booking store, before its server is removed:"]
    for hold_id, confirmation_id, table, start, end, party_size, name, expires_at in rows:
        what = f"reservation {confirmation_id}" if confirmation_id else \
            f"hold {hold_id}, expires {expires_at.astimezone(timezone.utc):%Y-%m-%d %H:%M} UTC"
        lines.append(f"  {what}: table {table}, {start:%Y-%m-%d %H:%M} to {end:%H:%M}, party of {party_size}, {name}")
    if not rows:
        lines.append("  no holds or reservations")
    return "\n".join(lines)


def _claude():
    """The café agent's Messages API call on the Claude API, each call's usage appended to the ledger."""
    if str(HARNESS) not in sys.path:
        sys.path.append(str(HARNESS))  # appended, so none of the harness's folders shadows one of this folder's
    from probe.llm import LLM
    llm = LLM(model=MODEL)

    def create(model, **request):
        assert model == llm.model, f"the café agent asked for {model}, the ledger prices {llm.model}"
        return llm.create("agent", **request)

    return create


if __name__ == "__main__":
    main()
