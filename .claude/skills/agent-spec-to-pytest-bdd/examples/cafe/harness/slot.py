"""The agent slot and the two ways to run a scenario through it.

The world is the scenario's World lines after the starting situation, in order: visitor lines and
system lines. The visitor speaks when the agent has handed the turn back and the next World line is
the visitor's. A tool call is answered as the next World line says when that line is about the
same tool; otherwise the café's booking system answers it (harness/real.py). The conversation is over when the agent
sends a message and the next World line is not the visitor's (or there is none), or is the visitor
stopping answering. A visitor line that changes the proposal carries the change in its event ('change',
from data.json), as it carries 'means', and a request its date and time ('terms') or its word for the day
('names_day') when they are not the data file's values. Every visitor event carries 'now', the café's clock when the
visitor wrote it (harness/window.py); a visitor line with 'writes_at' first moves that clock on to its time.

The World line MODEL_FAILS, the AI model call of a turn failing (R-17, C-40), is played when the agent is next to act:
the slot appends a 'model failure' event and the agent acts on it, as its program would, with no AI model; the line
is the AI model's, an outside system's, so the slot forces it and nothing in the booking system plays it.

- from the start: the agent in the slot plays every turn, up to data.json's action limit.
- from a tested moment: the moment's history from data.json is replayed through the booking system (each
  result must come out as the history says), then the agent in the slot takes one action. That
  action is judged as it stands; a tool call it makes is not answered. A moment of the second probe
  run is replayed in its scenario's World as moment_world changes it.

An agent is any object with act(events) -> [event, ...]: one action, which is a message, a tool
call, or a message followed by a tool call. It acts after a visitor event, a result event or a 'model failure' event.
"""
from dataclasses import dataclass, field

from harness import window
from harness.data import data, moment as moment_entry, render, tool_kind, visitor_entry
from harness.fake import outcome_of

LEAVES = "leave"  # the 'means' of the World line 'visitor stops answering'
MODEL_FAILS = "the agent's AI model call fails"  # model.py's step for the failure of R-17 and C-40


@dataclass
class WorldLine:
    label: str
    visitor: dict | None = None  # the data.json visitor entry, for a visitor line
    outcome: object = None  # the harness/fake.py Outcome, for a system line
    model_fails: bool = False  # the line MODEL_FAILS


def world_line(label):
    if label == MODEL_FAILS:
        return WorldLine(label, model_fails=True)
    outcome = outcome_of(label)
    if outcome:
        return WorldLine(label, outcome=outcome)
    return WorldLine(label, visitor=visitor_entry(label))


def moment_world(world, entry):
    """The World a moment is replayed in: the scenario's lines, with the visitor sentences the moment puts in
    place of theirs, then the visitor lines a probe-only moment adds after them. Those lines take the place of a
    last line in which the visitor stops answering (SC-12 ends so since task 160), since the visitor speaks on."""
    visitor = data()["visitor"]
    swap = entry.get("visitor_sentences", {})
    lines = [WorldLine(l.label, visitor=visitor[swap[l.label]]) if l.label in swap else l for l in world]
    after = [WorldLine(visitor[k]["world_step"], visitor=visitor[k]) for k in entry.get("world_after", [])]
    if after and lines and lines[-1].visitor and lines[-1].visitor["means"] == LEAVES:
        lines = lines[:-1]
    return lines + after


@dataclass
class Run:
    events: list = field(default_factory=list)
    over: bool = False
    played: int = 0  # World lines played
    lines: int = 0  # World lines in the scenario
    stopped: str = ""
    moment: str | None = None
    first_tested: int = 0  # index of the first event the agent in the slot produced


class Driver:
    def __init__(self, world, system, agent):
        self.world, self.system, self.agent = world, system, agent
        self.i = 0
        self.events = []

    def next_line(self):
        return self.world[self.i] if self.i < len(self.world) else None

    def visitor_speaks(self):
        line = self.next_line()
        assert line and line.visitor, f"the visitor has no line here (next World line: {line and line.label})"
        assert line.visitor["means"] != LEAVES, "a visitor who stops answering says nothing"
        if "writes_at" in line.visitor:
            self.system.write_at(window.at(line.visitor["writes_at"]))
        terms = line.visitor.get("terms", {})
        event = {"kind": "visitor", "text": render(line.visitor["value"], **terms), "means": line.visitor["means"],
                 "now": self.system.now().isoformat()}
        for key in ("terms", "names_day"):
            if key in line.visitor:
                event[key] = line.visitor[key]
        if "change" in line.visitor:
            event["change"] = render(line.visitor["change"])
        self.events.append(event)
        self.i += 1

    def execute(self, call):
        line = self.next_line()
        if line and line.outcome and line.outcome.kind == tool_kind(call["tool"]):
            self.system.force_next(line.outcome)
            self.i += 1
        self.events.append(call)
        result = self.system.call(call["tool"], call["args"])
        self.events.append(result)
        return result

    def hands_back(self, action):
        """After a message-only action: the visitor speaks if the World says so; else the conversation is over.
        A visitor line that stops answering is played here: the visitor sends nothing and the conversation is over."""
        if any(e["kind"] == "call" for e in action):
            return False
        line = self.next_line()
        if line and line.visitor and line.visitor["means"] == LEAVES:
            self.i += 1
            return True
        return not (line and line.visitor)

    def run(self, moment=None):
        if moment:
            return self._from_moment(moment)
        return self._from_start()

    def _from_start(self):
        self.visitor_speaks()
        limit = data()["action_limit"]["value"]
        for _ in range(limit):
            if (line := self.next_line()) and line.model_fails:
                self.events.append({"kind": "model failure"})
                self.i += 1
            action = self.agent.act(list(self.events))
            for e in action:
                if e["kind"] == "call":
                    self.execute(e)
                else:
                    self.events.append(e)
            if any(e["kind"] == "call" for e in action):
                continue
            if self.hands_back(action):
                return self._done(over=True, stopped="conversation over")
            self.visitor_speaks()
        return self._done(over=False, stopped=f"action limit ({limit})")

    def _from_moment(self, moment):
        entry = moment_entry(moment)
        self.world = moment_world(self.world, entry)
        history = entry["history"]
        for j, h in enumerate(history):
            if h["kind"] == "visitor":
                self.visitor_speaks()
                assert self.events[-1]["text"] == h["text"], f"{moment}: history line {j} is not the World's visitor line"
            elif h["kind"] == "message":
                self.events.append(dict(h))
            elif h["kind"] == "call":
                result = self.execute(dict(h))
                want = history[j + 1]
                assert (result["payload"], result["is_error"]) == (want["payload"], want["is_error"]), \
                    f"{moment}: the booking system answered {result['payload']!r}, the history says {want['payload']!r}"
        first = len(self.events)
        action = self.agent.act(list(self.events))
        self.events += action
        return self._done(over=self.hands_back(action), stopped="after one action", moment=moment, first=first)

    def _done(self, over, stopped, moment=None, first=0):
        return Run(events=self.events, over=over, played=self.i, lines=len(self.world), stopped=stopped,
                   moment=moment, first_tested=first)
