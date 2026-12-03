"""The conversation agent with a scripted stand-in for the model: what reaches the model, and what reaches the
booking system. No API call."""
import json
import re
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import throwaway_store
from cafe_agent.booking_tools import Answered, SystemCall, Unanswered
from cafe_agent.conversation import Conversation, Say
from conftest import NOW

TERMS = {"date": "2026-11-21", "time": "19:00", "party_size": 8, "name": "Dana Lee"}
YES_TO_THE_FIRST = {"proposal": 1, **TERMS}


def at_now():
    """The clock of these tests: conftest.NOW, at which TERMS are inside the allowed window."""
    return NOW


class ScriptedModel:
    """Answers each Messages API call with the next scripted reply: ('text', str) or ('tool', name, input)."""

    def __init__(self, *replies):
        self.replies, self.requests, self.systems = list(replies), [], []

    def __call__(self, **request):
        self.requests.append(json.loads(json.dumps(request["messages"], default=vars)))
        self.systems.append(request["system"])
        kind, *rest = self.replies.pop(0)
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


def test_unanswered_hold_reaches_the_model_as_unknown():
    """Should tell the model an unanswered hold call is unknown, and pass on what the model then says."""
    model = ScriptedModel(("tool", "hold_table", TERMS), ("text", "I could not hold the table."))
    steps = turn(Conversation(model, at_now), "A table for 8, please.", Unanswered())
    assert steps == [SystemCall("hold_table", TERMS), Say("I could not hold the table.")]
    assert last_tool_result(model)["status"] == "unknown"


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
    assert steps == [SystemCall("release_hold", {"hold_id": "H-1001"}), SystemCall("hold_table", changed),
                     Say("Shall I book it for 6?")]
    assert last_tool_result(model)["status"] == "succeeded"


def test_booking_without_a_yes_reaches_no_booking_system():
    """Should refuse a model that books right after the hold, sending no booking call, and tell it so."""
    model = ScriptedModel(("tool", "hold_table", TERMS), ("tool", "visitor_said_yes", TERMS),
                          ("tool", "book_held_table", {}), ("text", "Shall I book it?"))
    steps = turn(Conversation(model, at_now), "A table for 8, please.", Answered({"answer": "held", "hold_id": "H-1001"}))
    assert steps == [SystemCall("hold_table", TERMS), Say("Shall I book it?")]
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
    assert steps[:2] == [SystemCall("book_held_table", {"hold_id": "H-1001"}), SystemCall("hold_table", TERMS)]
    assert last_tool_result(model)["proposal"] == 2
    steps = turn(conversation, "Yes, the table you offered me the first time.")
    assert steps == [Say("Please say yes to the table I offered last.")]
    assert last_tool_result(model)["status"] == "refused"
    assert "proposal 1" in last_tool_result(model)["meaning"]


def test_instructions_of_each_turn_give_todays_date_with_its_weekday_and_the_time_on_the_cafes_clock():
    """Should give the model, on each turn, today's date with its weekday and the time now, read from the clock in
    the café's time zone: at 00:25 UTC on Saturday 21 November it is Friday, 20 November 2026, 19:25 in New York, and
    five hours on it is Saturday there too (R-15, C-21, C-22)."""
    clock = throwaway_store.Clock(datetime(2026, 11, 21, 0, 25, tzinfo=timezone.utc))
    model = ScriptedModel(("text", "At what time?"), ("text", "For how many people?"))
    conversation = Conversation(model, clock)
    turn(conversation, "A table tomorrow, please.")
    clock.move_on(timedelta(hours=5))
    turn(conversation, "At 19:00.")
    first, second = model.systems
    assert first.endswith("\n\nToday is Friday, 20 November 2026, and the time now is 19:25, on the café's clock.")
    assert second.endswith("\n\nToday is Saturday, 21 November 2026, and the time now is 00:25, on the café's clock.")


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


# Words of a sentence about the allowed window, or the limits it is one of, in lower case
WINDOW_WORDS = ("window", "30 minutes", "60 days", "limit")
# Words that have the model work a start's place in the window out itself: from the time now, by counting, by
# checking or otherwise
WORKS_IT_OUT = ("work out", "work it out", "worked out", "count", "calculat", "comput", "time now", "yourself",
                "check", "determin", "verif", "decid")
# The instructions' own words that leave the check to the tools, in lower case
LEAVES_IT_TO_THE_TOOLS = ("leave that check to hold_table", "the tools check the limits", "do not check them yourself")


def test_instructions_leave_the_window_to_the_tools():
    """Should have no sentence of the instructions about the allowed window or the limits have the model work out
    itself whether a start is inside the window: the tools check it on the café's clock and their answers name it
    (R-14, AD-1; finding 1 of task 159's review). The sentences that say "check" or "yourself" say to leave it to the
    tools."""
    system = instructions_sent()
    # Split at full stops only, so a colon or semicolon does not part a window word from the verb it goes with
    sentences = re.split(r"(?<=[.!?])\s+", " ".join(system.lower().split()))
    about_the_window = [s for s in sentences if any(w in s for w in WINDOW_WORDS)]
    assert len(about_the_window) > 10
    for sentence in about_the_window:
        told = sentence
        for words in LEAVES_IT_TO_THE_TOOLS:
            told = told.replace(words, "")
        assert not [w for w in WORKS_IT_OUT if w in told], sentence


def test_instructions_give_the_answer_to_a_call_sent_once_more_and_keep_the_model_from_sending_it_again():
    """Should tell the model that a tool may send a call that got no answer once more by itself, that its answer is
    then the repeat's, which it answers as for that answer, telling the visitor nothing of the first send, and that it
    does not call a tool again itself to send a call once more (R-11, C-36, AD-5)."""
    system = " ".join(instructions_sent().split())
    assert ("A tool whose call to the booking system got no answer may send that call once more by itself, before it "
            "answers you. Its answer is then the answer to the call sent once more: answer it as this list says for "
            "that answer, and tell the visitor nothing of the first send. Do not call a tool again yourself to send "
            "its call once more.") in system
