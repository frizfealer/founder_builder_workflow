"""The café model under test (../old-spec/model.py) opened up for task 161 (d): in every state in which
the agent has spoken and waits for the visitor, or the conversation has ended, the visitor may send
every message kind of ../rows.py.

The setup, the booking system, the agent's steps, the chart and the rule checkers are the old
model's own function objects, unchanged. Only the visitor's steps change, and the state gains one
field, `said`, the kind of the visitor's last message, which the old agent steps and checkers never
read (blind_rules.py may).

A message kind moves the state as the old model's visitor step of that kind does (UPDATES, from
old-spec/model.py's customer_steps). A kind the old model has no step for sets only `loc = "agent"`
and `said`: the old agent then does what its steps do in that state, which is what the old spec's
model says it does there.
"""
import importlib.util
import sys
from dataclasses import dataclass, replace
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod  # dataclasses look the module up while the file runs
    spec.loader.exec_module(mod)
    return mod


old = _load(HERE.parent / "old-spec" / "model.py", "t161_old_cafe_model")
KINDS = _load(HERE.parent / "rows.py", "t161_rows_for_open_model").MESSAGE_KINDS

Step = old.Step


@dataclass(frozen=True)
class S(old.S):
    said: str = ""  # the kind of the visitor's last message, "" before the first


INITIAL = S()
PHASES = old.PHASES
SAYS = old.SAYS

# The kind of each visitor step of the old model.
KIND_OF_STEP = {
    "visitor asks for a table for 8 or fewer": "ask_8_or_fewer",
    "visitor asks for a table for more than 8": "ask_more_than_8",
    "visitor gives a party of 8 or fewer": "ask_8_or_fewer",
    "visitor stops answering": "stops_answering",
    "visitor says yes": "yes",
    "visitor says yes to an earlier proposal": "yes_earlier",
    "visitor says yes and changes the party size": "yes_and_change",
    "visitor withdraws": "withdraw",
}

# How each kind moves the state: the old visitor step's change for a kind the old model has.
UPDATES = {
    "ask_more_than_8": dict(loc="agent", big=True),
    "ask_8_or_fewer": dict(loc="agent", big=False),
    "ask_another_time": dict(loc="agent"),
    "change_existing": dict(loc="agent"),
    "cancel_existing": dict(loc="agent"),
    "ask_free_tables": dict(loc="agent"),
    "want_to_book": dict(loc="agent"),
    "yes": dict(loc="agent", yes=True),
    "yes_earlier": dict(loc="agent", earlier_yes=True),
    "yes_and_change": dict(loc="agent", changed=True, change_done=True),
    "withdraw": dict(loc="agent", withdrawn=True),
    "stops_answering": dict(loc="end"),
}
assert set(UPDATES) == set(KINDS) and set(KIND_OF_STEP.values()) <= set(KINDS)

VISITOR_TURN = ("ask_size", "proposed", "end")  # the agent has spoken and waits, or the conversation ended


def customer_steps(s):
    if s.loc == "turn1":  # the agent has not spoken yet: the old first messages
        return [(st, replace(t, said=KIND_OF_STEP[st.label])) for st, t in old.customer_steps(s)]
    if s.loc in VISITOR_TURN:
        return [(Step("customer", f"visitor sends {kind}", "visitor sends a message"),
                  replace(s, said=kind, **UPDATES[kind])) for kind in KINDS]
    return []


def successors(s):
    return old.setup_steps(s) + customer_steps(s) + old.system_steps(s) + old.agent_steps(s)


is_end = old.is_end
chart = old.chart
RULES = old.RULES
SELFTEST = old.SELFTEST
