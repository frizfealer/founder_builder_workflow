"""Task 200's paid check: the Claude API, enforcing its history-editing check, accepts every request of a café
conversation of three turns with tool calls.

The café agent's model, claude-sonnet-5-5, binds each thinking block to everything sent before it: the top-level
system prompt, the tools and the earlier messages. Every model call here asks the API to enforce that check, with
thinking.block_binding.prefix_mismatch_behavior set to "error" under the beta header
thinking-binding-controls-2026-08-01 (the claude-api skill, shared/model-migration.md, Breaking change 3), so a request whose history changed under a
thinking block it sends back gets a 400 instead of passing. The agent is otherwise as it runs in service
(cafe_agent.conversation.Conversation, streamed), against the café's own booking system on a throwaway Postgres server,
as talk.py runs it, with a café clock that moves on between the turns.

After the conversation, a control: one more request with the same history and a visitor message, but with today's
date and time added to the end of the instructions, as the agent sent them before task 200. It must get the 400, which
shows the check ran; the script says whether the history held a thinking block for the check to bind.

Run from examples/cafe_reservation_agent; it makes Claude API calls, which cost money, counted in the ledger of the
task's gate so the gate's cap counts them too:

  CAFE_USAGE_LEDGER=../../.claude/skills/agent-spec-to-pytest-bdd/examples/cafe/runs/task-200-usage.jsonl \\
      uv run python runs/task-200-binding.py --cap 2 > runs/task-200-binding.txt

Exit 0 only when no request of the conversation got a 400, each sent the same system prompt and tools, each only
added to the messages of the one before it, and the control got the 400.
"""
import argparse
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parents[1]  # examples/cafe_reservation_agent
sys.path.insert(0, str(HERE))

import anthropic  # noqa: E402

import talk  # noqa: E402
import throwaway_store  # noqa: E402
import usage_ledger  # noqa: E402
from cafe_agent.booking_system import BookingSystem  # noqa: E402
from cafe_agent.conversation import MODEL, SYSTEM, Conversation, clock_note, streamed  # noqa: E402

sys.path.append(str(usage_ledger.HARNESS))
from probe import money  # noqa: E402
from probe.llm import LLM  # noqa: E402

SOURCE = "task 200 binding check"
BETA = "thinking-binding-controls-2026-08-01"
BINDING = {"prefix_mismatch_behavior": "error"}
BOUND = 0.4  # USD the conversation and the control could cost: about 9 calls of some 7,000 input tokens each, twice
MOVES = [timedelta(minutes=7), timedelta(minutes=2)]  # the café clock's moves before the second and third turns


def visitor_lines():
    return ["Hi, I'd like a table for 2 tomorrow at 19:00, under Dana Lee.", "Make it 3 people, please.",
            "Yes, please book it."]


def plain(messages):
    """The messages as the request sends them, as JSON: the SDK's blocks as their fields."""
    return json.loads(json.dumps(messages, default=lambda block: block.model_dump(exclude_none=True)))


def thinking_blocks(messages):
    return [b for m in plain(messages) if isinstance(m["content"], list) for b in m["content"]
            if b["type"] in ("thinking", "redacted_thinking")]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cap", type=float, required=True, help="USD the ledger may reach")
    cap = parser.parse_args().cap
    usage_ledger.require("runs/task-200-binding.py")
    ledger = os.environ[usage_ledger.LEDGER]
    if money.spent(ledger) + BOUND > cap:
        sys.exit(f"stopped: the ledger holds {money.spent(ledger):.4f} USD, and this check could cost {BOUND} USD "
                 f"more, past the cap of {cap} USD")
    os.environ["CAFE_USAGE_SOURCE"] = SOURCE
    before = len(money.calls(ledger))
    # The SDK's beta Messages API, which takes the beta header and thinking.block_binding, through the café harness's
    # doorway to the Claude API, which counts each call in the ledger
    llm = LLM(client=SimpleNamespace(messages=anthropic.Anthropic().beta.messages), model=MODEL)
    requests, errors, out = [], [], []

    def stream(model, **request):
        assert model == llm.model, f"the café agent asked for {model}, the ledger prices {llm.model}"
        requests.append({"system": request["system"], "tools": request["tools"],
                         "messages": plain(request["messages"])})
        thinking = {**request.pop("thinking"), "block_binding": BINDING}
        return llm.stream(SOURCE, betas=[BETA], thinking=thinking, **request)

    def create(**request):
        # The agent ends a turn whose model call fails with its program's message (R-17), so a 400 is caught here
        try:
            return streamed(stream)(**request)
        except anthropic.APIError as e:
            errors.append(e)
            raise
    now = datetime.now(timezone.utc)
    clock = throwaway_store.Clock(now)
    out.append(f"Task 200's paid check, {now:%Y-%m-%d %H:%M} UTC: {MODEL}, thinking {{'type': 'adaptive', 'display': "
               f"'summarized', 'block_binding': {BINDING}}}, beta {BETA}.")
    with throwaway_store.server() as postgres, postgres.store() as conninfo:
        system = BookingSystem(conninfo, clock=clock)
        try:
            conversation = Conversation(create, clock)
            for k, text in enumerate(visitor_lines()):
                if k:
                    clock.move_on(MOVES[k - 1])
                out.append(f"\nVisitor ({clock_note(clock())['content']}): {text}")
                talk._turn(conversation, system, text, out.append)
            out.append("")
            out.append(talk.store_state(conninfo))
            history = conversation._messages
        finally:
            system.close()

    same = all(r["system"] == SYSTEM and r["tools"] == requests[0]["tools"] for r in requests)
    appended = all(later["messages"][:len(earlier["messages"])] == earlier["messages"]
                   for earlier, later in zip(requests, requests[1:]))
    notes = [m["content"] for m in requests[-1]["messages"] if m["role"] == "system"]
    blocks = thinking_blocks(history)
    out += ["", f"Model calls: {len(requests)}; failed: {len(errors)}"
                + "".join(f"\n  HTTP {getattr(e, 'status_code', '-')}: {e}" for e in errors) + ".",
            f"Every call sent the same top-level system prompt (SYSTEM) and the same tools: {same}.",
            f"Every call's messages began with the messages of the call before it: {appended}.",
            f"The program's notes in the last call's messages: {notes}.",
            f"Thinking blocks the conversation sent back: {len(blocks)}, of which with a signature: "
            f"{sum(bool(b.get('signature') or b.get('data')) for b in blocks)}."]

    # The control: the instructions changed under the thinking blocks the history sends back, as before task 200
    old_system = f"{SYSTEM}\n\n{clock_note(clock())['content']}"
    control = history + [{"role": "user", "content": "Thank you."}, clock_note(clock())]
    try:
        # the request is sent as the `with` opens; LLM.stream reads the whole response as it closes
        with llm.stream(SOURCE, betas=[BETA], max_tokens=1000, system=old_system,
                        tools=requests[0]["tools"], messages=control, output_config={"effort": "low"},
                        thinking={"type": "adaptive", "display": "summarized", "block_binding": BINDING}):
            pass
        control_400 = None
    except anthropic.BadRequestError as e:
        control_400 = e
    out.append("Control, the same history and a visitor message, with today's date and time added to the end of the "
               "instructions: " + (f"HTTP {control_400.status_code}: {control_400.message}" if control_400 else
                                   "no 400"))

    calls = money.calls(ledger)[before:]
    out.append(f"\nSpend: {len(calls)} calls, {money.cost(calls):.4f} USD ({sum(c['input_tokens'] for c in calls)} "
               f"input, {sum(c['output_tokens'] for c in calls)} output tokens); the ledger {ledger} holds "
               f"{money.spent(ledger):.4f} USD.")
    print("\n".join(out))
    held = not errors and same and appended and control_400 is not None and control_400.status_code == 400
    return 0 if held else 1


if __name__ == "__main__":
    sys.exit(main())
