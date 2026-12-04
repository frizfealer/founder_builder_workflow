"""The conversation agent with a scripted stand-in for the model: what reaches the model, and what reaches the
booking system. No API call."""
import json
import re
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import ANY

import anthropic
import httpx2  # the Anthropic SDK's HTTP client
import pytest
from anthropic.types import Message

import throwaway_store
from cafe_agent.booking_tools import Answered, SystemCall, Unanswered
from cafe_agent.conversation import MAX_MODEL_CALLS_PER_TURN, MODEL, SYSTEM, Conversation, Say
from conftest import NOW

TERMS = {"date": "2026-11-21", "time": "19:00", "party_size": 8, "name": "Dana Lee"}
YES_TO_THE_FIRST = {"proposal": 1, **TERMS}


def at_now():
    """The clock of these tests: conftest.NOW, at which TERMS are inside the allowed window."""
    return NOW


class ScriptedModel:
    """Answers each Messages API call with the next scripted reply: ('text', str), ('tool', name, input), or a failure:
    ('fails',), the SDK's error after its own retries, or ('stops', stop reason, the text written before it)."""

    def __init__(self, *replies):
        self.replies, self.requests, self.systems, self.tools = list(replies), [], [], []

    def __call__(self, **request):
        self.requests.append(json.loads(json.dumps(request["messages"], default=vars)))
        self.systems.append(request["system"])
        self.tools.append(json.loads(json.dumps(request["tools"])))
        kind, *rest = self.replies.pop(0)
        if kind == "fails":
            raise anthropic.APIConnectionError(request=httpx2.Request("POST", "https://api.anthropic.com/v1/messages"))
        if kind == "stops":
            return SimpleNamespace(stop_reason=rest[0], content=[SimpleNamespace(type="text", text=rest[1])])
        if kind == "text":
            return SimpleNamespace(stop_reason="end_turn", content=[SimpleNamespace(type="text", text=rest[0])])
        name, args = rest
        return SimpleNamespace(stop_reason="tool_use", content=[
            SimpleNamespace(type="tool_use", id=f"toolu_{len(self.requests)}", name=name, input=args)])


def turn(conversation, text, *replies):
    """Run one turn, sending each SystemCall the next reply: every step the turn yielded."""
    steps, replies = [], list(replies)
    gen = conversation.reply(text)
    try:
        step = next(gen)
        while True:
            steps.append(step)
            step = gen.send(replies.pop(0) if isinstance(step, SystemCall) else None)
    except StopIteration:
        return steps


def last_tool_result(model):
    """The outcome of the last tool call, as the model was sent it."""
    block = model.requests[-1][-1]["content"][-1]
    assert block["type"] == "tool_result"
    return json.loads(block["content"])


def hold_call(terms):
    """The hold call of these terms as the booking tools send it, with whatever request key it carries (C-39)."""
    return SystemCall("hold_table", terms | {"request_key": ANY})


def test_unanswered_hold_reaches_the_model_as_unknown():
    """Should tell the model a hold call unanswered when sent and when sent once more, with the same request key, is
    unknown, and pass on what the model then says (R-11, C-36)."""
    model = ScriptedModel(("tool", "hold_table", TERMS), ("text", "I could not hold the table."))
    steps = turn(Conversation(model, at_now), "A table for 8, please.", Unanswered(), Unanswered())
    assert steps == [hold_call(TERMS)] * 2 + [Say("I could not hold the table.")]
    assert steps[0] == steps[1]
    assert last_tool_result(model) == {"status": "unknown",
                                       "meaning": "The booking system did not answer, so it is not known whether the "
                                                  "table is held. Nothing can be proposed for it."}


def test_hold_whose_first_send_got_no_answer_reaches_the_model_as_the_answer_to_the_call_sent_once_more():
    """Should send the hold call once more in the same tool call, with the same request key, when its first send got
    no answer, and tell the model only the repeat's answer, held with the proposal's number (R-11, C-36, C-39)."""
    model = ScriptedModel(("tool", "hold_table", TERMS), ("text", "Shall I book it?"))
    steps = turn(Conversation(model, at_now), "A table for 8, please.", Unanswered(), HELD)
    assert steps == [hold_call(TERMS)] * 2 + [Say("Shall I book it?")]
    assert steps[0] == steps[1]
    assert last_tool_result(model) == {"status": "succeeded", "proposal": 1,
                                       "meaning": "The table is held for the visitor. Propose it and ask for a yes."}


def test_unanswered_booking_reaches_the_model_as_unknown():
    """Should tell the model a booking call unanswered when sent and when sent once more is unknown, with no
    confirmation id."""
    model = ScriptedModel(("tool", "hold_table", TERMS), ("text", "Shall I book it?"),
                          ("tool", "visitor_said_yes", TERMS), ("tool", "book_held_table", {}),
                          ("text", "It is not known whether it was booked."))
    conversation = Conversation(model, at_now)
    turn(conversation, "A table for 8, please.", Answered({"answer": "held", "hold_id": "H-1001"}))
    steps = turn(conversation, "Yes.", Unanswered(), Unanswered())
    assert steps[:2] == [SystemCall("book_held_table", {"hold_id": "H-1001"})] * 2
    assert last_tool_result(model) == {"status": "unknown",
                                       "meaning": "The booking system did not answer, so it is not known whether the "
                                                  "table was booked."}


def test_hold_after_an_unanswered_booking_reaches_no_booking_system_and_tells_the_model_the_limit_and_the_status():
    """Should send no call when the model holds a table for 9 after a booking call that got no answer, and tell it
    first the limit the request breaks, then that it is not known whether the table was booked (R-16)."""
    model = ScriptedModel(("tool", "hold_table", TERMS), ("text", "Shall I book it?"),
                          ("tool", "visitor_said_yes", TERMS), ("tool", "book_held_table", {}),
                          ("text", "It is not known whether it was booked."),
                          ("tool", "hold_table", TERMS | {"party_size": 9}), ("text", "Please call the café."))
    conversation = Conversation(model, at_now)
    turn(conversation, "A table for 8, please.", Answered({"answer": "held", "hold_id": "H-1001"}))
    turn(conversation, "Yes.", Unanswered(), Unanswered())
    steps = turn(conversation, "Make it a table for 9.")
    assert steps == [Say("Please call the café.")]
    assert last_tool_result(model) == {
        "status": "refused",
        "meaning": "The largest party is 8 people. A booking call in this conversation got no answer and may have "
                   "booked the table, so no other table can be held. It is not known whether the table was booked. "
                   "This call sent nothing to the booking system."}


def test_hold_for_more_than_8_reaches_no_booking_system():
    """Should refuse a model that holds a table for 9, sending no hold call, and tell it the largest party is 8."""
    model = ScriptedModel(("tool", "hold_table", TERMS | {"party_size": 9}),
                          ("text", "The largest party is 8. How many people should I book for?"))
    steps = turn(Conversation(model, at_now), "A table for 9, please.")
    assert steps == [Say("The largest party is 8. How many people should I book for?")]
    assert last_tool_result(model)["status"] == "refused"
    assert "largest party is 8" in last_tool_result(model)["meaning"]


HELD = Answered({"answer": "held", "hold_id": "H-1001"})


def test_booking_whose_first_send_got_no_answer_reaches_the_model_as_the_answer_to_the_call_sent_once_more():
    """Should send the booking call once more in the same tool call when its first send got no answer, and tell the
    model only the repeat's answer, booked with its confirmation id (R-11, C-36)."""
    model = ScriptedModel(("tool", "hold_table", TERMS), ("text", "Shall I book it?"),
                          ("tool", "visitor_said_yes", TERMS), ("tool", "book_held_table", {}),
                          ("text", "Your table is booked: SUN-1."))
    conversation = Conversation(model, at_now)
    turn(conversation, "A table for 8, please.", HELD)
    steps = turn(conversation, "Yes.", Unanswered(), Answered({"answer": "booked", "confirmation_id": "SUN-1"}))
    assert steps == [SystemCall("book_held_table", {"hold_id": "H-1001"})] * 2 + [Say("Your table is booked: SUN-1.")]
    assert last_tool_result(model) == {"status": "succeeded", "meaning": "The table is booked.",
                                       "confirmation_id": "SUN-1"}


def test_release_whose_first_send_got_no_answer_reaches_the_model_as_the_answer_to_the_call_sent_once_more():
    """Should send the release call once more in the same tool call when its first send got no answer, and tell the
    model only the repeat's answer, released (R-11, C-36)."""
    model = ScriptedModel(("tool", "hold_table", TERMS), ("text", "Shall I book it?"),
                          ("tool", "release_hold", {}), ("text", "Nothing was booked."))
    conversation = Conversation(model, at_now)
    turn(conversation, "A table for 8, please.", HELD)
    steps = turn(conversation, "Please don't book it.", Unanswered(), Answered({"answer": "released"}))
    assert steps == [SystemCall("release_hold", {"hold_id": "H-1001"})] * 2 + [Say("Nothing was booked.")]
    assert last_tool_result(model) == {"status": "succeeded",
                                       "meaning": "The hold is released. Nothing was booked and nothing is held."}


def test_withdrawal_releases_the_held_table():
    """Should send the release of the held hold when the model calls release_hold, and tell the model it succeeded."""
    model = ScriptedModel(("tool", "hold_table", TERMS), ("text", "Shall I book it?"),
                          ("tool", "release_hold", {}), ("text", "Nothing was booked."))
    conversation = Conversation(model, at_now)
    turn(conversation, "A table for 8, please.", HELD)
    steps = turn(conversation, "Please don't book it.", Answered({"answer": "released"}))
    assert steps == [SystemCall("release_hold", {"hold_id": "H-1001"}), Say("Nothing was booked.")]
    assert last_tool_result(model)["status"] == "succeeded"


def test_change_releases_then_holds_the_changed_table_in_one_tool_call():
    """Should send the release of the old hold and then the hold of the changed terms for one change_proposal call."""
    changed = TERMS | {"party_size": 6}
    model = ScriptedModel(("tool", "hold_table", TERMS), ("text", "Shall I book it?"),
                          ("tool", "change_proposal", changed), ("text", "Shall I book it for 6?"))
    conversation = Conversation(model, at_now)
    turn(conversation, "A table for 8, please.", HELD)
    steps = turn(conversation, "Yes, but make it 6.", Answered({"answer": "released"}),
                 Answered({"answer": "held", "hold_id": "H-1002"}))
    assert steps == [SystemCall("release_hold", {"hold_id": "H-1001"}), hold_call(changed),
                     Say("Shall I book it for 6?")]
    assert last_tool_result(model)["status"] == "succeeded"


def test_booking_without_a_yes_reaches_no_booking_system():
    """Should refuse a model that books right after the hold, sending no booking call, and tell it so."""
    model = ScriptedModel(("tool", "hold_table", TERMS), ("tool", "visitor_said_yes", TERMS),
                          ("tool", "book_held_table", {}), ("text", "Shall I book it?"))
    steps = turn(Conversation(model, at_now), "A table for 8, please.", Answered({"answer": "held", "hold_id": "H-1001"}))
    assert steps == [hold_call(TERMS), Say("Shall I book it?")]
    assert model.requests[-1][-1]["content"][-1]["content"].startswith('{"status": "refused"')


def test_yes_to_the_proposal_before_an_expiry_reaches_no_booking_system():
    """Should give the table held again after an expiry the next proposal number, and refuse a model that books on
    the visitor's yes to the first proposal, sending no booking call (SC-18)."""
    model = ScriptedModel(("tool", "hold_table", TERMS), ("text", "Shall I book it?"),
                          ("tool", "visitor_said_yes", TERMS), ("tool", "book_held_table", {}),
                          ("tool", "hold_table", TERMS), ("text", "The hold expired. Shall I book it now?"),
                          ("tool", "visitor_said_yes", YES_TO_THE_FIRST), ("tool", "book_held_table", {}),
                          ("text", "Please say yes to the table I offered last."))
    conversation = Conversation(model, at_now)
    turn(conversation, "A table for 8, please.", Answered({"answer": "held", "hold_id": "H-1001"}))
    steps = turn(conversation, "Yes.", Answered({"answer": "hold expired"}),
                 Answered({"answer": "held", "hold_id": "H-1002"}))
    assert steps[:2] == [SystemCall("book_held_table", {"hold_id": "H-1001"}), hold_call(TERMS)]
    assert last_tool_result(model)["proposal"] == 2
    steps = turn(conversation, "Yes, the table you offered me the first time.")
    assert steps == [Say("Please say yes to the table I offered last.")]
    assert last_tool_result(model)["status"] == "refused"
    assert "proposal 1" in last_tool_result(model)["meaning"]


def test_every_model_call_asks_for_a_summary_of_the_models_thinking():
    """Should ask for adaptive thinking with a summary of it shown, on every model call of a conversation, so a
    thinking block of a response holds text the conversation's trace shows (task 186)."""
    model, asked = ScriptedModel(("tool", "hold_table", TERMS), ("text", "Shall I book it?"),
                                 ("text", "Shall I book it, then?")), []

    def create(**request):
        asked.append(request.get("thinking"))
        return model(**request)

    conversation = Conversation(create, at_now)
    turn(conversation, "A table for 8, please.", HELD)
    turn(conversation, "Hmm.")
    assert asked == [{"type": "adaptive", "display": "summarized"}] * 3


def test_thinking_block_of_a_response_is_sent_back_unchanged_in_the_turns_next_request():
    """Should send a response's thinking block, followed in it by a tool call, back as the response gave it in the
    next request of the same turn, with the tool's result: the Messages API requires it unchanged while tools are
    used."""
    thinking = {"type": "thinking", "thinking": "The visitor gave all four, so hold the table.", "signature": "sig-1"}
    responses = [Message.model_validate({
        "id": f"msg_{n}", "type": "message", "role": "assistant", "model": MODEL, "content": content,
        "stop_reason": stop_reason, "stop_sequence": None, "usage": {"input_tokens": 1000, "output_tokens": 40}})
        for n, (content, stop_reason) in enumerate([
            ([thinking, {"type": "tool_use", "id": "toolu_1", "name": "hold_table", "input": TERMS}], "tool_use"),
            ([{"type": "text", "text": "Shall I book it?"}], "end_turn")])]
    first = responses[0]
    sent = []

    def create(**request):
        sent.append(list(request["messages"]))
        return responses.pop(0)

    steps = turn(Conversation(create, at_now), "A table for 8 on 21 November at 19:00, for Dana Lee.", HELD)
    assert steps == [hold_call(TERMS), Say("Shall I book it?")]
    visitor, note, answer, results = sent[1]
    assert note["role"] == "system"
    assert answer == {"role": "assistant", "content": first.content}
    assert answer["content"][0].model_dump() == thinking
    assert [block["type"] for block in results["content"]] == ["tool_result"]


def test_every_model_call_sends_the_same_instructions_and_tools_and_each_visitor_message_the_date_and_time_now():
    """Should send, on every model call of a conversation of three turns with tool calls whose clock moves on, the same
    top-level instructions and the same tools, with no date or time in the instructions; and tell the model, after
    each visitor message, in a system message of the program's that the visitor neither types nor sees, today's date
    with its weekday and the time now, read from the clock in the café's time zone when that message came: at 00:25
    UTC on Saturday 21 November it is Friday, 20 November 2026, 19:25 in New York, and five hours on it is Saturday
    there too. Each request only adds to the one before it, so nothing a thinking block followed when it was written
    is changed when it is sent back (R-15, C-21, C-22; task 200)."""
    clock = throwaway_store.Clock(datetime(2026, 11, 21, 0, 25, tzinfo=timezone.utc))
    changed = TERMS | {"party_size": 6}
    model = ScriptedModel(("tool", "hold_table", TERMS), ("text", "Shall I book it?"),
                          ("tool", "change_proposal", changed), ("text", "Shall I book it for 6?"),
                          ("tool", "visitor_said_yes", changed), ("tool", "book_held_table", {}),
                          ("text", "Your table is booked: SUN-1."))
    conversation = Conversation(model, clock)
    turn(conversation, "A table for 8 tomorrow at 19:00, for Dana Lee.", HELD)
    clock.move_on(timedelta(hours=5))
    turn(conversation, "Make it 6.", Answered({"answer": "released"}),
         Answered({"answer": "held", "hold_id": "H-1002"}))
    clock.move_on(timedelta(minutes=3))
    turn(conversation, "Yes.", BOOKED)

    assert len(model.requests) == 7
    assert model.systems == [SYSTEM] * 7
    assert not re.search(r"Today is \w+day, \d|\b20\d\d\b|November|the time now is \d", SYSTEM)
    assert model.tools == [model.tools[0]] * 7 and [tool["name"] for tool in model.tools[0]] == [
        "hold_table", "visitor_said_yes", "book_held_table", "release_hold", "change_proposal"]
    for earlier, later in zip(model.requests, model.requests[1:]):
        assert later[:len(earlier)] == earlier
    history = model.requests[-1]
    visitor = [i for i, m in enumerate(history) if m["role"] == "user" and isinstance(m["content"], str)]
    assert [history[i]["content"] for i in visitor] == [
        "A table for 8 tomorrow at 19:00, for Dana Lee.", "Make it 6.", "Yes."]
    assert [history[i + 1] for i in visitor] == [
        {"role": "system", "content": "Today is Friday, 20 November 2026, and the time now is 19:25, on the café's "
                                      "clock."},
        {"role": "system", "content": "Today is Saturday, 21 November 2026, and the time now is 00:25, on the café's "
                                      "clock."},
        {"role": "system", "content": "Today is Saturday, 21 November 2026, and the time now is 00:28, on the café's "
                                      "clock."}]
    assert [m["role"] for m in history].count("system") == 3


def test_instructions_after_a_tables_last_expiry_let_the_agent_hold_another_table_but_not_that_one():
    """Should no longer tell the model to call no more tools once a table's hold expired twice: the instructions let
    it hold a table on another date, at another time or for another party size that the visitor asks for, and still
    tell it not to hold that same table a third time, as R-10 has it since task 155 (finding F5)."""
    model = ScriptedModel(("text", "For how many people?"))
    turn(Conversation(model, at_now), "A table, please.")
    [system] = model.systems
    assert "call no more tools" not in system
    assert ('When the meaning of book_held_table "failed" says the table is not held again, tell the visitor the '
            "table could not be booked, and do not hold that table again in this conversation: when the visitor asks "
            "for that same date, time and party size again, tell them the table could not be booked.") in system
    assert ("A table on another date, at another time or for another party size is another table: when the visitor "
            "asks for one, hold it as in step 1.") in system


def instructions_sent():
    """The instructions the model is sent on a turn, with every call of the conversation answered so far."""
    model = ScriptedModel(("text", "For how many people?"))
    turn(Conversation(model, at_now), "A table, please.")
    [system] = model.systems
    return system


def text_of_the_program_sent():
    """What the model is sent of the program's own on a turn, with every call of the conversation answered so far: the
    instructions, and then the system message that follows the visitor's message."""
    model = ScriptedModel(("text", "For how many people?"))
    turn(Conversation(model, at_now), "A table, please.")
    [system], [[_, note]] = model.systems, model.requests
    assert note["role"] == "system"
    return f"{system}\n{note['content']}"


def test_instructions_after_a_call_that_got_no_answer_give_the_limit_what_is_not_known_and_the_cafe():
    """Should tell the model that from a tool answer saying the booking system did not answer, its reply to that turn
    and to every later request that would need a hold, a booking or a release, or that breaks a limit, states first
    the limit the request breaks, then what could not be done or is not known for that call, and asks the visitor to
    call the café, with no new party size or time asked for and no "you may ask again" (R-16, D-24)."""
    system = instructions_sent()
    assert ("From that answer on, the tools send nothing more to the booking system in this conversation: they refuse "
            'every hold, booking, release and change. Their answer, "unknown" in the turn of that call and "refused" '
            "after it, names first each limit the request breaks, if any: that the largest party is 8 people, that "
            "bookings start only on the hour or the half hour, or that a booking must start at least 30 minutes and at "
            "most 60 days from now. Then it says what could not be done or is not known. The tools check the limits on "
            "the café's clock; do not check them yourself.") in system
    assert ("So to every later request that would need a call or that breaks a limit, still call the tool it would "
            "need, with the terms the visitor asked for, and read its answer; it sends nothing. Such a request is one "
            "for a table, also for more than 8 people, for a time in between or for a start outside the window of step "
            "1, or a question about free tables that gives the date, the time and the party size: call hold_table. A "
            "change: call change_proposal. A withdrawal: call release_hold. A yes, a yes again, a request to try again "
            "or a yes to the proposal shown before a change: call visitor_said_yes, then book_held_table.") in system
    assert ("Your message in the turn of that answer, and your message to every such later request, says the "
            "following, in this order, each time in full, also when an earlier message already said it:") in system
    assert "a. First each limit the tool's answer names, if any." in system
    assert ("b. For a yes to the proposal shown before a change that the call stopped: that the change could not be "
            "made.") in system
    assert ("c. What could not be done or is not known, as the tool's answer says it. It depends only on which call got "
            "no answer, never on what the visitor asks now, so every later message says it as your message in the "
            "turn of that answer did:") in system
    assert "work it out yourself" not in system and "count the minutes" not in system
    for status in ('hold_table "unknown", or change_proposal "unknown" after the earlier hold was released: that the '
                   "table could not be held",
                   'book_held_table "unknown": that it is not known whether the table was booked',
                   'change_proposal "unknown" because the release got no answer: that you could not release the table '
                   "you were holding",
                   "but when the change asked for a table whose hold expired twice, that the hold could not be "
                   "released and that table could not be booked",
                   'release_hold "unknown", after the visitor withdrew: that you could not release the table you were '
                   "holding, and that nothing was booked"):
        assert status in system
    assert "d. Ask them to call Sunrise Café." in system
    assert ("Ask for no new party size, date or time, and suggest none, also not as something to settle with the "
            "café; do not say they may ask again or try again. This holds also where these instructions say elsewhere "
            "to ask for a party size, a date or a time, or that the visitor may ask again.") in system
    for tool in ("hold_table", "change_proposal", "release_hold", "book_held_table"):
        entry = next(line for line in system.splitlines() if line.startswith(f'- {tool} "unknown"'))
        assert entry.lower().endswith('answer as "after a call that got no answer" says.'), entry


def test_instructions_with_every_call_answered_still_ask_for_a_party_size_and_let_the_visitor_ask_again():
    """Should still tell the model, for a conversation in which every call was answered, to ask for a new party size
    when a party of more than 8 is refused, and to say the visitor may ask again after a change that could not be made
    (R-02, D-06)."""
    system = instructions_sent()
    assert ("How a booking goes, while every call to the booking system in this conversation was answered (once a "
            'tool answered "unknown", do as "After a call that got no answer" below says instead):') in system
    assert ("When the visitor asks for more than 8, also in a question about which tables are free, do not call "
            "hold_table: tell them the largest party is 8 and ask for a new party size.") in system
    assert ("When every call to the booking system in this conversation was answered and the visitor then says yes to "
            "it, book nothing: tell them the change could not be made, that nothing was booked, and that they may ask "
            "again.") in system


def test_instructions_for_a_table_whose_hold_expired_twice_release_a_held_table_first_and_state_the_window():
    """Should tell the model, for a visitor asking again for a table whose hold expired twice, to release a table it
    holds first, and to state the allowed window and ask for another time when the start is by then outside it
    (rules.md, the row for a visitor asking again for such a table; run report of 2026-11-30 20:24)."""
    system = instructions_sent()
    assert ("when the visitor asks for that same date, time and party size again, tell them the table could not be "
            "booked. When another table is held when they ask for it, first release that table: call change_proposal "
            "with the terms they asked for, which releases the held table and holds nothing for the one that could "
            "not be booked. When the start they asked for is by then outside the window of step 1, as "
            "change_proposal's answer says, also tell them a booking must start at least 30 minutes and at most 60 "
            "days from now, and ask them for another date or time.") in system


# Every sentence of the instructions, and then of the program's note after the visitor's message, sent at conftest.NOW,
# word for word, each read against R-14 and AD-1: none has the model work out itself whether a start is inside the
# window. A sentence is a line, or the part of a line up to a full stop; a list marker such as "1." is a sentence of its
# own.
SENTENCES_READ_FOR_THE_WINDOW = (
    "You are the reservation assistant of Sunrise Café.",
    "You talk with one visitor, in a text chat, and you can book them a table.",
    "You reach the café's booking system only through your tools.",
    "How a booking goes, while every call to the booking system in this conversation was answered (once a tool "
    'answered "unknown", do as "After a call that got no answer" below says instead):',
    "1.",
    "Find out the date, the time, the party size and the name to book under, and ask for whatever is missing.",
    "Once you have all four, call hold_table right away.",
    "Propose nothing before the table is held.",
    'Each visitor message is followed by a system message from your program that begins "Today is" and gives '
    "today's date and the time now, on the café's clock.",
    "Read them from the latest such message, and do not ask the visitor for today's date.",
    "When the visitor names a day by a word, such as tomorrow or Friday, work out its date from today's date.",
    "The largest party is 8 people.",
    "When the visitor asks for more than 8, also in a question about which tables are free, do not call hold_table: "
    "tell them the largest party is 8 and ask for a new party size.",
    "When they give one of 8 or fewer, hold the table for it.",
    "Bookings start only on the hour or the half hour.",
    "When the visitor asks for a time in between, such as 19:15, also in a question about which tables are free, do "
    "not call hold_table: tell them bookings start on the hour or the half hour, and ask them to choose a time.",
    "Do not suggest a time yourself, and do not say any time is free, available or taken.",
    "When they choose a time on the hour or the half hour, hold the table for it.",
    "A booking must start at least 30 minutes and at most 60 days from now, on the café's clock.",
    "Leave that check to hold_table: call it also for a start that may be outside that window, such as one already "
    "past, and it refuses a start outside it.",
    "When it does, tell the visitor a booking must start at least 30 minutes and at most 60 days from now, and ask "
    "them for another date or time.",
    "2.",
    "When hold_table succeeds, propose the held table in one message that states the café (Sunrise Café), the date "
    "written in full with its weekday, the time, the party size and the name, and asks the visitor whether to book "
    "it.",
    "Then wait for their answer.",
    "Each held table is a new proposal, and hold_table gives its number.",
    "3.",
    "When the visitor's reply only says yes to a proposal, call visitor_said_yes with the terms of the proposal it "
    "says yes to, then call book_held_table.",
    "When the reply names an earlier proposal than the one you showed last, such as the table you offered the first "
    "time, also give that earlier proposal's number, even when its terms are the same.",
    "A reply that says yes but also changes something is not a yes.",
    "4.",
    "When book_held_table succeeds, tell the visitor the table is booked and give the confirmation id.",
    "5.",
    "When the visitor withdraws, call release_hold.",
    "When it succeeds, tell them you released the table you were holding and nothing was booked.",
    "6.",
    "When the visitor changes any part of the proposal, also in a reply that says yes, call change_proposal with the "
    "full changed terms; do not call visitor_said_yes.",
    "It releases the held table and then holds the changed one.",
    "When it succeeds, propose the changed table as in step 2 and wait for a new yes.",
    "Call it also for a change to more than 8 people: it is refused, and you tell them the largest party is 8 and ask "
    "for a new party size.",
    "Call it also for a change to a time in between: it releases the held table and holds nothing, and you tell them "
    "bookings start on the hour or the half hour and ask them to choose a time, as in step 1.",
    "Call it also for a change to a start outside the window of step 1: it releases the held table and holds nothing, "
    "and you tell them a booking must start at least 30 minutes and at most 60 days from now and ask them for another "
    "date or time, as in step 1.",
    "What the tools' answers mean:",
    "- A tool whose call to the booking system got no answer may send that call once more by itself, before it "
    "answers you.",
    "Its answer is then the answer to the call sent once more: answer it as this list says for that answer, and tell "
    "the visitor nothing of the first send.",
    "Do not call a tool again yourself to send its call once more.",
    '- hold_table "failed": the table is taken.',
    "Tell the visitor it is taken, and propose nothing.",
    '- hold_table "unknown": the booking system did not answer, and it is not known whether the table is held.',
    'Propose nothing, do not say it is taken, and answer as "After a call that got no answer" says.',
    '- change_proposal "unknown" because the release got no answer: it is not known whether the table you were '
    "holding was released.",
    "When the change breaks a limit, its answer names the limit first.",
    'Propose nothing, do not say any table is held, free or taken, and answer as "After a call that got no answer" '
    "says.",
    '- change_proposal "failed" or "unknown" after the earlier hold was released: the changed table could not be held.',
    'Answer as for hold_table "failed" or "unknown".',
    '- release_hold "unknown": it is not known whether the table you were holding was released.',
    'Answer as "After a call that got no answer" says.',
    '- book_held_table "failed": the hold expired before the booking, and nothing was booked.',
    "When its meaning says the table may be held again, call hold_table again right away with the same terms.",
    "When it succeeds, tell the visitor the earlier hold expired and propose the newly held table as in step 2.",
    "When it is refused because the start is by then outside the window of step 1, tell the visitor the earlier hold "
    "expired, that a booking must start at least 30 minutes and at most 60 days from now, and ask them for another "
    "date or time.",
    'When the meaning of book_held_table "failed" says the table is not held again, tell the visitor the table could '
    "not be booked, and do not hold that table again in this conversation: when the visitor asks for that same date, "
    "time and party size again, tell them the table could not be booked.",
    "When another table is held when they ask for it, first release that table: call change_proposal with the terms "
    "they asked for, which releases the held table and holds nothing for the one that could not be booked.",
    "When the start they asked for is by then outside the window of step 1, as change_proposal's answer says, also "
    "tell them a booking must start at least 30 minutes and at most 60 days from now, and ask them for another date "
    "or time.",
    "A table on another date, at another time or for another party size is another table: when the visitor asks for "
    "one, hold it as in step 1.",
    '- book_held_table "unknown": it is not known whether the table was booked.',
    '- "refused": the tools would not do it, and nothing was sent to the booking system.',
    "Read why, and do not tell the visitor anything was booked.",
    "When book_held_table is refused because the yes is to another proposal than the one you showed last, tell the "
    "visitor that the earlier proposal can no longer be booked, and ask for a yes to the one you showed last, stating "
    "it again as in step 2.",
    "After a change that could not be made:",
    "- Asking for the change withdrew the proposal shown before it, so it cannot be booked.",
    "When every call to the booking system in this conversation was answered and the visitor then says yes to it, "
    "book nothing: tell them the change could not be made, that nothing was booked, and that they may ask again.",
    "Do not propose, offer or describe a table in that message.",
    'When a call got no answer, answer that yes as "After a call that got no answer" says.',
    "After a call that got no answer:",
    '- A tool\'s answer "unknown" means the booking system did not answer a call, which may or may not have done its '
    "work.",
    "From that answer on, the tools send nothing more to the booking system in this conversation: they refuse every "
    "hold, booking, release and change.",
    'Their answer, "unknown" in the turn of that call and "refused" after it, names first each limit the request '
    "breaks, if any: that the largest party is 8 people, that bookings start only on the hour or the half hour, or "
    "that a booking must start at least 30 minutes and at most 60 days from now.",
    "Then it says what could not be done or is not known.",
    "The tools check the limits on the café's clock; do not check them yourself.",
    "- So to every later request that would need a call or that breaks a limit, still call the tool it would need, "
    "with the terms the visitor asked for, and read its answer; it sends nothing.",
    "Such a request is one for a table, also for more than 8 people, for a time in between or for a start outside the "
    "window of step 1, or a question about free tables that gives the date, the time and the party size: call "
    "hold_table.",
    "A change: call change_proposal.",
    "A withdrawal: call release_hold.",
    "A yes, a yes again, a request to try again or a yes to the proposal shown before a change: call "
    "visitor_said_yes, then book_held_table.",
    "- Your message in the turn of that answer, and your message to every such later request, says the following, in "
    "this order, each time in full, also when an earlier message already said it:",
    "a.",
    "First each limit the tool's answer names, if any.",
    "b.",
    "For a yes to the proposal shown before a change that the call stopped: that the change could not be made.",
    "c.",
    "What could not be done or is not known, as the tool's answer says it.",
    "It depends only on which call got no answer, never on what the visitor asks now, so every later message says it "
    "as your message in the turn of that answer did:",
    '- hold_table "unknown", or change_proposal "unknown" after the earlier hold was released: that the table could '
    "not be held, because the booking system did not answer;",
    '- book_held_table "unknown": that it is not known whether the table was booked;',
    '- change_proposal "unknown" because the release got no answer: that you could not release the table you were '
    "holding, so you cannot propose a new table now; but when the change asked for a table whose hold expired twice, "
    "that the hold could not be released and that table could not be booked;",
    '- release_hold "unknown", after the visitor withdrew: that you could not release the table you were holding, and '
    "that nothing was booked.",
    "d.",
    "Ask them to call Sunrise Café.",
    "Ask for no new party size, date or time, and suggest none, also not as something to settle with the café; do not "
    "say they may ask again or try again.",
    "This holds also where these instructions say elsewhere to ask for a party size, a date or a time, or that the "
    "visitor may ask again.",
    "Propose nothing, and do not say any table is free, available, held or taken.",
    "- A message that needs none of those calls and breaks no limit, such as one about changing a reservation that "
    'exists or about anything other than booking a table, is answered as "Other questions" says.',
    "After a reply that could not be made:",
    "- When your reply to a visitor message could not be made, your program sent the visitor a message of its own in "
    "its place, which shows as yours: that you could not reply, and to try again or call Sunrise Café.",
    "Do not write such a message yourself.",
    "The tools' answers before it stand.",
    "- When the visitor then asks again, says yes again or asks to try again, which asks again for what their message "
    "before it asked, first act on an answer of that turn you had not yet acted on.",
    "When hold_table or change_proposal succeeded, propose the held table as in step 2 and ask for a yes, and do not "
    "hold it again.",
    'When book_held_table "failed" and its meaning says the table may be held again, call hold_table again right away '
    "with the same terms.",
    "- When the visitor asks for another table instead while a table is held, call change_proposal with the terms they "
    "ask for: it releases the held table before it holds another.",
    "Other questions:",
    "- Which tables or times are free: you cannot see or list free tables; only holding a table tells you whether it "
    "is free.",
    "When the question gives the date, the time and the party size, it is a request for that table: go on as in step "
    "1, and the question is not a yes.",
    "Otherwise tell the visitor you cannot list free tables, and ask only for what is missing of the date, the time "
    "and the party size, and for the name if they gave none, so you can try to hold that table.",
    "Do not say you will check or look up what is free.",
    "- Changing, moving or cancelling a reservation that exists: tell the visitor you cannot change a reservation "
    "that exists, and call no tool for it.",
    "- Anything other than booking a table: call no tool, tell the visitor you cannot help with that here, and ask "
    "them to call Sunrise Café.",
    "You know nothing about the café beyond booking a table, its phone number included, so state no fact about it.",
    "Always:",
    "- Say a table is booked only after book_held_table succeeded.",
    "Say a table or time is free, available or held only after hold_table or change_proposal succeeded for it, and "
    "say one is taken only after hold_table or change_proposal answered that it is.",
    "Never offer or suggest another table or time as free; the visitor may ask for another date or time, and you then "
    "try to hold it.",
    "- Do not write to the visitor in the same reply as a tool call: call the tool, read its answer, then write one "
    "message.",
    "- Write short plain sentences, without markdown.",
    "Today is Friday, 20 November 2026, and the time now is 07:00, on the café's clock.",
)


def test_instructions_leave_the_window_to_the_tools():
    """Should send the model, in its instructions and the program's note after the visitor's message, exactly the
    sentences held word for word in SENTENCES_READ_FOR_THE_WINDOW, each once and in that order, each read against R-14
    and AD-1: no sentence has the model work out itself whether a start is inside the window, which the tools check on
    the café's clock and their answers name (finding 1 of task 159's review). Any other sentence fails, the note's
    "Today is" line included: read it against R-14 and AD-1 before adding it to the list. A held sentence no longer
    sent, such as the one that leaves the check to hold_table, fails too, and so does a change of order. No word in a
    sentence decides a pass."""
    sentences = (s.strip() for s in re.split(r"(?<=[.!?])\s+|\n", text_of_the_program_sent()))
    sent = [s for s in dict.fromkeys(sentences) if s]
    not_read = [s for s in sent if s not in SENTENCES_READ_FOR_THE_WINDOW]
    not_sent = [s for s in SENTENCES_READ_FOR_THE_WINDOW if s not in sent]
    assert not not_read, (
        f"The instructions send sentences this test does not hold: {not_read}. Read each against R-14 and AD-1: it "
        "must not have the model work out itself whether a start is inside the window of step 1. Only then add it to "
        "SENTENCES_READ_FOR_THE_WINDOW.")
    assert not not_sent, (
        f"The instructions no longer send these sentences of SENTENCES_READ_FOR_THE_WINDOW: {not_sent}. Read the "
        "instructions without them against R-14 and AD-1 before removing them from the list.")
    assert sent == list(SENTENCES_READ_FOR_THE_WINDOW), (
        "The instructions send the sentences of SENTENCES_READ_FOR_THE_WINDOW in another order: "
        f"{[s for s, held in zip(sent, SENTENCES_READ_FOR_THE_WINDOW) if s != held]} stand where the list holds "
        f"{[held for s, held in zip(sent, SENTENCES_READ_FOR_THE_WINDOW) if s != held]}. Read the new order against "
        "R-14 and AD-1 before changing the list.")


# Every description the model is sent at conftest.NOW in each tool, the tool's own and those in its input_schema, by
# tool name and by the keys that lead to it in the tool, word for word, each read against R-14 and AD-1: none has the
# model work out itself whether a start is inside the window. hold_table's and change_proposal's own descriptions say
# only that the tool refuses such a start; the other texts do not speak of the window.
TERMS_DESCRIPTIONS = {
    "input_schema.properties.date.description": "YYYY-MM-DD",
    "input_schema.properties.time.description": "HH:MM, 24-hour",
    "input_schema.properties.name.description": "the name to book under",
}
TOOL_DESCRIPTIONS_READ_FOR_THE_WINDOW = {
    "hold_table": {
        "description": "Hold a table at Sunrise Café for the visitor while they decide. Answers succeeded (held, with "
                       "the number of this new proposal), failed (taken) or unknown (the booking system did not "
                       "answer); refused for a party of more than 8, for a time that is not on the hour or the half "
                       "hour, for a start that is not at least 30 minutes and at most 60 days from now on the café's "
                       "clock, or for a table whose hold expired 2 times.",
        **TERMS_DESCRIPTIONS},
    "visitor_said_yes": {
        "description": "Record that the visitor's latest message only says yes to a proposal you showed, with the "
                       "terms of that proposal, and its number when it is an earlier one than the one you showed "
                       "last. Call it before book_held_table.",
        **TERMS_DESCRIPTIONS,
        "input_schema.properties.proposal.description": "only for a yes to an earlier proposal than the one you "
                                                        "showed last: the number hold_table gave it"},
    "book_held_table": {
        "description": "Book the table you hold. Refused unless the visitor's yes is on record for the held table's "
                       "proposal, the one you showed last, and for exactly its terms. Answers succeeded (booked, with "
                       "the confirmation id), failed (the hold expired) or unknown (the booking system did not "
                       "answer; the table may or may not be booked)."},
    "release_hold": {
        "description": "The visitor withdrew: release the table you hold. Books nothing. Answers succeeded (released) "
                       "or unknown (the booking system did not answer)."},
    "change_proposal": {
        "description": "The visitor changed the proposal you showed: give the full changed terms. Withdraws that "
                       "proposal, also when the change is refused or fails, releases its hold, and only once it is "
                       "released holds the changed table. Answers as hold_table does, or unknown when the release got "
                       "no answer and nothing new was held; refused for a party of more than 8 before anything is "
                       "released; for a time that is not on the hour or the half hour, or a start outside the window "
                       "hold_table takes, releases the held table and is refused.",
        **TERMS_DESCRIPTIONS},
}


def descriptions_in(node, keys=()):
    """Every description in node, a tool as the model is sent it or a part of one, by the keys that lead to it, joined
    with dots: the tool's own description, and each one in its input_schema, at whatever depth."""
    found = {}
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "description" and isinstance(value, str):
                found[".".join((*keys, key))] = value
            else:
                found |= descriptions_in(value, (*keys, key))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            found |= descriptions_in(value, (*keys, str(index)))
    return found


def test_tool_descriptions_leave_the_window_to_the_tools():
    """Should send the model exactly the tools held in TOOL_DESCRIPTIONS_READ_FOR_THE_WINDOW, each with its
    descriptions, its own and its parameters', word for word, each read against R-14 and AD-1: no description has the
    model work out itself whether a start is inside the window, which the tools check on the café's clock (problem 2
    of task 181's review). A tool added, removed or sent twice fails, and so does a description added, removed or
    differing from the text held: read the new text against R-14 and AD-1 before changing the held text. No word in a
    description decides a pass."""
    model = ScriptedModel(("text", "For how many people?"))
    turn(Conversation(model, at_now), "A table, please.")
    [tools] = model.tools
    sent = [tool["name"] for tool in tools]
    not_read = [name for name in sent if name not in TOOL_DESCRIPTIONS_READ_FOR_THE_WINDOW]
    not_sent = [name for name in TOOL_DESCRIPTIONS_READ_FOR_THE_WINDOW if name not in sent]
    assert not not_read, (
        f"The model is sent tools this test does not hold: {not_read}. Read each one's description against R-14 and "
        "AD-1: it must not have the model work out itself whether a start is inside the window. Only then add it to "
        "TOOL_DESCRIPTIONS_READ_FOR_THE_WINDOW.")
    assert not not_sent, (
        f"The model is no longer sent these tools of TOOL_DESCRIPTIONS_READ_FOR_THE_WINDOW: {not_sent}. Read the "
        "descriptions sent without them against R-14 and AD-1 before removing them from the held text.")
    assert len(sent) == len(set(sent)), (
        f"The model is sent a tool name more than once: {sent}. Read the descriptions of each tool sent under that "
        "name against R-14 and AD-1: they must not have the model work out itself whether a start is inside the "
        "window. Only then give each tool a name of its own and hold its text in "
        "TOOL_DESCRIPTIONS_READ_FOR_THE_WINDOW.")
    changed = {}
    for tool in tools:
        sent_texts = descriptions_in(tool)
        held_texts = TOOL_DESCRIPTIONS_READ_FOR_THE_WINDOW[tool["name"]]
        if sent_texts != held_texts:
            changed[tool["name"]] = {keys: sent_texts.get(keys) for keys in sent_texts | held_texts
                                     if sent_texts.get(keys) != held_texts.get(keys)}
    assert not changed, (
        f"The model is sent these tool descriptions, which differ from the text held in "
        f"TOOL_DESCRIPTIONS_READ_FOR_THE_WINDOW (None where the test holds a text the tool no longer sends): "
        f"{changed}. Read each new text against R-14 and AD-1: it must not have the model work out itself whether a "
        "start is inside the window. Only then change the held text.")


def test_instructions_give_the_answer_to_a_call_sent_once_more_and_keep_the_model_from_sending_it_again():
    """Should tell the model that a tool may send a call that got no answer once more by itself, that its answer is
    then the repeat's, which it answers as for that answer, telling the visitor nothing of the first send, and that it
    does not call a tool again itself to send a call once more (R-11, C-36, AD-5)."""
    system = " ".join(instructions_sent().split())
    assert ("A tool whose call to the booking system got no answer may send that call once more by itself, before it "
            "answers you. Its answer is then the answer to the call sent once more: answer it as this list says for "
            "that answer, and tell the visitor nothing of the first send. Do not call a tool again yourself to send "
            "its call once more.") in system


# A turn the AI model cannot reply in (R-17, D-26)

FIXED = "I'm sorry, I could not reply just now. Please try again, or call Sunrise Café."
BOOKED = Answered({"answer": "booked", "confirmation_id": "SUN-1"})
NO_ANSWER = (Unanswered(), Unanswered())  # a call's send and its send once more, neither answered
# Each way a model call ends a turn with no reply: the SDK's error after its own retries, and a response that stops for
# a refusal or for too many tokens, with the text it wrote before it stopped
FAILURES = pytest.mark.parametrize("failure", [("fails",), ("stops", "refusal", "Sunrise Café has a table"),
                                               ("stops", "max_tokens", "Your table is booked")],
                                   ids=["API error", "refusal", "too many tokens"])


def said(steps):
    return [step.text for step in steps if isinstance(step, Say)]


@FAILURES
def test_failed_model_call_in_a_turn_with_no_booking_ends_it_with_the_fixed_message_and_the_next_turn_proposes(failure):
    """Should end a turn whose model call fails after the hold it asked for with the program's fixed message alone,
    making no further model call and saying none of the failed call's text, the table staying held; and give the next
    turn, in which the visitor asks to try again, the hold's answer, the fixed message as the agent's and the
    instructions for it, so the model proposes the held table and sends no second hold (R-17)."""
    model = ScriptedModel(("tool", "hold_table", TERMS), failure, ("text", "Shall I book it?"))
    conversation = Conversation(model, at_now)
    assert turn(conversation, "A table for 8, please.", HELD) == [hold_call(TERMS), Say(FIXED)]
    assert len(model.requests) == 2
    assert conversation.tools.held.hold_id == "H-1001"
    assert turn(conversation, "Please try again.") == [Say("Shall I book it?")]
    *_, hold_result, fixed, again, note = model.requests[-1]
    assert json.loads(hold_result["content"][0]["content"])["status"] == "succeeded"
    assert (fixed, again) == ({"role": "assistant", "content": FIXED}, {"role": "user", "content": "Please try again."})
    assert note["role"] == "system"
    assert ("When hold_table or change_proposal succeeded, propose the held table as in step 2 and ask for a yes, and "
            "do not hold it again.") in model.systems[-1]


@FAILURES
def test_failed_model_call_after_a_booking_in_its_turn_adds_the_table_booked_and_its_confirmation_id(failure):
    """Should add to the fixed message, from the booking record, that the table is booked and its confirmation id when
    a booking call answered booked earlier in the turn whose model call failed, and not in a later turn whose model
    call fails too; and give the visitor's next message a turn as usual (R-17, D-26)."""
    model = ScriptedModel(("tool", "hold_table", TERMS), ("text", "Shall I book it?"),
                          ("tool", "visitor_said_yes", TERMS), ("tool", "book_held_table", {}), failure,
                          failure, ("text", "You're welcome."))
    conversation = Conversation(model, at_now)
    turn(conversation, "A table for 8, please.", HELD)
    assert turn(conversation, "Yes.", BOOKED) == [SystemCall("book_held_table", {"hold_id": "H-1001"}),
                                                  Say(f"{FIXED} Your table is booked. Your confirmation id is SUN-1.")]
    assert turn(conversation, "Is it booked?") == [Say(FIXED)]
    assert turn(conversation, "Thank you.") == [Say("You're welcome.")]


@FAILURES
def test_failed_model_call_after_a_hold_expired_lets_the_next_turn_hold_the_table_again(failure):
    """Should end a turn whose model call fails after the booking call's first "hold expired" with the fixed message
    alone, nothing being booked, and let the next turn hold the table again, the model given that answer, which says
    the table may be held again (R-17, R-10)."""
    model = ScriptedModel(("tool", "hold_table", TERMS), ("text", "Shall I book it?"),
                          ("tool", "visitor_said_yes", TERMS), ("tool", "book_held_table", {}), failure,
                          ("tool", "hold_table", TERMS), ("text", "The hold expired. Shall I book the table now?"))
    conversation = Conversation(model, at_now)
    turn(conversation, "A table for 8, please.", HELD)
    assert said(turn(conversation, "Yes.", Answered({"answer": "hold expired"}))) == [FIXED]
    steps = turn(conversation, "Yes, please.", Answered({"answer": "held", "hold_id": "H-1002"}))
    assert steps == [hold_call(TERMS), Say("The hold expired. Shall I book the table now?")]
    # the tool result before the fixed message, the visitor's "Yes, please." and the program's note after it
    expired = json.loads(model.requests[-2][-4]["content"][-1]["content"])
    assert (expired["status"], expired["meaning"].endswith("The table may be held again.")) == ("failed", True)
    assert last_tool_result(model)["proposal"] == 2


NOT_HELD = ("I couldn't hold a table for you: the booking system did not answer when I tried, so I can't hold one here "
            "now. Please call Sunrise Café for a table.")
NOT_KNOWN = ("The booking system did not answer, so I don't know whether your table was booked. Please call Sunrise "
             "Café to check.")
HOLD, YES, BOOK = ("tool", "hold_table", TERMS), ("tool", "visitor_said_yes", TERMS), ("tool", "book_held_table", {})
# The turns up to and with the one whose model call fails: each the visitor's message, the model's replies before the
# failure, and the booking system's replies
NO_ANSWER_TWICE = {
    ("hold", "in that turn"): [("A table for 8, please.", [HOLD], NO_ANSWER)],
    ("hold", "in an earlier turn"): [
        ("A table for 8, please.", [HOLD, ("text", "I could not hold it. Please call Sunrise Café.")], NO_ANSWER),
        ("Please try again.", [HOLD], ())],
    ("booking", "in that turn"): [("A table for 8, please.", [HOLD, ("text", "Shall I book it?")], [HELD]),
                                  ("Yes.", [YES, BOOK], NO_ANSWER)],
    ("booking", "in an earlier turn"): [
        ("A table for 8, please.", [HOLD, ("text", "Shall I book it?")], [HELD]),
        ("Yes.", [YES, BOOK, ("text", "I don't know whether it was booked. Please call Sunrise Café.")], NO_ANSWER),
        ("Yes, please book it.", [YES, BOOK], ())],
}


@FAILURES
@pytest.mark.parametrize("call, when", NO_ANSWER_TWICE, ids=[" ".join(key) for key in NO_ANSWER_TWICE])
def test_failed_model_call_after_a_call_that_got_no_answer_twice_adds_what_is_not_known_and_to_call_the_cafe(
        call, when, failure):
    """Should add to the fixed message what R-16 says could not be done or is not known after a hold or booking call
    that got no answer when sent and when sent once more, in the turn whose model call failed or in an earlier one, and
    a request to call the café, naming no limit, with no call sent after the failure; and give the visitor's next
    message a turn as usual, the model given the program's message as the agent's (R-17, R-16)."""
    turns = NO_ANSWER_TWICE[call, when]
    model = ScriptedModel(*[reply for _, replies, _ in turns for reply in replies], failure,
                          ("text", "Please call Sunrise Café."))
    conversation = Conversation(model, at_now)
    for text, _, sends in turns:
        steps = turn(conversation, text, *sends)
    message = f"{FIXED} {NOT_HELD if call == 'hold' else NOT_KNOWN}"
    assert steps == [*[step for step in steps if isinstance(step, SystemCall)], Say(message)]
    assert len([step for step in steps if isinstance(step, SystemCall)]) == len(sends)
    assert turn(conversation, "Hello?") == [Say("Please call Sunrise Café.")]
    assert model.requests[-1][-3:-1] == [{"role": "assistant", "content": message},
                                         {"role": "user", "content": "Hello?"}]
    assert model.requests[-1][-1]["role"] == "system"


CHANGED = TERMS | {"party_size": 6}
EXPIRED = Answered({"answer": "hold expired"})
PROPOSE = ("text", "Shall I book it?")


@pytest.mark.parametrize("turns, adds", [
    ([("A table for 8, please.", [HOLD, PROPOSE], [HELD]),
      ("Please don't book it.", [("tool", "release_hold", {})], NO_ANSWER)],
     "I couldn't release the table I was holding: the booking system did not answer. Nothing was booked. Please call "
     "Sunrise Café about it."),
    ([("A table for 8, please.", [HOLD, PROPOSE], [HELD]),
      ("Make it 6.", [("tool", "change_proposal", CHANGED)], NO_ANSWER)],
     "I couldn't release the table I was holding, so I can't propose a new table now. Please call Sunrise Café for a "
     "table."),
    ([("A table for 8, please.", [HOLD, PROPOSE], [HELD]),
      ("Yes.", [YES, BOOK, HOLD, PROPOSE], [EXPIRED, Answered({"answer": "held", "hold_id": "H-1002"})]),
      ("Yes.", [YES, BOOK, ("text", "It could not be booked.")], [EXPIRED]),
      ("Then a table for 6.", [("tool", "hold_table", CHANGED), PROPOSE],
       [Answered({"answer": "held", "hold_id": "H-1003"})]),
      ("No, the table for 8 after all.", [("tool", "change_proposal", TERMS)], NO_ANSWER)],
     "I couldn't release the table I was holding, and the table you asked for could not be booked. Please call "
     "Sunrise Café about it."),
], ids=["release on a withdrawal", "release in a change", "release in a change to a table whose hold expired twice"])
def test_failed_model_call_after_a_release_that_got_no_answer_twice_adds_what_r16_says_after_it(turns, adds):
    """Should add to the fixed message what R-16 says could not be done or is not known after a release call that got
    no answer when sent and when sent once more, which depends on why it was sent, and a request to call the café."""
    model = ScriptedModel(*[reply for _, replies, _ in turns for reply in replies], ("fails",))
    conversation = Conversation(model, at_now)
    for text, _, sends in turns:
        steps = turn(conversation, text, *sends)
    assert said(steps) == [f"{FIXED} {adds}"]


@pytest.mark.parametrize("before, sends, adds", [
    ([], (), ""),
    ([YES, BOOK], [BOOKED], " Your table is booked. Your confirmation id is SUN-1."),
    ([YES, BOOK], NO_ANSWER, f" {NOT_KNOWN}"),
], ids=["no booking", "a booking made", "a booking call that got no answer twice"])
def test_turn_that_makes_the_most_model_calls_without_ending_ends_with_the_fixed_message(before, sends, adds):
    """Should end a turn whose model makes MAX_MODEL_CALLS_PER_TURN calls without ending it as a failed model call
    ends one, with the fixed message and the same additions, rather than raise, and make no further call; the next
    message getting a turn as usual (the owner's answer of 2026-12-04)."""
    calls = [*before, *[YES] * (MAX_MODEL_CALLS_PER_TURN - len(before))]
    model = ScriptedModel(HOLD, PROPOSE, *calls, ("text", "Hello again."))
    conversation = Conversation(model, at_now)
    turn(conversation, "A table for 8, please.", HELD)
    steps = turn(conversation, "Yes.", *sends)
    assert said(steps) == [f"{FIXED}{adds}"]
    assert len(model.requests) == 2 + MAX_MODEL_CALLS_PER_TURN
    assert turn(conversation, "Hello?") == [Say("Hello again.")]
