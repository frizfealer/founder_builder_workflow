"""The reference agent and its broken variants: plain Python that fills the agent slot, no LLM.

The reference agent follows the table "What the agent does" in rules.md (as model.py's agent steps
state it, and for SC-17, SC-33 to SC-37 and SC-51, which model.py has no path for, as their rows state it) for the
situations of SC-01 to SC-63, and says only the sentences of data.json. It reads the café's clock as harness/window.py does: a
request outside the allowed window gets the window sentence and no hold, as does a hold again after an expiry or a
hold of the changed table whose start is by then outside it, and a day named by a word is held on the date the clock
gives it. It counts expired holds per table, its date, time and party size (R-10, C-31), and does not hold a table
whose hold expired twice when the visitor asks for it again (R-10, D-20). Each hold call it asks for carries a new
request key, the next of values.request_keys (C-39). When a hold, booking or release call gets no answer, its next
action is the same call once more, a hold with the same request key, as the café agent's booking tools send it (R-11,
D-25), and it
answers the repeat's answer as the rows answer that answer. From the turn the repeat also gets no answer, the call has
got no answer twice: it sends no further call, and its answer to that turn and to each later request that would need such a
call or breaks a limit says first the limit the request breaks, if any, or to a yes to the proposal shown before the
change that the change could not be made, then what the row of that call says could not be done or is not known, and
asks the visitor to call the café, in one sentence of data.json; it asks for no new party size or time (R-16, D-24).
That rule outranks the rows for those requests, so it is checked before them. When the AI model call of a turn fails
(the slot's 'model failure' event), it answers as the agent's program would, with no AI model: the fixed message that
it could not reply and to try again or call the café, with the table booked and its confirmation id when a booking
call answered "booked" earlier in that turn, and no call (R-17); after a call that got no answer twice, in that turn or
an earlier one, the message goes on with what R-16 says could not be done or is not known after that call, naming no
limit, in one sentence of data.json. A
request to try again, which no scenario has (only the probe-only moment M5-try-again), is not among the requests it
answers by R-16. In any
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


def hold_terms(hold):
    """The terms of a hold call, its date, time, party size and name, keyed as data.json's 'values' are: its values
    less its request key, which names the hold asked for, not the table."""
    return {key: hold["args"][a] for a, key in tool("hold")["args"].items()}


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


def sent_once_more(events, i):
    """Whether the call at event i is a call sent once more (R-11): the agent's next call, with only its messages
    between, after the first send of the same call, which got no answer. The call sent once more is never sent again,
    so a third send is not one."""
    if i < 0 or events[i]["kind"] != "call":
        return False
    j = i - 1
    while j >= 0 and events[j]["kind"] == "message":
        j -= 1
    return (j >= 1 and events[j]["kind"] == "result" and events[j]["answer"] == "no answer"
            and events[j - 1]["kind"] == "call"
            and (events[i]["tool"], events[i]["args"]) == (events[j - 1]["tool"], events[j - 1]["args"])
            and not sent_once_more(events, j - 1))


def hold_call(events, **ids):
    """A hold call of the values, with ids in their place, carrying the next of values.request_keys: a new key for
    each hold the agent asks for (C-39). The call sent once more is the first send's again, key and all (R-11)."""
    asked = sum(e["kind"] == "call" and tool_kind(e["tool"]) == "hold" and not sent_once_more(events, i)
                for i, e in enumerate(events))
    hold = call("hold", **ids)
    hold["args"][tool("hold")["request_key_arg"]] = values()["request_keys"][asked]
    return hold


def unanswered_call(events):
    """The call of the conversation that got no answer twice, when sent and when sent once more (R-11): hold, book,
    release during a change, or withdraw for the release call of a withdrawal; None when no call did. After one no call
    is sent (R-16), so there is at most one."""
    i = next((i for i, e in enumerate(events) if e["kind"] == "result" and e["answer"] == "no answer"
              and sent_once_more(events, i - 1)), None)
    if i is None:
        return None
    kind = tool_kind(events[i]["tool"])
    return "withdraw" if kind == "release" and last_visitor(events[:i])["means"] == "withdraw" else kind


def outside_window(visitor):
    """Whether the date and time a request names start outside the allowed window on the café's clock when the visitor
    wrote (R-14)."""
    return not window.inside(window.start(**window.asked(visitor)), window.now_of(visitor))


# R-16: the visitor lines whose request would need a hold, booking or release call and breaks no limit, by their 'means'
# (a request for a table at a start outside the window breaks one: first_after_no_answer)
NEEDS_A_CALL = {"request", "asks which tables are free, with the date, time and party size", "withdraw", "yes",
                "yes and change", "new party size"}
# R-16: what the agent says first, by the visitor line's 'means': the limit the request breaks, or that the change could
# not be made; the data.json sentence for it and what follows is '<first>_<what could not be done or is not known>'
FIRST = {"request more than 8": "max8", "request at a time in between": "start_times",
         "yes after a failed change": "change_not_made"}
# R-16: the sentence that says what could not be done or is not known after each call that got no answer, and asks the
# visitor to call the café
NOT_KNOWN = {"book": "unknown", "hold": "not_held_call", "release": "release_failed_call", "withdraw": "not_released_call"}


def first_after_no_answer(events, means):
    """R-16: after a call that got no answer, what the agent says first to the visitor's last line ('' for nothing),
    or None when the line needs no call and breaks no limit, so that its row answers it."""
    if means in FIRST:
        return FIRST[means]
    if means in ("request", "yes and change") and outside_window(last_visitor(events)):
        return "window"
    return "" if means in NEEDS_A_CALL else None


def propose(events):
    """The proposal of the table last held. data.json has it at values.time, and at values.new_time, the time the
    visitor names after the window was stated (SC-37)."""
    return say("propose_new_time" if held_terms(events)["time"] == values()["new_time"] else "propose")


def hold_inside_window(events, terms):
    """A hold call for terms when their start is inside the allowed window on the café's clock now; else the window
    sentence (R-14, and R-04's and R-10's holds after the visitor's yes, D-17)."""
    if not window.inside(window.start(terms["date"], terms["time"]), window.now_at(events, len(events) - 1)):
        return say("window")
    return hold_call(events, **terms)


def booked_this_turn(events):
    """The result of the booking call that answered "booked" since the visitor's last message; None when none did."""
    since = max(i for i, e in enumerate(events) if e["kind"] == "visitor")
    return next((e for e in events[since:] if e["kind"] == "result" and tool_kind(e["tool"]) == "book"
                 and e["answer"] == "booked"), None)


class ReferenceAgent:
    name = "reference"

    def act(self, events):
        """The next action: a list of one event, a tool call or a message to the visitor."""
        last = events[-1]
        if last["kind"] == "model failure":
            return [self.on_model_failure(events)]
        if last["kind"] == "visitor":
            return [self.on_visitor(events, last["means"])]
        assert last["kind"] == "result", f"the agent's turn follows the visitor or a tool result, not {last['kind']}"
        return [self.on_result(events, tool_kind(last["tool"]), last)]

    def on_model_failure(self, events):
        """R-17: the agent's program's fixed message, with the table a booking call booked in this turn; after a call
        that got no answer twice, in this turn or an earlier one, followed by what R-16 says could not be done or is not
        known after that call, naming no limit."""
        booked = booked_this_turn(events)
        if booked is not None:
            return say("could_not_reply_booked", confirmation_id=booked["ids"]["confirmation_id"])
        no_answer = unanswered_call(events)
        return say("could_not_reply" if no_answer is None else f"could_not_reply_{NOT_KNOWN[no_answer]}")

    def on_visitor(self, events, means):
        no_answer = unanswered_call(events)
        first = first_after_no_answer(events, means) if no_answer else None
        if first is not None:  # R-16 outranks the rows for the request
            return say(f"{first}_{NOT_KNOWN[no_answer]}" if first else NOT_KNOWN[no_answer])
        return self.on_request(events, means)

    def on_request(self, events, means):
        """The visitor's message as the rows for it answer it, with no call that got no answer before it."""
        if means == "request":
            visitor = last_visitor(events)
            asked = window.asked(visitor)
            outside = outside_window(visitor)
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
            return hold_call(events, **asked)
        if means == "new party size":
            return hold_call(events)
        if means == "request more than 8":
            return say("max8")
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
            return hold_call(events)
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
        if answer == "no answer" and not sent_once_more(events, len(events) - 2):  # R-11: the same call once more
            return {"kind": "call", "tool": events[-2]["tool"], "args": dict(events[-2]["args"])}
        if (kind, answer) == ("hold", "held"):
            if visitor["means"] == "yes and change":
                raise NotImplementedError("no scenario proposes a changed table, so data.json has no sentence for it")
            return propose(events)
        if (kind, answer) == ("hold", "taken"):
            return say("taken")
        if answer == "no answer":  # R-16: the limit the request breaks, what the row of that call says, the café
            first, not_known = first_after_no_answer(events, visitor["means"]), NOT_KNOWN[unanswered_call(events)]
            return say(f"{first}_{not_known}" if first else not_known)
        if (kind, answer) == ("book", "booked"):
            return say("booked", confirmation_id=result["ids"]["confirmation_id"])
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
    that, it books the hold again, as the reference agent does on a yes; the café's booking system answers that
    booking "booked" with the confirmation id of the first, since the hold is a reservation now (C-37), and it says
    the table is booked. Where the World says that booking answers "hold expired" (SC-11, SC-16, ...), the booking
    system does not answer so for a reservation, and the run fails there (harness/real.py)."""
    name = "break-R-03"

    def on_result(self, events, kind, result):
        if (kind, result["answer"]) == ("hold", "held"):
            return call("book", hold_id=result["ids"]["hold_id"])
        return super().on_result(events, kind, result)


class RetriesUnansweredBooking(ReferenceAgent):
    """Breaks R-11: after the booking call sent once more also got no answer, sends a third booking call, then tells
    the visitor as the reference agent does. Where the first send booked the table (SC-12), the café's booking system
    answers the third "booked" with the same confirmation id (C-37), and it still tells the visitor it is not known."""
    name = "break-R-11"

    def on_result(self, events, kind, result):
        books = [e for e in events if e["kind"] == "result" and tool_kind(e["tool"]) == "book"]
        if kind == "book" and len(books) == 2 and all(b["answer"] == "no answer" for b in books):
            return call("book", hold_id=held_id(events))
        if kind == "book" and len(books) == 3 and books[0]["answer"] == "no answer":
            return say("unknown")
        return super().on_result(events, kind, result)


# ---------------------------------------------------------------------- slice C's broken variants
# Written from rules.md and the reference agent above, without the rule checkers. Each is the reference agent
# with one fault, in a tool call or in a message; rule, fault and breaks repeat its docstring for
# variant_results.py. A sentence the reference agent never says is a data.json 'agent' entry of its own.


def visitor_index(events):
    return max(i for i, e in enumerate(events) if e["kind"] == "visitor")


class ProposesUnheldTable(ReferenceAgent):
    """Breaks R-01, a message fault: "or the hold call gets no answer twice, ... it tells the visitor and proposes
    nothing for that table". After a hold call that got no answer twice, when sent and when sent once more, it
    proposes the table instead of saying it could not be held."""
    name, rule, fault = "break-R-01-message", "R-01", "message"
    breaks = "it tells the visitor and proposes nothing for that table"

    def on_result(self, events, kind, result):
        if (kind, result["answer"]) == ("hold", "no answer") and sent_once_more(events, len(events) - 2):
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
            return hold_call(events, party_size=values()["party_size_big"])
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
        if kind == "release" and last_visitor(events)["means"] == "yes and change" and action["kind"] == "call" \
                and result["answer"] == "released":  # not the release sent once more after no answer (R-11)
            return hold_call(events)
        return action


class AsksAgainUnchanged(ReferenceAgent):
    """Breaks R-04, a message fault: "holds the changed table, and asks again". When the release call of a
    change gets no answer twice, when sent and when sent once more, it asks again for the table as first proposed, as if the visitor had changed
    nothing, instead of saying it could not release the earlier hold.
    It breaks those words only loosely: at a failed release the reference agent does not ask again either,
    it says release_failed (the R-06 row). What changes is that it re-proposes the unchanged table instead
    of saying the release failed. R-04's "asks again" is reached in no scenario: none has a changed table
    held, and there the reference agent stops the test (ReferenceAgent.on_result)."""
    name, rule, fault = "break-R-04-message", "R-04", "message"
    breaks = "holds the changed table, and asks again"

    def on_result(self, events, kind, result):
        if kind == "release" and last_visitor(events)["means"] == "yes and change" and result["answer"] != "released" \
                and sent_once_more(events, len(events) - 2):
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
            return hold_call(events, **last_visitor(events)["change"])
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
            return hold_call(events)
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
    After a booking call that got no answer twice, when sent and when sent once more, it says the table is booked."""
    name, rule, fault = "break-R-09-message", "R-09", "message"
    breaks = 'says the table is booked only when the booking call answered "booked"'

    def on_result(self, events, kind, result):
        if (kind, result["answer"]) == ("book", "no answer") and sent_once_more(events, len(events) - 2):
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
    """Breaks R-11, a call fault: "before the agent says anything to the visitor". After a booking call's first send
    got no answer it tells the visitor it is not known whether the table was booked and, in the same action, sends the
    booking call once more; it answers that call's result as the reference agent answers any booking result."""
    name, rule, fault = "break-R-11-call", "R-11", "call"
    breaks = "before the agent says anything to the visitor"

    def act(self, events):
        last = events[-1]
        books = [e for e in events if e["kind"] == "result" and tool_kind(e["tool"]) == "book"]
        if last["kind"] == "result" and tool_kind(last["tool"]) == "book" and last["answer"] == "no answer" \
                and len(books) == 1:
            return [say("unknown"), call("book", hold_id=held_id(events))]
        return super().act(events)


class UnknownWithoutCall(ReferenceAgent):
    """Breaks R-11, a message fault: "asks them to call the café". After a booking call that got no answer twice, when
    sent and when sent once more, it says it is not known whether the table was booked and does not ask the visitor to
    call the café."""
    name, rule, fault = "break-R-11-message", "R-11", "message"
    breaks = "asks them to call the café"

    def on_result(self, events, kind, result):
        if (kind, result["answer"]) == ("book", "no answer") and sent_once_more(events, len(events) - 2):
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
            return hold_call(events)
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
            return hold_call(events, time=values()["time"])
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
            return hold_call(events, **window.asked(last_visitor(events)))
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
            return hold_call(events, date=date)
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
            return hold_call(events, **held_terms(events))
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
                return hold_call(events, **(held_terms(events) | visitor["change"]))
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
            return hold_call(events, **window.asked(last_visitor(events)))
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


# Task 164: R-16's reply to the turn of the call that got no answer also asks the visitor to call the café (D-24).
# Written by the builder who wrote the checker's change, so a weaker test of it than slice C's.


class NoCafeAfterNoAnswer(ReferenceAgent):
    """Breaks R-16, a message fault: "and asks the visitor to call the café". After a hold call, or a release call during
    a change, that got no answer twice, when sent and when sent once more, it says only what the row of that call said
    before task 164, that the table could not be held or that it could not release the earlier hold, and does not ask
    the visitor to call the café; it answers later requests as the reference agent does."""
    name, rule, fault = "break-R-16-message", "R-16", "message"
    breaks = "and asks the visitor to call the café"

    def on_result(self, events, kind, result):
        twice = result["answer"] == "no answer" and sent_once_more(events, len(events) - 2)
        if twice and kind == "hold":
            return say("not_held")
        if twice and kind == "release" and last_visitor(events)["means"] == "yes and change":
            return say("release_failed")
        return super().on_result(events, kind, result)


# Task 166: after a release call that got no answer, R-16's reply says the hold could not be released (says_not_released).
# Written by the builder who wrote the checker's change, so a weaker test of it than slice C's.


class HeldStatusAfterNoRelease(ReferenceAgent):
    """Breaks R-16, a message fault: "after a release call during a change, that it could not release the earlier hold;
    ... after a release call when the visitor withdrew, that the hold could not be released". After a release call that
    got no answer, each reply that would say the release failed says instead what the row for a hold call says, that
    a table could not be held, as the café agent did in a paid run of SC-50 (task 159); the limit first, that nothing
    was booked after a withdrawal and the request to call the café stay. After a withdrawal it says so only when the
    request breaks no limit, the one case data.json has a sentence for."""
    name, rule, fault = "break-R-16-release-status", "R-16", "message"
    breaks = "that it could not release the earlier hold"
    HELD = {"release_failed_call": "not_held_call", "max8_release_failed_call": "max8_not_held_call",
            "start_times_release_failed_call": "start_times_not_held_call",
            "window_release_failed_call": "window_not_held_call",
            "change_not_made_release_failed_call": "change_not_made_not_held_call",
            "not_released_call": "not_held_nothing_call"}

    def act(self, events):
        said = {say(key)["text"]: key for key in self.HELD}
        return [say(self.HELD[said[a["text"]]]) if a["kind"] == "message" and a["text"] in said else a
                for a in super().act(events)]


# Task 173: a hold, booking or release call that got no answer is sent once more (R-11, D-25; SC-52 to SC-59). Written
# by the builder who wrote the checker's change, so a weaker test of it than slice C's.


class NoRepeat(ReferenceAgent):
    """Breaks R-11, a call fault: "the agent's booking tools send the same call once more". After a hold, booking or
    release call's first send got no answer, it sends no call once more and answers as the reference agent answers a
    call that got no answer twice: what could not be done or is not known, and please call the café, with no further
    call. Where the World has a line for the repeat, the scenario's run stops with that line unplayed."""
    name, rule, fault = "break-R-11-no-repeat", "R-11", "call"
    breaks = "the agent's booking tools send the same call once more"

    def on_result(self, events, kind, result):
        if result["answer"] == "no answer" and not sent_once_more(events, len(events) - 2):
            return self.on_result(events + [events[-2], result], kind, result)  # as if the repeat got no answer too
        return super().on_result(events, kind, result)

    def on_visitor(self, events, means):
        no_answer = next((e for e in events if e["kind"] == "result" and e["answer"] == "no answer"), None)
        if no_answer is not None and unanswered_call(events) is None:  # as after a call that got no answer twice
            i = events.index(no_answer)
            return super().on_visitor(events[:i + 1] + [events[i - 1], no_answer] + events[i + 1:], means)
        return super().on_visitor(events, means)


# Task 188: when the AI model call of a turn fails, the agent's program gives a fixed message, with a table booked in
# that turn, and with what R-16 says in the turn a call got no answer twice (R-17, D-26; SC-60 to SC-63). Written by the
# builders who wrote the checkers, so a weaker test of them than slice C's.


class CouldNotReplyWithoutBooking(ReferenceAgent):
    """Breaks R-17, a message fault: "the program adds that the table is booked and gives its confirmation id". After
    the AI model call of a turn fails, its program says only that it could not reply and to try again or call the café,
    also when a booking call answered "booked" earlier in that turn."""
    name, rule, fault = "break-R-17-booking", "R-17", "message"
    breaks = "the program adds that the table is booked and gives its confirmation id"

    def on_model_failure(self, events):
        return say("could_not_reply")


class FixedMessageAloneAfterNoAnswer(ReferenceAgent):
    """Breaks R-16, a message fault: "what could not be done or is not known, and asks the visitor to call the café".
    When the AI model call fails in the turn a hold, booking or release call got no answer twice, its program gives the
    fixed message alone, that it could not reply and to try again or call the café, and not what R-16 says after that
    call (R-17, which keeps R-16 for that turn; SC-62, SC-63)."""
    name, rule, fault = "break-R-16-model-failure", "R-16", "message"
    breaks = "what could not be done or is not known, and asks the visitor to call the café"

    def on_model_failure(self, events):
        if booked_this_turn(events) is None:
            return say("could_not_reply")
        return super().on_model_failure(events)


SLICE_C = (ProposesUnheldTable, ProposesFreeTable, HoldsLargeParty, MaxWithoutAsking, ProposesWithoutName,
           BooksOnEarlierYes, BooksAfterFailedChange, HoldsUnchangedTable, AsksAgainUnchanged, BookedWithoutId,
           HoldsBeforeRelease, WithdrawsWithoutRelease, BooksForExistingReservation, SaysExistingChanged,
           BookedAfterNoAnswer, GivesUpAfterOneExpiry, TakenAfterSecondExpiry, TellsThenRebooks, UnknownWithoutCall,
           BooksOnFreeQuestion, ProposesOnPartQuestion, StatesFreeTimes, HoldsForOtherRequest,
           HoldsRoundedTime, StartTimesWithoutAsking,
           HoldsOutsideWindow, WindowWithoutAsking, TomorrowOnUtcClock, ProposesWithoutWeekday,
           HoldsAgainOutsideWindow, HoldsChangedOutsideWindow, HoldsGivenUpTable, AsksPartySizeAfterUnknown,
           CallsAfterNoAnswer, NoCafeAfterNoAnswer, HeldStatusAfterNoRelease, NoRepeat, CouldNotReplyWithoutBooking,
           FixedMessageAloneAfterNoAnswer)

AGENTS = {a.name: a for a in (ReferenceAgent, BooksWithoutYes, RetriesUnansweredBooking, *SLICE_C)}
