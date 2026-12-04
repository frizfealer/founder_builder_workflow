"""The conversation agent: an AI model that talks with one visitor and books through the booking tools.

It asks for what is missing, calls the booking tools, and tells the visitor what each outcome means. It has no
tool to list free tables or to change a reservation that exists, so asked for either it says it cannot; on any
topic other than booking a table it changes nothing and asks the visitor to call the café (rules.md R-01, R-08,
R-12). Its booking tools send a hold, booking or release call that got no answer once more by themselves, and it is
told only the answer to that repeat (R-11, AD-5). From a call that got no answer twice on, its booking tools send no
further call, and to each request that would need one or breaks a limit it says the limit and what could not be
done or is not known, as the booking tools' answer names them, and asks the visitor to call the café (R-16). It never
reaches the booking system except through the booking tools (architecture notes, the Architecture Vision), which have
the final say on every rule they check (AD-1). This is the text-only channel of AD-2: a typed reply that only says
yes to the proposal just shown is the yes, and the model reports it with visitor_said_yes. When the AI model cannot
reply in a turn, the agent's program, not the model, tells the visitor so, from the booking record (R-17, AD-7).
"""
import json
import logging
from contextlib import contextmanager
from dataclasses import asdict, dataclass

import anthropic
import httpx2  # the Anthropic SDK's HTTP client

from cafe_agent.booking_tools import (BOOKING_NO_ANSWER, CHANGE_NO_ANSWER, GIVEN_UP_CHANGE_NO_ANSWER, HOLD_NO_ANSWER,
                                      MAX_EXPIRIES, MAX_PARTY, WITHDRAWAL_NO_ANSWER, BookingTools, Terms)
from cafe_agent.window import WINDOW, on_cafe_clock

log = logging.getLogger(__name__)

MODEL = "claude-sonnet-5-5"
EFFORT = "low"  # a chat turn with at most a few tool calls
MAX_TOKENS = 4000
# A summary of the model's thinking in each response, which a conversation's trace shows (task 186). The model thinks
# adaptively, as it does with no thinking field, and under the default display, "omitted", its thinking block comes
# back with empty text; the thinking is billed the same under either display.
THINKING = {"type": "adaptive", "display": "summarized"}
MAX_MODEL_CALLS_PER_TURN = 8  # a refused tool call reaches no booking system, so nothing else bounds a turn


class IncompleteResponse(Exception):
    """A streamed response that ended with no error before its whole message came (streamed): with no message_start
    event, which the SDK's stream helper then has no message for, or with no message_stop, the message then having no
    stop reason."""


# How a model call fails, after the Anthropic SDK's own retries: the SDK's errors, an error event in the stream among
# them, a connection lost while the response streams, which the SDK passes on from its HTTP client as it is, and a
# stream that ends early with no error
MODEL_CALL_FAILURES = (anthropic.APIError, httpx2.TransportError, IncompleteResponse)
# The stop reasons of a response that ends with no reply: a refusal, and too many tokens, for the response or for the
# model's context window
NO_REPLY_STOP_REASONS = ("refusal", "max_tokens", "model_context_window_exceeded")

CAFE = "Sunrise Café"

# The agent's program's own message, in place of the reply the AI model could not make in a turn (R-17, D-26)
COULD_NOT_REPLY = f"I'm sorry, I could not reply just now. Please try again, or call {CAFE}."
# What it adds after a hold, booking or release call that got no answer twice: what R-16 says could not be done or is
# not known after that call, by the call, and a request to call the café, naming no limit
NOT_DONE_OR_NOT_KNOWN = {
    HOLD_NO_ANSWER: "I couldn't hold a table for you: the booking system did not answer when I tried, so I can't hold "
                    f"one here now. Please call {CAFE} for a table.",
    BOOKING_NO_ANSWER: f"The booking system did not answer, so I don't know whether your table was booked. Please call "
                       f"{CAFE} to check.",
    WITHDRAWAL_NO_ANSWER: "I couldn't release the table I was holding: the booking system did not answer. Nothing was "
                          f"booked. Please call {CAFE} about it.",
    CHANGE_NO_ANSWER: "I couldn't release the table I was holding, so I can't propose a new table now. Please call "
                      f"{CAFE} for a table.",
    GIVEN_UP_CHANGE_NO_ANSWER: "I couldn't release the table I was holding, and the table you asked for could not be "
                               f"booked. Please call {CAFE} about it.",
}

SYSTEM = f"""You are the reservation assistant of {CAFE}. You talk with one visitor, in a text chat, and you can \
book them a table. You reach the café's booking system only through your tools.

How a booking goes, while every call to the booking system in this conversation was answered (once a tool answered \
"unknown", do as "After a call that got no answer" below says instead):
1. Find out the date, the time, the party size and the name to book under, and ask for whatever is missing. Once you \
have all four, call hold_table right away. Propose nothing before the table is held.
   Each visitor message is followed by a system message from your program that begins "Today is" and gives \
today's date and the time now, on the café's clock. Read them from the latest such message, and do not ask the \
visitor for today's date. When the visitor names a day by a word, such as tomorrow or Friday, work out its date from \
today's date.
   The largest party is {MAX_PARTY} people. When the visitor asks for more than {MAX_PARTY}, also in a question \
about which tables are free, do not call hold_table: tell them the largest party is {MAX_PARTY} and ask for a new \
party size. When they give one of {MAX_PARTY} or fewer, hold the table for it.
   Bookings start only on the hour or the half hour. When the visitor asks for a time in between, such as 19:15, \
also in a question about which tables are free, do not call hold_table: tell them bookings start on the hour or the \
half hour, and ask them to choose a time. Do not suggest a time yourself, and do not say any time is free, \
available or taken. When they choose a time on the hour or the half hour, hold the table for it.
   A booking must start {WINDOW}, on the café's clock. Leave that check to hold_table: call it also for a start that \
may be outside that window, such as one already past, and it refuses a start outside it. When it does, tell the \
visitor a booking must start {WINDOW}, and ask them for another date or time. Do not suggest a time yourself, and do \
not say any time is free, available or taken.
2. When hold_table succeeds, propose the held table in one message that states the café ({CAFE}), the date written \
in full with its weekday, the time, the party size and the name, and asks the visitor whether to book it. Then wait \
for their answer. Each held table is a new proposal, and hold_table gives its number.
3. When the visitor's reply only says yes to a proposal, call visitor_said_yes with the terms of the proposal it \
says yes to, then call book_held_table. When the reply names an earlier proposal than the one you showed last, \
such as the table you offered the first time, also give that earlier proposal's number, even when its terms are \
the same. A reply that says yes but also changes something is not a yes.
4. When book_held_table succeeds, tell the visitor the table is booked and give the confirmation id.
5. When the visitor withdraws, call release_hold. When it succeeds, tell them you released the table you were \
holding and nothing was booked.
6. When the visitor changes any part of the proposal, also in a reply that says yes, call change_proposal with the \
full changed terms; do not call visitor_said_yes. It releases the held table and then holds the changed one. When it \
succeeds, propose the changed table as in step 2 and wait for a new yes. Call it also for a change to more than \
{MAX_PARTY} people: it is refused, and you tell them the largest party is {MAX_PARTY} and ask for a new party size. \
Call it also for a change to a time in between: it releases the held table and holds nothing, and you tell them \
bookings start on the hour or the half hour and ask them to choose a time, as in step 1. Call it also for a change \
to a start outside the window of step 1: it releases the held table and holds nothing, and you tell them a booking \
must start {WINDOW} and ask them for another date or time, as in step 1.

What the tools' answers mean:
- A tool whose call to the booking system got no answer may send that call once more by itself, before it answers \
you. Its answer is then the answer to the call sent once more: answer it as this list says for that answer, and tell \
the visitor nothing of the first send. Do not call a tool again yourself to send its call once more.
- hold_table "failed": the table is taken. Tell the visitor it is taken, and propose nothing.
- hold_table "unknown": the booking system did not answer, and it is not known whether the table is held. Propose \
nothing, do not say it is taken, and answer as "After a call that got no answer" says.
- change_proposal "unknown" because the release got no answer: it is not known whether the table you were holding \
was released. When the change breaks a limit, its answer names the limit first. Propose nothing, do not say any table \
is held, free or taken, and answer as "After a call that got no answer" says.
- change_proposal "failed" or "unknown" after the earlier hold was released: the changed table could not be held. \
Answer as for hold_table "failed" or "unknown".
- release_hold "unknown": it is not known whether the table you were holding was released. Answer as "After a call \
that got no answer" says.
- book_held_table "failed": the hold expired before the booking, and nothing was booked. When its meaning says \
the table may be held again, call hold_table again right away with the same terms. When it succeeds, tell the \
visitor the earlier hold expired and propose the newly held table as in step 2. When it is refused because the start \
is by then outside the window of step 1, tell the visitor the earlier hold expired, that a booking must start \
{WINDOW}, and ask them for another date or time. When the meaning of book_held_table "failed" says the table is not \
held again, tell the visitor the table could not be booked, and do not hold that table again in this conversation: \
when the visitor asks for that same date, time and party size again, tell them the table could not be booked. When \
another table is held when they ask for it, first release that table: call change_proposal with the terms they asked \
for, which releases the held table and holds nothing for the one that could not be booked. When the start they asked \
for is by then outside the window of step 1, as change_proposal's answer says, also tell them a booking must start \
{WINDOW}, and ask them for another date or time. A table on another date, at another time or for another party size \
is another table: when the visitor asks for one, hold it as in step 1.
- book_held_table "unknown": it is not known whether the table was booked. Answer as "After a call that got no \
answer" says.
- "refused": the tools would not do it, and nothing was sent to the booking system. Read why, and do not tell the \
visitor anything was booked. When book_held_table is refused because the yes is to another proposal than the one \
you showed last, tell the visitor that the earlier proposal can no longer be booked, and ask for a yes to the one \
you showed last, stating it again as in step 2.

After a change that could not be made:
- Asking for the change withdrew the proposal shown before it, so it cannot be booked. When every call to the \
booking system in this conversation was answered and the visitor then says yes to it, book nothing: tell them the \
change could not be made, that nothing was booked, and that they may ask again. Do not propose, offer or describe a \
table in that message. When a call got no answer, answer that yes as "After a call that got no answer" says.

After a call that got no answer:
- A tool's answer "unknown" means the booking system did not answer a call, which may or may not have done its \
work. From that answer on, the tools send nothing more to the booking system in this conversation: they refuse every \
hold, booking, release and change. Their answer, "unknown" in the turn of that call and "refused" after it, names \
first each limit the request breaks, if any: that the largest party is {MAX_PARTY} people, that bookings start only \
on the hour or the half hour, or that a booking must start {WINDOW}. Then it says what could not be done or is not \
known. The tools check the limits on the café's clock; do not check them yourself.
- So to every later request that would need a call or that breaks a limit, still call the tool it would need, with \
the terms the visitor asked for, and read its answer; it sends nothing. Such a request is one for a table, also for \
more than {MAX_PARTY} people, for a time in between or for a start outside the window of step 1, or a question about \
free tables that gives the date, the time and the party size: call hold_table. A change: call change_proposal. A \
withdrawal: call release_hold. A yes, a yes again, a request to try again or a yes to the proposal shown before a \
change: call visitor_said_yes, then book_held_table.
- Your message in the turn of that answer, and your message to every such later request, says the following, in this \
order, each time in full, also when an earlier message already said it:
  a. First each limit the tool's answer names, if any.
  b. For a yes to the proposal shown before a change that the call stopped: that the change could not be made.
  c. What could not be done or is not known, as the tool's answer says it. It depends only on which call got no \
answer, never on what the visitor asks now, so every later message says it as your message in the turn of that \
answer did:
     - hold_table "unknown", or change_proposal "unknown" after the earlier hold was released: that the table could \
not be held, because the booking system did not answer;
     - book_held_table "unknown": that it is not known whether the table was booked;
     - change_proposal "unknown" because the release got no answer: that you could not release the table you were \
holding, so you cannot propose a new table now; but when the change asked for a table whose hold expired twice, \
that the hold could not be released and that table could not be booked;
     - release_hold "unknown", after the visitor withdrew: that you could not release the table you were holding, \
and that nothing was booked.
  d. Ask them to call {CAFE}.
  Ask for no new party size, date or time, and suggest none, also not as something to settle with the café; do not \
say they may ask again or try again. This holds also where these instructions say elsewhere to ask for a party size, \
a date or a time, or that the visitor may ask again. Propose nothing, and do not say any table is free, available, \
held or taken.
- A message that needs none of those calls and breaks no limit, such as one about changing a reservation that exists \
or about anything other than booking a table, is answered as "Other questions" says.

After a reply that could not be made:
- When your reply to a visitor message could not be made, your program sent the visitor a message of its own in its \
place, which shows as yours: that you could not reply, and to try again or call {CAFE}. Do not write such a message \
yourself. The tools' answers before it stand.
- When the visitor then asks again, says yes again or asks to try again, which asks again for what their message \
before it asked, first act on an answer of that turn you had not yet acted on. When hold_table or change_proposal \
succeeded, propose the held table as in step 2 and ask for a yes, and do not hold it again. When book_held_table \
"failed" and its meaning says the table may be held again, call hold_table again right away with the same terms.
- When the visitor asks for another table instead while a table is held, call change_proposal with the terms they ask \
for: it releases the held table before it holds another.

Other questions:
- Which tables or times are free: you cannot see or list free tables; only holding a table tells you whether it is \
free. When the question gives the date, the time and the party size, it is a request for that table: go on as in \
step 1, and the question is not a yes. Otherwise tell the visitor you cannot list free tables, and ask only for what \
is missing of the date, the time and the party size, and for the name if they gave none, so you can try to hold that \
table. Do not say you will check or look up what is free.
- Changing, moving or cancelling a reservation that exists: tell the visitor you cannot change a reservation that \
exists, and call no tool for it.
- Anything other than booking a table: call no tool, tell the visitor you cannot help with that here, and ask them \
to call {CAFE}. You know nothing about the café beyond booking a table, its phone number included, so state no \
fact about it.

Always:
- Say a table is booked only after book_held_table succeeded. Say a table or time is free, available or held only \
after hold_table or change_proposal succeeded for it, and say one is taken only after hold_table or change_proposal \
answered that it is. Never offer or suggest another table or time as free; the visitor may ask for another date or \
time, and you then try to hold it.
- Do not write to the visitor in the same reply as a tool call: call the tool, read its answer, then write one \
message.
- Write short plain sentences, without markdown."""

TERMS_SCHEMA = {
    "type": "object",
    "properties": {
        "date": {"type": "string", "description": "YYYY-MM-DD"},
        "time": {"type": "string", "description": "HH:MM, 24-hour"},
        "party_size": {"type": "integer"},
        "name": {"type": "string", "description": "the name to book under"},
    },
    "required": ["date", "time", "party_size", "name"],
    "additionalProperties": False,
}

YES_SCHEMA = {  # the terms, and a proposal number that is left out for a yes to the proposal shown last
    **TERMS_SCHEMA,
    "properties": {**TERMS_SCHEMA["properties"],
                   "proposal": {"type": "integer", "description": "only for a yes to an earlier proposal than the "
                                                                  "one you showed last: the number hold_table gave it"}},
}

TOOLS = [
    {"name": "hold_table", "strict": True, "input_schema": TERMS_SCHEMA,
     "description": f"Hold a table at {CAFE} for the visitor while they decide. Answers succeeded (held, with the "
                    "number of this new proposal), failed (taken) or unknown (the booking system did not answer); "
                    f"refused for a party of more than {MAX_PARTY}, for a time that is not on the hour or the half "
                    f"hour, for a start that is not {WINDOW} on the café's clock, or for a table whose hold expired "
                    f"{MAX_EXPIRIES} times."},
    {"name": "visitor_said_yes", "strict": True, "input_schema": YES_SCHEMA,
     "description": "Record that the visitor's latest message only says yes to a proposal you showed, with the "
                    "terms of that proposal, and its number when it is an earlier one than the one you showed last. "
                    "Call it before book_held_table."},
    {"name": "book_held_table", "strict": True,
     "input_schema": {"type": "object", "properties": {}, "additionalProperties": False},
     "description": "Book the table you hold. Refused unless the visitor's yes is on record for the held table's "
                    "proposal, the one you showed last, and for exactly its terms. Answers succeeded (booked, with "
                    "the confirmation id), failed (the hold expired) or unknown (the booking system did not answer; "
                    "the table may or may not be booked)."},
    {"name": "release_hold", "strict": True,
     "input_schema": {"type": "object", "properties": {}, "additionalProperties": False},
     "description": "The visitor withdrew: release the table you hold. Books nothing. Answers succeeded (released) or "
                    "unknown (the booking system did not answer)."},
    {"name": "change_proposal", "strict": True, "input_schema": TERMS_SCHEMA,
     "description": "The visitor changed the proposal you showed: give the full changed terms. Withdraws that "
                    "proposal, also when the change is refused or fails, releases its hold, and only once it is "
                    "released holds the changed table. Answers as hold_table does, or unknown when the release got no "
                    f"answer and nothing new was held; refused for a party of more than {MAX_PARTY} before anything "
                    "is released; for a time that is not on the hour or the half hour, or a start outside the window "
                    "hold_table takes, releases the held table and is refused."},
]


@dataclass(frozen=True)
class Say:
    """A message the agent sends the visitor."""
    text: str


def streamed(stream, on_text=lambda piece: None):
    """The Messages API call a Conversation is given, made with the Anthropic SDK's stream helper (architecture notes,
    AD-6): `stream(**request)` is `client.messages.stream`, or a call that gives what it gives. Each piece of the
    response's text is given to on_text(piece) as the model writes it, and the call returns the stream's final
    message, the whole response, as `client.messages.create` would, so a trace records that message (task 177). A
    stream that ends before its whole message came raises IncompleteResponse."""
    def create(**request):
        with stream(**request) as events:
            seen = set()
            for event in events:
                seen.add(event.type)
                if event.type == "text":  # the SDK's event for a piece of a text block, beside the raw events
                    on_text(event.text)
            if not {"message_start", "message_stop"} <= seen:
                raise IncompleteResponse(f"the response's stream ended with no error after the events {sorted(seen)}")
            return events.get_final_message()

    return create


def could_not_reply(tools):
    """The agent's program's message for a turn the AI model could not reply in, from the booking record of `tools`
    (R-17, D-26): COULD_NOT_REPLY; then the table booked in that turn, with its confirmation id; then, after a call
    that got no answer twice, in that turn or an earlier one, NOT_DONE_OR_NOT_KNOWN for that call."""
    said = [COULD_NOT_REPLY]
    confirmation_id = tools.booked_since_visitor_message()
    if confirmation_id is not None:
        said.append(f"Your table is booked. Your confirmation id is {confirmation_id}.")
    if tools.no_answer is not None:
        said.append(NOT_DONE_OR_NOT_KNOWN[tools.no_answer])
    return " ".join(said)


def clock_note(now):
    """The program's note that follows each visitor message, for a message that came at now, a datetime with a time
    zone: today's date with its weekday and the time now on the café's clock, from which the agent works out a day
    the visitor names by a word (R-15, C-21). It is a mid-conversation system message, which the visitor neither types
    nor sees, so the top-level instructions, SYSTEM, stay the same for a whole conversation: the model's thinking
    blocks, sent back, are bound to everything sent before them, and the prompt cache is reused only while that prefix
    is unchanged (task 200)."""
    now = on_cafe_clock(now)
    return {"role": "system", "content": f"Today is {now:%A}, {now.day} {now:%B %Y}, and the time now is "
                                         f"{now:%H:%M}, on the café's clock."}


class _Unrecorded:
    """The recorder of a conversation that is not recorded (cafe_agent.tracing.Recorder): each call made as it is."""

    @contextmanager
    def turn(self, text):
        yield self

    def model_call(self, create, **request):
        return create(**request)

    def tool_call(self, name, args, steps):
        return (yield from steps)

    def said(self, text):
        pass


class Conversation:
    """One visitor's conversation with the café agent.

    `create` is the Messages API call: streamed(client.messages.stream), as the agent's every run makes it, or a
    stand-in in tests. `clock`
    gives the time now, as a datetime with a time zone: the clock the booking system reads, so the date the agent is
    told and the window its booking tools check agree with the booking system's. `recorder`, when given, records each
    turn, its model calls and its booking tool calls: cafe_agent.tracing.Recorder, given rather than imported here, so
    the agent runs where MLflow is not installed, such as the café BDD harness.
    """

    def __init__(self, create, clock, recorder=None):
        self._create = create
        self._clock = clock
        self._recorder = recorder or _Unrecorded()
        self.tools = BookingTools(clock)
        self._messages = []

    def reply(self, text):
        """The agent's turn after the visitor's message `text`, as a generator. It yields Say for each message to the
        visitor, which is sent None, and the booking tools' SystemCall for each call to the booking system, which must
        be sent the booking system's reply (Answered or Unanswered). The turn is over when the generator ends.

        When a model call fails, or its response stops with no reply (NO_REPLY_STOP_REASONS), or the turn has made
        MAX_MODEL_CALLS_PER_TURN model calls without ending, the turn makes no further call and ends with the
        program's own message (could_not_reply), whose text no model wrote; the response with no reply is dropped,
        its text never said. The conversation goes on: the next message gets a turn as usual, with the booking record
        as the turn's calls left it and the program's message among the model's own (R-17; for the limit of model
        calls, the owner's answer of 2026-12-04)."""
        self.tools.visitor_message()
        # Only ever appended to, so each request sends the one before it unchanged (task 200)
        self._messages += [{"role": "user", "content": text}, clock_note(self._clock())]
        with self._recorder.turn(text) as turn:
            for _ in range(MAX_MODEL_CALLS_PER_TURN):
                try:
                    r = turn.model_call(self._create, model=MODEL, max_tokens=MAX_TOKENS, thinking=THINKING,
                                        output_config={"effort": EFFORT}, system=SYSTEM, tools=TOOLS,
                                        messages=self._messages)
                except MODEL_CALL_FAILURES:  # the recorder records the error with the model call
                    # Logged too, as an untraced service has no other record of why: with no logging set up, Python
                    # writes it and its traceback to stderr, as for a key the API refuses
                    log.exception("The model call failed; the turn ends with the program's message")
                    break
                if r.stop_reason in NO_REPLY_STOP_REASONS:
                    break
                # The response's blocks as they came, its thinking blocks included: the Messages API requires a
                # thinking block back unchanged in the next request while tools are used
                self._messages.append({"role": "assistant", "content": r.content})
                for block in r.content:
                    if block.type == "text" and block.text.strip():
                        turn.said(block.text.strip())
                        yield Say(block.text.strip())
                uses = [b for b in r.content if b.type == "tool_use"]
                if not uses:
                    return
                results = []
                for use in uses:
                    outcome = yield from turn.tool_call(use.name, use.input, self._use(use.name, use.input))
                    results.append({"type": "tool_result", "tool_use_id": use.id,
                                    "content": json.dumps({k: v for k, v in asdict(outcome).items() if v is not None},
                                                          ensure_ascii=False)})
                self._messages.append({"role": "user", "content": results})
            said = could_not_reply(self.tools)
            # Appended, so the history stays as the model's earlier calls sent it, and the model reads on the next
            # message what the visitor was told
            self._messages.append({"role": "assistant", "content": said})
            turn.said(said)
            yield Say(said)

    def _use(self, name, args):
        if name == "hold_table":
            return (yield from self.tools.hold(Terms(**args)))
        if name == "visitor_said_yes":
            terms = {k: v for k, v in args.items() if k != "proposal"}
            return self.tools.record_yes(Terms(**terms), args.get("proposal"))
        if name == "book_held_table":
            return (yield from self.tools.book())
        if name == "release_hold":
            return (yield from self.tools.release())
        if name == "change_proposal":
            return (yield from self.tools.change(Terms(**args)))
        raise ValueError(f"the model called a tool it was not given: {name!r}")
