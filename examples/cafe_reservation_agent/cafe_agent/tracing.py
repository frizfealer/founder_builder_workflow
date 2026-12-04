"""The record of a conversation with the café agent in MLflow Tracing, which talk.py keeps when CAFE_TRACING_URI names
an MLflow tracking server (task 177).

Each turn of the agent, from the visitor's message to the agent's last message of it, is one trace. Its root span
holds the visitor's message and the messages the agent sent; under it, one span for each model call, with its whole
request, its whole response (its text, tool-use and thinking blocks), its token counts and its duration, and one for
each booking tool call, with its arguments and the outcome the model was told, a call the booking system did not
answer included. Every trace of a conversation carries the conversation's id as its MLflow session (trace metadata
mlflow.trace.session) and the turn's number (cafe.turn), by which one conversation's traces are listed in order, and
a conversation of the agent service (serve.py) carries the label of the tester whose access code started it
(cafe.tester; architecture notes, AD-8, AD-9).

The traces go to MLflow's Default experiment, which every tracking server has, so no call is made to set one up.
MLflow exports a trace in the background once its turn ends, and logs a failed export as a warning: a server that
does not answer loses the traces, not the conversation. A trace holds what the visitor wrote, their name included.
"""
import uuid
from contextlib import contextmanager

import mlflow
from mlflow.entities import SpanType
from mlflow.tracing.constant import SpanAttributeKey, TokenUsageKey, TraceMetadataKey

EXPERIMENT_ID = "0"  # MLflow's Default experiment
TURN = "cafe.turn"  # the trace metadata key of the turn's number in its conversation, from 1
TESTER = "cafe.tester"  # the trace metadata key of the label of the tester whose conversation it is (AD-9)


class Recorder:
    """Records one conversation, given to cafe_agent.conversation.Conversation, to the MLflow tracking server at
    `tracking_uri`. `tester`, the label of the access code the conversation started with, is recorded in each of its
    traces; a conversation no access code started, as talk.py's, has none. MLflow's tracking URI belongs to the
    process, so the conversations of one process are recorded to one server."""

    def __init__(self, tracking_uri, tester=None):
        mlflow.set_tracking_uri(tracking_uri)
        self.conversation_id = uuid.uuid4().hex
        self.tester = tester
        self.trace_ids = []  # the conversation's traces, one for each turn, in order

    @contextmanager
    def turn(self, text):
        """The agent's turn after the visitor's message `text`, recorded as one trace: a _Turn, through which the turn
        makes its model calls and booking tool calls and reports the messages it sends."""
        metadata = {TraceMetadataKey.TRACE_SESSION: self.conversation_id, TURN: str(len(self.trace_ids) + 1)}
        if self.tester is not None:
            metadata[TESTER] = self.tester
        # The experiment is given to the root span only: MLflow 3.18 fails to start a child span given one
        with _span("turn", SpanType.AGENT, {"visitor": text}, metadata=metadata, experiment_id=EXPERIMENT_ID) as root:
            self.trace_ids.append(root.trace_id)
            turn = _Turn(root)
            try:
                yield turn
            finally:
                root.set_outputs({"agent": turn.messages})


class _Turn:
    def __init__(self, root):
        self._root = root
        self.messages = []  # what the agent sent the visitor in this turn

    def model_call(self, create, **request):
        """create(**request), the Messages API call, recorded with its request, its response and its token counts."""
        with _span("model call", SpanType.CHAT_MODEL, request, parent_span=self._root,
                   attributes={SpanAttributeKey.MESSAGE_FORMAT: "anthropic"}) as span:
            response = create(**request)
            usage = response.usage
            span.set_attribute(SpanAttributeKey.CHAT_USAGE, {
                TokenUsageKey.INPUT_TOKENS: usage.input_tokens, TokenUsageKey.OUTPUT_TOKENS: usage.output_tokens,
                TokenUsageKey.TOTAL_TOKENS: usage.input_tokens + usage.output_tokens})
            span.set_outputs(response)
            return response

    def tool_call(self, name, args, steps):
        """The booking tool call `name` with `args`, carried out by the generator `steps` (Conversation._use), whose
        steps it passes on and whose outcome it records and returns."""
        with _span(name, SpanType.TOOL, args, parent_span=self._root) as span:
            outcome = yield from steps
            span.set_outputs(outcome)
            return outcome

    def said(self, text):
        """The agent sent the visitor the message `text`."""
        self.messages.append(text)


@contextmanager
def _span(name, span_type, inputs, **options):
    """A span that ends when the block does, with the error that ended it, if any. It is not made the thread's current
    span, so a turn's spans stay open across the yields of the generator Conversation.reply, while its caller runs."""
    span = mlflow.start_span_no_context(name, span_type=span_type, inputs=inputs, **options)
    try:
        yield span
    except Exception as e:
        span.record_exception(e)
        raise
    finally:
        span.end()
