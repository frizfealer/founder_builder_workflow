"""Task 186's paid check: what asking for a summary of the model's thinking adds to a café conversation.

One scripted two-turn booking runs through the café agent on the Claude API, as talk.py runs it (talk.talk: the real
booking system on a throwaway Postgres server of its own), 5 times with the thinking field of
cafe_agent.conversation.THINKING and 5 times without it, as the request was before task 186, one setting after the
other. Tracing is on: each conversation is recorded by cafe_agent.tracing.Recorder to a local MLflow store, a SQLite
file in build/ (git ignores it). The report is read from those traces and from the usage ledger, whose lines are
tagged with the conversation's setting and number (CAFE_USAGE_SOURCE, read by the café harness's probe/llm.py).

Run from examples/cafe_reservation_agent; it makes Claude API calls, which cost money:

  MLFLOW_DISABLE_TELEMETRY=true CAFE_USAGE_LEDGER=runs/task-186-usage.jsonl \\
      uv run python runs/task-186-thinking.py --cap 2 > runs/task-186-thinking.txt

No conversation starts whose cost could take the ledger past --cap US dollars, judged at BOUND a conversation.
"""
import argparse
import json
import os
import statistics
import sys
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]  # examples/cafe_reservation_agent
sys.path.insert(0, str(HERE))
os.environ.setdefault("MLFLOW_DISABLE_TELEMETRY", "true")

import mlflow  # noqa: E402
from mlflow.entities import SpanType  # noqa: E402
from mlflow.store.tracking.sqlalchemy_store import SqlAlchemyStore  # noqa: E402

import talk  # noqa: E402
from cafe_agent.tracing import Recorder  # noqa: E402
from cafe_agent.window import TIME_ZONE  # noqa: E402

RUNS = 5  # conversations of each setting
BOUND = 0.15  # USD one conversation could cost: task 177's two-turn booking cost 0.057
STORE = HERE / "build" / "task-186-mlflow"
WITH, WITHOUT = "with thinking field", "without thinking field"


class RecorderWithoutThinking(Recorder):
    """A Recorder whose model calls are sent without the thinking field, as before task 186, and recorded as sent."""

    @contextmanager
    def turn(self, text):
        with super().turn(text) as turn:
            yield _TurnWithoutThinking(turn)


class _TurnWithoutThinking:
    def __init__(self, turn):
        self._turn = turn

    def model_call(self, create, **request):
        del request["thinking"]
        return self._turn.model_call(create, **request)

    def tool_call(self, name, args, steps):
        return (yield from self._turn.tool_call(name, args, steps))

    def said(self, text):
        self._turn.said(text)


def visitor_lines():
    """The scripted visitor: a table for 2 a week ahead on the café's clock, inside the window, then a yes."""
    day = datetime.now(TIME_ZONE).date() + timedelta(days=7)
    return [f"Hi, I'd like a table for 2 on {day:%A} {day.day} {day:%B %Y} at 19:00, under Dana Lee.",
            "Yes, please book it."]


def conversation(create, uri, setting, k):
    """One conversation, recorded: (its recorder, its ledger source, what talk.talk showed)."""
    source = f"task-186 {setting} {k}"
    os.environ["CAFE_USAGE_SOURCE"] = source
    recorder = (Recorder if setting == WITH else RecorderWithoutThinking)(uri)
    lines = visitor_lines()

    def read(prompt):
        if not lines:
            raise EOFError
        return lines.pop(0)

    shown = []
    talk.talk(create, read, shown.append, recorder)
    return recorder, source, shown


def spans(trace, span_type):
    return sorted((s for s in trace.data.spans if s.span_type == span_type), key=lambda s: s.start_time_ns)


def ms(span):
    return (span.end_time_ns - span.start_time_ns) / 1e6


def thinking_blocks(call):
    """The thinking blocks of a model call's recorded response."""
    return [b for b in call.outputs["content"] if b["type"] == "thinking"]


def read_back(recorder, source, shown, ledger_calls):
    """One conversation's numbers, read from its traces in the store and its lines of the ledger."""
    traces = mlflow.search_traces(locations=["0"], include_spans=True, return_type="list",
                                  filter_string=f"metadata.`mlflow.trace.session` = '{recorder.conversation_id}'")
    traces = sorted(traces, key=lambda t: int(t.info.trace_metadata["cafe.turn"]))
    assert [t.info.trace_id for t in traces] == recorder.trace_ids, (recorder.trace_ids, traces)
    turns = [spans(t, SpanType.AGENT)[0] for t in traces]
    calls = [c for t in traces for c in spans(t, SpanType.CHAT_MODEL)]
    mine = [c for c in ledger_calls if c["source"] == source]
    assert len(mine) == len(calls), f"{source}: {len(mine)} ledger lines, {len(calls)} model calls traced"
    return {
        "source": source, "conversation": recorder.conversation_id, "trace_ids": recorder.trace_ids,
        "turn_ms": [ms(s) for s in turns], "call_ms": [ms(c) for c in calls],
        "requests_with_field": sum("thinking" in c.inputs for c in calls),
        "output_tokens": sum(c.attributes["mlflow.chat.tokenUsage"]["output_tokens"] for c in calls),
        "ledger_output_tokens": sum(c["output_tokens"] for c in mine),
        "usd": cost(mine),
        "calls": len(calls),
        "with_thinking_block": sum(bool(thinking_blocks(c)) for c in calls),
        "with_thinking_text": sum(any(b["thinking"].strip() for b in thinking_blocks(c)) for c in calls),
        "thinking_texts": [b["thinking"].strip() for c in calls for b in thinking_blocks(c) if b["thinking"].strip()],
        "booked": any("\n  reservation " in line for line in shown),  # talk.store_state's lines, shown as one
        "agent": [line for line in shown if line.startswith("Agent: ")],
    }


def report(results, total_usd, uri):
    out = [f"Task 186's paid check, {datetime.now(TIME_ZONE):%Y-%m-%d %H:%M} on the café's clock: one scripted two-turn "
           f"booking through the café agent ({talk.MODEL}, effort low), {RUNS} times with the thinking field and {RUNS} "
           "times without it, alternating, tracing on.",
           f"Visitor's lines: {' / '.join(visitor_lines())}",
           f"Traces: MLflow store {uri} (Default experiment). Spend of the ledger: {total_usd:.4f} USD.", ""]
    for setting in (WITH, WITHOUT):
        mine = [r for r in results if r["source"].startswith(f"task-186 {setting} ")]
        call_ms = [x for r in mine for x in r["call_ms"]]
        turn_ms = [x for r in mine for x in r["turn_ms"]]
        out += [f"{setting}: {len(mine)} conversations, {sum(r['booked'] for r in mine)} booked",
                f"  median model call {statistics.median(call_ms):.0f} ms (of {len(call_ms)}); "
                f"median turn {statistics.median(turn_ms):.0f} ms (of {len(turn_ms)})",
                f"  median output tokens of a conversation {statistics.median(r['output_tokens'] for r in mine):.0f}; "
                f"median spend of a conversation {statistics.median(r['usd'] for r in mine):.4f} USD "
                f"(all {len(mine)}: {sum(r['usd'] for r in mine):.4f} USD)",
                f"  model calls with a thinking block with text: {sum(r['with_thinking_text'] for r in mine)} of "
                f"{len(call_ms)} (with a thinking block at all: {sum(r['with_thinking_block'] for r in mine)}); "
                f"requests carrying the thinking field: {sum(r['requests_with_field'] for r in mine)}", ""]
    out.append("Each conversation, in the order run:")
    for r in results:
        out += [f"  {r['source']}: conversation {r['conversation']}, traces {', '.join(r['trace_ids'])}",
                f"    turns {', '.join(f'{x:.0f}' for x in r['turn_ms'])} ms; model calls "
                f"{', '.join(f'{x:.0f}' for x in r['call_ms'])} ms; output tokens {r['output_tokens']} (ledger "
                f"{r['ledger_output_tokens']}); {r['usd']:.4f} USD; thinking with text in {r['with_thinking_text']} of "
                f"{r['calls']} calls, a thinking block in {r['with_thinking_block']}; booked: {r['booked']}"]
        out += [f"    thinking: {' '.join(text.split())}" for text in r["thinking_texts"]]
        out += [f"    {line}" for line in r["agent"]]
    return "\n".join(out)


def calls(ledger):
    path = Path(ledger)
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()] \
        if path.exists() else []


def cost(ledger_calls):
    if str(talk.HARNESS) not in sys.path:
        sys.path.append(str(talk.HARNESS))
    from probe.llm import cost as priced
    return priced(ledger_calls)


def spent(ledger):
    return cost(calls(ledger))


def main(create=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--cap", type=float, required=True, help="USD the ledger may reach")
    cap = parser.parse_args().cap
    ledger = os.environ.get(talk.LEDGER)
    if not ledger:
        sys.exit(f"set {talk.LEDGER} to the task's ledger, runs/task-186-usage.jsonl")
    STORE.mkdir(parents=True, exist_ok=True)
    uri = f"sqlite:///{STORE}/mlflow.db"
    # made here with its artifacts in its own folder: MLflow would otherwise put them in ./mlruns
    SqlAlchemyStore(uri, default_artifact_root=f"{STORE}/artifacts").engine.dispose()
    create = create or talk._claude()
    done = []
    for k in range(1, RUNS + 1):
        for setting in (WITH, WITHOUT):
            if spent(ledger) + BOUND > cap:
                sys.exit(f"stopped before {setting} {k}: the ledger holds {spent(ledger):.4f} USD of the {cap} cap")
            done.append(conversation(create, uri, setting, k))
            print(f"done: {done[-1][1]}", file=sys.stderr)
    mlflow.flush_trace_async_logging()
    ledger_calls = calls(ledger)
    results = [read_back(recorder, source, shown, ledger_calls) for recorder, source, shown in done]
    print(report(results, spent(ledger), uri))


if __name__ == "__main__":
    main()
