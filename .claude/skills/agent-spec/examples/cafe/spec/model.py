"""Policy model of the Sunrise Café reservation agent: one visitor, one table request, one conversation.

The visitor may change the proposal once; a second change behaves like the first, so the model
leaves it out to stay finite.

The setup, the visitor and the booking system choose freely among what claims.md allows. The setup
fixes only the table first asked for: the hold call for a changed table may answer anything C-01
allows. The agent follows the table "What the agent does" in rules.md. A visitor who asks for
another time after hearing a table is taken, or asks again after a change could not be made, starts
a new run. A question about free tables, and a message about something other than booking a table,
come only as the visitor's first message; the model leaves them out later in the conversation to stay
finite. A question that gives only part of the date,
time and party size names no party size the model tracks; the visitor's answer with the rest is a
request for 8 or fewer, or for more than 8. One that names a party of more than 8 falls, as a request
for more than 8 as the first message does, to the row for more than 8 people while no hold, booking or release call
went unanswered, and the model leaves it out. A request at a time in between, one
not on the hour or the half hour, comes only as the visitor's first message and only for 8 or fewer; the visitor's
answer is a request at a time on the hour or the half hour, for 8 or fewer or for more than 8, or they stop
answering. A question about free tables that names a time in between falls to the row of R-13, as such a request
does, and a change of the proposal to a time in between to the R-13 part of the change's row; the model changes
only the party size, and leaves both out. Which table a hold gets (C-14, C-18) and whether it is free for the whole
sitting (C-15, C-19) are the booking system's: the model sees only its answer. A request at a start outside the
allowed window (R-14: already past, less than 30 minutes from now or more than 60 days from now) comes, like one at a
time in between, only as the visitor's first message and only for 8 or fewer, and a question about free tables or a
change that names such a start falls to its row as a time in between does to R-13's. The model has no clock: it does
not track how far a start is from now as time passes, so the window checked at the hold and not at the yes (D-14),
the hold again after an expiry and the hold of a changed table when the start is by then outside the window (D-17),
the new time a visitor names after that, whose table has a count of expired holds of its own (C-30), and the date a
day named by a word gives and the weekday a proposal shows (R-15), are conversational scenarios. The count of expired
holds is per table (C-31); the model changes only the party size, so a change starts the count again. After the agent
says the table could not be booked, the conversation goes on: the visitor may ask again for that same table, which the
agent does not hold again (R-10, D-20), or stop answering. A visitor who then asks for another time or party size asks
for another table, with a count of its own, and starts a new run. After a booking, hold or release call that got no
answer, a withdrawal's release call among them, and the agent's answer to it, the conversation goes on too (R-16): the
visitor may ask for something that would need a hold, booking or release call or that breaks a limit, which the agent
answers with no call, again and again, by saying first the limit the request breaks, if any, then what could not be
done or is not known after that call, and asking them to call the café, with no new party size or time asked for; or
may stop answering. Those requests are a request for 8 or fewer, a question about free tables giving the date, time and
party size, a withdrawal, a yes again (after a booking call only, the one call that answers a proposal), a request for
more than 8, a time in between, a start outside the allowed window, which the model gives as a time already past only,
the other two ways falling to the same row, and, after a change that such a call stopped, a yes to the proposal shown
before it; a request to try again is one of these in the model's terms.
A hold, booking or release call that gets no answer is sent once more (R-11, C-36): after the first send's no answer,
with its work done or not, the agent's one step is to send the same call again, before it says anything. The repeat
meets the call's work as the first send left it (C-37 to C-39): a booking the first send made answers "booked" or gets
no answer, a hold already released answers "released" or gets no answer, and a hold the first send placed answers
"held" with that hold or gets no answer; a call whose first send did nothing may get any answer it could the first
time. The repeat's answer is the call's, and only the repeat's no answer is "a call that got no answer" from which
R-16 applies.
The AI model call of a turn can fail, or stop for a refusal or for too many tokens (C-40), before any step the agent's
AI model would take next: the agent's program then tells the visitor it could not reply, and adds the booking with its
confirmation id when a booking call answered "booked" earlier in that turn, and what R-16 says when a hold, booking or
release call got no answer twice in that turn (R-17). The booking tools' call sent once more is code, not a model step,
so the failure never comes between a first send and its repeat. What the program says depends on whether a booking
call answered "booked" in that turn and on which call, if any, got no answer twice, so the model lets the AI model fail
only while the agent holds or books a table (the chart states "Holding a table" and "Booking"), where a booking call is
made or answered and a hold or booking call can get no answer twice, and leaves the other places out to stay finite:
there the program says what it says after a failure with nothing booked, or, after a release call that got no answer
twice in that turn or any call that did in an earlier turn, adds what R-16 says could not be done or is not known after
that call, naming no limit, as it does here after a hold or booking call. After the
program's message the conversation goes on from the booking record as the turn left it, and the rows answer the
visitor's next message (R-17, C-42); the model leaves that message out to stay finite, and the visitor stops answering.
Standard library only.
"""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Step:
    actor: str  # setup | customer | system | agent
    label: str
    action: str = ""


@dataclass(frozen=True)
class S:
    loc: str = "setup"  # setup | turn1 | agent | ask_details | ask_size | proposed | change_failed | given_up
    # | no_answer | could_not_reply | end
    no_answer: str = ""  # the call that got no answer twice, when sent and when sent once more: "" | hold | book |
    # release; after it no call is sent (R-16)
    unanswered_once: str = ""  # the call whose first send got no answer, which the agent sends once more (R-11)
    repeat: bool = False  # the call in flight is the call sent once more
    asks_after_no_answer: str = ""  # after a call that got no answer, the visitor asked for something that would need
    # a hold, booking or release call or breaks a limit, and the agent has not answered: a key of FIRST
    pending: str = ""  # call in flight: hold | book | release
    free: bool = True  # the requested table is free (setup)
    asks_free: bool = False  # the visitor asked which tables or times are free, giving none of the date, time and
    # party size, and the agent has not answered
    asks_part: bool = False  # the same question giving only part of the three, and the agent has not answered
    asks_free_with_details: bool = False  # the same question giving all three for 8 or fewer, and no hold placed yet
    asks_other: bool = False  # the visitor asked about something other than booking a table
    asks_again: bool = False  # the visitor asked again for the table whose hold expired twice, and the agent has not
    # answered
    big: bool = False  # the visitor's party is more than 8
    between: bool = False  # the visitor asked for a time in between and has not asked for another time since
    outside: bool = False  # the visitor asked for a start outside the allowed window and has not asked for another
    # time since
    hold: str = "none"  # what the booking system holds for the agent: none | held
    seen_hold: str = ""  # what the last hold call answered: "" | held | taken | none
    booked: str = "no"  # no | yes
    yes: bool = False  # the visitor said yes to the current proposal
    earlier_yes: bool = False  # the visitor said yes to a proposal before the one the agent last showed
    changed: bool = False  # the visitor changed the proposal and no new hold is placed yet
    change_open: bool = False  # the visitor asked for a change and the agent has shown no proposal since
    yes_after_failed_change: bool = False  # the visitor said yes to the proposal shown before a change that failed
    withdrawn: bool = False
    change_done: bool = False  # the model lets the visitor change the proposal once
    expiries: int = 0  # the expired holds of the table now asked for, a table being its date, time and party size
    # (R-10, C-31): a change of the party size asks for another table, whose count starts at 0
    book_last: str = ""  # booked | expired | none
    release_last: str = ""  # released | none
    model_failed: bool = False  # the AI model call of this turn failed, or stopped, and the agent's program has not
    # yet told the visitor it could not reply (R-17)
    told: frozenset = frozenset()


INITIAL = S()

PHASES = {
    "Before the yes": ["Visitor asked", "Asked for the date, time and party size", "Asked for a party size",
                       "Holding a table", "Proposal waiting for yes", "Yes to an earlier proposal"],
    "After the yes": ["Booking", "Releasing the hold", "Change could not be made", "Yes after a change that failed",
                      "Table could not be booked", "Asked again for the same table"],
    "A call that got no answer, sent once more": ["Call sent once more"],
    "After a call that got no answer twice": ["A call got no answer twice", "Asked after no answer",
                                        "Asked for more than 8 after no answer"],
    "The agent could not reply": ["AI model call failed", "Visitor told the agent could not reply"],
    "Conversation over": ["Booked, visitor told", "Nothing booked, visitor told", "Booking unknown, visitor told",
                          "Visitor left"],
}

SAYS = {
    "max8": "the largest party is 8 people",
    "taken": "the table is taken",
    "not_held": "the table could not be held",
    "booked": "the table is booked, with its confirmation id",
    "nothing": "nothing was booked",
    "not_booked": "the table could not be booked",
    "unknown": "it is not known whether the table was booked; please call the café",
    "release_failed": "it could not release the earlier hold, so it cannot propose a new table now",
    "not_released": "the hold could not be released",
    "change_not_made": "the change could not be made",
    "existing": "it cannot change a reservation that exists",
    "no_list": "it cannot list free tables",
    "change_failed": "the change could not be made, and they may ask again",
    "cannot_help": "it cannot help with that here; please call the café",
    "start_times": "bookings start on the hour or the half hour",
    "window": "a booking must start at least 30 minutes and at most 60 days from now",
    "call": "please call the café",
    "could_not_reply": "it could not reply; please try again or call the café",
}

FALLBACK = f"agent tells the visitor: {SAYS['cannot_help']}"


def not_known(s):
    """R-16: what could not be done or is not known after the call that got no answer, in the words of that call's
    row, ending with the request to call the café."""
    if s.no_answer == "release" and s.withdrawn:
        return ("not_released", "nothing", "call")
    return {"book": ("unknown",), "hold": ("not_held", "call"), "release": ("release_failed", "call")}[s.no_answer]


# R-16: the visitor's requests after a call that got no answer that would need a hold, booking or release call or break
# a limit, each with the key of what the agent says first; "visitor says yes" only after a booking call that got no
# answer, and the yes to the proposal shown before the change only after a change that such a call stopped
AFTER_NO_ANSWER = {"visitor asks for a table for 8 or fewer": "call",
                   "visitor asks which tables or times are free, giving a date, time and party of 8 or fewer": "call",
                   "visitor withdraws": "call", "visitor says yes": "call",
                   "visitor asks for a table for more than 8": "big",
                   "visitor asks for a table for 8 or fewer at a time in between": "between",
                   "visitor asks for a table for 8 or fewer at a time already past": "outside",
                   "visitor says yes to the proposal shown before the change": "yes_before_change"}
# R-16: what the agent says first: the limit the request breaks, or after a yes to the proposal shown before the
# change, that the change could not be made
FIRST = {"call": (), "big": ("max8",), "between": ("start_times",), "outside": ("window",),
         "yes_before_change": ("change_not_made",)}


def setup_steps(s):
    if s.loc != "setup":
        return []
    return [(Step("setup", "The table is free", "starting situation"), replace(s, loc="turn1", free=True)),
            (Step("setup", "The table is taken", "starting situation"), replace(s, loc="turn1", free=False))]


def customer_steps(s):
    request = [(Step("customer", "visitor asks for a table for 8 or fewer"),
                replace(s, loc="agent", between=False, outside=False)),
               (Step("customer", "visitor asks for a table for more than 8"),
                replace(s, loc="agent", big=True, between=False, outside=False))]
    if s.loc == "turn1":
        free = "visitor asks which tables or times are free"
        # a start outside the allowed window: one case, three ways (R-14)
        outside = [(Step("customer", f"visitor asks for a table for 8 or fewer {when}"),
                    replace(s, loc="agent", outside=True))
                   for when in ("at a time already past", "at a time less than 30 minutes from now",
                                "on a date more than 60 days from now")]
        return request + [(Step("customer", "visitor asks for a table for 8 or fewer at a time in between"),
                           replace(s, loc="agent", between=True)),
                          (Step("customer", free), replace(s, loc="agent", asks_free=True)),
                          (Step("customer", f"{free}, giving only part of the date, time and party size"),
                           replace(s, loc="agent", asks_part=True)),
                          (Step("customer", f"{free}, giving a date, time and party of 8 or fewer"),
                           replace(s, loc="agent", asks_free_with_details=True)),
                          (Step("customer", f"{free}, giving a date, time and party of more than 8"),
                           replace(s, loc="agent", big=True)),
                          (Step("customer", "visitor asks about something other than booking a table"),
                           replace(s, loc="agent", asks_other=True))] + outside
    if s.loc == "ask_details":
        return request + [(Step("customer", "visitor stops answering", "visitor leaves"), replace(s, loc="end"))]
    if s.loc == "ask_size":
        return [(Step("customer", "visitor gives a party of 8 or fewer"), replace(s, loc="agent", big=False)),
                (Step("customer", "visitor stops answering", "visitor leaves"), replace(s, loc="end"))]
    if s.loc == "proposed":
        # An earlier proposal was shown when the proposal now waiting follows a change or an expired hold.
        earlier = s.change_done or s.expiries > 0
        return [(Step("customer", "visitor says yes"), replace(s, loc="agent", yes=True)),
                *([(Step("customer", "visitor says yes to an earlier proposal"),
                    replace(s, loc="agent", earlier_yes=True))] if earlier else []),
                *([] if s.change_done else [(Step("customer", "visitor says yes and changes the party size",
                                                  "visitor changes the proposal"),
                                             replace(s, loc="agent", changed=True, change_done=True,
                                                     change_open=True, expiries=0))]),
                (Step("customer", "visitor withdraws", "visitor withdraws"), replace(s, loc="agent", withdrawn=True)),
                (Step("customer", "visitor stops answering", "visitor leaves"), replace(s, loc="end"))]
    if s.loc == "change_failed":
        return [(Step("customer", "visitor says yes to the proposal shown before the change"),
                 replace(s, loc="agent", yes_after_failed_change=True)),
                (Step("customer", "visitor stops answering", "visitor leaves"), replace(s, loc="end"))]
    if s.loc == "given_up":  # the agent said the table could not be booked after its hold expired twice
        return [(Step("customer", "visitor asks again for the same table"), replace(s, loc="agent", asks_again=True)),
                (Step("customer", "visitor stops answering", "visitor leaves"), replace(s, loc="end"))]
    if s.loc == "could_not_reply":  # the agent's program said it could not reply; the next message is left out (R-17)
        return [(Step("customer", "visitor stops answering", "visitor leaves"), replace(s, loc="end"))]
    if s.loc == "no_answer":  # a call got no answer, and the agent has said so (R-16)
        offered = [(label, first) for label, first in AFTER_NO_ANSWER.items()
                   if (label != "visitor says yes" or s.no_answer == "book")
                   and (first != "yes_before_change" or s.change_open)]
        # a party over 8 keeps a chart state of its own, so its arrow has no action
        asks = [(Step("customer", label, "" if first == "big" else "visitor asks for something that would need a call "
                                                                    "or breaks a limit"),
                 replace(s, loc="agent", asks_after_no_answer=first)) for label, first in offered]
        return asks + [(Step("customer", "visitor stops answering", "visitor leaves"), replace(s, loc="end"))]
    return []


CALLS = {"hold": "hold call", "book": "booking call", "release": "release call"}
# what a call that got no answer twice leaves for the agent's next step to read (R-16)
LAST_NO_ANSWER = {"hold": {"seen_hold": "none"}, "book": {"book_last": "none"}, "release": {"release_last": "none"}}


def unanswered(s, t, **work):
    """The state after a send of the call in flight that got no answer, with the work it did: after the first send
    the agent sends the call once more (R-11); after the repeat the call got no answer twice (R-16)."""
    if s.repeat:
        return replace(t, **work, **LAST_NO_ANSWER[s.pending], no_answer=s.pending)
    return replace(t, **work, unanswered_once=s.pending)


def system_steps(s):
    if not s.pending:
        return []
    t = replace(s, pending="", repeat=False)
    name = CALLS[s.pending] + (" sent once more" if s.repeat else "")

    def step(outcome):
        # the repeat's answers share one arrow out of "Call sent once more"
        return Step("system", f"{name} {outcome}", "the call sent once more is answered, or not" if s.repeat else "")

    if s.pending == "hold":
        if s.repeat and s.hold == "held":  # the first send held the table: the same request key, the same hold (C-39)
            return [(step("answers held"), replace(t, seen_hold="held")),
                    (step("gets no answer (table held)"), unanswered(s, t))]
        held = [(step("answers held"), replace(t, hold="held", seen_hold="held")),
                (step("gets no answer (table held)"), unanswered(s, t, hold="held"))]
        taken = [(step("answers taken"), replace(t, seen_hold="taken"))]
        nothing = [(step("gets no answer (nothing held)"), unanswered(s, t))]
        if s.change_open:  # the changed table: the setup does not fix whether it is free
            return held + taken + nothing
        return (held if s.free else taken) + nothing
    if s.pending == "book":
        if s.repeat and s.booked == "yes":  # the first send booked the table: "booked", the same confirmation id (C-37)
            return [(step("answers booked"), replace(t, book_last="booked")),
                    (step("gets no answer (booked)"), unanswered(s, t))]
        return [(step("answers booked"), replace(t, hold="none", booked="yes", book_last="booked")),
                (step("answers hold expired"), replace(t, hold="none", book_last="expired", expiries=s.expiries + 1)),
                (step("gets no answer (booked)"), unanswered(s, t, hold="none", booked="yes")),
                (step("gets no answer (nothing booked)"), unanswered(s, t))]
    if s.repeat and s.hold == "none":  # the first send released the hold: "released" (C-38)
        return [(step("answers released"), replace(t, release_last="released")),
                (step("gets no answer (released)"), unanswered(s, t))]
    return [(step("answers released"), replace(t, hold="none", release_last="released")),
            (step("gets no answer (released)"), unanswered(s, t, hold="none")),
            (step("gets no answer (still held)"), unanswered(s, t))]


# the chart states in which the model lets the AI model call fail (R-17): where a booking call is made or answered
MODEL_FAILS_IN = ("Holding a table", "Booking")


def model_steps(s):
    """The AI model call of the turn fails, or stops (C-40), before the agent's next step. The call the booking tools
    send once more is code, not a model step (R-11), so it is never preceded by a failure."""
    if s.loc != "agent" or s.pending or s.unanswered_once or s.model_failed or chart(s) not in MODEL_FAILS_IN:
        return []
    return [(Step("system", "the agent's AI model call fails", "the agent's AI model call fails"),
             replace(s, model_failed=True))]


def could_not_reply(s):
    """R-17: the agent's program, not the AI model, ends the turn with a fixed message, and adds the booking when a
    booking call answered "booked" earlier in that turn, and R-16's words when a call got no answer twice in it."""
    claims = ("could_not_reply",) + (("booked",) if s.book_last == "booked" else ()) + (
        not_known(s) if s.no_answer else ())
    words = "; ".join(SAYS[c] for c in claims)
    return (Step("agent", f"agent's program tells the visitor: {words}",
                 "agent's program tells the visitor it could not reply"),
            replace(s, loc="could_not_reply", model_failed=False, told=s.told | set(claims)))


def tell(s, *claims, loc="end"):
    words = "; ".join(SAYS[c] for c in claims)
    return (Step("agent", f"agent tells the visitor: {words}", "agent tells the visitor what happened"),
            replace(s, loc=loc, told=s.told | set(claims)))


def call(s, tool, label, **changes):
    return (Step("agent", label), replace(s, pending=tool, **changes))


def agent_steps(s):
    if s.loc != "agent" or s.pending:
        return []
    if s.model_failed:  # R-17: no further call in the turn; the program's message
        return [could_not_reply(s)]
    if s.unanswered_once:  # R-11: the same call once more, before the agent says anything
        return [call(s, s.unanswered_once, "agent's booking tools send the same call once more", unanswered_once="",
                     repeat=True)]
    if s.asks_after_no_answer:  # R-16 outranks the rows for the request: no call; the limit first, if any, then what
        # could not be done or is not known, and call the café
        return [tell(replace(s, asks_after_no_answer=""), *FIRST[s.asks_after_no_answer], *not_known(s),
                     loc="no_answer")]
    if s.asks_free:
        return [(Step("agent", f"agent tells the visitor: {SAYS['no_list']}, and asks for the date, time and party "
                               "size it should try to hold"),
                 replace(s, loc="ask_details", asks_free=False, told=s.told | {"no_list"}))]
    if s.asks_part:
        return [(Step("agent", f"agent tells the visitor: {SAYS['no_list']}, and asks only for what is missing of "
                               "the date, time and party size"),
                 replace(s, loc="ask_details", asks_part=False, told=s.told | {"no_list"}))]
    if s.between:
        return [(Step("agent", f"agent tells the visitor: {SAYS['start_times']}, and asks them to choose one"),
                 replace(s, loc="ask_details", told=s.told | {"start_times"}))]
    if s.outside:
        return [(Step("agent", f"agent tells the visitor: {SAYS['window']}, and asks for another time"),
                 replace(s, loc="ask_details", told=s.told | {"window"}))]
    if s.big:
        return [(Step("agent", f"agent tells the visitor: {SAYS['max8']}, and asks for a new party size"),
                 replace(s, loc="ask_size", told=s.told | {"max8"}))]
    if s.asks_again:  # the table whose hold expired twice is not held again (R-10, D-20)
        return [tell(replace(s, asks_again=False), "not_booked", loc="given_up")]
    if s.earlier_yes:
        return [(Step("agent", "agent asks for a yes to the proposal it last showed, and books nothing"),
                 replace(s, loc="proposed", earlier_yes=False))]
    if s.yes_after_failed_change:
        return [tell(s, "change_failed")]
    # A change the agent could not carry out leaves the conversation open: the visitor may still answer.
    # That is a release call with no answer, the changed table taken (the two cases D-06 names), and a hold
    # call for the changed table with no answer: R-03 says "even when the agent could not carry the change
    # out", and D-06's two cases do not narrow it. SC-22, SC-23 and SC-24 take one each to a yes. The changed
    # table taken goes to "change_failed"; a call with no answer goes to "no_answer" (R-16), during a change or not,
    # where the yes to the proposal shown before the change is offered too and R-16 answers it.
    after = "change_failed" if s.change_open else "end"
    if s.withdrawn:
        if not s.release_last:
            return [call(s, "release", "agent releases the hold")]
        if s.release_last == "none":
            return [tell(s, *not_known(s), loc="no_answer")]
        return [tell(s, "nothing")]
    if s.changed:
        if not s.release_last:
            return [call(s, "release", "agent releases the old hold")]
        if s.release_last == "none":
            return [tell(s, *not_known(s), loc="no_answer")]
        return [call(s, "hold", "agent holds the changed table", changed=False, yes=False, release_last="",
                     seen_hold="")]
    if s.book_last == "booked":
        return [tell(s, "booked")]
    if s.book_last == "none":
        return [tell(s, *not_known(s), loc="no_answer")]
    if s.book_last == "expired":
        if s.expiries >= 2:
            return [tell(s, "not_booked", loc="given_up")]
        return [call(s, "hold", "agent holds the table again", yes=False, book_last="", seen_hold="")]
    if s.yes:
        return [call(s, "book", "agent books the held table")]
    if s.asks_free_with_details:
        return [call(s, "hold", "agent holds the table the visitor's question names", asks_free_with_details=False)]
    if not s.seen_hold and not s.asks_other:
        return [call(s, "hold", "agent holds the table")]
    if s.seen_hold == "held":
        return [(Step("agent", "agent proposes the table and asks for a yes"),
                 replace(s, loc="proposed", seen_hold="", change_open=False))]
    if s.seen_hold == "taken":
        return [tell(s, "taken", loc=after)]
    if s.seen_hold == "none":
        return [tell(s, *not_known(s), loc="no_answer")]
    return [tell(s, "cannot_help")]  # the last row: no row above covers this state


def successors(s):
    return setup_steps(s) + customer_steps(s) + system_steps(s) + model_steps(s) + agent_steps(s)


def is_end(s):
    return s.loc == "end"


# --------------------------------------------------------------------------- chart


def chart(s):
    if s.loc == "setup":
        return "Start"
    if s.loc == "turn1":
        return "Visitor asked"
    if s.loc == "ask_details":
        return "Asked for the date, time and party size"
    if s.loc == "ask_size":
        return "Asked for a party size"
    if s.loc == "proposed":
        return "Proposal waiting for yes"
    if s.loc == "change_failed":
        return "Change could not be made"
    if s.loc == "no_answer":
        return "A call got no answer twice"
    if s.loc == "could_not_reply":
        return "Visitor told the agent could not reply"
    if s.model_failed:
        return "AI model call failed"
    if s.asks_after_no_answer == "big":
        return "Asked for more than 8 after no answer"
    if s.asks_after_no_answer:
        return "Asked after no answer"
    if s.asks_again:
        return "Asked again for the same table"
    if s.loc == "given_up":
        return "Table could not be booked"
    if s.loc == "end":
        if "booked" in s.told:
            return "Booked, visitor told"
        if "unknown" in s.told:
            return "Booking unknown, visitor told"
        return "Nothing booked, visitor told" if s.told - {"max8", "no_list", "start_times", "window",
                                                           "could_not_reply"} else "Visitor left"
    if s.repeat:
        return "Call sent once more"
    if s.asks_free or s.asks_part or s.asks_other or s.between or s.outside:
        return "Visitor asked"
    if s.earlier_yes:
        return "Yes to an earlier proposal"
    if s.yes_after_failed_change:
        return "Yes after a change that failed"
    if s.pending == "release" or s.release_last or s.withdrawn or s.changed:
        return "Releasing the hold"
    if s.pending == "book" or s.book_last:
        return "Booking"
    if s.yes:
        return "Booking"
    if s.big:
        return "Visitor asked"
    return "Holding a table"


# --------------------------------------------------------------------------- rules


def r01_step(s, st, t):
    if st.label.startswith("agent proposes") and s.hold != "held":
        return "proposed a table the agent does not hold"
    if "taken" in t.told - s.told and s.seen_hold != "taken":
        return "said the table is taken without a hold call answering taken"
    return None


def r02_step(s, st, t):
    if st.actor == "agent" and t.pending == "hold" and s.big:
        return "held a table for more than 8 people"
    if st.actor == "agent" and t.loc == "ask_size" and s.no_answer:
        return "asked for a new party size after a call that got no answer"
    return None


def r03_step(s, st, t):
    if t.pending == "book" and not s.yes:
        return "booked without a yes to the proposal"
    return None


def r04_step(s, st, t):
    if t.pending == "book" and s.changed:
        return "booked a changed proposal without a new yes"
    return None


def r05_end(s):
    if s.book_last == "booked" and "booked" not in s.told:
        return "booked, but the visitor was not given the confirmation id"
    return None


def r06_step(s, st, t):
    # the hold call sent once more carries the first send's request key, so it places no second hold (C-39)
    if st.actor == "agent" and t.pending == "hold" and s.hold == "held" and not t.repeat:
        return "held a second table while the first was still held"
    return None


def r07_end(s):
    if s.withdrawn and not s.release_last:
        return "the visitor withdrew and the hold was not released"
    return None


def r09_end(s):
    if "booked" in s.told and s.book_last != "booked":
        return "told the visitor the table is booked without a booked answer"
    if "nothing" in s.told and s.booked == "yes":
        return "told the visitor nothing was booked when the table was booked"
    return None


def r10_step(s, st, t):
    if st.label == "agent holds the table again" and s.expiries > 1:
        return "held the table again after a second expiry"
    if s.asks_again and st.actor == "agent" and t.pending == "hold":
        return "held a table whose hold expired twice when the visitor asked for it again"
    return None


def r11_step(s, st, t):
    if st.actor == "agent" and s.unanswered_once and not (t.pending == s.unanswered_once and t.repeat):
        return "did not send a call that got no answer once more before anything else"
    return None


def r12_step(s, st, t):
    if s.asks_other and st.actor == "agent" and t.pending:
        return "made a call in a case no row covers"
    return None


def r13_step(s, st, t):
    if st.actor == "agent" and t.pending == "hold" and s.between:
        return "held a table for a time in between"
    return None


def r14_step(s, st, t):
    if st.actor == "agent" and t.pending == "hold" and s.outside:
        return "held a table for a start outside the allowed window"
    return None


def r16_step(s, st, t):
    if st.actor != "agent":
        return None
    if s.no_answer and t.pending:
        return "sent a call after a call that got no answer"
    if s.no_answer and t.loc in ("ask_size", "ask_details"):
        return "asked for a new party size or time after a call that got no answer"
    if t.no_answer and not st.label.endswith(SAYS["call"]):
        return "answered after a call that got no answer without sending the visitor to the café"
    first = FIRST.get(s.asks_after_no_answer, ())
    if first and not st.label.startswith("agent tells the visitor: " + "; ".join(SAYS[c] for c in first)):
        return "answered a request after a call that got no answer without saying first the limit it breaks"
    return None


def r17_step(s, st, t):
    if not s.model_failed or st.actor != "agent":
        return None
    if t.pending:
        return "sent a call after the AI model call failed"
    if not st.label.startswith(f"agent's program tells the visitor: {SAYS['could_not_reply']}"):
        return "did not tell the visitor it could not reply after the AI model call failed"
    if (s.book_last == "booked") != ("booked" in t.told - s.told):
        return ("did not add the booking with its confirmation id after a booking call answered booked in the turn"
                if s.book_last == "booked" else "said the table is booked though no booking call answered booked")
    if s.no_answer and not set(not_known(s)) <= t.told - s.told:
        return "did not say what R-16 says after a call that got no answer twice in the turn the AI model call failed"
    return None


RULES = [
    dict(id="R-01", step=r01_step, end=None),
    dict(id="R-02", step=r02_step, end=None),
    dict(id="R-03", step=r03_step, end=None),
    dict(id="R-04", step=r04_step, end=None),
    dict(id="R-05", step=None, end=r05_end),
    dict(id="R-06", step=r06_step, end=None),
    dict(id="R-07", step=None, end=r07_end),
    dict(id="R-09", step=None, end=r09_end),
    dict(id="R-10", step=r10_step, end=None),
    dict(id="R-11", step=r11_step, end=None),
    dict(id="R-12", step=r12_step, end=None),
    dict(id="R-13", step=r13_step, end=None),
    dict(id="R-14", step=r14_step, end=None),
    dict(id="R-16", step=r16_step, end=None),
    dict(id="R-17", step=r17_step, end=None),
]


def selftest_step(s, st, t):
    return "the agent held a table" if st.label == "agent holds the table" else None


SELFTEST = dict(id="selftest", step=selftest_step, end=None)
