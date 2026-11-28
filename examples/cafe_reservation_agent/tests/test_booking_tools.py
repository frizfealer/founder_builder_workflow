"""The booking tools with no model: the booking record, the refusals, and the unknown outcome."""
from dataclasses import replace

import pytest

from cafe_agent.booking_tools import (BOOK, FAILED, HOLD, MAX_EXPIRIES, REFUSED, RELEASE, SUCCEEDED, UNKNOWN,
                                      Answered, BookingTools, SystemCall, Terms, Unanswered)

TERMS = Terms(date="2026-11-21", time="19:00", party_size=8, name="Dana Lee")
CHANGED = replace(TERMS, party_size=6)
HELD = Answered({"answer": "held", "hold_id": "H-1001"})
HELD_AGAIN = Answered({"answer": "held", "hold_id": "H-1002"})
BOOKED = Answered({"answer": "booked", "confirmation_id": "SUN-4821"})
RELEASED = Answered({"answer": "released"})
TAKEN = Answered({"answer": "taken"})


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


def test_hold_at_a_time_in_between_is_refused_and_on_the_hour_or_the_half_hour_is_sent():
    """Should refuse a hold for 19:15, sending nothing and holding nothing, and send holds for 19:00 and for 19:30 on
    to the booking system, since bookings start only on the hour or the half hour (C-16, R-13, AD-1)."""
    tools = BookingTools()
    tools.visitor_message()
    sent, refused = run(tools.hold(replace(TERMS, time="19:15")))
    assert (sent, refused.status) == ([], REFUSED)
    assert "on the hour or the half hour" in refused.meaning and "Nothing was sent" in refused.meaning
    assert (tools.held, tools.calls) == (None, [])
    for time in ("19:00", "19:30"):
        tools = BookingTools()
        tools.visitor_message()
        sent, held = run(tools.hold(replace(TERMS, time=time)), HELD)
        assert sent == [SystemCall(HOLD, {"date": "2026-11-21", "time": time, "party_size": 8, "name": "Dana Lee"})]
        assert (held.status, tools.held.terms.time) == (SUCCEEDED, time)


@pytest.mark.parametrize("time", ["19:45", "19:59"])
def test_hold_at_any_other_time_than_on_the_hour_or_the_half_hour_is_refused(time):
    """Should refuse a hold at a time in between, sending nothing (C-16)."""
    tools = BookingTools()
    tools.visitor_message()
    sent, refused = run(tools.hold(replace(TERMS, time=time)))
    assert (sent, refused.status, tools.held) == ([], REFUSED, None)


@pytest.mark.parametrize("time", ["7pm", "19:00:00"])
def test_hold_at_a_time_not_written_hh_mm_is_refused_as_not_hh_mm(time):
    """Should refuse a hold whose time is not written HH:MM, sending nothing, with a meaning that asks for the time
    written HH:MM and does not say the time is not on the hour or the half hour, which may be false: 7pm is 19:00."""
    tools = BookingTools()
    tools.visitor_message()
    sent, refused = run(tools.hold(replace(TERMS, time=time)))
    assert (sent, refused.status, tools.held) == ([], REFUSED, None)
    assert "HH:MM" in refused.meaning and "Nothing was sent" in refused.meaning
    assert "half hour" not in refused.meaning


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
    assert_refusal_after_unanswered_booking_does_not_say_nothing_was_booked(outcome)


def assert_refusal_after_unanswered_booking_does_not_say_nothing_was_booked(outcome):
    """The earlier booking call may have booked the table, so the refusal says only that this call sent nothing."""
    assert "This call sent nothing to the booking system." in outcome.meaning
    assert "nothing was booked" not in outcome.meaning.lower()
    assert "not known whether the table was booked" in outcome.meaning


def test_book_of_another_hold_after_an_unanswered_booking_is_refused():
    """Should refuse any booking call later in the conversation once one got no answer, even of a table held after
    the first was released, with a yes to its terms, sending nothing, since the first call may have booked the
    visitor a table (R-11)."""
    tools = held_tools()
    tools.visitor_message()
    tools.record_yes(TERMS)
    run(tools.book(), Unanswered())
    later = replace(TERMS, time="20:00")
    tools.visitor_message()
    run(tools.release(), RELEASED)
    _, held = run(tools.hold(later), HELD_AGAIN)
    assert (held.status, tools.held.hold_id) == (SUCCEEDED, "H-1002")
    tools.visitor_message()
    tools.record_yes(later)
    sent, outcome = run(tools.book())
    assert (sent, outcome.status) == ([], REFUSED)
    assert "never sent again" in outcome.meaning
    assert_refusal_after_unanswered_booking_does_not_say_nothing_was_booked(outcome)


def nothing_held(tools):
    tools.visitor_message()
    run(tools.release(), RELEASED)
    tools.visitor_message()
    tools.record_yes(TERMS)


def proposal_withdrawn(tools):
    tools.visitor_message()
    run(tools.change(replace(TERMS, party_size=9)))
    tools.visitor_message()
    tools.record_yes(TERMS)


def no_yes(tools):
    tools.visitor_message()


def yes_to_an_earlier_proposal(tools):
    expire(tools)
    run(tools.hold(TERMS), HELD_AGAIN)
    tools.visitor_message()
    tools.record_yes(TERMS, proposal=1)


def yes_to_other_terms(tools):
    tools.visitor_message()
    tools.record_yes(CHANGED)


@pytest.mark.parametrize("arrange, meaning", [
    (nothing_held, "No table is held, so there is nothing to book."),
    (proposal_withdrawn, "The proposal shown was withdrawn when the visitor asked to change it, so it books nothing "
                         "until a changed table is held and proposed."),
    (no_yes, "No yes from the visitor to the held proposal is on record."),
    (yes_to_an_earlier_proposal, "The yes on record is to proposal 1, not to proposal 2, the held table's and the "
                                 "last one made, so it books nothing."),
    (yes_to_other_terms, "The yes on record is for other terms than the held proposal's."),
], ids=lambda value: getattr(value, "__name__", None))
def test_every_other_booking_refusal_says_nothing_was_sent_and_nothing_was_booked(arrange, meaning):
    """Should keep the text of every booking refusal but the one after an unanswered booking call, each ending in
    that nothing was sent to the booking system and nothing was booked, since no booking call went unanswered."""
    tools = held_tools()
    arrange(tools)
    sent, outcome = run(tools.book())
    assert (sent, outcome.status) == ([], REFUSED)
    assert outcome.meaning == f"{meaning} Nothing was sent to the booking system and nothing was booked."


EXPIRED = Answered({"answer": "hold expired"})


def expire(tools):
    """The visitor says yes to the held proposal in a new message, and the booking call answers hold expired."""
    tools.visitor_message()
    tools.record_yes(TERMS)
    return run(tools.book(), EXPIRED)[1]


def test_hold_numbers_each_proposal_and_a_new_one_replaces_the_earlier():
    """Should give each held table the next proposal number, and keep only the last one as the held proposal."""
    tools = BookingTools()
    tools.visitor_message()
    _, first = run(tools.hold(TERMS), HELD)
    expire(tools)
    _, second = run(tools.hold(TERMS), HELD_AGAIN)
    assert (first.proposal, second.proposal) == (1, 2)
    assert (tools.held.proposal, tools.held.hold_id) == (2, "H-1002")


def test_hold_after_one_expiry_is_sent_and_a_third_after_two_expiries_is_refused():
    """Should send a hold of the table again after its hold expired once, and refuse a third hold of it after a
    second expiry, sending nothing and holding nothing (D4, R-10)."""
    tools = held_tools()
    once = expire(tools)
    assert (once.status, "may be held again" in once.meaning, "not held again" in once.meaning) == (FAILED, True, False)
    sent, again = run(tools.hold(TERMS), HELD_AGAIN)
    assert (sent, again.status) == ([SystemCall(HOLD, {"date": "2026-11-21", "time": "19:00", "party_size": 8,
                                                        "name": "Dana Lee"})], SUCCEEDED)
    twice = expire(tools)
    assert (twice.status, "not held again" in twice.meaning, "may be held again" in twice.meaning) == (FAILED, True,
                                                                                                    False)
    calls_before = list(tools.calls)
    sent, third = run(tools.hold(TERMS))
    assert (sent, third.status) == ([], REFUSED)
    assert f"expired {MAX_EXPIRIES} times" in third.meaning
    assert (tools.held, tools.calls) == (None, calls_before)


def test_hold_of_another_table_after_two_expiries_is_sent():
    """Should count expiries per table: after two expiries of one table's hold, a hold of other terms still goes
    to the booking system."""
    tools = held_tools()
    expire(tools)
    run(tools.hold(TERMS), HELD_AGAIN)
    expire(tools)
    later = replace(TERMS, time="20:00")
    sent, held = run(tools.hold(later), Answered({"answer": "held", "hold_id": "H-1003"}))
    assert (sent[0].args["time"], held.status, held.proposal) == ("20:00", SUCCEEDED, 3)


def test_hold_with_a_corrected_name_after_two_expiries_is_refused():
    """Should count expiries by the table, its date, time and party size, so a hold of the same table under a
    corrected name after two expiries is refused, sending nothing (D4, R-10)."""
    tools = held_tools()
    expire(tools)
    run(tools.hold(TERMS), HELD_AGAIN)
    expire(tools)
    sent, outcome = run(tools.hold(replace(TERMS, name="Dana Leigh")))
    assert (sent, outcome.status) == ([], REFUSED)


def test_book_on_a_yes_to_an_earlier_proposal_is_refused():
    """Should refuse a booking, sending nothing, when the visitor's yes after the table was held again is to the
    proposal shown before the hold expired, though its terms are the same (D-04, R-03)."""
    tools = held_tools()
    expire(tools)
    run(tools.hold(TERMS), HELD_AGAIN)
    tools.visitor_message()
    tools.record_yes(TERMS, proposal=1)
    sent, outcome = run(tools.book())
    assert (sent, outcome.status) == ([], REFUSED)
    assert "proposal 1" in outcome.meaning and "proposal 2" in outcome.meaning
    assert tools.held.proposal == 2


def test_book_on_a_yes_to_an_earlier_proposal_with_no_number_is_refused_on_its_other_terms():
    """Should take a yes that names no proposal as one to the last proposal, so a yes to an earlier proposal of other
    terms that the agent gives without its number is refused on the terms, sending nothing (AD-2, R-03)."""
    tools = held_tools()
    tools.visitor_message()
    later = replace(TERMS, time="20:00")
    run(tools.change(later), RELEASED, HELD_AGAIN)
    tools.visitor_message()
    tools.record_yes(TERMS)
    sent, outcome = run(tools.book())
    assert (tools.yes.proposal, sent, outcome.status) == (2, [], REFUSED)
    assert "other terms" in outcome.meaning


def test_book_on_a_yes_to_the_proposal_after_an_expiry_books_the_new_hold():
    """Should book the table held again, by its new hold id, on a yes to the new proposal, which is the one a
    yes that names no proposal is to."""
    tools = held_tools()
    expire(tools)
    run(tools.hold(TERMS), HELD_AGAIN)
    tools.visitor_message()
    tools.record_yes(TERMS)
    assert tools.yes.proposal == 2
    sent, outcome = run(tools.book(), BOOKED)
    assert sent == [SystemCall(BOOK, {"hold_id": "H-1002"})]
    assert (outcome.status, outcome.confirmation_id) == (SUCCEEDED, "SUN-4821")


def test_an_answer_the_tools_do_not_know_fails_fast():
    """Should raise on an answer the booking system is not known to give, rather than guess what it means."""
    with pytest.raises(ValueError):
        run(BookingTools().hold(TERMS), Answered({"answer": "maybe"}))


def test_hold_while_another_table_is_held_is_refused():
    """Should refuse a hold while a table is held, sending nothing and keeping the held table (D3, R-06)."""
    tools = held_tools()
    tools.visitor_message()
    sent, outcome = run(tools.hold(CHANGED))
    assert (sent, outcome.status) == ([], REFUSED)
    assert "already held" in outcome.meaning
    assert (tools.held.hold_id, tools.held.terms) == ("H-1001", TERMS)


def test_hold_after_an_unanswered_hold_is_refused():
    """Should refuse a hold after a hold call got no answer, sending nothing, since that call may have held a table
    (D2, R-06)."""
    tools = BookingTools()
    tools.visitor_message()
    run(tools.hold(TERMS), Unanswered())
    tools.visitor_message()
    sent, outcome = run(tools.hold(CHANGED))
    assert (sent, outcome.status) == ([], REFUSED)
    assert "may have held" in outcome.meaning


def test_release_sends_the_held_hold_and_books_nothing():
    """Should send one release call naming the held hold, hold nothing after a released answer, and refuse a booking
    after it, even on a yes to the released proposal's terms (R-07)."""
    tools = held_tools()
    tools.visitor_message()
    sent, outcome = run(tools.release(), RELEASED)
    assert sent == [SystemCall(RELEASE, {"hold_id": "H-1001"})]
    assert outcome.status == SUCCEEDED
    assert tools.held is None
    tools.visitor_message()
    tools.record_yes(TERMS)
    sent, refused = run(tools.book())
    assert (sent, refused.status) == ([], REFUSED)


def test_release_with_nothing_held_is_refused():
    """Should refuse a release, sending nothing, when no table is held."""
    tools = BookingTools()
    tools.visitor_message()
    sent, outcome = run(tools.release())
    assert (sent, outcome.status) == ([], REFUSED)


def test_unanswered_release_is_unknown_and_refuses_every_later_hold():
    """Should tell the agent an unanswered release is unknown, and refuse any hold after it, sending nothing, since
    the earlier table may still be held (D2, R-06)."""
    tools = held_tools()
    tools.visitor_message()
    _, outcome = run(tools.release(), Unanswered())
    assert outcome.status == UNKNOWN
    assert "not known whether the hold was released" in outcome.meaning
    for terms in (TERMS, CHANGED):
        sent, refused = run(tools.hold(terms))
        assert (sent, refused.status) == ([], REFUSED)
        assert "release call" in refused.meaning


def test_change_releases_the_old_hold_before_it_holds_the_changed_table():
    """Should send the release of the held hold, then the hold of the changed terms, and record the changed table as
    held (R-04, R-06)."""
    tools = held_tools()
    tools.visitor_message()
    sent, outcome = run(tools.change(CHANGED), RELEASED, HELD_AGAIN)
    assert sent == [SystemCall(RELEASE, {"hold_id": "H-1001"}),
                    SystemCall(HOLD, {"date": "2026-11-21", "time": "19:00", "party_size": 6, "name": "Dana Lee"})]
    assert outcome.status == SUCCEEDED
    assert (tools.held.hold_id, tools.held.terms) == ("H-1002", CHANGED)


def test_change_whose_release_is_unanswered_holds_nothing_new():
    """Should send only the release when it gets no answer, and tell the agent the change could not be made (R-06)."""
    tools = held_tools()
    tools.visitor_message()
    sent, outcome = run(tools.change(CHANGED), Unanswered())
    assert sent == [SystemCall(RELEASE, {"hold_id": "H-1001"})]
    assert outcome.status == UNKNOWN
    assert "change could not be made" in outcome.meaning


def test_change_to_more_than_8_is_refused_keeps_the_held_table_and_withdraws_its_proposal():
    """Should refuse a change to a party of 9 before releasing anything, sending nothing and keeping the table held
    (D5, R-02); yet asking for the change withdrew the proposal shown, so a yes to it in a later message books
    nothing (R-03), and the next change releases the held table before it holds the changed one (R-06)."""
    tools = held_tools()
    tools.visitor_message()  # "Yes, but make it 9 people."
    sent, outcome = run(tools.change(replace(TERMS, party_size=9)))
    assert (sent, outcome.status) == ([], REFUSED)
    assert "largest party is 8" in outcome.meaning
    assert "still held" in outcome.meaning and "withdrawn" in outcome.meaning
    assert (tools.held.hold_id, tools.held.terms) == ("H-1001", TERMS)
    tools.visitor_message()  # "Fine, then book the 8 you offered."
    tools.record_yes(TERMS)
    sent, refused = run(tools.book())
    assert (sent, refused.status) == ([], REFUSED)
    assert "withdrawn" in refused.meaning
    tools.visitor_message()  # "Make it 6, then."
    sent, changed = run(tools.change(CHANGED), RELEASED, HELD_AGAIN)
    assert sent == [SystemCall(RELEASE, {"hold_id": "H-1001"}),
                    SystemCall(HOLD, {"date": "2026-11-21", "time": "19:00", "party_size": 6, "name": "Dana Lee"})]
    assert (changed.status, tools.held.hold_id, tools.held.terms) == (SUCCEEDED, "H-1002", CHANGED)


@pytest.mark.parametrize("party_size", [6, 9], ids=["for 6", "for more than 8"])
def test_change_to_a_time_in_between_releases_the_held_table_and_holds_nothing(party_size):
    """Should release the held table on a change to 19:15, then send no hold and hold nothing, also for a party of
    more than 8: a visitor who asks for a time in between while a table is held lets go of it (C-20, D-12, R-13)."""
    tools = held_tools()
    tools.visitor_message()  # "Yes, but make it 19:15."
    sent, outcome = run(tools.change(replace(TERMS, time="19:15", party_size=party_size)), RELEASED)
    assert sent == [SystemCall(RELEASE, {"hold_id": "H-1001"})]
    assert outcome.status == REFUSED
    assert "released" in outcome.meaning and "change could not be made" in outcome.meaning
    assert tools.held is None


def test_hold_after_a_refused_change_makes_the_change():
    """Should take a hold of a new party size after a change to more than 8 was refused as that change asked again:
    refuse one for 10 keeping the table held, and for 6 release the withdrawn table's hold before holding the new one,
    since the prompt's step 1 asks the model to hold the table once the party is 8 or fewer (R-04, R-06)."""
    tools = held_tools()
    tools.visitor_message()  # "Make it 9 people."
    run(tools.change(replace(TERMS, party_size=9)))
    tools.visitor_message()  # "10, then."
    sent, refused = run(tools.hold(replace(TERMS, party_size=10)))
    assert (sent, refused.status) == ([], REFUSED)
    assert "still held" in refused.meaning and "withdrawn" in refused.meaning
    assert (tools.held.hold_id, tools.held.withdrawn) == ("H-1001", True)
    tools.visitor_message()  # "Fine, 6."
    sent, held = run(tools.hold(CHANGED), RELEASED, HELD_AGAIN)
    assert sent == [SystemCall(RELEASE, {"hold_id": "H-1001"}),
                    SystemCall(HOLD, {"date": "2026-11-21", "time": "19:00", "party_size": 6, "name": "Dana Lee"})]
    assert (held.status, tools.held.hold_id, tools.held.terms) == (SUCCEEDED, "H-1002", CHANGED)


def test_change_with_nothing_held_holds_the_changed_table():
    """Should send only the hold of the changed terms when no table is held, as after a change whose table was taken."""
    tools = BookingTools()
    tools.visitor_message()
    sent, outcome = run(tools.change(CHANGED), HELD)
    assert sent == [SystemCall(HOLD, {"date": "2026-11-21", "time": "19:00", "party_size": 6, "name": "Dana Lee"})]
    assert (outcome.status, tools.held.terms) == (SUCCEEDED, CHANGED)


def test_book_after_the_terms_changed_needs_a_new_yes_to_the_changed_terms():
    """Should refuse a booking after a change on the yes given before it, on a yes to the old terms, and on a yes to
    the changed terms given in the message that asked for the change; and book the changed table on a yes to its
    terms in a later message (D1, R-04)."""
    tools = held_tools()
    tools.visitor_message()
    tools.record_yes(TERMS)
    tools.visitor_message()  # "Yes, but please make it 6 people instead of 8."
    run(tools.change(CHANGED), RELEASED, HELD_AGAIN)
    for yes in (None, TERMS, CHANGED):
        if yes:
            tools.record_yes(yes)
        sent, outcome = run(tools.book())
        assert (sent, outcome.status) == ([], REFUSED), yes
    tools.visitor_message()
    tools.record_yes(CHANGED)
    sent, outcome = run(tools.book(), BOOKED)
    assert sent == [SystemCall(BOOK, {"hold_id": "H-1002"})]
    assert outcome.status == SUCCEEDED


@pytest.mark.parametrize("replies, status", [((Unanswered(),), UNKNOWN), ((RELEASED, TAKEN), FAILED),
                                             ((RELEASED, Unanswered()), UNKNOWN)],
                         ids=["release unanswered", "changed table taken", "changed hold unanswered"])
def test_book_on_the_proposal_a_failed_change_withdrew_is_refused(replies, status):
    """Should refuse a booking on a yes to the proposal shown before a change that failed, in each of the three ways
    the change can fail, sending nothing: asking for the change withdrew that proposal (R-03, D-06)."""
    tools = held_tools()
    tools.visitor_message()  # "Yes, but please make it 6 people instead of 8."
    _, changed = run(tools.change(CHANGED), *replies)
    assert changed.status == status
    tools.visitor_message()  # "Never mind the change, then. Yes, please book the table you offered me before."
    tools.record_yes(TERMS)
    sent, outcome = run(tools.book())
    assert (sent, outcome.status) == ([], REFUSED)
    assert "No table is held" in outcome.meaning
