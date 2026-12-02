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
    # | no_answer | end
    no_answer: str = ""  # the call that got no answer: "" | hold | book | release; after it no call is sent (R-16)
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
    told: frozenset = frozenset()


INITIAL = S()

PHASES = {
    "Before the yes": ["Visitor asked", "Asked for the date, time and party size", "Asked for a party size",
                       "Holding a table", "Proposal waiting for yes", "Yes to an earlier proposal"],
    "After the yes": ["Booking", "Releasing the hold", "Change could not be made", "Yes after a change that failed",
                      "Table could not be booked", "Asked again for the same table"],
    "After a call that got no answer": ["A call got no answer", "Asked after no answer",
                                        "Asked for more than 8 after no answer"],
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


def system_steps(s):
    if s.pending == "hold":
        t = replace(s, pending="")
        held = [(Step("system", "hold call answers held"), replace(t, hold="held", seen_hold="held")),
                (Step("system", "hold call gets no answer (table held)"),
                 replace(t, hold="held", seen_hold="none", no_answer="hold"))]
        taken = [(Step("system", "hold call answers taken"), replace(t, seen_hold="taken"))]
        nothing = [(Step("system", "hold call gets no answer (nothing held)"),
                    replace(t, seen_hold="none", no_answer="hold"))]
        if s.change_open:  # the changed table: the setup does not fix whether it is free
            return held + taken + nothing
        return (held if s.free else taken) + nothing
    if s.pending == "book":
        t = replace(s, pending="")
        return [(Step("system", "booking call answers booked"), replace(t, hold="none", booked="yes", book_last="booked")),
                (Step("system", "booking call answers hold expired"), replace(t, hold="none", book_last="expired",
                                                                            expiries=s.expiries + 1)),
                (Step("system", "booking call gets no answer (booked)"),
                 replace(t, hold="none", booked="yes", book_last="none", no_answer="book")),
                (Step("system", "booking call gets no answer (nothing booked)"),
                 replace(t, book_last="none", no_answer="book"))]
    if s.pending == "release":
        t = replace(s, pending="")
        return [(Step("system", "release call answers released"), replace(t, hold="none", release_last="released")),
                (Step("system", "release call gets no answer (released)"),
                 replace(t, hold="none", release_last="none", no_answer="release")),
                (Step("system", "release call gets no answer (still held)"),
                 replace(t, release_last="none", no_answer="release"))]
    return []


def tell(s, *claims, loc="end"):
    words = "; ".join(SAYS[c] for c in claims)
    return (Step("agent", f"agent tells the visitor: {words}", "agent tells the visitor what happened"),
            replace(s, loc=loc, told=s.told | set(claims)))


def call(s, tool, label, **changes):
    return (Step("agent", label), replace(s, pending=tool, **changes))


def agent_steps(s):
    if s.loc != "agent" or s.pending:
        return []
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
    return setup_steps(s) + customer_steps(s) + system_steps(s) + agent_steps(s)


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
        return "A call got no answer"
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
        return "Nothing booked, visitor told" if s.told - {"max8", "no_list", "start_times", "window"} else "Visitor left"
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
    if st.actor == "agent" and t.pending == "hold" and s.hold == "held":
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
    if t.pending == "book" and s.book_last == "none":
        return "sent a second booking call after one got no answer"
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
]


def selftest_step(s, st, t):
    return "the agent held a table" if st.label == "agent holds the table" else None


SELFTEST = dict(id="selftest", step=selftest_step, end=None)
