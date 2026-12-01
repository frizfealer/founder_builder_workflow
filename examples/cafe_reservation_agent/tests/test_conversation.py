"""The conversation agent with a scripted stand-in for the model: what reaches the model, and what reaches the
booking system. No API call."""
import json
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
    """Should tell the model an unanswered booking call is unknown, with no confirmation id."""
    model = ScriptedModel(("tool", "hold_table", TERMS), ("text", "Shall I book it?"),
                          ("tool", "visitor_said_yes", TERMS), ("tool", "book_held_table", {}),
                          ("text", "It is not known whether it was booked."))
    conversation = Conversation(model, at_now)
    turn(conversation, "A table for 8, please.", Answered({"answer": "held", "hold_id": "H-1001"}))
    steps = turn(conversation, "Yes.", Unanswered())
    assert steps[0] == SystemCall("book_held_table", {"hold_id": "H-1001"})
    assert last_tool_result(model) == {"status": "unknown",
                                       "meaning": "The booking system did not answer, so it is not known whether the "
                                                  "table was booked."}


def test_hold_for_more_than_8_reaches_no_booking_system():
    """Should refuse a model that holds a table for 9, sending no hold call, and tell it the largest party is 8."""
    model = ScriptedModel(("tool", "hold_table", TERMS | {"party_size": 9}),
                          ("text", "The largest party is 8. How many people should I book for?"))
    steps = turn(Conversation(model, at_now), "A table for 9, please.")
    assert steps == [Say("The largest party is 8. How many people should I book for?")]
    assert last_tool_result(model)["status"] == "refused"
    assert "largest party is 8" in last_tool_result(model)["meaning"]


HELD = Answered({"answer": "held", "hold_id": "H-1001"})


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
