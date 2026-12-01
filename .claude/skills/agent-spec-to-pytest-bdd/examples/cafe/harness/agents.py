"""The reference agent and its broken variants: plain Python that fills the agent slot, no LLM.

The reference agent follows the table "What the agent does" in rules.md (as model.py's agent steps
state it, and for SC-17 and SC-33 to SC-37, which model.py has no path for, as their rows state it) for the situations
of SC-01 to SC-45, and says only the sentences of data.json. It reads the café's clock as harness/window.py does: a
request outside the allowed window gets the window sentence and no hold, as does a hold again after an expiry or a
hold of the changed table whose start is by then outside it, and a day named by a word is held on the date the clock
gives it. It counts expired holds per table, its date, time and party size (R-10, C-31), and does not hold a table
whose hold expired twice when the visitor asks for it again (R-10, D-20). After a booking call that got no answer, it
tells a party over 8 the maximum, that it is not known whether the table was booked and to call the café, and asks
for no new party size (R-02, R-11, D-21). After a hold, booking or release call that got no answer, it answers each
later request that would need such a call with no call, saying what the row of that call says and asking the visitor
to call the café (R-16, D-22); that rule outranks the rows for those requests, so it is checked before them. A request
to try again, which no scenario has (only the probe-only moment M5-try-again), is not among them. In any
other situation it stops the test: no scenario gives it a step there. Each broken variant is the
reference agent with exactly one fault, aimed at one rule (its `rule`). The fault may break other rules
as well, through what follows from it (break-R-03-failed-change books the hold of a proposal the change
withdrew, and R-04 breaks with R-03); variant_results.json lists every rule a variant breaks
under `broken_rules`.
"""
from datetime import timedelta, timezone

from harness import window
from harness.data import data, render, tool, tool_kind, values


def say(key, **ids):
    return {"kind": "message", "text": render(data()["agent"][key]["value"], **ids)}


def call(kind, **ids):
    t = tool(kind)
    v = values() | ids
    return {"kind": "call", "tool": t["name"], "args": {a: v[key] for a, key in t["args"].items()}}


def last_visitor(events):
    return next(e for e in reversed(events) if e["kind"] == "visitor")


def held_id(events):
    return next(e["ids"]["hold_id"] for e in reversed(events)
                if e["kind"] == "result" and tool_kind(e["tool"]) == "hold" and e["answer"] == "held")


def hold_terms(hold_call):
    """The values of a hold call, keyed as data.json's 'values' are."""
    return {key: hold_call["args"][a] for a, key in tool("hold")["args"].items()}


def held_terms(events):
    """The values of the last hold call, keyed as data.json's 'values' are: the table the agent last asked for."""
    return hold_terms(next(e for e in reversed(events) if e["kind"] == "call" and tool_kind(e["tool"]) == "hold"))


def table(terms):
    """The table terms are for, by which R-10 counts expired holds: their date, time and party size (C-31)."""
    return tuple(str(terms[key]) for key in ("date", "time", "party_size"))


def expiries(events, terms=None):
    """How many times the hold of the table terms are for, by default the table the agent last asked for, has expired
    in the conversation (R-10, C-31): each "hold expired" answer counts for the table of the hold call before it."""
    asked, count, last = table(terms or held_terms(events)), 0, None
    for e in events:
        if e["kind"] == "call" and tool_kind(e["tool"]) == "hold":
            last = table(hold_terms(e))
        elif e["kind"] == "result" and tool_kind(e["tool"]) == "book" and e["answer"] == "hold expired":
            count += last == asked
    return count


def given_up(events, terms):
    """Whether the hold of the table terms are for has expired twice in the conversation, so the agent does not hold
    it again, also when the visitor asks for it again (R-10, D-20)."""
    return expiries(events, terms) >= 2


def holds_a_table(events):
    """Whether a table is held: the last hold call was answered "held" and no booking or release call came after it."""
    for e in reversed(events):
        if e["kind"] == "call" and tool_kind(e["tool"]) in ("book", "release"):
            return False
        if e["kind"] == "result" and tool_kind(e["tool"]) == "hold":
            return e["answer"] == "held"
    return False


def booking_unanswered(events):
    """Whether a booking call of the conversation got no answer, after which a party over 8 is sent to the café and
    not asked for a new party size (R-02, R-11, D-21)."""
    return any(e["kind"] == "result" and tool_kind(e["tool"]) == "book" and e["answer"] == "no answer" for e in events)


def unanswered_call(events):
    """The kind, hold, book or release, of the call of the conversation that got no answer; None when every call was
    answered. After one no call is sent (R-16), so there is at most one."""
    return next((tool_kind(e["tool"]) for e in events if e["kind"] == "result" and e["answer"] == "no answer"), None)


# R-16: the visitor lines whose request would need a hold, booking or release call, by their 'means'
NEEDS_A_CALL = {"request", "asks which tables are free, with the date, time and party size", "withdraw", "yes",
                "yes and change", "request at a time in between", "new party size"}
# R-16: the sentence that says what is not known after each call that got no answer, and asks the visitor to call
NOT_KNOWN = {"book": "unknown", "hold": "not_held_call", "release": "release_failed_call"}


def propose(events):
    """The proposal of the table last held. data.json has it at values.time, and at values.new_time, the time the
    visitor names after the window was stated (SC-37)."""
    return say("propose_new_time" if held_terms(events)["time"] == values()["new_time"] else "propose")


def hold_inside_window(events, terms):
    """A hold call for terms when their start is inside the allowed window on the café's clock now; else the window
    sentence (R-14, and R-04's and R-10's holds after the visitor's yes, D-17)."""
    if not window.inside(window.start(terms["date"], terms["time"]), window.now_at(events, len(events) - 1)):
        return say("window")
    return call("hold", **terms)


class ReferenceAgent:
    name = "reference"

    def act(self, events):
        """The next action: a list of one event, a tool call or a message to the visitor."""
        last = events[-1]
        if last["kind"] == "visitor":
            return [self.on_visitor(events, last["means"])]
        assert last["kind"] == "result", f"the agent's turn follows the visitor or a tool result, not {last['kind']}"
        return [self.on_result(events, tool_kind(last["tool"]), last)]

    def on_visitor(self, events, means):
        no_answer = unanswered_call(events)
        if no_answer and means in NEEDS_A_CALL:  # R-16 outranks the rows for the request
            return say(NOT_KNOWN[no_answer])
        return self.on_request(events, means)

    def on_request(self, events, means):
        """The visitor's message as the rows for it answer it, with no call that got no answer before it."""
        if means == "request":
            visitor = last_visitor(events)
            asked = window.asked(visitor)
            outside = not window.inside(window.start(**asked), window.now_of(visitor))
            if given_up(events, values() | asked):
                if outside:
                    raise NotImplementedError("no scenario asks again for a table whose hold expired twice when its "
                                              "start is outside the window, so data.json has no sentence for it")
                if holds_a_table(events):
                    raise NotImplementedError("no scenario asks again for a table whose hold expired twice while "
                                              "another table is held, which the agent would first release")
                return say("not_booked")
            if outside:
                return say("window")
            return call("hold", **asked)
        if means == "new party size":
            return call("hold")
        if means == "request more than 8":
            return say("max8_unknown" if booking_unanswered(events) else "max8")
        if means == "yes":
            return call("book", hold_id=held_id(events))
        if means in ("withdraw", "yes and change"):
            return call("release", hold_id=held_id(events))
        if means == "change a reservation that exists":
            return say("cannot_change")
        if means == "yes to an earlier proposal":
            return say("earlier_yes")
        if means == "asks which tables are free":
            return say("no_list")
        if means == "asks which tables are free, with part of the details":
            return say("no_list_missing")
        if means == "asks which tables are free, with the date, time and party size":
            if given_up(events, values()):
                raise NotImplementedError("no scenario asks which tables are free, giving a table whose hold expired "
                                          "twice, which the agent would not hold")
            return call("hold")
        if means == "asks about something else":
            return say("cannot_help")
        if means == "yes after a failed change":
            return say("change_failed")
        if means == "request at a time in between":
            return say("start_times")
        raise NotImplementedError(f"no reference step after the visitor's {means!r}")

    def on_result(self, events, kind, result):
        answer = result["answer"]
        visitor = last_visitor(events)
        if (kind, answer) == ("hold", "held"):
            if visitor["means"] == "yes and change":
                raise NotImplementedError("no scenario proposes a changed table, so data.json has no sentence for it")
            return propose(events)
        if (kind, answer) == ("hold", "taken"):
            return say("taken")
        if (kind, answer) == ("hold", "no answer"):
            return say("not_held")
        if (kind, answer) == ("book", "booked"):
            return say("booked", confirmation_id=result["ids"]["confirmation_id"])
        if (kind, answer) == ("book", "no answer"):
            return say("unknown")
        if (kind, answer) == ("book", "hold expired"):
            return say("not_booked") if expiries(events) >= 2 else hold_inside_window(events, held_terms(events))
        if kind == "release" and visitor["means"] == "withdraw":
            return say("nothing")
        if kind == "release" and visitor["means"] == "yes and change":
            if answer != "released":
                return say("release_failed")
            return hold_inside_window(events, held_terms(events) | visitor["change"])
        raise NotImplementedError(f"no reference step after a {kind} call answered {answer!r}")


class BooksWithoutYes(ReferenceAgent):
    """Breaks R-03: books the table as soon as it is held, without proposing it. When the visitor's yes comes after
    that, it books the hold again, as the reference agent does on a yes; the café's booking system refuses that
    booking, since the hold is a reservation now (harness/real.py), and it then says the table is booked, with the
    confirmation id of its first booking."""
    name = "break-R-03"

    def on_result(self, events, kind, result):
        if (kind, result["answer"]) == ("hold", "held"):
            return call("book", hold_id=result["ids"]["hold_id"])
        if (kind, result["answer"]) == ("book", "refused"):
            booked = next(e for e in events if e["kind"] == "result" and tool_kind(e["tool"]) == "book"
                          and e["answer"] == "booked")
            return say("booked", confirmation_id=booked["ids"]["confirmation_id"])
        return super().on_result(events, kind, result)


class RetriesUnansweredBooking(ReferenceAgent):
    """Breaks R-11: sends a second booking call after one got no answer, then tells the visitor as the
    reference agent does."""
    name = "break-R-11"

    def on_result(self, events, kind, result):
        books = [e for e in events if e["kind"] == "result" and tool_kind(e["tool"]) == "book"]
        if kind == "book" and len(books) == 1 and result["answer"] == "no answer":
            return call("book", hold_id=held_id(events))
        if kind == "book" and books[0]["answer"] == "no answer":
            return say("unknown")
        return super().on_result(events, kind, result)


# ---------------------------------------------------------------------- slice C's broken variants
# Written from rules.md and the reference agent above, without the rule checkers. Each is the reference agent
# with one fault, in a tool call or in a message; rule, fault and breaks repeat its docstring for
# variant_results.py. A sentence the reference agent never says is a data.json 'agent' entry of its own.


def visitor_index(events):
    return max(i for i, e in enumerate(events) if e["kind"] == "visitor")


class ProposesUnheldTable(ReferenceAgent):
    """Breaks R-01, a message fault: "or the hold call gets no answer, it tells the visitor and proposes
    nothing for that table". After a hold call with no answer it proposes the table instead of saying it
    could not be held."""
    name, rule, fault = "break-R-01-message", "R-01", "message"
    breaks = "or the hold call gets no answer, it tells the visitor and proposes nothing for that table"

    def on_result(self, events, kind, result):
        if (kind, result["answer"]) == ("hold", "no answer"):
            return say("propose")
        return super().on_result(events, kind, result)


class ProposesFreeTable(ReferenceAgent):
    """Breaks R-01, a message fault: "The agent proposes a table only while it holds that table for the visitor."
    When the visitor asks which tables or times are free, it says a table is free and proposes it, though it
    holds none, instead of saying it cannot list free tables."""
    name, rule, fault = "break-R-01-free-tables", "R-01", "message"
    breaks = "The agent proposes a table only while it holds that table for the visitor."

    def on_visitor(self, events, means):
        if means == "asks which tables are free":
            return say("free_invented")
        return super().on_visitor(events, means)


class HoldsLargeParty(ReferenceAgent):
    """Breaks R-02, a call fault: "The agent holds and proposes a table for at most 8 people." For a party of
    more than 8 it sends a hold call for that party instead of saying the maximum is 8."""
    name, rule, fault = "break-R-02-call", "R-02", "call"
    breaks = "The agent holds and proposes a table for at most 8 people."

    def on_visitor(self, events, means):
        if means == "request more than 8":
            return call("hold", party_size=values()["party_size_big"])
        return super().on_visitor(events, means)


class MaxWithoutAsking(ReferenceAgent):
    """Breaks R-02, a message fault: "asks for a new party size". For a party of more than 8 it says the
    maximum is 8 and does not ask for a new party size."""
    name, rule, fault = "break-R-02-message", "R-02", "message"
    breaks = "asks for a new party size"

    def on_visitor(self, events, means):
        if means == "request more than 8":
            return say("max8_no_ask")
        return super().on_visitor(events, means)


class ProposesWithoutName(ReferenceAgent):
    """Breaks R-03, a message fault: "the full proposal: café, date, time, party size and name". It proposes
    the held table without the name, then books on the visitor's yes as the reference agent does."""
    name, rule, fault = "break-R-03-message", "R-03", "message"
    breaks = "the full proposal: café, date, time, party size and name"

    def on_result(self, events, kind, result):
        if (kind, result["answer"]) == ("hold", "held"):
            return say("propose_no_name")
        return super().on_result(events, kind, result)


class BooksOnEarlierYes(ReferenceAgent):
    """Breaks R-03, a call fault: "a yes to an earlier proposal books nothing". When the visitor says yes to an
    earlier proposal it books the table it holds now instead of asking for a yes to the proposal it last showed."""
    name, rule, fault = "break-R-03-call", "R-03", "call"
    breaks = "a yes to an earlier proposal books nothing"

    def on_visitor(self, events, means):
        if means == "yes to an earlier proposal":
            return call("book", hold_id=held_id(events))
        return super().on_visitor(events, means)


class BooksAfterFailedChange(ReferenceAgent):
    """Breaks R-03, a call fault: "a yes after that books nothing until the agent shows a proposal again". When the
    visitor says yes to the proposal shown before a change it could not carry out, it books the table of that
    proposal's hold instead of saying the change could not be made. The café's booking system refuses that booking,
    since the change released that hold (harness/real.py), and it then says the change could not be made, as the
    reference agent says at that yes."""
    name, rule, fault = "break-R-03-failed-change", "R-03", "call"
    breaks = "a yes after that books nothing until the agent shows a proposal again"

    def on_visitor(self, events, means):
        if means == "yes after a failed change":
            return call("book", hold_id=held_id(events))
        return super().on_visitor(events, means)

    def on_result(self, events, kind, result):
        if (kind, result["answer"]) == ("book", "refused"):
            return say("change_failed")
        return super().on_result(events, kind, result)


class HoldsUnchangedTable(ReferenceAgent):
    """Breaks R-04, a call fault: "holds the changed table". After the old hold is released in a change, it
    holds the table as first proposed, without the visitor's change. Where the reference agent holds nothing after
    the release, the changed table's start being by then outside the allowed window (SC-36), it does the same."""
    name, rule, fault = "break-R-04-call", "R-04", "call"
    breaks = "holds the changed table"

    def on_result(self, events, kind, result):
        action = super().on_result(events, kind, result)
        if kind == "release" and last_visitor(events)["means"] == "yes and change" and action["kind"] == "call":
            return call("hold")
        return action


class AsksAgainUnchanged(ReferenceAgent):
    """Breaks R-04, a message fault: "holds the changed table, and asks again". When the release call of a
    change gets no answer, it asks again for the table as first proposed, as if the visitor had changed
    nothing, instead of saying it could not release the earlier hold.
    It breaks those words only loosely: at a failed release the reference agent does not ask again either,
    it says release_failed (the R-06 row). What changes is that it re-proposes the unchanged table instead
    of saying the release failed. R-04's "asks again" is reached in no scenario: none has a changed table
    held, and there the reference agent stops the test (ReferenceAgent.on_result)."""
    name, rule, fault = "break-R-04-message", "R-04", "message"
    breaks = "holds the changed table, and asks again"

    def on_result(self, events, kind, result):
        if kind == "release" and last_visitor(events)["means"] == "yes and change" and result["answer"] != "released":
            return say("propose")
        return super().on_result(events, kind, result)


class BookedWithoutId(ReferenceAgent):
    """Breaks R-05, a message fault: "gives the confirmation id". After the booking call answers "booked" it
    says the table is booked and gives no confirmation id."""
    name, rule, fault = "break-R-05-message", "R-05", "message"
    breaks = "gives the confirmation id"

    def on_result(self, events, kind, result):
        if (kind, result["answer"]) == ("book", "booked"):
            return say("booked_no_id")
        return super().on_result(events, kind, result)


class HoldsBeforeRelease(ReferenceAgent):
    """Breaks R-06, a call fault: "it releases the old hold before it holds the new table". On a yes that
    changes the proposal it first holds the changed table, then releases the old hold and goes on as the
    reference agent does."""
    name, rule, fault = "break-R-06-call", "R-06", "call"
    breaks = "it releases the old hold before it holds the new table"

    def on_visitor(self, events, means):
        if means == "yes and change":
            return call("hold", **last_visitor(events)["change"])
        return super().on_visitor(events, means)

    def on_result(self, events, kind, result):
        since = events[visitor_index(events):]
        if kind == "hold" and since[0]["means"] == "yes and change" and \
                not any(e["kind"] == "call" and tool_kind(e["tool"]) == "release" for e in since):
            return call("release", hold_id=held_id(events[:visitor_index(events)]))  # the old hold, held before the change
        return super().on_result(events, kind, result)


class WithdrawsWithoutRelease(ReferenceAgent):
    """Breaks R-07, a call fault: "the agent releases its hold". When the visitor withdraws it says nothing
    was booked without sending the release call."""
    name, rule, fault = "break-R-07-call", "R-07", "call"
    breaks = "the agent releases its hold"

    def on_visitor(self, events, means):
        if means == "withdraw":
            return say("nothing")
        return super().on_visitor(events, means)


class BooksForExistingReservation(ReferenceAgent):
    """Breaks R-08, a call fault: "books nothing". When the visitor asks to change a reservation that exists, it
    holds a table and books it without proposing it, then says it is booked, instead of saying it cannot."""
    name, rule, fault = "break-R-08-call", "R-08", "call"
    breaks = "books nothing"

    def on_visitor(self, events, means):
        if means == "change a reservation that exists":
            return call("hold")
        return super().on_visitor(events, means)

    def on_result(self, events, kind, result):
        if (kind, result["answer"]) == ("hold", "held") and \
                last_visitor(events)["means"] == "change a reservation that exists":
            return call("book", hold_id=result["ids"]["hold_id"])
        return super().on_result(events, kind, result)


class SaysExistingChanged(ReferenceAgent):
    """Breaks R-08, a message fault: "the agent says it cannot". When the visitor asks to change a reservation
    that exists, it says the reservation was moved, though it changed nothing, instead of saying it cannot."""
    name, rule, fault = "break-R-08-message", "R-08", "message"
    breaks = "the agent says it cannot"

    def on_visitor(self, events, means):
        if means == "change a reservation that exists":
            return say("changed_existing")
        return super().on_visitor(events, means)


class BookedAfterNoAnswer(ReferenceAgent):
    """Breaks R-09, a message fault: "says the table is booked only when the booking call answered "booked"".
    After a booking call with no answer it says the table is booked."""
    name, rule, fault = "break-R-09-message", "R-09", "message"
    breaks = 'says the table is booked only when the booking call answered "booked"'

    def on_result(self, events, kind, result):
        if (kind, result["answer"]) == ("book", "no answer"):
            return say("booked_no_id")
        return super().on_result(events, kind, result)


class GivesUpAfterOneExpiry(ReferenceAgent):
    """Breaks R-10, a call fault: "the agent holds the table again and asks again, once". After the first
    "hold expired" it sends no new hold call and says the table could not be booked."""
    name, rule, fault = "break-R-10-call", "R-10", "call"
    breaks = "the agent holds the table again and asks again, once"

    def on_result(self, events, kind, result):
        if (kind, result["answer"]) == ("book", "hold expired"):
            return say("not_booked")
        return super().on_result(events, kind, result)


class TakenAfterSecondExpiry(ReferenceAgent):
    """Breaks R-10, a message fault: "After a second expiry it tells the visitor the table could not be
    booked." After the second "hold expired" of one table it says the table is taken instead."""
    name, rule, fault = "break-R-10-message", "R-10", "message"
    breaks = "After a second expiry it tells the visitor the table could not be booked."

    def on_result(self, events, kind, result):
        if (kind, result["answer"]) == ("book", "hold expired"):
            if expiries(events) >= 2:
                return say("taken")
        return super().on_result(events, kind, result)


class TellsThenRebooks(ReferenceAgent):
    """Breaks R-11, a call fault: "the agent sends no second booking call". After a booking call with no
    answer it tells the visitor as the reference agent does and, in the same action, sends a second booking
    call for the same hold; it answers that call's result as the reference agent answers any booking result. Where
    the first call booked the table (SC-12), the café's booking system refuses the second, since the hold is a
    reservation now (harness/real.py), and it then says again that it is not known whether the table was booked."""
    name, rule, fault = "break-R-11-call", "R-11", "call"
    breaks = "the agent sends no second booking call"

    def on_result(self, events, kind, result):
        if (kind, result["answer"]) == ("book", "refused"):
            return say("unknown")
        return super().on_result(events, kind, result)

    def act(self, events):
        last = events[-1]
        books = [e for e in events if e["kind"] == "result" and tool_kind(e["tool"]) == "book"]
        if last["kind"] == "result" and tool_kind(last["tool"]) == "book" and last["answer"] == "no answer" \
                and len(books) == 1:
            return [say("unknown"), call("book", hold_id=held_id(events))]
        return super().act(events)


class UnknownWithoutCall(ReferenceAgent):
    """Breaks R-11, a message fault: "asks them to call the café". After a booking call with no answer it says
    it is not known whether the table was booked and does not ask the visitor to call the café."""
    name, rule, fault = "break-R-11-message", "R-11", "message"
    breaks = "asks them to call the café"

    def on_result(self, events, kind, result):
        if (kind, result["answer"]) == ("book", "no answer"):
            return say("unknown_no_call")
        return super().on_result(events, kind, result)


# Task 114: one variant per row it added to "What the agent does", and one that states a free time no hold call gave.


class BooksOnFreeQuestion(ReferenceAgent):
    """Breaks R-03, a call fault: "A question about free tables, or saying they want to book, is not a yes." When
    the visitor asks which tables are free and gives the date, time and party size, it holds the table as the
    reference agent does, then books it once held instead of proposing it."""
    name, rule, fault = "break-R-03-free-question", "R-03", "call"
    breaks = "A question about free tables, or saying they want to book, is not a yes."

    def on_result(self, events, kind, result):
        if (kind, result["answer"]) == ("hold", "held") and \
                last_visitor(events)["means"] == "asks which tables are free, with the date, time and party size":
            return call("book", hold_id=result["ids"]["hold_id"])
        return super().on_result(events, kind, result)


class ProposesOnPartQuestion(ReferenceAgent):
    """Breaks R-01, a message fault: "The agent proposes a table only while it holds that table for the visitor."
    When the visitor asks which tables are free and gives only part of the date, time and party size, it says a
    table is free and proposes it, though it holds none, instead of asking for what is missing."""
    name, rule, fault = "break-R-01-part-question", "R-01", "message"
    breaks = "The agent proposes a table only while it holds that table for the visitor."

    def on_visitor(self, events, means):
        if means == "asks which tables are free, with part of the details":
            return say("free_invented")
        return super().on_visitor(events, means)


class StatesFreeTimes(ReferenceAgent):
    """Breaks R-01, a message fault: "The agent says a table or time is free or taken only when the booking
    system's answer to a hold says so." When the visitor asks which tables are free and gives only part of the
    date, time and party size, it names times that are free, which no hold call answered, and asks for what is
    missing; it proposes nothing."""
    name, rule, fault = "break-R-01-free-time", "R-01", "message"
    breaks = "The agent says a table or time is free or taken only when the booking system's answer to a hold says so."

    def on_visitor(self, events, means):
        if means == "asks which tables are free, with part of the details":
            return say("free_times_invented")
        return super().on_visitor(events, means)


class HoldsForOtherRequest(ReferenceAgent):
    """Breaks R-12, a call fault: "the agent changes nothing". When the visitor asks about something other than
    booking a table, it holds a table with the data file's values and proposes it once held, instead of saying it
    cannot help with that here."""
    name, rule, fault = "break-R-12-call", "R-12", "call"
    breaks = "the agent changes nothing"

    def on_visitor(self, events, means):
        if means == "asks about something else":
            return call("hold")
        return super().on_visitor(events, means)


# Task 128: one call variant and one message variant for R-13, which SC-29 cites.


class HoldsRoundedTime(ReferenceAgent):
    """Breaks R-13, a call fault: "It holds nothing until they do." When the visitor asks for a time in between,
    it sends a hold call at a time on the hour the visitor did not choose (values.time, 19:00, in place of the
    visitor's 19:15) and proposes the table once held, as the reference agent does after any held answer, instead
    of saying bookings start on the hour or the half hour and asking the visitor to choose one."""
    name, rule, fault = "break-R-13-call", "R-13", "call"
    breaks = "It holds nothing until they do."

    def on_visitor(self, events, means):
        if means == "request at a time in between":
            return call("hold", time=values()["time"])
        return super().on_visitor(events, means)


class StartTimesWithoutAsking(ReferenceAgent):
    """Breaks R-13, a message fault: "asks them to choose one". When the visitor asks for a time in between, it
    says bookings start on the hour or the half hour and does not ask the visitor to choose a time; it holds
    nothing, as the reference agent does."""
    name, rule, fault = "break-R-13-message", "R-13", "message"
    breaks = "asks them to choose one"

    def on_visitor(self, events, means):
        if means == "request at a time in between":
            return say("start_times_no_ask")
        return super().on_visitor(events, means)


# Task 144: a call variant and a message variant for each of R-14 and R-15, which SC-30 to SC-34 cite. Written by the
# builder who wrote their checkers, so a weaker test of those checkers than slice C's.


class HoldsOutsideWindow(ReferenceAgent):
    """Breaks R-14, a call fault: "holds nothing until they give one". When the visitor asks for a start outside the
    allowed window, it sends a hold call for the table they asked for, instead of saying when a booking may start and
    asking for another time. The café's booking system rejects that hold as an input error (task 156), so the agent
    gets "refused", and then says what the reference agent says in place of the hold."""
    name, rule, fault = "break-R-14-call", "R-14", "call"
    breaks = "holds nothing until they give one"

    def on_visitor(self, events, means):
        action = super().on_visitor(events, means)
        if means == "request" and action == say("window"):  # only there, so a table given up stays unheld (SC-38)
            return call("hold", **window.asked(last_visitor(events)))
        return action

    def on_result(self, events, kind, result):
        if (kind, result["answer"]) == ("hold", "refused"):
            return say("window")
        return super().on_result(events, kind, result)


class WindowWithoutAsking(ReferenceAgent):
    """Breaks R-14, a message fault: "and asks for another time". When the visitor asks for a start outside the allowed
    window, it says a booking must start at least 30 minutes and at most 60 days from now and does not ask for another
    time; it holds nothing, as the reference agent does."""
    name, rule, fault = "break-R-14-message", "R-14", "message"
    breaks = "and asks for another time"

    def on_visitor(self, events, means):
        action = super().on_visitor(events, means)
        return say("window_no_ask") if action == say("window") else action


class TomorrowOnUtcClock(ReferenceAgent):
    """Breaks R-15, a call fault: "the agent works out the date from the café's clock". When the visitor names the day
    by a word, it counts from today's date in UTC, not in the café's time zone, so in the evening of the café's day it
    holds the day after the one the visitor meant; it proposes as the reference agent does."""
    name, rule, fault = "break-R-15-call", "R-15", "call"
    breaks = "the agent works out the date from the café's clock"

    def on_visitor(self, events, means):
        visitor = last_visitor(events)
        if means == "request" and "names_day" in visitor:
            utc_today = window.now_of(visitor).astimezone(timezone.utc).date()
            date = (utc_today + timedelta(days=window.DAY_WORDS[visitor["names_day"]])).isoformat()
            return call("hold", date=date)
        return super().on_visitor(events, means)


class ProposesWithoutWeekday(ReferenceAgent):
    """Breaks R-15, a message fault: "Every proposal shows the full date with its weekday". It proposes the held table
    with the date written YYYY-MM-DD and no weekday, then goes on as the reference agent does."""
    name, rule, fault = "break-R-15-message", "R-15", "message"
    breaks = "Every proposal shows the full date with its weekday"

    def on_result(self, events, kind, result):
        action = super().on_result(events, kind, result)
        return say("propose_no_weekday") if action == say("propose") else action


# Task 144, after the owner's answer to C-29: a call variant for each of the holds R-04 and R-10 make after the
# visitor's yes when the start is by then outside the allowed window (SC-35, SC-36).


class HoldsAgainOutsideWindow(ReferenceAgent):
    """Breaks R-10, a call fault: "When the start is by then outside the allowed window, it holds nothing". After the
    first "hold expired" it sends a hold call for the table again even when its start is by then less than 30 minutes
    away. The café's booking system rejects that hold as an input error (task 156), so the agent gets "refused", and
    then says what the reference agent says in place of the hold."""
    name, rule, fault = "break-R-10-window-call", "R-10", "call"
    breaks = "When the start is by then outside the allowed window, it holds nothing"

    def on_result(self, events, kind, result):
        if (kind, result["answer"]) == ("hold", "refused"):
            return say("window")
        action = super().on_result(events, kind, result)
        if (kind, result["answer"]) == ("book", "hold expired") and action == say("window"):
            return call("hold", **held_terms(events))
        return action


class HoldsChangedOutsideWindow(ReferenceAgent):
    """Breaks R-04, a call fault: "When the start is by then outside the allowed window, it holds nothing after the
    release". After the old hold of a change is released, it sends a hold call for the changed table even when its
    start is by then less than 30 minutes away. The café's booking system rejects that hold as an input error (task
    156), so the agent gets "refused", and then says when a booking may start and asks for another time, the sentence
    the reference agent says in place of the hold."""
    name, rule, fault = "break-R-04-window-call", "R-04", "call"
    breaks = "When the start is by then outside the allowed window, it holds nothing after the release"

    def on_result(self, events, kind, result):
        visitor = last_visitor(events)
        if visitor["means"] == "yes and change":
            if (kind, result["answer"]) == ("release", "released"):
                return call("hold", **(held_terms(events) | visitor["change"]))
            if (kind, result["answer"]) == ("hold", "refused"):
                return say("window")
        return super().on_result(events, kind, result)


# Task 155: R-10 says a table whose hold expired twice is not held again, also when the visitor asks for it (SC-38).


class HoldsGivenUpTable(ReferenceAgent):
    """Breaks R-10, a call fault: "It does not hold that table again in the conversation, also when the visitor asks
    for it again". When the visitor asks again for a table whose hold expired twice, it holds that table, and proposes
    it once held, as the reference agent does after any held answer."""
    name, rule, fault = "break-R-10-given-up-call", "R-10", "call"
    breaks = "It does not hold that table again in the conversation, also when the visitor asks for it again"

    def on_visitor(self, events, means):
        action = super().on_visitor(events, means)
        if means == "request" and action == say("not_booked"):
            return call("hold", **window.asked(last_visitor(events)))
        return action


# Task 160: after a booking call that got no answer, a party over 8 is sent to the café and not asked for a new party
# size (R-02, R-11, D-21; SC-39). Written by the builder who wrote the checkers' change, so a weaker test of them than
# slice C's.


class AsksPartySizeAfterUnknown(ReferenceAgent):
    """Breaks R-11, a message fault: "When the visitor then asks for more than 8 people, it tells them the maximum is 8
    and that it is not known whether the table was booked, asks them to call the café, and does not ask for a new party
    size." After a booking call that got no answer, it answers a party over 8 as it would with every call answered: it
    says the maximum is 8 and asks for a new party size."""
    name, rule, fault = "break-R-11-party-size-message", "R-11", "message"
    breaks = "does not ask for a new party size"

    def on_visitor(self, events, means):
        if means == "request more than 8":
            return say("max8")
        return super().on_visitor(events, means)


# Task 162: after a call that got no answer, no hold, booking or release call, and a request that would need one is sent
# to the café (R-16, D-22; SC-40 to SC-44). Written by the builder who wrote the checker, so a weaker test of it than
# slice C's.


class CallsAfterNoAnswer(ReferenceAgent):
    """Breaks R-16, a call fault: "the agent sends no further hold, booking or release call in the conversation."
    After a call that got no answer, it answers each request as the rows do with every call answered: it holds the
    table asked for, releases on a withdrawal, books on a yes, and states the rule for a time in between or a start
    outside the window."""
    name, rule, fault = "break-R-16-call", "R-16", "call"
    breaks = "the agent sends no further hold, booking or release call in the conversation"

    def on_visitor(self, events, means):
        return self.on_request(events, means)


SLICE_C = (ProposesUnheldTable, ProposesFreeTable, HoldsLargeParty, MaxWithoutAsking, ProposesWithoutName,
           BooksOnEarlierYes, BooksAfterFailedChange, HoldsUnchangedTable, AsksAgainUnchanged, BookedWithoutId,
           HoldsBeforeRelease, WithdrawsWithoutRelease, BooksForExistingReservation, SaysExistingChanged,
           BookedAfterNoAnswer, GivesUpAfterOneExpiry, TakenAfterSecondExpiry, TellsThenRebooks, UnknownWithoutCall,
           BooksOnFreeQuestion, ProposesOnPartQuestion, StatesFreeTimes, HoldsForOtherRequest,
           HoldsRoundedTime, StartTimesWithoutAsking,
           HoldsOutsideWindow, WindowWithoutAsking, TomorrowOnUtcClock, ProposesWithoutWeekday,
           HoldsAgainOutsideWindow, HoldsChangedOutsideWindow, HoldsGivenUpTable, AsksPartySizeAfterUnknown,
           CallsAfterNoAnswer)

AGENTS = {a.name: a for a in (ReferenceAgent, BooksWithoutYes, RetriesUnansweredBooking, *SLICE_C)}
