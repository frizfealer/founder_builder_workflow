"""The booking tools with no model: the booking record, the refusals, and the unknown outcome."""
from dataclasses import replace

import pytest

from cafe_agent.booking_tools import (BOOK, FAILED, HOLD, REFUSED, SUCCEEDED, UNKNOWN, Answered, BookingTools,
                                      SystemCall, Terms, Unanswered)

TERMS = Terms(date="2026-11-21", time="19:00", party_size=8, name="Dana Lee")
HELD = Answered({"answer": "held", "hold_id": "H-1001"})
BOOKED = Answered({"answer": "booked", "confirmation_id": "SUN-4821"})


def run(gen, *replies):
    """Run one tool call: [the SystemCalls it sent], its Outcome. Each SystemCall gets the next reply."""
    sent, replies = [], list(replies)
    try:
        sent.append(next(gen))
        while True:
            sent.append(gen.send(replies.pop(0)))
    except StopIteration as done:
        assert not replies, "a reply was left over"
        return sent, done.value


def held_tools():
    """Tools that held TERMS during the visitor's first message."""
    tools = BookingTools()
    tools.visitor_message()
    run(tools.hold(TERMS), HELD)
    return tools


def test_hold_sends_the_terms_and_records_the_held_table():
    """Should send one hold call with the terms, and record the hold id and terms on a held answer."""
    tools = BookingTools()
    tools.visitor_message()
    sent, outcome = run(tools.hold(TERMS), HELD)
    assert sent == [SystemCall(HOLD, {"date": "2026-11-21", "time": "19:00", "party_size": 8, "name": "Dana Lee"})]
    assert outcome.status == SUCCEEDED
    assert (tools.held.hold_id, tools.held.terms) == ("H-1001", TERMS)
    assert [c.answer for c in tools.calls] == ["held"]


def test_hold_for_more_than_8_is_refused_and_for_8_is_sent():
    """Should refuse a hold for 9, sending nothing and holding nothing, and send a hold for 8 on to the booking
    system (D5, R-02)."""
    tools = BookingTools()
    tools.visitor_message()
    sent, refused = run(tools.hold(replace(TERMS, party_size=9)))
    assert (sent, refused.status) == ([], REFUSED)
    assert "largest party is 8" in refused.meaning
    assert (tools.held, tools.calls) == (None, [])
    sent, held = run(tools.hold(TERMS), HELD)
    assert sent == [SystemCall(HOLD, {"date": "2026-11-21", "time": "19:00", "party_size": 8, "name": "Dana Lee"})]
    assert (held.status, tools.held.terms) == (SUCCEEDED, TERMS)


def test_book_after_a_yes_to_the_held_terms_books_the_held_table():
    """Should send the booking call for the held hold, and pass on the confirmation id, after a yes to the held terms."""
    tools = held_tools()
    tools.visitor_message()
    tools.record_yes(TERMS)
    sent, outcome = run(tools.book(), BOOKED)
    assert sent == [SystemCall(BOOK, {"hold_id": "H-1001"})]
    assert (outcome.status, outcome.confirmation_id) == (SUCCEEDED, "SUN-4821")
    assert tools.held is None


def test_book_with_no_yes_on_record_is_refused():
    """Should refuse a booking, sending nothing, when no yes is on record."""
    tools = held_tools()
    tools.visitor_message()
    sent, outcome = run(tools.book())
    assert (sent, outcome.status) == ([], REFUSED)
    assert "No yes" in outcome.meaning
    assert tools.held is not None


@pytest.mark.parametrize("change", [{"date": "2026-11-22"}, {"time": "20:00"}, {"party_size": 6}, {"name": "Dan Lee"}])
def test_book_with_a_yes_to_other_terms_is_refused(change):
    """Should refuse a booking, sending nothing, when the yes on record names other terms than the held proposal's."""
    tools = held_tools()
    tools.visitor_message()
    tools.record_yes(replace(TERMS, **change))
    sent, outcome = run(tools.book())
    assert (sent, outcome.status) == ([], REFUSED)
    assert "other terms" in outcome.meaning


def test_book_with_a_yes_given_before_the_visitor_answered_the_proposal_is_refused():
    """Should refuse a booking on a yes recorded in the same visitor message as the hold, before the visitor could
    answer the proposal."""
    tools = held_tools()
    tools.record_yes(TERMS)
    sent, outcome = run(tools.book())
    assert (sent, outcome.status) == ([], REFUSED)
    assert "No yes" in outcome.meaning


def test_book_with_nothing_held_is_refused():
    """Should refuse a booking, sending nothing, when no table is held."""
    tools = BookingTools()
    tools.visitor_message()
    tools.record_yes(TERMS)
    sent, outcome = run(tools.book())
    assert (sent, outcome.status) == ([], REFUSED)


def test_unanswered_hold_is_unknown_apart_from_held_and_taken():
    """Should tell the agent an unanswered hold is unknown, neither held nor taken, and record the call as unanswered."""
    tools = BookingTools()
    tools.visitor_message()
    _, unknown = run(tools.hold(TERMS), Unanswered())
    _, taken = run(BookingTools().hold(TERMS), Answered({"answer": "taken"}))
    _, held = run(BookingTools().hold(TERMS), HELD)
    assert (unknown.status, taken.status, held.status) == (UNKNOWN, FAILED, SUCCEEDED)
    assert "not known" in unknown.meaning
    assert tools.held is None
    assert [c.answer for c in tools.calls] == [None]


def test_unanswered_booking_is_unknown_apart_from_booked_and_expired():
    """Should tell the agent an unanswered booking is unknown, neither booked nor not booked, with no confirmation id."""
    outcomes = []
    for reply in (Unanswered(), BOOKED, Answered({"answer": "hold expired"})):
        tools = held_tools()
        tools.visitor_message()
        tools.record_yes(TERMS)
        _, outcome = run(tools.book(), reply)
        outcomes.append(outcome)
    unknown, booked, expired = outcomes
    assert (unknown.status, booked.status, expired.status) == (UNKNOWN, SUCCEEDED, FAILED)
    assert unknown.confirmation_id is None
    assert "not known whether the table was booked" in unknown.meaning


def test_book_after_an_unanswered_booking_of_the_held_table_is_refused():
    """Should refuse a second booking of a hold whose booking call got no answer, sending nothing, since the first
    may have booked it (D2)."""
    tools = held_tools()
    tools.visitor_message()
    tools.record_yes(TERMS)
    run(tools.book(), Unanswered())
    sent, outcome = run(tools.book())
    assert (sent, outcome.status) == ([], REFUSED)
    assert "never sent again" in outcome.meaning


def test_book_of_another_hold_after_an_unanswered_booking_is_refused():
    """Should refuse any booking call later in the conversation once one got no answer, even of a table held after
    it with a yes to its terms, sending nothing, since the first call may have booked the visitor a table (R-11)."""
    tools = held_tools()
    tools.visitor_message()
    tools.record_yes(TERMS)
    run(tools.book(), Unanswered())
    later = replace(TERMS, time="20:00")
    run(tools.hold(later), Answered({"answer": "held", "hold_id": "H-1002"}))
    tools.visitor_message()
    tools.record_yes(later)
    sent, outcome = run(tools.book())
    assert (sent, outcome.status) == ([], REFUSED)
    assert "never sent again" in outcome.meaning


def test_an_answer_the_tools_do_not_know_fails_fast():
    """Should raise on an answer the booking system is not known to give, rather than guess what it means."""
    with pytest.raises(ValueError):
        run(BookingTools().hold(TERMS), Answered({"answer": "maybe"}))
