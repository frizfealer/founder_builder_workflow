"""The café agent of examples/cafe_reservation_agent in the agent slot, for pytest --agent cafe.

The café agent answers a visitor message with messages and calls to the booking system (cafe_agent.conversation);
this adapter turns them into the slot's actions (harness/slot.py), one call at a time, and hands the booking
system's result (harness/real.py) back to the agent. The agent is given what a transcript shows of a result, its
payload and is_error, and nothing a checker reads. A result marked as an error is an unanswered call: harness/real.py
gives "no answer" so, and the café agent sends only data.json's tools (tests/test_cafe_slot.py checks their names and
arguments against data.json).
"""
import sys

from harness.data import HERE

CAFE_AGENT = HERE.parents[4] / "examples" / "cafe_reservation_agent"
if str(CAFE_AGENT) not in sys.path:
    sys.path.insert(0, str(CAFE_AGENT))

from cafe_agent.booking_tools import Answered, SystemCall, Unanswered  # noqa: E402
from cafe_agent.conversation import MODEL, Conversation, Say, streamed  # noqa: E402

NAME = "cafe"


class CafeAgentInSlot:
    name = NAME

    def __init__(self, conversation):
        self.conversation = conversation
        self._turn = None  # the agent's turn in progress: a Conversation.reply generator

    def act(self, events):
        last = events[-1]
        if last["kind"] == "visitor":
            assert self._turn is None, "the visitor spoke while the café agent's turn was not over"
            self._turn = self.conversation.reply(last["text"])
            return self._next(None)
        assert last["kind"] == "result" and self._turn is not None, f"no call of the café agent is waiting for {last}"
        return self._next(Unanswered() if last["is_error"] else Answered(last["payload"]))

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

    return CafeAgentInSlot(Conversation(streamed(stream), clock))
