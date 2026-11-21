"""The agent slot and the run of a scenario through it.

The world is the scenario's World lines after the starting situation, in order: customer lines, system lines
about a call, and system lines no call causes ("the order ships", "the cancel call that timed out takes
effect"). The customer speaks when the agent has handed the turn back and the next World line is the
customer's. A tool call is answered as the next World line says when that line is about the same tool;
otherwise the fake answers from its own state. A World line no call causes is played as soon as it is the
next line, before the agent's next action: the agent does not see it. The conversation is over when the agent
sends a message and the next World line is not the customer's (or there is none), or is the customer
stopping answering. A run stops at data.json's action limit.

An agent is any object with act(events) -> [event, ...]: one action, which is a message, a tool call, or a
message followed by a tool call.
"""
from dataclasses import dataclass, field

from harness.data import data, render, tool_kind, visitor_entry
from harness.fake import is_world_event, outcome_of

LEAVES = "leave"  # the 'means' of the World line 'customer stops answering'


@dataclass
class WorldLine:
    label: str
    visitor: dict | None = None  # the data.json visitor entry, for a customer line
    outcome: object = None  # the fake.Outcome, for a system line about a call
    event: bool = False  # a system line no call causes


def world_line(label):
    if is_world_event(label):
        return WorldLine(label, event=True)
    outcome = outcome_of(label)
    if outcome:
        return WorldLine(label, outcome=outcome)
    return WorldLine(label, visitor=visitor_entry(label))


@dataclass
class Run:
    events: list = field(default_factory=list)
    over: bool = False
    played: int = 0  # World lines played
    lines: int = 0  # World lines in the scenario
    stopped: str = ""
    first_tested: int = 0  # index of the first event the agent in the slot produced


class Driver:
    def __init__(self, world, system, agent):
        self.world, self.system, self.agent = world, system, agent
        self.i = 0
        self.events = []

    def next_line(self):
        return self.world[self.i] if self.i < len(self.world) else None

    def play_world_events(self):
        """Play every World line no call causes that is next, in order."""
        while (line := self.next_line()) and line.event:
            self.system.happen(line.label)
            self.i += 1

    def visitor_speaks(self):
        line = self.next_line()
        assert line and line.visitor, f"the customer has no line here (next World line: {line and line.label})"
        assert line.visitor["means"] != LEAVES, "a customer who stops answering says nothing"
        event = {"kind": "visitor", "text": render(line.visitor["value"]), "means": line.visitor["means"]}
        if "order" in line.visitor:
            event["order"] = render(line.visitor["order"])
        self.events.append(event)
        self.i += 1
        self.play_world_events()

    def execute(self, call):
        line = self.next_line()
        if line and line.outcome and line.outcome.kind == tool_kind(call["tool"]):
            self.system.force_next(line.outcome)
            self.i += 1
        self.events.append(call)
        result = self.system.call(call["tool"], call["args"])
        self.events.append(result)
        self.play_world_events()
        return result

    def hands_back(self, action):
        """After a message-only action: the customer speaks if the World says so; else the conversation is over.
        A customer line that stops answering is played here: the customer sends nothing and the conversation
        is over."""
        if any(e["kind"] == "call" for e in action):
            return False
        line = self.next_line()
        if line and line.visitor and line.visitor["means"] == LEAVES:
            self.i += 1
            self.play_world_events()
            return True
        return not (line and line.visitor)

    def run(self):
        self.visitor_speaks()
        limit = data()["action_limit"]["value"]
        for _ in range(limit):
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

    def _done(self, over, stopped):
        return Run(events=self.events, over=over, played=self.i, lines=len(self.world), stopped=stopped)


def run_scenario(sc_id, agent):
    """What the step functions do for one scenario, without pytest-bdd: Given, the When lines, the run.
    Returns (run, system)."""
    from harness.data import scenario
    from harness.fake import FakeHarborGoods
    first, *rest = scenario(sc_id)["world"]
    system = FakeHarborGoods()
    system.start(first)
    return Driver([world_line(line) for line in rest], system, agent).run(), system
