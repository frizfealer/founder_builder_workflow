"""The booking tools with no model: the booking record, the refusals, and the unknown outcome, each call they send
answered by the café's booking system on the test's own store (architecture notes, AD-4). A failure a test needs comes
from a switch of throwaway_store.py, which only forces a failure: the test's clock moved on past a hold's 10 minutes,
so the booking system answers "hold expired", or a call whose answer is withheld. "Taken" comes from the café's tables,
held or booked for that sitting. Only test_an_answer_the_tools_do_not_know_fails_fast scripts its answer, "maybe",
which no booking system gives."""
import re
import uuid
from dataclasses import dataclass, replace
from datetime import timedelta
from unittest.mock import ANY

import pytest

import throwaway_store
from cafe_agent.booking_system import HOLD_LIFETIME
from cafe_agent.booking_tools import (BOOK, FAILED, HELD, HOLD, MAX_EXPIRIES, REFUSED, RELEASE, SUCCEEDED, UNKNOWN,
                                      Answered, BookingTools, SystemCall, Terms)
from test_booking_system import holds, reservations

TERMS = Terms(date="2026-11-21", time="19:00", party_size=8, name="Dana Lee")
CHANGED = replace(TERMS, party_size=6)
ASK_FOR_A_NEW_PARTY_SIZE = "ask for a new party size"  # how a refusal of a party over 8 asks for a smaller one

# What a call meets on its way to the booking system, one per call the tools send (Cafe.run)
ANSWERED = "answered"  # it reaches the booking system, and the booking system's answer comes back
EXPIRED = "expired"  # the clock first moves on by the hold's lifetime, so a booking answers "hold expired"
TAKEN = "taken"  # another visitor first holds and books every free table that seats the party for that sitting


@dataclass(frozen=True)
class Withheld:
    """The call's answer is withheld (throwaway_store.withhold): it reaches the booking system only when did_work."""
    did_work: bool


def unanswered_twice(did_work):
    """The switches of a hold, booking or release call whose first send and the send once more both get no answer
    (R-11), each one doing its work or not as did_work says."""
    return Withheld(did_work), Withheld(did_work)


def hold_call(terms):
    """The hold call of these terms as the tools send it, with whatever request key it carries: the tests of the key
    read it from the calls sent (C-39)."""
    return SystemCall(HOLD, {"date": terms.date, "time": terms.time, "party_size": terms.party_size, "name": terms.name,
                             "request_key": ANY})


def drive(gen, reply):
    """Run one tool call of the booking tools, gen, giving each SystemCall it sends reply(call), an Answered or an
    Unanswered: returns ([(each SystemCall, its reply)], the tool call's Outcome). Every runner of these tests runs
    the tools through it."""
    exchanged = []
    try:
        call = next(gen)
        while True:
            exchanged.append((call, reply(call)))
            call = gen.send(exchanged[-1][1])
    except StopIteration as done:
        return exchanged, done.value


class Cafe:
    """The café's booking system on the test's own store, with its clock."""

    def __init__(self, booking_system, clock):
        self.booking_system, self.clock = booking_system, clock

    def run(self, gen, *switches):
        """Run one tool call: [the SystemCalls it sent], its Outcome. Each SystemCall meets the next of switches on its
        way to the booking system; a call with no switch left, or a switch left over, fails the test."""
        switches = list(switches)

        def reply(call):
            assert switches, f"the tools sent {call}, for which the test gives no switch"
            return self._reply(call, switches.pop(0))

        exchanged, outcome = drive(gen, reply)
        assert not switches, "a switch was left over"
        return [call for call, _ in exchanged], outcome

    def _reply(self, call, switch):
        if isinstance(switch, Withheld):
            return throwaway_store.withhold(self.booking_system, call, switch.did_work)
        if switch == EXPIRED:
            self.clock.move_on(HOLD_LIFETIME)
        elif switch == TAKEN:
            self._another_visitor_books(call)
        else:
            assert switch == ANSWERED, switch
        return self.booking_system.call(call)

    def _another_visitor_books(self, call):
        """Another visitor holds and books every table still free that seats the party of the hold call for its
        sitting, until the booking system answers their hold "taken". Each of their holds has a request key of its
        own."""
        def hold():
            return SystemCall(HOLD, call.args | {"name": "Another Visitor", "request_key": uuid.uuid4().hex})

        while (held := self.booking_system.call(hold()).payload)["answer"] == HELD:
            self.booking_system.call(SystemCall(BOOK, {"hold_id": held["hold_id"]}))


@pytest.fixture
def cafe(booking_system, clock):
    """The café's booking system on this test's own store, the café's tables and no holds or reservations."""
    return Cafe(booking_system, clock)


def held_tools(cafe):
    """Tools that held TERMS during the visitor's first message."""
    tools = BookingTools(cafe.clock)
    tools.visitor_message()
    cafe.run(tools.hold(TERMS), ANSWERED)
    return tools


def test_hold_sends_the_terms_and_records_the_held_table(cafe):
    """Should send one hold call with the terms, and record the hold id and terms on a held answer."""
    tools = BookingTools(cafe.clock)
    tools.visitor_message()
    sent, outcome = cafe.run(tools.hold(TERMS), ANSWERED)
    assert sent == [hold_call(TERMS)]
    assert outcome.status == SUCCEEDED
    assert (tools.held.hold_id, tools.held.terms) == ("H-1", TERMS)
    assert [c.answer for c in tools.calls] == ["held"]


def test_hold_for_more_than_8_is_refused_and_for_8_is_sent(cafe):
    """Should refuse a hold for 9, sending nothing and holding nothing, and send a hold for 8 on to the booking
    system (D5, R-02)."""
    tools = BookingTools(cafe.clock)
    tools.visitor_message()
    sent, refused = cafe.run(tools.hold(replace(TERMS, party_size=9)))
    assert (sent, refused.status) == ([], REFUSED)
    assert "largest party is 8" in refused.meaning
    assert (tools.held, tools.calls) == (None, [])
    sent, held = cafe.run(tools.hold(TERMS), ANSWERED)
    assert sent == [hold_call(TERMS)]
    assert (held.status, tools.held.terms) == (SUCCEEDED, TERMS)


def test_hold_at_a_time_in_between_is_refused_and_on_the_hour_or_the_half_hour_is_sent(cafe):
    """Should refuse a hold for 19:15, sending nothing and holding nothing, and send holds for 19:00 and for 19:30 on
    to the booking system, since bookings start only on the hour or the half hour (C-16, R-13, AD-1)."""
    tools = BookingTools(cafe.clock)
    tools.visitor_message()
    sent, refused = cafe.run(tools.hold(replace(TERMS, time="19:15")))
    assert (sent, refused.status) == ([], REFUSED)
    assert "on the hour or the half hour" in refused.meaning and "Nothing was sent" in refused.meaning
    assert (tools.held, tools.calls) == (None, [])
    for time in ("19:00", "19:30"):
        tools = BookingTools(cafe.clock)
        tools.visitor_message()
        sent, held = cafe.run(tools.hold(replace(TERMS, time=time)), ANSWERED)
        assert sent == [hold_call(replace(TERMS, time=time))]
        assert (held.status, tools.held.terms.time) == (SUCCEEDED, time)
        tools.visitor_message()
        cafe.run(tools.release(), ANSWERED)  # frees the café's one table for 8 for the next time's hold


@pytest.mark.parametrize("time", ["19:45", "19:59"])
def test_hold_at_any_other_time_than_on_the_hour_or_the_half_hour_is_refused(cafe, time):
    """Should refuse a hold at a time in between, sending nothing (C-16)."""
    tools = BookingTools(cafe.clock)
    tools.visitor_message()
    sent, refused = cafe.run(tools.hold(replace(TERMS, time=time)))
    assert (sent, refused.status, tools.held) == ([], REFUSED, None)


@pytest.mark.parametrize("time", ["7pm", "19:00:00"])
def test_hold_at_a_time_not_written_hh_mm_is_refused_as_not_hh_mm(cafe, time):
    """Should refuse a hold whose time is not written HH:MM, sending nothing, with a meaning that asks for the time
    written HH:MM and does not say the time is not on the hour or the half hour, which may be false: 7pm is 19:00."""
    tools = BookingTools(cafe.clock)
    tools.visitor_message()
    sent, refused = cafe.run(tools.hold(replace(TERMS, time=time)))
    assert (sent, refused.status, tools.held) == ([], REFUSED, None)
    assert "HH:MM" in refused.meaning and "Nothing was sent" in refused.meaning
    assert "half hour" not in refused.meaning


def test_book_after_a_yes_to_the_held_terms_books_the_held_table(cafe):
    """Should send the booking call for the held hold, and pass on the confirmation id, after a yes to the held terms."""
    tools = held_tools(cafe)
    tools.visitor_message()
    tools.record_yes(TERMS)
    sent, outcome = cafe.run(tools.book(), ANSWERED)
    assert sent == [SystemCall(BOOK, {"hold_id": "H-1"})]
    assert (outcome.status, outcome.confirmation_id) == (SUCCEEDED, "SUN-1")
    assert tools.held is None


def test_book_with_no_yes_on_record_is_refused(cafe):
    """Should refuse a booking, sending nothing, when no yes is on record."""
    tools = held_tools(cafe)
    tools.visitor_message()
    sent, outcome = cafe.run(tools.book())
    assert (sent, outcome.status) == ([], REFUSED)
    assert "No yes" in outcome.meaning
    assert tools.held is not None


@pytest.mark.parametrize("change", [{"date": "2026-11-22"}, {"time": "20:00"}, {"party_size": 6}, {"name": "Dan Lee"}])
def test_book_with_a_yes_to_other_terms_is_refused(cafe, change):
    """Should refuse a booking, sending nothing, when the yes on record names other terms than the held proposal's."""
    tools = held_tools(cafe)
    tools.visitor_message()
    tools.record_yes(replace(TERMS, **change))
    sent, outcome = cafe.run(tools.book())
    assert (sent, outcome.status) == ([], REFUSED)
    assert "other terms" in outcome.meaning


def test_book_with_a_yes_given_before_the_visitor_answered_the_proposal_is_refused(cafe):
    """Should refuse a booking on a yes recorded in the same visitor message as the hold, before the visitor could
    answer the proposal."""
    tools = held_tools(cafe)
    tools.record_yes(TERMS)
    sent, outcome = cafe.run(tools.book())
    assert (sent, outcome.status) == ([], REFUSED)
    assert "No yes" in outcome.meaning


def test_book_with_nothing_held_is_refused(cafe):
    """Should refuse a booking, sending nothing, when no table is held."""
    tools = BookingTools(cafe.clock)
    tools.visitor_message()
    tools.record_yes(TERMS)
    sent, outcome = cafe.run(tools.book())
    assert (sent, outcome.status) == ([], REFUSED)


def test_unanswered_hold_is_unknown_apart_from_held_and_taken(cafe):
    """Should tell the agent a hold unanswered when sent and when sent once more is unknown, neither held nor taken,
    and record both sends as unanswered (R-11). The hold that is answered takes the café's one table for 8, so the hold
    after it is taken."""
    tools = BookingTools(cafe.clock)
    tools.visitor_message()
    sent, unknown = cafe.run(tools.hold(TERMS), *unanswered_twice(did_work=False))
    assert sent == [hold_call(TERMS)] * 2
    _, held = cafe.run(BookingTools(cafe.clock).hold(TERMS), ANSWERED)
    _, taken = cafe.run(BookingTools(cafe.clock).hold(TERMS), ANSWERED)
    assert (unknown.status, taken.status, held.status) == (UNKNOWN, FAILED, SUCCEEDED)
    assert "not known" in unknown.meaning
    assert tools.held is None
    assert [c.answer for c in tools.calls] == [None, None]


@pytest.mark.parametrize("switches, status", [(unanswered_twice(did_work=True), UNKNOWN), ((ANSWERED,), SUCCEEDED),
                                              ((EXPIRED,), FAILED)], ids=["unanswered", "booked", "hold expired"])
def test_unanswered_booking_is_unknown_apart_from_booked_and_expired(cafe, switches, status):
    """Should tell the agent a booking unanswered when sent and when sent once more is unknown, neither booked nor not
    booked, with no confirmation id. Each booking is of a table held in a store of its own: the café has one table for
    8."""
    tools = held_tools(cafe)
    tools.visitor_message()
    tools.record_yes(TERMS)
    _, outcome = cafe.run(tools.book(), *switches)
    assert outcome.status == status
    if status == UNKNOWN:
        assert outcome.confirmation_id is None
        assert "not known whether the table was booked" in outcome.meaning


def test_book_after_an_unanswered_booking_of_the_held_table_is_refused(cafe):
    """Should refuse a second booking of a hold whose booking call got no answer, sending nothing, since the first
    may have booked it (D2)."""
    tools = held_tools(cafe)
    tools.visitor_message()
    tools.record_yes(TERMS)
    cafe.run(tools.book(), *unanswered_twice(did_work=True))
    sent, outcome = cafe.run(tools.book())
    assert (sent, outcome.status) == ([], REFUSED)
    assert "never sent again" in outcome.meaning
    assert_refusal_after_unanswered_booking_does_not_say_nothing_was_booked(outcome)


def assert_refusal_after_unanswered_booking_does_not_say_nothing_was_booked(outcome):
    """The earlier booking call may have booked the table, so the refusal says only that this call sent nothing."""
    assert "This call sent nothing to the booking system." in outcome.meaning
    assert "nothing was booked" not in outcome.meaning.lower()
    assert "not known whether the table was booked" in outcome.meaning


def test_book_of_another_table_after_an_unanswered_booking_is_refused(cafe):
    """Should refuse any booking call later in the conversation once one got no answer, sending nothing, also after
    the visitor withdrew and asked for another table, which the tools do not hold either: the first table is still
    held or booked, since no release is sent after an unanswered booking (R-11, R-06)."""
    tools = held_tools(cafe)
    tools.visitor_message()
    tools.record_yes(TERMS)
    cafe.run(tools.book(), *unanswered_twice(did_work=False))
    later = replace(TERMS, time="20:00")
    tools.visitor_message()  # "Forget it. Can I have 20:00 instead?"
    sent, released = cafe.run(tools.release())
    assert (sent, released.status) == ([], REFUSED)
    sent, held = cafe.run(tools.hold(later))
    assert (sent, held.status) == ([], REFUSED)
    assert "already held" not in held.meaning  # the first table may be booked, not held
    assert_refusal_after_unanswered_booking_does_not_say_nothing_was_booked(held)
    tools.visitor_message()
    tools.record_yes(later)
    sent, outcome = cafe.run(tools.book())
    assert (sent, outcome.status) == ([], REFUSED)
    assert "never sent again" in outcome.meaning
    assert_refusal_after_unanswered_booking_does_not_say_nothing_was_booked(outcome)


@pytest.mark.parametrize("did_work, in_store, later_hold", [(True, ([], ["SUN-1"]), FAILED),
                                                            (False, (["H-1"], []), SUCCEEDED)],
                         ids=["it booked", "it booked nothing"])
def test_release_after_an_unanswered_booking_sends_nothing_and_the_store_keeps_what_it_did(cafe, store, did_work,
                                                                                         in_store, later_hold):
    """Should refuse a release, or a change, after a booking call that got no answer, sending nothing and raising
    nothing, whether or not that call booked the table: a reservation it made stays, since R-08 lets the agent
    neither change nor cancel one, and a hold it left lapses by itself after its 10 minutes, freeing the table for
    another visitor (C-03, C-05, R-11)."""
    tools = held_tools(cafe)
    tools.visitor_message()
    tools.record_yes(TERMS)
    cafe.run(tools.book(), *unanswered_twice(did_work=did_work))
    tools.visitor_message()  # "Forget it, then."
    sent, released = cafe.run(tools.release())
    assert (sent, released.status) == ([], REFUSED)
    assert "not known whether the table was booked" in released.meaning
    assert "lapses by itself" in released.meaning
    assert "This call sent nothing to the booking system." in released.meaning
    assert "nothing was booked" not in released.meaning.lower()
    tools.visitor_message()  # "Make it 6 people, then."
    sent, changed = cafe.run(tools.change(CHANGED))
    assert (sent, changed.status) == ([], REFUSED)
    assert "change could not be made" in changed.meaning
    assert ([h[0] for h in holds(store)], [r[0] for r in reservations(store)]) == in_store
    cafe.clock.move_on(HOLD_LIFETIME)
    another_visitor = BookingTools(cafe.clock)
    _, another = cafe.run(another_visitor.hold(TERMS), ANSWERED)  # the café's one table for 8
    assert another.status == later_hold


def nothing_held(tools, cafe):
    tools.visitor_message()
    cafe.run(tools.release(), ANSWERED)
    tools.visitor_message()
    tools.record_yes(TERMS)


def proposal_withdrawn(tools, cafe):
    tools.visitor_message()
    cafe.run(tools.change(replace(TERMS, party_size=9)))
    tools.visitor_message()
    tools.record_yes(TERMS)


def no_yes(tools, cafe):
    tools.visitor_message()


def yes_to_an_earlier_proposal(tools, cafe):
    expire(tools, cafe)
    cafe.run(tools.hold(TERMS), ANSWERED)
    tools.visitor_message()
    tools.record_yes(TERMS, proposal=1)


def yes_to_other_terms(tools, cafe):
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
def test_every_other_booking_refusal_says_nothing_was_sent_and_nothing_was_booked(cafe, arrange, meaning):
    """Should keep the text of every booking refusal but the one after an unanswered booking call, each ending in
    that nothing was sent to the booking system and nothing was booked, since no booking call went unanswered."""
    tools = held_tools(cafe)
    arrange(tools, cafe)
    sent, outcome = cafe.run(tools.book())
    assert (sent, outcome.status) == ([], REFUSED)
    assert outcome.meaning == f"{meaning} Nothing was sent to the booking system and nothing was booked."


def expire(tools, cafe, terms=TERMS):
    """The visitor says yes to the held proposal of terms in a new message, and the booking call answers hold
    expired."""
    tools.visitor_message()
    tools.record_yes(terms)
    return cafe.run(tools.book(), EXPIRED)[1]


def test_hold_numbers_each_proposal_and_a_new_one_replaces_the_earlier(cafe):
    """Should give each held table the next proposal number, and keep only the last one as the held proposal."""
    tools = BookingTools(cafe.clock)
    tools.visitor_message()
    _, first = cafe.run(tools.hold(TERMS), ANSWERED)
    expire(tools, cafe)
    _, second = cafe.run(tools.hold(TERMS), ANSWERED)
    assert (first.proposal, second.proposal) == (1, 2)
    assert (tools.held.proposal, tools.held.hold_id) == (2, "H-2")


def test_hold_after_one_expiry_is_sent_and_a_third_after_two_expiries_is_refused(cafe):
    """Should send a hold of the table again after its hold expired once, and refuse a third hold of it after a
    second expiry, sending nothing and holding nothing (D4, R-10)."""
    tools = held_tools(cafe)
    once = expire(tools, cafe)
    assert (once.status, "may be held again" in once.meaning, "not held again" in once.meaning) == (FAILED, True, False)
    sent, again = cafe.run(tools.hold(TERMS), ANSWERED)
    assert (sent, again.status) == ([hold_call(TERMS)], SUCCEEDED)
    twice = expire(tools, cafe)
    assert (twice.status, "not held again" in twice.meaning, "may be held again" in twice.meaning) == (FAILED, True,
                                                                                                    False)
    calls_before = list(tools.calls)
    sent, third = cafe.run(tools.hold(TERMS))
    assert (sent, third.status) == ([], REFUSED)
    assert f"expired {MAX_EXPIRIES} times" in third.meaning
    assert (tools.held, tools.calls) == (None, calls_before)


def test_hold_of_another_table_after_two_expiries_is_sent(cafe):
    """Should count expiries per table: after two expiries of one table's hold, a hold of other terms still goes
    to the booking system."""
    tools = held_tools(cafe)
    expire(tools, cafe)
    cafe.run(tools.hold(TERMS), ANSWERED)
    expire(tools, cafe)
    later = replace(TERMS, time="20:00")
    sent, held = cafe.run(tools.hold(later), ANSWERED)
    assert (sent[0].args["time"], held.status, held.proposal) == ("20:00", SUCCEEDED, 3)


def test_hold_of_another_table_again_after_its_first_expiry_is_sent_after_an_earlier_tables_expiry(cafe):
    """Should count expiries per table: when one table's hold expired once and the visitor then names a new time, that
    table's first expiry says it may be held again, and its hold again goes to the booking system and is held (C-30,
    D4, R-10)."""
    tools = held_tools(cafe)
    expire(tools, cafe)
    later = replace(TERMS, time="21:00")
    tools.visitor_message()
    cafe.run(tools.hold(later), ANSWERED)
    once = expire(tools, cafe, later)
    assert (once.status, "expiry 1 of" in once.meaning, "may be held again" in once.meaning) == (FAILED, True, True)
    sent, again = cafe.run(tools.hold(later), ANSWERED)
    assert (sent, again.status) == ([hold_call(later)], SUCCEEDED)
    assert tools.held.terms == later


def test_hold_with_a_corrected_name_after_two_expiries_is_refused(cafe):
    """Should count expiries by the table, its date, time and party size, so a hold of the same table under a
    corrected name after two expiries is refused, sending nothing (D4, R-10)."""
    tools = held_tools(cafe)
    expire(tools, cafe)
    cafe.run(tools.hold(TERMS), ANSWERED)
    expire(tools, cafe)
    sent, outcome = cafe.run(tools.hold(replace(TERMS, name="Dana Leigh")))
    assert (sent, outcome.status) == ([], REFUSED)


def test_book_on_a_yes_to_an_earlier_proposal_is_refused(cafe):
    """Should refuse a booking, sending nothing, when the visitor's yes after the table was held again is to the
    proposal shown before the hold expired, though its terms are the same (D-04, R-03)."""
    tools = held_tools(cafe)
    expire(tools, cafe)
    cafe.run(tools.hold(TERMS), ANSWERED)
    tools.visitor_message()
    tools.record_yes(TERMS, proposal=1)
    sent, outcome = cafe.run(tools.book())
    assert (sent, outcome.status) == ([], REFUSED)
    assert "proposal 1" in outcome.meaning and "proposal 2" in outcome.meaning
    assert tools.held.proposal == 2


def test_book_on_a_yes_to_an_earlier_proposal_with_no_number_is_refused_on_its_other_terms(cafe):
    """Should take a yes that names no proposal as one to the last proposal, so a yes to an earlier proposal of other
    terms that the agent gives without its number is refused on the terms, sending nothing (AD-2, R-03)."""
    tools = held_tools(cafe)
    tools.visitor_message()
    later = replace(TERMS, time="20:00")
    cafe.run(tools.change(later), ANSWERED, ANSWERED)
    tools.visitor_message()
    tools.record_yes(TERMS)
    sent, outcome = cafe.run(tools.book())
    assert (tools.yes.proposal, sent, outcome.status) == (2, [], REFUSED)
    assert "other terms" in outcome.meaning


def test_book_on_a_yes_to_the_proposal_after_an_expiry_books_the_new_hold(cafe):
    """Should book the table held again, by its new hold id, on a yes to the new proposal, which is the one a
    yes that names no proposal is to."""
    tools = held_tools(cafe)
    expire(tools, cafe)
    cafe.run(tools.hold(TERMS), ANSWERED)
    tools.visitor_message()
    tools.record_yes(TERMS)
    assert tools.yes.proposal == 2
    sent, outcome = cafe.run(tools.book(), ANSWERED)
    assert sent == [SystemCall(BOOK, {"hold_id": "H-2"})]
    assert (outcome.status, outcome.confirmation_id) == (SUCCEEDED, "SUN-1")


def test_an_answer_the_tools_do_not_know_fails_fast(clock):
    """Should raise on an answer the booking system is not known to give, rather than guess what it means. Its answer
    stays scripted: no booking system gives "maybe"."""
    gen = BookingTools(clock).hold(TERMS)
    next(gen)
    with pytest.raises(ValueError):
        gen.send(Answered({"answer": "maybe"}))


def test_hold_while_another_table_is_held_is_refused(cafe):
    """Should refuse a hold while a table is held, sending nothing and keeping the held table (D3, R-06)."""
    tools = held_tools(cafe)
    tools.visitor_message()
    sent, outcome = cafe.run(tools.hold(CHANGED))
    assert (sent, outcome.status) == ([], REFUSED)
    assert "already held" in outcome.meaning
    assert (tools.held.hold_id, tools.held.terms) == ("H-1", TERMS)


def test_hold_after_an_unanswered_hold_is_refused(cafe):
    """Should refuse a hold after a hold call got no answer when sent and when sent once more, sending nothing, since
    that call may have held a table (D2, R-06)."""
    tools = BookingTools(cafe.clock)
    tools.visitor_message()
    cafe.run(tools.hold(TERMS), *unanswered_twice(did_work=True))
    tools.visitor_message()
    sent, outcome = cafe.run(tools.hold(CHANGED))
    assert (sent, outcome.status) == ([], REFUSED)
    assert "may have held" in outcome.meaning


def test_release_sends_the_held_hold_and_books_nothing(cafe):
    """Should send one release call naming the held hold, hold nothing after a released answer, and refuse a booking
    after it, even on a yes to the released proposal's terms (R-07)."""
    tools = held_tools(cafe)
    tools.visitor_message()
    sent, outcome = cafe.run(tools.release(), ANSWERED)
    assert sent == [SystemCall(RELEASE, {"hold_id": "H-1"})]
    assert outcome.status == SUCCEEDED
    assert tools.held is None
    tools.visitor_message()
    tools.record_yes(TERMS)
    sent, refused = cafe.run(tools.book())
    assert (sent, refused.status) == ([], REFUSED)


def test_release_with_nothing_held_is_refused(cafe):
    """Should refuse a release, sending nothing, when no table is held."""
    tools = BookingTools(cafe.clock)
    tools.visitor_message()
    sent, outcome = cafe.run(tools.release())
    assert (sent, outcome.status) == ([], REFUSED)


def test_unanswered_release_is_unknown_and_refuses_every_later_hold(cafe):
    """Should tell the agent an unanswered release is unknown, and refuse any hold after it, sending nothing, since
    the earlier table may still be held (D2, R-06)."""
    tools = held_tools(cafe)
    tools.visitor_message()
    _, outcome = cafe.run(tools.release(), *unanswered_twice(did_work=False))
    assert outcome.status == UNKNOWN
    assert "not known whether the hold was released" in outcome.meaning
    for terms in (TERMS, CHANGED):
        sent, refused = cafe.run(tools.hold(terms))
        assert (sent, refused.status) == ([], REFUSED)
        assert "release call" in refused.meaning


def test_change_releases_the_old_hold_before_it_holds_the_changed_table(cafe):
    """Should send the release of the held hold, then the hold of the changed terms, and record the changed table as
    held (R-04, R-06)."""
    tools = held_tools(cafe)
    tools.visitor_message()
    sent, outcome = cafe.run(tools.change(CHANGED), ANSWERED, ANSWERED)
    assert sent == [SystemCall(RELEASE, {"hold_id": "H-1"}),
                    hold_call(CHANGED)]
    assert outcome.status == SUCCEEDED
    assert (tools.held.hold_id, tools.held.terms) == ("H-2", CHANGED)


def test_change_whose_release_is_unanswered_holds_nothing_new(cafe):
    """Should send only the release, and it once more, when it gets no answer both times, and tell the agent the
    change could not be made (R-06, R-11)."""
    tools = held_tools(cafe)
    tools.visitor_message()
    sent, outcome = cafe.run(tools.change(CHANGED), *unanswered_twice(did_work=False))
    assert sent == [SystemCall(RELEASE, {"hold_id": "H-1"})] * 2
    assert outcome.status == UNKNOWN
    assert "change could not be made" in outcome.meaning


def test_change_to_more_than_8_is_refused_keeps_the_held_table_and_withdraws_its_proposal(cafe):
    """Should refuse a change to a party of 9 before releasing anything, sending nothing and keeping the table held
    (D5, R-02); yet asking for the change withdrew the proposal shown, so a yes to it in a later message books
    nothing (R-03), and the next change releases the held table before it holds the changed one (R-06)."""
    tools = held_tools(cafe)
    tools.visitor_message()  # "Yes, but make it 9 people."
    sent, outcome = cafe.run(tools.change(replace(TERMS, party_size=9)))
    assert (sent, outcome.status) == ([], REFUSED)
    assert "largest party is 8" in outcome.meaning and ASK_FOR_A_NEW_PARTY_SIZE in outcome.meaning
    assert "still held" in outcome.meaning and "withdrawn" in outcome.meaning
    assert (tools.held.hold_id, tools.held.terms) == ("H-1", TERMS)
    tools.visitor_message()  # "Fine, then book the 8 you offered."
    tools.record_yes(TERMS)
    sent, refused = cafe.run(tools.book())
    assert (sent, refused.status) == ([], REFUSED)
    assert "withdrawn" in refused.meaning
    tools.visitor_message()  # "Make it 6, then."
    sent, changed = cafe.run(tools.change(CHANGED), ANSWERED, ANSWERED)
    assert sent == [SystemCall(RELEASE, {"hold_id": "H-1"}),
                    hold_call(CHANGED)]
    assert (changed.status, tools.held.hold_id, tools.held.terms) == (SUCCEEDED, "H-2", CHANGED)


@pytest.mark.parametrize("did_work, in_store", [(True, ([], ["SUN-1"])), (False, (["H-1"], []))],
                         ids=["it booked", "it booked nothing"])
def test_change_to_more_than_8_after_an_unanswered_booking_does_not_say_the_table_is_held(cafe, store, did_work,
                                                                                         in_store):
    """Should refuse a change to a party of 9 after a booking call that got no answer, sending nothing, with a meaning
    that does not say the table is still held, which is false when that call booked it, and withdrawing nothing, since
    after an unanswered booking nothing is withdrawn (R-11, R-02). Nor does it ask for a new party size, since no
    table of any size can be held any more (R-06)."""
    tools = held_tools(cafe)
    tools.visitor_message()
    tools.record_yes(TERMS)
    cafe.run(tools.book(), *unanswered_twice(did_work=did_work))
    calls_before = list(tools.calls)
    tools.visitor_message()  # "Can we make it 9 people?"
    sent, refused = cafe.run(tools.change(replace(TERMS, party_size=9)))
    assert (sent, refused.status, tools.calls) == ([], REFUSED, calls_before)
    assert "largest party is 8" in refused.meaning
    assert "party size" not in refused.meaning
    assert "still held" not in refused.meaning and "withdrawn" not in refused.meaning
    assert_refusal_after_unanswered_booking_does_not_say_nothing_was_booked(refused)
    assert not tools.held.withdrawn
    assert ([h[0] for h in holds(store)], [r[0] for r in reservations(store)]) == in_store


def held_before(tools, cafe):
    """A table is held."""


def hold_unanswered(tools, cafe):
    """The held table was released, then a hold call got no answer twice, and may have held a table."""
    cafe.run(tools.release(), ANSWERED)
    cafe.run(tools.hold(CHANGED), *unanswered_twice(did_work=True))


def release_unanswered(tools, cafe):
    """A release call got no answer, so the table may still be held."""
    cafe.run(tools.release(), *unanswered_twice(did_work=False))


def booking_unanswered(tools, cafe):
    """A booking call got no answer, so the table may be booked or still held."""
    tools.visitor_message()
    tools.record_yes(TERMS)
    cafe.run(tools.book(), *unanswered_twice(did_work=True))


@pytest.mark.parametrize("arrange, says", [
    (held_before, "A table is already held for the visitor"),
    (hold_unanswered, "may have held a table"),
    (release_unanswered, "the earlier table may still be held"),
    (booking_unanswered, "It is not known whether the table was booked. This call sent nothing"),
], ids=lambda value: getattr(value, "__name__", None))
def test_hold_for_more_than_8_while_a_table_is_or_may_be_held_does_not_say_nothing_is_held(cafe, arrange, says):
    """Should refuse a hold for a party of 9 while a table is held, or may be, sending nothing and keeping the record
    as it was, with a meaning that says what is known of the held table and not that nothing is held (D5, R-02)."""
    tools = held_tools(cafe)
    tools.visitor_message()
    arrange(tools, cafe)
    held, calls_before = tools.held, list(tools.calls)
    tools.visitor_message()  # "Actually, we are 9."
    sent, refused = cafe.run(tools.hold(replace(TERMS, party_size=9)))
    assert (sent, refused.status) == ([], REFUSED)
    assert (tools.held, tools.calls) == (held, calls_before)
    assert "largest party is 8" in refused.meaning and says in refused.meaning
    assert "nothing is held" not in refused.meaning.lower()


@pytest.mark.parametrize("arrange, asks", [
    (held_before, True),
    (nothing_held, True),
    (hold_unanswered, False),
    (release_unanswered, False),
    (booking_unanswered, False),
], ids=lambda value: getattr(value, "__name__", None))
def test_refusal_of_a_hold_for_more_than_8_asks_for_a_new_party_size_only_while_no_call_went_unanswered(cafe, arrange,
                                                                                                       asks):
    """Should refuse a hold for a party of 9, sending nothing, and ask for a new party size only when no call in the
    conversation got no answer: after a hold, release or booking call that got no answer no table can be held, of
    any party size (R-06, R-11), so the refusal then neither asks for a new party size nor adds anything of its own."""
    tools = held_tools(cafe)
    tools.visitor_message()
    arrange(tools, cafe)
    calls_before = list(tools.calls)
    tools.visitor_message()  # "Actually, we are 9."
    sent, refused = cafe.run(tools.hold(replace(TERMS, party_size=9)))
    assert (sent, refused.status, tools.calls) == ([], REFUSED, calls_before)
    assert "largest party is 8" in refused.meaning
    if asks:
        assert refused.meaning.endswith(f"Tell the visitor the largest party is 8 and {ASK_FOR_A_NEW_PARTY_SIZE}.")
    else:
        assert "party size" not in refused.meaning
        assert refused.meaning.endswith("to the booking system.")  # its last words say what was sent: nothing


@pytest.mark.parametrize("party_size", [6, 9], ids=["for 6", "for more than 8"])
def test_change_to_a_time_in_between_releases_the_held_table_and_holds_nothing(cafe, party_size):
    """Should release the held table on a change to 19:15, then send no hold and hold nothing, also for a party of
    more than 8: a visitor who asks for a time in between while a table is held lets go of it (C-20, D-12, R-13)."""
    tools = held_tools(cafe)
    tools.visitor_message()  # "Yes, but make it 19:15."
    sent, outcome = cafe.run(tools.change(replace(TERMS, time="19:15", party_size=party_size)), ANSWERED)
    assert sent == [SystemCall(RELEASE, {"hold_id": "H-1"})]
    assert outcome.status == REFUSED
    assert "released" in outcome.meaning and "change could not be made" in outcome.meaning
    assert tools.held is None


def test_hold_after_a_refused_change_makes_the_change(cafe):
    """Should take a hold of a new party size after a change to more than 8 was refused as that change asked again:
    refuse one for 10 keeping the table held, and for 6 release the withdrawn table's hold before holding the new one,
    since the prompt's step 1 asks the model to hold the table once the party is 8 or fewer (R-04, R-06)."""
    tools = held_tools(cafe)
    tools.visitor_message()  # "Make it 9 people."
    cafe.run(tools.change(replace(TERMS, party_size=9)))
    tools.visitor_message()  # "10, then."
    sent, refused = cafe.run(tools.hold(replace(TERMS, party_size=10)))
    assert (sent, refused.status) == ([], REFUSED)
    assert "still held" in refused.meaning and "withdrawn" in refused.meaning
    assert (tools.held.hold_id, tools.held.withdrawn) == ("H-1", True)
    tools.visitor_message()  # "Fine, 6."
    sent, held = cafe.run(tools.hold(CHANGED), ANSWERED, ANSWERED)
    assert sent == [SystemCall(RELEASE, {"hold_id": "H-1"}),
                    hold_call(CHANGED)]
    assert (held.status, tools.held.hold_id, tools.held.terms) == (SUCCEEDED, "H-2", CHANGED)


def test_change_with_nothing_held_holds_the_changed_table(cafe):
    """Should send only the hold of the changed terms when no table is held, as after a change whose table was taken."""
    tools = BookingTools(cafe.clock)
    tools.visitor_message()
    sent, outcome = cafe.run(tools.change(CHANGED), ANSWERED)
    assert sent == [hold_call(CHANGED)]
    assert (outcome.status, tools.held.terms) == (SUCCEEDED, CHANGED)


def test_book_after_the_terms_changed_needs_a_new_yes_to_the_changed_terms(cafe):
    """Should refuse a booking after a change on the yes given before it, on a yes to the old terms, and on a yes to
    the changed terms given in the message that asked for the change; and book the changed table on a yes to its
    terms in a later message (D1, R-04)."""
    tools = held_tools(cafe)
    tools.visitor_message()
    tools.record_yes(TERMS)
    tools.visitor_message()  # "Yes, but please make it 6 people instead of 8."
    cafe.run(tools.change(CHANGED), ANSWERED, ANSWERED)
    for yes in (None, TERMS, CHANGED):
        if yes:
            tools.record_yes(yes)
        sent, outcome = cafe.run(tools.book())
        assert (sent, outcome.status) == ([], REFUSED), yes
    tools.visitor_message()
    tools.record_yes(CHANGED)
    sent, outcome = cafe.run(tools.book(), ANSWERED)
    assert sent == [SystemCall(BOOK, {"hold_id": "H-2"})]
    assert outcome.status == SUCCEEDED


@pytest.mark.parametrize("switches, status, says", [
    (unanswered_twice(did_work=False), UNKNOWN, "The earlier hold could not be released"),
    ((ANSWERED, TAKEN), FAILED, "No table is held"),
    ((ANSWERED, *unanswered_twice(did_work=True)), UNKNOWN, "The table could not be held")],
    ids=["release unanswered", "changed table taken", "changed hold unanswered"])
def test_book_on_the_proposal_a_failed_change_withdrew_is_refused(cafe, switches, status, says):
    """Should refuse a booking on a yes to the proposal shown before a change that failed, in each of the three ways
    the change can fail, sending nothing: asking for the change withdrew that proposal (R-03, D-06). After a call that
    got no answer the refusal says what that call left not done, not that no table is held, which may be false (R-16)."""
    tools = held_tools(cafe)
    tools.visitor_message()  # "Yes, but please make it 6 people instead of 8."
    _, changed = cafe.run(tools.change(CHANGED), *switches)
    assert changed.status == status
    tools.visitor_message()  # "Never mind the change, then. Yes, please book the table you offered me before."
    tools.record_yes(TERMS)
    sent, outcome = cafe.run(tools.book())
    assert (sent, outcome.status) == ([], REFUSED)
    assert says in outcome.meaning


# ---------------------------------------------------------------------- the allowed window (R-14)

# The test's clock starts at conftest.NOW, 12:00 UTC, which is 07:00 on TODAY on the café's clock (America/New_York):
# a start read against the clock in UTC would count TODAY at 07:30 as already past.
TODAY = "2026-11-20"
SOON = replace(TERMS, date=TODAY, time="07:30")  # exactly 30 minutes after the clock's start
# How a refusal of a start outside the window tells the agent what to say: both limits, and to ask for another time
STATES_THE_WINDOW = ("Tell the visitor a booking must start at least 30 minutes and at most 60 days from now, and ask "
                     "for another date or time.")
OUTSIDE = pytest.mark.parametrize("minutes_on, date, time", [(0, TODAY, "06:30"), (1, TODAY, "07:30"),
                                                             (0, "2027-01-19", "07:30")],
                                  ids=["already past", "29 minutes away", "60 days and 30 minutes away"])


def assert_states_the_window(outcome):
    """A refusal of a start outside the window: it states both limits, asks for another time, and names no time."""
    assert outcome.status == REFUSED
    assert STATES_THE_WINDOW in outcome.meaning
    assert re.search(r"\d:\d\d", outcome.meaning) is None, outcome.meaning


@OUTSIDE
def test_hold_for_a_start_outside_the_allowed_window_is_refused_stating_both_limits(cafe, minutes_on, date, time):
    """Should refuse a hold for a start already past, less than 30 minutes away or more than 60 days away on the café's
    clock, sending nothing and holding nothing, with a meaning that states both limits and names no time (R-14,
    C-23 to C-25)."""
    cafe.clock.move_on(timedelta(minutes=minutes_on))
    tools = BookingTools(cafe.clock)
    tools.visitor_message()
    sent, refused = cafe.run(tools.hold(replace(TERMS, date=date, time=time)))
    assert sent == []
    assert_states_the_window(refused)
    assert "Nothing was sent to the booking system and nothing is held." in refused.meaning
    assert (tools.held, tools.calls) == (None, [])


@pytest.mark.parametrize("date, time", [(TODAY, "07:30"), ("2027-01-19", "07:00")],
                         ids=["exactly 30 minutes away", "exactly 60 days away"])
def test_hold_exactly_30_minutes_or_exactly_60_days_away_is_sent(cafe, date, time):
    """Should send a hold whose start is exactly 30 minutes or exactly 60 days after now on the café's clock on to the
    booking system: both limits are inside the window (R-14)."""
    tools = BookingTools(cafe.clock)
    tools.visitor_message()
    sent, held = cafe.run(tools.hold(replace(TERMS, date=date, time=time)), ANSWERED)
    assert sent == [hold_call(replace(TERMS, date=date, time=time))]
    assert held.status == SUCCEEDED


@OUTSIDE
@pytest.mark.parametrize("party_size", [8, 9], ids=["for 8", "for more than 8"])
def test_change_to_a_start_outside_the_allowed_window_releases_the_held_table_and_holds_nothing(cafe, minutes_on, date,
                                                                                               time, party_size):
    """Should release the held table on a change to a start outside the window, then send no hold and hold nothing,
    also for a party of more than 8: a visitor who asks for a start outside the window while a table is held lets go
    of it (C-28, D-16)."""
    tools = held_tools(cafe)
    cafe.clock.move_on(timedelta(minutes=minutes_on))
    tools.visitor_message()  # "Can we make it ... instead?"
    sent, outcome = cafe.run(tools.change(replace(TERMS, date=date, time=time, party_size=party_size)), ANSWERED)
    assert sent == [SystemCall(RELEASE, {"hold_id": "H-1"})]
    assert "The earlier hold is released." in outcome.meaning and "change could not be made" in outcome.meaning
    assert tools.held is None
    if party_size == 9:  # the hold refuses the party first, as for any request for more than 8 (R-02)
        assert (outcome.status, "largest party is 8" in outcome.meaning) == (REFUSED, True)
    else:
        assert_states_the_window(outcome)


def test_hold_again_after_an_expiry_when_the_start_is_by_then_less_than_30_minutes_away_holds_nothing(cafe):
    """Should refuse the hold again after an expired hold when the start is by then less than 30 minutes away,
    sending nothing and stating the window: the window is checked when the table is held, and a hold again is a hold
    (C-29, D-17)."""
    tools = BookingTools(cafe.clock)
    tools.visitor_message()
    cafe.run(tools.hold(SOON), ANSWERED)
    once = expire(tools, cafe, SOON)  # the clock is now 10 minutes on: SOON starts in 20 minutes
    assert (once.status, "may be held again" in once.meaning) == (FAILED, True)
    calls_before = list(tools.calls)
    sent, again = cafe.run(tools.hold(SOON))
    assert sent == []
    assert_states_the_window(again)
    assert (tools.held, tools.calls) == (None, calls_before)


def test_change_with_the_yes_when_the_start_is_by_then_less_than_30_minutes_away_releases_and_holds_nothing(cafe):
    """Should release the held table on a yes that changes the party size when the start is by then less than 30
    minutes away, then send no hold of the changed table and state the window (C-29, D-17, R-04)."""
    tools = BookingTools(cafe.clock)
    tools.visitor_message()
    cafe.run(tools.hold(SOON), ANSWERED)
    cafe.clock.move_on(timedelta(minutes=1))
    tools.visitor_message()  # "Yes, but please make it 6 people instead of 8."
    sent, outcome = cafe.run(tools.change(replace(SOON, party_size=6)), ANSWERED)
    assert sent == [SystemCall(RELEASE, {"hold_id": "H-1"})]
    assert_states_the_window(outcome)
    assert tools.held is None


def test_yes_to_a_table_held_inside_the_window_is_booked_when_the_start_is_by_then_less_than_30_minutes_away(cafe):
    """Should book on a yes to a table held exactly 30 minutes before its start, given while the hold lasts and the
    start is by then 24 minutes away: the window is checked when the table is held, not at the yes (C-26, D-14)."""
    tools = BookingTools(cafe.clock)
    tools.visitor_message()
    cafe.run(tools.hold(SOON), ANSWERED)
    cafe.clock.move_on(timedelta(minutes=6))
    tools.visitor_message()
    tools.record_yes(SOON)
    sent, outcome = cafe.run(tools.book(), ANSWERED)
    assert sent == [SystemCall(BOOK, {"hold_id": "H-1"})]
    assert (outcome.status, outcome.confirmation_id) == (SUCCEEDED, "SUN-1")


def test_hold_of_a_table_given_up_whose_start_is_by_then_outside_the_window_says_both(cafe):
    """Should refuse a hold of a table whose hold expired twice when its start is by then less than 30 minutes away,
    sending nothing, with a meaning that says it is not held again and states the window (R-10, R-14)."""
    at_eight = replace(TERMS, date=TODAY, time="08:00")
    tools = BookingTools(cafe.clock)
    tools.visitor_message()
    cafe.run(tools.hold(at_eight), ANSWERED)
    expire(tools, cafe, at_eight)
    cafe.run(tools.hold(at_eight), ANSWERED)
    expire(tools, cafe, at_eight)  # the clock is now 07:20 on the café's clock
    cafe.clock.move_on(timedelta(minutes=20))
    tools.visitor_message()  # "Could you please try that table again?"
    sent, refused = cafe.run(tools.hold(at_eight))
    assert sent == []
    assert f"expired {MAX_EXPIRIES} times" in refused.meaning and "not held again" in refused.meaning
    assert_states_the_window(refused)


@pytest.mark.parametrize("date", ["21 November", "2026-11-31"])
def test_hold_on_a_date_not_written_yyyy_mm_dd_is_refused(cafe, date):
    """Should refuse a hold whose date is not a date written YYYY-MM-DD, sending nothing, with a meaning that asks for
    the date written so: the window cannot be checked without it."""
    tools = BookingTools(cafe.clock)
    tools.visitor_message()
    sent, refused = cafe.run(tools.hold(replace(TERMS, date=date)))
    assert (sent, refused.status, tools.held) == ([], REFUSED, None)
    assert "YYYY-MM-DD" in refused.meaning and "Nothing was sent" in refused.meaning


# ---------------------------------------------------------------------- a call sent once more (R-11, AD-5)

# What the send once more meets, after a first send that got no answer: its answer, or none, after it did its work or
# not. Each send of a call meets a switch of its own (Cafe.run).
ONCE_MORE = pytest.mark.parametrize("once_more", [ANSWERED, Withheld(did_work=True), Withheld(did_work=False)],
                                    ids=["sent once more, answered", "sent once more, unanswered, did its work",
                                         "sent once more, unanswered, did nothing"])
FIRST_SEND = pytest.mark.parametrize("first_did_work", [True, False],
                                     ids=["first send did its work", "first send did nothing"])


def assert_every_later_call_is_refused(tools, cafe):
    """After a call that got no answer when sent and when sent once more, every hold, booking, release and change is
    refused and sends nothing, so no third call is sent (R-11, R-16)."""
    tools.visitor_message()
    tools.record_yes(TERMS)
    for call in (tools.book(), tools.release(), tools.hold(CHANGED), tools.change(CHANGED)):
        sent, refused = cafe.run(call)
        assert (sent, refused.status) == ([], REFUSED)


@FIRST_SEND
@ONCE_MORE
def test_booking_that_got_no_answer_is_sent_once_more_for_the_same_hold_and_books_it_once(cafe, store, first_did_work,
                                                                                          once_more):
    """Should send a booking call that got no answer once more, in the same tool call, for the same hold, and tell the
    agent one outcome: the repeat's answer, booked with the confirmation id of the one reservation the hold became,
    also when the first send booked it (C-37); or unknown when the repeat got no answer too, after which no call is
    sent. One hold becomes at most one reservation (R-11, C-36, AD-5)."""
    tools = held_tools(cafe)
    tools.visitor_message()
    tools.record_yes(TERMS)
    sent, outcome = cafe.run(tools.book(), Withheld(first_did_work), once_more)
    assert sent == [SystemCall(BOOK, {"hold_id": "H-1"})] * 2
    booked = first_did_work or once_more != Withheld(did_work=False)
    assert ([h[0] for h in holds(store)], [r[0] for r in reservations(store)]) == (([], ["SUN-1"]) if booked
                                                                                  else (["H-1"], []))
    if once_more == ANSWERED:
        assert (outcome.status, outcome.confirmation_id) == (SUCCEEDED, "SUN-1")
        assert outcome.meaning == "The table is booked."
        assert tools.held is None
    else:
        assert (outcome.status, outcome.confirmation_id) == (UNKNOWN, None)
        assert "not known whether the table was booked" in outcome.meaning
        assert_every_later_call_is_refused(tools, cafe)


@FIRST_SEND
@ONCE_MORE
def test_release_that_got_no_answer_is_sent_once_more_for_the_same_hold_and_the_hold_stays_released(cafe, store,
                                                                                                    first_did_work,
                                                                                                    once_more):
    """Should send a release call that got no answer once more, in the same tool call, for the same hold, and tell the
    agent one outcome: the repeat's answer, released, also when the first send released the hold (C-38), the table
    then free for the next hold; or unknown when the repeat got no answer too, after which no call is sent (R-11, C-36,
    AD-5)."""
    tools = held_tools(cafe)
    tools.visitor_message()
    sent, outcome = cafe.run(tools.release(), Withheld(first_did_work), once_more)
    assert sent == [SystemCall(RELEASE, {"hold_id": "H-1"})] * 2
    released = first_did_work or once_more != Withheld(did_work=False)
    assert ([h[0] for h in holds(store)], reservations(store)) == (([], []) if released else (["H-1"], []))
    _, another = cafe.run(BookingTools(cafe.clock).hold(TERMS), ANSWERED)  # the café's one table for 8
    assert another.status == (SUCCEEDED if released else FAILED)
    if once_more == ANSWERED:
        assert (outcome.status, outcome.meaning) == (SUCCEEDED, "The hold is released. Nothing was booked and nothing "
                                                                "is held.")
    else:
        assert outcome.status == UNKNOWN
        assert "not known whether the hold was released" in outcome.meaning
        assert_every_later_call_is_refused(tools, cafe)


@FIRST_SEND
def test_change_whose_release_got_no_answer_sends_it_once_more_then_holds_the_changed_table(cafe, store,
                                                                                            first_did_work):
    """Should send the release a change sends first once more when it got no answer, and, once the repeat answers
    released, also after a first send that released the hold, hold the changed table in the same tool call (R-11,
    R-04, R-06)."""
    tools = held_tools(cafe)
    tools.visitor_message()  # "Yes, but please make it 6 people instead of 8."
    sent, outcome = cafe.run(tools.change(CHANGED), Withheld(first_did_work), ANSWERED, ANSWERED)
    assert sent == [SystemCall(RELEASE, {"hold_id": "H-1"})] * 2 + [hold_call(CHANGED)]
    assert outcome.status == SUCCEEDED
    assert (tools.held.hold_id, tools.held.terms) == ("H-2", CHANGED)
    assert [h[0] for h in holds(store)] == ["H-2"]


@FIRST_SEND
@ONCE_MORE
def test_hold_that_got_no_answer_is_sent_once_more_with_the_same_request_key_and_holds_one_table(cafe, store,
                                                                                                 first_did_work,
                                                                                                 once_more):
    """Should send a hold call that got no answer once more, in the same tool call, with the same request key, and
    tell the agent one outcome: the repeat's answer, held with the one hold the request placed, also when the first
    send held the café's one table for 8, which the repeat then does not answer taken (C-39); or unknown when the
    repeat got no answer too, after which no call is sent. The store holds at most one hold (R-11, C-36, AD-5)."""
    tools = BookingTools(cafe.clock)
    tools.visitor_message()
    sent, outcome = cafe.run(tools.hold(TERMS), Withheld(first_did_work), once_more)
    assert sent == [hold_call(TERMS)] * 2
    assert sent[0].args["request_key"] == sent[1].args["request_key"]
    held = first_did_work or once_more != Withheld(did_work=False)
    assert ([h[0] for h in holds(store)], reservations(store)) == ((["H-1"] if held else []), [])
    if once_more == ANSWERED:
        assert (outcome.status, outcome.proposal, outcome.meaning) == (
            SUCCEEDED, 1, "The table is held for the visitor. Propose it and ask for a yes.")
        assert (tools.held.hold_id, tools.held.terms) == ("H-1", TERMS)
    else:
        assert (outcome.status, outcome.proposal) == (UNKNOWN, None)
        assert "not known whether the table is held" in outcome.meaning
        assert tools.held is None
        assert_every_later_call_is_refused(tools, cafe)


@FIRST_SEND
def test_change_whose_hold_got_no_answer_sends_it_once_more_with_the_same_request_key(cafe, store, first_did_work):
    """Should send the hold of a change once more, with the same request key, when it got no answer, and, once the
    repeat answers held, also after a first send that held the changed table, hold it once and propose it (R-11, R-04,
    C-39)."""
    tools = held_tools(cafe)
    tools.visitor_message()  # "Yes, but please make it 6 people instead of 8."
    sent, outcome = cafe.run(tools.change(CHANGED), ANSWERED, Withheld(first_did_work), ANSWERED)
    assert sent == [SystemCall(RELEASE, {"hold_id": "H-1"}), hold_call(CHANGED), hold_call(CHANGED)]
    assert sent[1].args["request_key"] == sent[2].args["request_key"]
    assert outcome.status == SUCCEEDED
    assert (tools.held.hold_id, tools.held.terms, tools.held.proposal) == ("H-2", CHANGED, 2)
    assert [h[0] for h in holds(store)] == ["H-2"]


def test_each_hold_asked_for_carries_a_new_request_key(cafe):
    """Should send a new request key with each hold the tools ask for, a hold again after an expiry and the hold of a
    change included, and a key of its own in another conversation, so the booking system never answers a hold asked
    for anew with an earlier hold (C-39, AD-5)."""
    tools = held_tools(cafe)
    expire(tools, cafe)
    cafe.run(tools.hold(TERMS), ANSWERED)
    tools.visitor_message()
    cafe.run(tools.change(CHANGED), ANSWERED, ANSWERED)
    other = BookingTools(cafe.clock)
    cafe.run(other.hold(replace(TERMS, time="21:00")), ANSWERED)
    keys = [c.call.args["request_key"] for t in (tools, other) for c in t.calls if c.call.tool == HOLD]
    assert len(keys) == 4 == len(set(keys))
    assert all(isinstance(key, str) and key for key in keys)
    assert (tools.held.hold_id, other.held.hold_id) == ("H-3", "H-4")


# ---------------------------------------------------------------------- after a call that got no answer (R-16)

# How a refusal after a call that got no answer names each limit the request breaks, in the order the tools check them
PARTY = "The largest party is 8 people."
IN_BETWEEN = "Bookings start only on the hour or the half hour, and the time asked for is not one of those."
OUTSIDE_THE_WINDOW = ("A booking must start at least 30 minutes and at most 60 days from now, on the café's clock, and "
                      "the start asked for is not.")


def change_release_unanswered(tools, cafe):
    """The visitor changed the party size with the yes, and the release that came first got no answer."""
    cafe.run(tools.change(CHANGED), *unanswered_twice(did_work=False))


@pytest.mark.parametrize("arrange, status", [
    (hold_unanswered, "The table could not be held, because the booking system did not answer."),
    (booking_unanswered, "It is not known whether the table was booked."),
    (release_unanswered, "The hold could not be released, and nothing was booked."),
    (change_release_unanswered, "The earlier hold could not be released, so no new table can be proposed."),
], ids=lambda value: getattr(value, "__name__", None))
@pytest.mark.parametrize("asked, limits", [
    (replace(TERMS, party_size=9), [PARTY]),
    (replace(TERMS, time="19:15"), [IN_BETWEEN]),
    (replace(TERMS, date=TODAY, time="06:30"), [OUTSIDE_THE_WINDOW]),
    (replace(TERMS, date=TODAY, time="07:15", party_size=9), [PARTY, IN_BETWEEN, OUTSIDE_THE_WINDOW]),
    (replace(TERMS, time="20:00"), []),
], ids=["more than 8", "a time in between", "already past", "all three", "none"])
def test_refusal_after_a_call_that_got_no_answer_names_first_each_limit_the_request_breaks(cafe, arrange, status,
                                                                                         asked, limits):
    """Should refuse a hold, and a change, after a hold, booking or release call that got no answer, sending nothing,
    with a meaning that names first each limit the request breaks on the test's clock (more than 8 people, a time in
    between, a start outside the window) and none when it breaks none, then what that call left not done or not known,
    and asks for no new party size or time: the conversation agent repeats the limit and does not work it out (R-16,
    AD-1)."""
    tools = held_tools(cafe)
    tools.visitor_message()
    arrange(tools, cafe)
    calls_before = list(tools.calls)
    tools.visitor_message()
    for tool in (tools.hold, tools.change):
        sent, refused = cafe.run(tool(asked))
        assert (sent, refused.status, tools.calls) == ([], REFUSED, calls_before), tool.__name__
        assert refused.meaning.startswith(" ".join([*limits, "A "])), refused.meaning
        assert [limit for limit in (PARTY, IN_BETWEEN, OUTSIDE_THE_WINDOW) if limit in refused.meaning] == limits
        assert status in refused.meaning and "This call sent nothing to the booking system." in refused.meaning
        assert "party size" not in refused.meaning and "another date or time" not in refused.meaning


@pytest.mark.parametrize("arrange, status", [
    (hold_unanswered, "The table could not be held, because the booking system did not answer."),
    (release_unanswered, "The hold could not be released, and nothing was booked."),
    (change_release_unanswered, "The earlier hold could not be released, so no new table can be proposed."),
], ids=lambda value: getattr(value, "__name__", None))
def test_booking_and_release_after_a_call_that_got_no_answer_say_what_it_left_not_done(cafe, arrange, status):
    """Should refuse a booking and a release after a hold or release call that got no answer, sending nothing, with a
    meaning that says what that call left not done, and not that no table is held, which may be false (R-16)."""
    tools = held_tools(cafe)
    tools.visitor_message()
    arrange(tools, cafe)
    tools.visitor_message()
    tools.record_yes(TERMS)
    for tool in (tools.book, tools.release):
        sent, refused = cafe.run(tool())
        assert (sent, refused.status) == ([], REFUSED), tool.__name__
        assert status in refused.meaning and "No table is held" not in refused.meaning


@pytest.mark.parametrize("minutes_on, changed, limits", [(1, replace(SOON, party_size=6), [OUTSIDE_THE_WINDOW]),
                                                         (1, replace(SOON, time="07:45", party_size=6), [IN_BETWEEN]),
                                                         (0, replace(SOON, date="2026-11-21", party_size=6), [])],
                         ids=["less than 30 minutes away", "a time in between", "inside the window"])
def test_change_whose_release_gets_no_answer_names_first_the_limit_the_changed_terms_break(cafe, minutes_on, changed,
                                                                                          limits):
    """Should tell the agent, when the release a change sends first gets no answer, first each limit the changed terms
    break on the test's clock, such as a start by then less than 30 minutes away (SC-51), then that the earlier hold
    could not be released; and name no limit for a change inside the window (R-16, C-28, D-17)."""
    tools = BookingTools(cafe.clock)
    tools.visitor_message()
    cafe.run(tools.hold(SOON), ANSWERED)
    cafe.clock.move_on(timedelta(minutes=minutes_on))
    tools.visitor_message()  # "Yes, but please make it 6 people instead of 8."
    sent, outcome = cafe.run(tools.change(changed), *unanswered_twice(did_work=False))
    assert sent == [SystemCall(RELEASE, {"hold_id": "H-1"})] * 2
    assert outcome.status == UNKNOWN
    assert outcome.meaning.startswith(" ".join([*limits, "The booking system did not answer"])), outcome.meaning
    assert "The earlier hold could not be released, so no new table can be proposed." in outcome.meaning
    assert "another date or time" not in outcome.meaning


def test_change_to_a_table_whose_hold_expired_twice_whose_release_gets_no_answer_says_it_could_not_be_booked(cafe):
    """Should tell the agent, when another table is held and the visitor asks again for a table whose hold expired
    twice, and the release sent first gets no answer, that the hold could not be released and that table could not be
    booked; and say the same in every later refusal (R-16, R-10)."""
    tools = held_tools(cafe)
    expire(tools, cafe)
    cafe.run(tools.hold(TERMS), ANSWERED)
    expire(tools, cafe)
    tools.visitor_message()
    cafe.run(tools.hold(replace(TERMS, time="20:00")), ANSWERED)
    tools.visitor_message()  # "Could I have the 19:00 table after all?"
    sent, outcome = cafe.run(tools.change(TERMS), *unanswered_twice(did_work=False))
    assert (sent, outcome.status) == ([SystemCall(RELEASE, {"hold_id": "H-3"})] * 2, UNKNOWN)
    status = "The hold could not be released, and the table asked for could not be booked: its hold expired 2 times."
    assert status in outcome.meaning
    tools.visitor_message()
    sent, refused = cafe.run(tools.hold(TERMS))
    assert (sent, refused.status) == ([], REFUSED)
    assert status in refused.meaning
