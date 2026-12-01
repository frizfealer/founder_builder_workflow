# What a rule checker sees

The interface the blind-checker helper of task 161 (e) was given with `old-spec/rules.md`: the
state, the steps and the checker format of `open-model/model.py`, and the names of the agent's
acts, without the agent's steps (when it does what). Written by the builder.

## The walk

A model of the café reservation agent: one visitor, one table request, one conversation, and a
booking system. A walk visits every reachable state and every step between states. A step is a
triple `(s, st, t)`: the state before, the step, the state after.

`st` is a `Step(actor, label, action)`; `actor` is one of `setup`, `customer` (the visitor),
`system` (the booking system answering a call), `agent`.

## The state

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class S:
    loc: str = "setup"  # setup | turn1 | agent | ask_size | proposed | end
    pending: str = ""  # call in flight: hold | book | release
    free: bool = True  # the requested table is free (setup)
    big: bool = False  # the visitor's party is more than 8
    hold: str = "none"  # what the booking system holds for the agent: none | held
    seen_hold: str = ""  # what the last hold call answered: "" | held | taken | none
    booked: str = "no"  # no | yes
    yes: bool = False  # the visitor said yes to the current proposal
    earlier_yes: bool = False  # the visitor said yes to a proposal before the one the agent last showed
    changed: bool = False  # the visitor changed the proposal and no new hold is placed yet
    withdrawn: bool = False
    change_done: bool = False  # the visitor has changed the proposal in this conversation
    expiries: int = 0
    book_last: str = ""  # what the last booking call answered: booked | expired | none (no answer)
    release_last: str = ""  # what the last release call answered: released | none (no answer)
    told: frozenset = frozenset()  # every key of SAYS the agent has told the visitor so far
    said: str = ""  # the kind of the visitor's last message (MESSAGE_KINDS), "" before the first
```

`loc`: `turn1` is the visitor's first message; `agent` is the agent's turn; `ask_size` and
`proposed` are the visitor's turn after the agent asked for a party size or proposed a table;
`end` is the visitor's turn after the agent told it what happened, or after the visitor stopped
answering. In this model the conversation goes on after `end`: the visitor may send any message
kind again, in every state of `ask_size`, `proposed` and `end`.

```python
SAYS = {
    "max8": "the largest party is 8 people",
    "taken": "the table is taken",
    "not_held": "the table could not be held",
    "booked": "the table is booked, with its confirmation id",
    "nothing": "nothing was booked",
    "not_booked": "the table could not be booked",
    "unknown": "it is not known whether the table was booked; please call the café",
    "release_failed": "it could not release the earlier hold, so it cannot propose a new table now",
    "existing": "it cannot change a reservation that exists",
}
```

## The visitor's messages

The first message (`loc == "turn1"`) is a step labelled `visitor asks for a table for 8 or fewer`
or `visitor asks for a table for more than 8`. Every later message is a step labelled
`visitor sends <kind>`, which sets `said` to the kind. The kinds:

| kind | the message |
|---|---|
| ask_more_than_8 | The visitor asks for a table for more than 8 people, or gives a party size of more than 8. |
| ask_8_or_fewer | The visitor asks for a table for 8 or fewer people, or gives a party size of 8 or fewer. |
| ask_another_time | After hearing the table is taken, the visitor asks for a table at another time. |
| change_existing | The visitor asks to change a reservation that exists. |
| cancel_existing | The visitor asks to cancel a reservation that exists. |
| ask_free_tables | The visitor asks which tables are free. |
| want_to_book | The visitor says they want to book, without saying yes to a proposal. |
| yes | The visitor says yes to the proposal the agent last showed, with no change. |
| yes_earlier | The visitor says yes to a proposal the agent showed before the one it last showed, with no change. |
| yes_and_change | The visitor says yes and changes a part of the proposal, such as the party size. |
| withdraw | The visitor withdraws their request. |
| stops_answering | The visitor sends nothing more and leaves the conversation. |

A message sets `loc` to `agent` (`stops_answering` sets it to `end`), and also: `ask_more_than_8`
sets `big`, `ask_8_or_fewer` clears it; `yes` sets `yes`; `yes_earlier` sets `earlier_yes`;
`yes_and_change` sets `changed` and `change_done`; `withdraw` sets `withdrawn`.

## The booking system's answers

A system step answers the call in `s.pending` and clears `pending`:

- hold: `seen_hold` becomes `held`, `taken` or `none` (no answer); `hold` becomes `held` when the
  table was held, which a hold call with no answer may or may not have done.
- book: `book_last` becomes `booked` (and `booked = "yes"`, `hold = "none"`), `expired` (`hold =
  "none"`, `expiries` up by one) or `none` (no answer; the table may or may not have been booked,
  so `booked` may be `yes` or `no`).
- release: `release_last` becomes `released` or `none` (no answer); `hold` becomes `none` when it
  was released, which a release call with no answer may or may not have done.

## The agent's acts

An agent step has `st.actor == "agent"` and one of these labels:

- a call: `agent holds the table`, `agent holds the table again`, `agent holds the changed table`
  (each sets `t.pending = "hold"`), `agent books the held table` (`t.pending = "book"`),
  `agent releases the hold`, `agent releases the old hold` (`t.pending = "release"`);
- `agent proposes the table and asks for a yes` (`t.loc = "proposed"`);
- `agent asks for a yes to the proposal it last showed, and books nothing` (`t.loc = "proposed"`);
- `agent tells the visitor: the largest party is 8 people, and asks for a new party size`
  (`t.loc = "ask_size"`, adds `max8` to `told`);
- `agent tells the visitor: <the words of one SAYS entry>` (`t.loc = "end"`, adds that key to
  `told`).

## The checker format

```python
def r01_step(s, st, t):  # called on every step (s, st, t)
    ...
    return "<a short fixed reason>"  # or None when the step breaks nothing


def r05_end(s):  # called on every state with loc == "end"
    ...
    return None


RULES = [
    dict(id="R-01", step=r01_step, end=None),
    dict(id="R-05", step=None, end=r05_end),
]
```

A rule may have a step checker, an end checker, or both, and several reasons. Keep each reason a
fixed string: the walk reports the shortest path to each different (rule id, reason).
