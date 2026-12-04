"""The agent service's guards (serve.py; architecture notes, AD-9, and the owner's decision of 2026-12-03), through its
HTTP interface: the access codes, the day's total of the spend and its cap, counted on the throwaway store's table
of it (cafe_agent.spending), and the limit of visitor messages in a conversation. A stand-in Claude API answers the
model calls (tests/test_serve.py), with token counts the tests set, and the service reads the test's clock. No API
call."""
import json
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import serve
from cafe_agent.spending import Prices, Spending
from cafe_agent.window import TIME_ZONE
from test_serve import (CODE, CODES, PRICES, TESTER, claude, messages_sent, page, running,  # noqa: F401  (fixtures)
                        service, streamed_response)

# Prices at which each of the stand-in's model calls, of 1000 input and 30 output tokens, costs 5 US dollars, so two
# calls bring the day's total to the cap of 10 exactly
FIVE_DOLLAR_CALLS = Prices.parse(json.dumps({"input": 5000, "output": 0, "cache_write": 0, "cache_read": 0}))
CLOSED = (200, [("closed", {"text": serve.CLOSED})])


def reply(text="Which day, please?"):
    """The stand-in's response of a turn's one model call: a message, of 1000 input and 30 output tokens."""
    return streamed_response(("text", [text]))


def answered(page, conversation, text="A table, please."):
    """Whether the visitor's message got the agent's turn, ending with the agent's message."""
    status, turn = page.say(conversation, text)
    return status == 200 and [e for e, _ in turn[-2:]] == ["message", "end"]


def test_conversation_starts_only_with_an_access_code_the_setting_lists(page, claude):
    """Should start a conversation only for an access code the setting lists, answering any other code, or none, that
    it is not one the agent knows, with no conversation and no model call (AD-9)."""
    assert page.opening("made-up-code-9") == (403, {"text": serve.UNKNOWN_CODE})
    assert page.opening(TESTER) == (403, {"text": serve.UNKNOWN_CODE})  # a label is not a code
    assert page.opening(None) == (403, {"text": serve.UNKNOWN_CODE})
    status, opened = page.opening(f"  {CODE} ")  # as typed, with spaces around it
    assert status == 201 and opened["id"]
    assert claude.requests == []


def test_code_taken_out_of_the_setting_lets_no_new_turn_in_also_in_a_conversation_it_started(store, claude):
    """Should, once the service starts again with a code taken out of its setting, as the owner withdraws a code,
    answer the next message of a conversation that code started that it has ended, and start no new conversation with
    that code, sending nothing to the model; another tester's code still starts one (AD-9, AD-6)."""
    claude.responses += [reply(), reply()]
    codes = {**CODES, "made-up-code-2": "tester 2"}
    with running(service(store, claude, codes)) as before:
        withdrawn = before.open(CODE)
        assert answered(before, withdrawn)
    with running(service(store, claude, {"made-up-code-2": "tester 2"})) as after:
        assert after.say(withdrawn, "Tomorrow at 19:00.") == (404, [("ended", {"text": serve.ENDED})])
        assert after.opening(CODE) == (403, {"text": serve.UNKNOWN_CODE})
        assert len(claude.requests) == 1
        assert answered(after, after.open("made-up-code-2"))


def test_days_total_is_the_cost_of_each_model_call_from_its_token_counts_and_the_prices(store, claude, clock):
    """Should add to the day's total, after each model call, its cost from its input, output, cache write and cache
    read tokens at the prices of the setting, so a turn of two calls of known token counts leaves their sum (AD-9)."""
    claude.responses += [
        streamed_response(("tool", "visitor_said_yes", {"date": "2026-11-27", "time": "19:00", "party_size": 2,
                                                        "name": "Dana Lee"}), stop_reason="tool_use",
                          usage={"input_tokens": 1000, "output_tokens": 30, "cache_creation_input_tokens": 200,
                                 "cache_read_input_tokens": 5000}),
        streamed_response(("text", ["Nothing is held to book."]), usage={"input_tokens": 1200, "output_tokens": 50})]
    with running(service(store, claude, clock=clock)) as page:
        assert answered(page, page.open(), "Yes.")
    # (1000 x 2 + 30 x 10 + 200 x 2.5 + 5000 x 0.2) + (1200 x 2 + 50 x 10) US dollars a million tokens
    assert Spending(store, PRICES).spent(clock()) == Decimal("0.0038") + Decimal("0.0029")


def test_turn_is_refused_once_the_days_total_reached_the_cap_between_two_turns(store, claude, clock):
    """Should refuse, before any model call, each new turn of every conversation once the day's total has reached 10
    US dollars, with the message that the agent is closed until tomorrow, the conversation not ended (AD-9)."""
    claude.responses += [reply(), reply()]
    with running(service(store, claude, prices=FIVE_DOLLAR_CALLS, clock=clock)) as page:
        conversation = page.open()
        assert answered(page, conversation)
        assert answered(page, conversation)  # the day's total is now 10 US dollars
        assert page.say(conversation, "Tomorrow at 19:00.") == CLOSED
        assert page.say(page.open(), "A table, please.") == CLOSED
    assert len(claude.requests) == 2
    assert Spending(store, PRICES).spent(clock()) == Decimal(10)


def test_turn_under_way_when_the_days_total_reaches_the_cap_finishes_and_the_next_is_refused(store, claude, clock):
    """Should let a turn whose model call brings the day's total to the cap make its next model call and finish with
    the agent's message, the total passing the cap by that call's cost, and refuse the next turn (AD-9)."""
    claude.responses += [reply(),
                         streamed_response(("tool", "visitor_said_yes", {"date": "2026-11-27", "time": "19:00",
                                                                         "party_size": 2, "name": "Dana Lee"}),
                                           stop_reason="tool_use"),
                         reply("Nothing is held to book.")]
    with running(service(store, claude, prices=FIVE_DOLLAR_CALLS, clock=clock)) as page:
        conversation = page.open()
        assert answered(page, conversation)
        status, turn = page.say(conversation, "Yes.")  # its first call brings the total to 10
        assert (status, turn[-2:]) == (200, [("message", {"text": "Nothing is held to book."}), ("end", {})])
        assert page.say(conversation, "Book it.") == CLOSED
    assert len(claude.requests) == 3
    assert Spending(store, PRICES).spent(clock()) == Decimal(15)


def test_days_total_outlasts_a_restart_of_the_service_on_the_same_store(store, claude, clock):
    """Should keep the day's total in the café's database, so a service started again on the same store adds to it,
    and refuses a turn once it has reached the cap, as does one started after that (AD-9)."""
    claude.responses += [reply(), reply()]
    with running(service(store, claude, prices=FIVE_DOLLAR_CALLS, clock=clock)) as first:
        assert answered(first, first.open())
    with running(service(store, claude, prices=FIVE_DOLLAR_CALLS, clock=clock)) as second:
        assert answered(second, second.open())
        assert second.say(second.open(), "A table, please.") == CLOSED
    with running(service(store, claude, prices=FIVE_DOLLAR_CALLS, clock=clock)) as third:
        assert third.say(third.open(), "A table, please.") == CLOSED
    assert len(claude.requests) == 2
    assert Spending(store, PRICES).spent(clock()) == Decimal(10)


def test_days_total_starts_anew_at_midnight_on_the_cafes_clock(store, claude, clock):
    """Should count the day's total by the café's day, on its clock: a cap reached in the evening holds past midnight
    in UTC and until 23:59 on the café's clock, and a turn is let in again at 00:00 there, its call counted in the new
    day's total (AD-9)."""
    claude.responses += [reply(), reply(), reply()]
    # In UTC, as the service's clock gives the time
    clock.now = datetime(2026, 11, 20, 18, 30, tzinfo=TIME_ZONE).astimezone(timezone.utc)  # 23:30 UTC
    with running(service(store, claude, prices=FIVE_DOLLAR_CALLS, clock=clock)) as page:
        conversation = page.open()
        assert answered(page, conversation) and answered(page, conversation)
        clock.move_on(timedelta(hours=1))  # 19:30 on the café's clock, 00:30 on 21 November in UTC
        assert page.say(conversation, "A table, please.") == CLOSED
        clock.now = datetime(2026, 11, 20, 23, 59, tzinfo=TIME_ZONE).astimezone(timezone.utc)
        assert page.say(conversation, "A table, please.") == CLOSED
        clock.move_on(timedelta(minutes=1))  # midnight on the café's clock
        assert answered(page, conversation)
    spending = Spending(store, PRICES)
    assert (spending.spent(datetime(2026, 11, 20, 12, tzinfo=TIME_ZONE)), spending.spent(clock())) == (10, 5)


def test_conversation_answers_its_30th_visitor_message_and_refuses_the_31st_and_each_after_it(page, claude):
    """Should give the 30th visitor message of a conversation its turn, and refuse the 31st, and each after it, before
    any model call, with the message that the conversation reached its limit, as an ended conversation, which the
    page offers a new one after; a new conversation takes messages (the owner's decision of 2026-12-03)."""
    claude.responses += [reply() for _ in range(31)]
    conversation = page.open()
    for n in range(1, 31):
        assert answered(page, conversation, f"Message {n}."), n
    assert [said for role, said in messages_sent(claude.requests[-1]) if role == "user"][-1] == "Message 30."
    for n in (31, 32):
        assert page.say(conversation, f"Message {n}.") == (200, [("ended", {"text": serve.AT_LIMIT})])
    assert len(claude.requests) == 30
    assert answered(page, page.open(), "A table, please.")
    assert messages_sent(claude.requests[-1]) == [("user", "A table, please.")]
