"""The ledger a local run's Claude API calls are counted in, which talk.py and serve.py's local run use: those calls
are a task's spend, so such a run refuses to start unless CAFE_USAGE_LEDGER names the ledger (require), and makes
each call through the café harness's one doorway to the Claude API, probe/llm.py, which appends the call's usage to
that ledger (stream). The harness's probe/money.py prices a ledger.

Like throwaway_store.py, it sits beside the cafe_agent package, not in it: the product does not ship it.
"""
import os
import sys
from pathlib import Path

from cafe_agent.conversation import MODEL

LEDGER = "CAFE_USAGE_LEDGER"  # the variable the café harness's probe/llm.py reads the ledger's path from
HARNESS = Path(__file__).resolve().parents[2] / ".claude" / "skills" / "agent-spec-to-pytest-bdd" / "examples" / "cafe"


def require(command):
    """Exit, naming CAFE_USAGE_LEDGER, unless it names a ledger in a folder that exists: `command` makes Claude API
    calls that are a task's spend, counted there."""
    if not os.environ.get(LEDGER):
        sys.exit(f"{command} makes Claude API calls: set {LEDGER} to the task's ledger, such as "
                 "runs/task-<id>-usage.jsonl, so their spend is counted")
    # probe/llm.py appends to the ledger only after a call is paid for, and cannot create its folder
    folder = Path(os.environ[LEDGER]).resolve().parent
    if not folder.is_dir():
        sys.exit(f"{LEDGER} names a ledger in {folder}, which is not a folder: a call's spend could not be counted")


def stream():
    """The Anthropic SDK's stream helper on the Claude API for the café agent's calls, through the café harness's
    probe/llm.py, which appends each call's usage to the ledger CAFE_USAGE_LEDGER names."""
    if str(HARNESS) not in sys.path:
        sys.path.append(str(HARNESS))  # appended, so none of the harness's folders shadows one of this folder's
    from probe.llm import LLM
    llm = LLM(model=MODEL)

    def stream(model, **request):
        assert model == llm.model, f"the café agent asked for {model}, the ledger prices {llm.model}"
        return llm.stream("agent", **request)

    return stream
