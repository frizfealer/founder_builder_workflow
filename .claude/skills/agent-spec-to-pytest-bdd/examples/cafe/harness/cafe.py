"""The café agent of examples/cafe_reservation_agent in the agent slot, for pytest --agent cafe.

The café agent answers a visitor message with messages and calls to the booking system (cafe_agent.conversation);
this adapter turns them into the slot's actions (harness/slot.py), one call at a time, and hands the booking
system's result (harness/real.py) back to the agent. The agent is given what a transcript shows of a result, its
payload and is_error, and nothing a checker reads. A result marked as an error is an unanswered call: harness/real.py
gives "no answer" so, and the café agent sends only data.json's tools (tests/test_cafe_slot.py checks their names and
arguments against data.json).

The slot's 'model failure' event, the World line in which the agent's AI model call fails (R-17), is forced here, at
the boundary with the Claude API, an outside system: the agent's next model call raises the Anthropic SDK's error, as
the SDK raises it after its own retries, and costs nothing. The agent's program then answers as it would in service.
"""
import sys

from harness.data import HERE

CAFE_AGENT = HERE.parents[4] / "examples" / "cafe_reservation_agent"
if str(CAFE_AGENT) not in sys.path:
    sys.path.insert(0, str(CAFE_AGENT))

import anthropic  # noqa: E402
import httpx2  # noqa: E402  (the Anthropic SDK's HTTP client)

from cafe_agent.booking_tools import Answered, SystemCall, Unanswered  # noqa: E402
from cafe_agent.conversation import MODEL, Conversation, Say, streamed  # noqa: E402

NAME = "cafe"


class CafeAgentInSlot:
    """The café agent on the Messages API call `create` (cafe_agent.conversation.Conversation), reading the café's
    clock `clock`."""
    name = NAME

    def __init__(self, create, clock):
        self._create = create
        self._model_fails = False  # the slot played a 'model failure' event, which the agent's next model call meets
        self.conversation = Conversation(self._model_call, clock)
        self._turn = None  # the agent's turn in progress: a Conversation.reply generator

    def act(self, events):
        last = events[-1]
        if last["kind"] == "model failure":  # the agent goes on from the event before it, and its next model call fails
            self._model_fails = True
            return self.act(events[:-1])
        if last["kind"] == "visitor":
            assert self._turn is None, "the visitor spoke while the café agent's turn was not over"
            self._turn = self.conversation.reply(last["text"])
            return self._next(None)
        assert last["kind"] == "result" and self._turn is not None, f"no call of the café agent is waiting for {last}"
        return self._next(Unanswered() if last["is_error"] else Answered(last["payload"]))

    def _model_call(self, **request):
        if self._model_fails:
            self._model_fails = False
            raise anthropic.APIConnectionError(request=httpx2.Request("POST", "https://api.anthropic.com/v1/messages"))
        return self._create(**request)

    def _next(self, sent):
        """The next action: what the agent says up to its next call to the booking system, and that call; or, when
        its turn ends, what it says."""
        said = []
        try:
            step = self._turn.send(sent)
            while isinstance(step, Say):
                said.append(step.text)
                step = self._turn.send(None)
        except StopIteration:
            self._turn = None
            if not said:
                raise RuntimeError("the café agent ended its turn without a word to the visitor")
            return [_message(said)]
        assert isinstance(step, SystemCall), f"not a call to the booking system: {step!r}"
        return [*([_message(said)] if said else []), {"kind": "call", "tool": step.tool, "args": dict(step.args)}]


def _message(said):
    """The slot takes one message per action; the agent's texts before a call, or at the end of its turn, are one."""
    return {"kind": "message", "text": "\n\n".join(said)}


def in_slot(clock):
    """The café agent on the Claude API, each call made with the SDK's stream helper, as the agent service makes it
    (cafe_agent.conversation.streamed), and recorded in the usage ledger (probe/llm.py). clock is the café's clock, the
    booking system's (harness/real.py), which the agent reads today and now from."""
    from probe.llm import LLM
    llm = LLM(model=MODEL)

    def stream(model, **request):
        assert model == llm.model, f"the café agent asked for {model}, the ledger prices {llm.model}"
        return llm.stream("agent", **request)

    return CafeAgentInSlot(streamed(stream), clock)
