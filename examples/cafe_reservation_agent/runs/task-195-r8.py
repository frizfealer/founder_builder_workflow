"""Task 195, risk R8 of the architecture notes: the booking system's tests, its two-connection test of D8 included,
run on a Postgres server of the major version render.yaml names for the Render database, with no Render account.

  PATH=<the bin folder of that version's Postgres>:$PATH \\
      uv run python runs/task-195-r8.py > runs/task-195-r8.txt 2>&1

Run from examples/cafe_reservation_agent, where that version's initdb and pg_ctl are first on PATH, as the throwaway
server of the tests finds them (throwaway_store.py, AD-4); in a Debian or Ubuntu container of the official postgres
image, or a cloud session with that version's package, they are found where the package puts them. It makes no
Claude API call. It
1. starts a throwaway server from those binaries and reads its version: when its major version is not the one
   render.yaml names, it says so and exits 1, running nothing;
2. runs the one-time setup (setup_database.py) on a database of that server, which ends with its R8 check;
3. runs this folder's whole test suite, which starts a server of its own from the same binaries: the booking
   system's tests (tests/test_booking_system.py, with D8's two-connection tests), the tests of the setup step
   (tests/test_deployment.py) and every other, each named with its result, so the saved output shows D8's tests
   (such as test_two_conversations_holding_at_the_same_moment_never_share_a_table) among those that ran.
It exits 0 when the check and every test pass.
"""
import os
import subprocess
import sys
from pathlib import Path

import psycopg
import yaml

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import setup_database  # noqa: E402
import throwaway_store  # noqa: E402


def main():
    [database] = yaml.safe_load((HERE / "render.yaml").read_text(encoding="utf-8"))["databases"]
    named = database["postgresMajorVersion"]
    with throwaway_store.server() as postgres:
        with psycopg.connect(postgres.conninfo("postgres"), autocommit=True) as conn:
            version = conn.execute("SHOW server_version").fetchone()[0]
            major = conn.execute("SHOW server_version_num").fetchone()[0][:-4]
            conn.execute("CREATE DATABASE cafe")
        print(f"render.yaml names PostgreSQL {named}; the throwaway server runs PostgreSQL {version}")
        if major != named:
            print(f"Its major version is {major}, not {named}: put PostgreSQL {named}'s bin folder first on PATH.")
            return 1
        print("\nThe one-time setup on its database cafe:")
        passed = setup_database.setup(postgres.conninfo("cafe"), lambda line: print(f"  {line}"))
    print(f"\nThe café's test suite, its throwaway servers started from the same binaries on this PATH, PostgreSQL "
          f"{version}:", flush=True)
    suite = subprocess.run([sys.executable, "-m", "pytest", "-v", "-p", "no:cacheprovider"], cwd=HERE,
                           env={**os.environ, "ANTHROPIC_BASE_URL": "http://127.0.0.1:9"})
    return 0 if passed and suite.returncode == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
