"""Task 194: one conversation through the agent service, serve.py, started locally as a process of its own on the
Claude API, and the day's total of the spend it counted in its store, against the cost the café harness's
probe/money.py gives the same calls in the ledger (architecture notes, AD-9).

  CAFE_USAGE_LEDGER=runs/task-194-usage.jsonl uv run python runs/task-194-conversation.py "<message>" "<message>" ...

Run from examples/cafe_reservation_agent. It starts serve.py, as `uv run python serve.py` starts it, with a made-up
access code and, as CAFE_MODEL_PRICES, the prices probe/money.py prices the ledger at (eval/agent-spec/grading.json;
it prices a cache write at the input price). It opens a conversation with the code and sends each message as the chat
page sends it, printing each turn's events as they arrive, with the milliseconds since the message was sent. Then it
reads the day's total from the service's own throwaway store, found by the socket folder that the store's server
names in its postmaster.pid, in the data folder it makes under the TMPDIR this script gives it, so no other throwaway
server on the machine is read. It prints that total and the cost probe/money.py gives the calls this run added to the
ledger, stops the service by SIGTERM, which removes its server, and exits 1 when the two differ by more than 0.01 US
dollars. It makes no Claude API call itself: the service does, each counted in the ledger.
"""
import http.client
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
from decimal import Decimal
from pathlib import Path

import psycopg
from psycopg import sql

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import usage_ledger  # noqa: E402

sys.path.append(str(usage_ledger.HARNESS))
from probe import money  # noqa: E402
from probe.llm import rates  # noqa: E402

CODE, TESTER = "made-up-code-194", "tester 0"  # made up: the owner chooses the real codes
TOLERANCE = Decimal("0.01")  # US dollars


def main(messages):
    usage_ledger.require("runs/task-194-conversation.py")
    ledger = Path(os.environ[usage_ledger.LEDGER])
    before = len(money.calls(ledger))
    r = rates()
    prices = {"input": r["in"], "output": r["out"], "cache_write": r["in"], "cache_read": r["cache_read"]}
    print(f"CAFE_MODEL_PRICES={json.dumps(prices)}")
    temp = Path(tempfile.mkdtemp(prefix="task-194-"))
    temp.chmod(0o755)  # as tests/conftest.py server_temp says a throwaway server's folder must be
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    env = {**os.environ, "PORT": str(port), "TMPDIR": str(temp), "CAFE_ACCESS_CODES": json.dumps({CODE: TESTER}),
           "CAFE_MODEL_PRICES": json.dumps(prices)}
    service = subprocess.Popen([sys.executable, "-u", "serve.py"], cwd=HERE, env=env, stdout=subprocess.PIPE,
                               text=True)
    try:
        print(service.stdout.readline().strip())
        conversation = request(port, "/conversations", {"code": CODE})
        print(f"POST /conversations with the code: HTTP {conversation.status}")
        conversation_id = json.loads(conversation.read())["id"]
        for text in messages:
            print(f"\nVisitor: {text}")
            sent = time.monotonic()
            response = request(port, f"/conversations/{conversation_id}/messages", {"text": text})
            print(f"HTTP {response.status} {response.getheader('Content-Type')}")
            while line := response.readline():
                line = line.decode().rstrip("\n")
                if line:
                    print(f"{(time.monotonic() - sent) * 1000:7.0f} ms  {line}")
        days = day_totals(temp)
    finally:
        service.send_signal(signal.SIGTERM)
        service.wait(60)
        shutil.rmtree(temp, ignore_errors=True)
    calls = money.calls(ledger)[before:]
    ledger_cost = Decimal(str(money.cost(calls)))
    print(f"\nThe service stopped (exit {service.returncode}), its throwaway server removed.")
    print(f"The day's totals in the service's store: {', '.join(f'{d}: {usd} USD' for d, usd in days)}")
    print(f"probe/money.py's cost of the {len(calls)} calls this run added to {ledger}: {ledger_cost} USD "
          f"({sum(c['input_tokens'] for c in calls)} input, {sum(c['output_tokens'] for c in calls)} output, "
          f"{sum(c['cache_creation_input_tokens'] for c in calls)} cache write, "
          f"{sum(c['cache_read_input_tokens'] for c in calls)} cache read tokens)")
    [(_, total)] = days
    print(f"Difference: {abs(total - ledger_cost)} USD; within {TOLERANCE} USD: {abs(total - ledger_cost) <= TOLERANCE}")
    return 0 if abs(total - ledger_cost) <= TOLERANCE else 1


def request(port, path, body):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=300)
    conn.request("POST", path, body=json.dumps(body), headers={"Content-Type": "application/json"})
    return conn.getresponse()


def day_totals(temp):
    """Every (day, US dollars) of the day's totals in the stores of the throwaway server the service made under
    temp: the service's store, and the empty stores its server made ahead."""
    [pid_file] = temp.glob("cafe-postgres-*/data/postmaster.pid")
    sockets = pid_file.read_text().splitlines()[4]  # Postgres writes its socket folder on the pid file's fifth line
    rows = []
    with psycopg.connect(f"host={sockets} port=5432 user=postgres dbname=cafe_stores", autocommit=True) as conn:
        schemas = [s for (s,) in conn.execute("SELECT nspname FROM pg_namespace WHERE nspname LIKE 'store%'")]
        for schema in schemas:
            rows += conn.execute(sql.SQL("SELECT day, usd FROM {}.day_spend").format(sql.Identifier(schema))).fetchall()
    return rows


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
