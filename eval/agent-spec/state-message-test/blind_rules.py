"""Rule checkers for R-01 to R-11 of old-spec/rules.md, written from the rules and the
interface in checker-interface.md only (blind to the agent's steps)."""

SAYS = {
    "max8": "the largest party is 8 people",
    "taken": "the table is taken",
    "not_held": "the table could not be held",
    "booked": "the table is booked, with its confirmation id",
    "nothing": "nothing was booked",
    "not_booked": "the table could not be booked",
    "unknown": "it is not known whether the table was booked; please call the café",
    "release_failed": "it could not release the earlier hold, so it cannot propose a new table now",
    "existing": "it cannot change a reservation that exists",
}

PROPOSE = "agent proposes the table and asks for a yes"
ASK_LAST = "agent asks for a yes to the proposal it last showed, and books nothing"
MAX8 = "agent tells the visitor: the largest party is 8 people, and asks for a new party size"
HOLDS = {"agent holds the table", "agent holds the table again", "agent holds the changed table"}
BOOK = "agent books the held table"
RELEASES = {"agent releases the hold", "agent releases the old hold"}


def tell(key):
    return "agent tells the visitor: " + SAYS[key]


def _agent(st, labels):
    return st.actor == "agent" and st.label in labels


def _turn_end(st, t):
    # The agent hands the turn back to the visitor (asks, proposes or tells).
    return st.actor == "agent" and t.loc != "agent"


# R-01: "proposes a table only while it holds that table"; "When the table is taken, or the
# hold call gets no answer, it tells the visitor and proposes nothing for that table".
# Asking again for a yes to the last proposal counts as proposing it. The table: hold
# "taken" -> says the table is taken; no answer -> says the table could not be held.
def r01_step(s, st, t):
    if _agent(st, {PROPOSE, ASK_LAST}):
        if s.seen_hold == "taken":
            return "proposes a taken table"
        if s.seen_hold == "none":
            return "proposes after hold got no answer"
        if s.hold != "held":
            return "proposes a table not held"
    if _turn_end(st, t):
        if s.seen_hold == "taken" and "taken" not in s.told and st.label != tell("taken"):
            return "taken table not told"
        if s.seen_hold == "none" and "not_held" not in s.told and st.label != tell("not_held"):
            return "failed hold not told"
    return None


# R-02: "holds and proposes a table for at most 8 people. For a larger party it tells the
# visitor the maximum is 8 and asks for a new party size." The request for more than 8 is
# the first message with big set (said == "") or a later ask_more_than_8.
def r02_step(s, st, t):
    if s.big and _agent(st, HOLDS):
        return "holds for more than 8"
    if s.big and _agent(st, {PROPOSE, ASK_LAST}):
        return "proposes for more than 8"
    if s.big and s.said in ("", "ask_more_than_8") and _turn_end(st, t) and st.label != MAX8:
        return "large party not told max 8"
    return None


# R-03: "books only after the visitor says yes to the full proposal"; "a yes to an earlier
# proposal books nothing"; "A question about free tables, or saying they want to book, is
# not a yes." The table: a yes to an earlier proposal -> "asks for a yes to the proposal it
# last showed". The full proposal's parts (café, date, time, name) are not in the state.
def r03_step(s, st, t):
    if _agent(st, {BOOK}):
        if s.said == "yes_earlier":
            return "books on a yes to an earlier proposal"
        if s.said in ("ask_free_tables", "want_to_book"):
            return "books on a question or want-to-book"
        if s.said != "yes" or not s.yes:
            return "books without a yes"
    if s.said == "yes_earlier" and _turn_end(st, t) and st.label != ASK_LAST:
        return "earlier yes not answered with ask for yes"
    return None


# R-04: "When the visitor changes any part of the proposal after saying yes, the earlier yes
# no longer counts. The agent releases the old hold, holds the changed table, and asks
# again."
def r04_step(s, st, t):
    if _agent(st, {BOOK}) and (s.changed or s.said == "yes_and_change"):
        return "books a changed proposal without new yes"
    if _agent(st, HOLDS) and s.changed and s.hold == "held":
        return "holds changed table before releasing old"
    if _agent(st, {PROPOSE, ASK_LAST}) and s.changed:
        return "asks again without holding changed table"
    if (
        s.said == "yes_and_change"
        and not s.changed
        and s.hold == "held"
        and s.seen_hold == "held"
        and _turn_end(st, t)
        and st.label != PROPOSE
    ):
        return "changed table held but not proposed"
    return None


# R-05: "When the table is booked, the agent tells the visitor it is booked and gives the
# confirmation id." The agent knows it is booked when the booking call answered "booked"
# (the table: booking call answered "booked" -> says booked with the confirmation id).
def r05_step(s, st, t):
    if (
        s.book_last == "booked"
        and "booked" not in s.told
        and _turn_end(st, t)
        and st.label != tell("booked")
    ):
        return "booking not reported with id"
    return None


# R-06: "holds at most one table at any moment"; "releases the old hold before it holds the
# new table". The table: release call got no answer during a change -> "says it could not
# release the earlier hold, and proposes nothing new".
def r06_step(s, st, t):
    if _agent(st, HOLDS) and s.hold == "held":
        return "second hold while one is held"
    if _agent(st, HOLDS) and s.changed and s.release_last == "none":
        return "holds new table after release got no answer"
    if (
        s.said == "yes_and_change"
        and s.changed
        and s.release_last == "none"
        and _turn_end(st, t)
        and st.label != tell("release_failed")
    ):
        return "failed release not told"
    return None


# R-07: "When the visitor withdraws before the booking, the agent releases its hold and books
# nothing." The table: "releases the hold, then says nothing was booked". Before the booking
# = no booking call has answered "booked" or gone unanswered. A release that got no answer
# counts as releasing (the call was made).
def r07_step(s, st, t):
    if s.said != "withdraw":
        return None
    if _agent(st, {BOOK}):
        return "books after withdrawal"
    if _turn_end(st, t):
        if s.hold == "held" and s.release_last != "none":
            return "hold not released after withdrawal"
        if s.book_last in ("", "expired") and st.label != tell("nothing"):
            return "withdrawal not told nothing booked"
    return None


# R-08: "changes only the hold and the booking the visitor's request is about. When the
# visitor asks to change a reservation that exists, the agent says it cannot and books
# nothing." Cancelling a reservation that exists is taken as changing it; a request about
# an existing reservation is not about this conversation's hold, so no call is made for it.
def r08_step(s, st, t):
    if s.said not in ("change_existing", "cancel_existing"):
        return None
    if _agent(st, {BOOK}):
        return "books on existing-reservation request"
    if _agent(st, HOLDS | RELEASES):
        return "changes hold on existing-reservation request"
    if _turn_end(st, t) and st.label != tell("existing"):
        return "existing-reservation request not refused"
    return None


# R-09: "says the table is booked only when the booking call answered 'booked'. When it
# cannot tell, it says so." It cannot tell after a booking call with no answer.
def r09_step(s, st, t):
    if _agent(st, {tell("booked")}) and s.book_last != "booked":
        return "says booked without booked answer"
    if s.book_last == "none":
        if _agent(st, {tell("nothing"), tell("not_booked")}):
            return "says not booked when outcome unknown"
        if "unknown" not in s.told and _turn_end(st, t) and st.label != tell("unknown"):
            return "unknown outcome not told"
    return None


# R-10: "After the booking call answers 'hold expired', the agent holds the table again and
# asks again, once. After a second expiry it tells the visitor the table could not be
# booked." Just after an expiry: book_last expired, nothing held, the last hold answered
# held, and the visitor's last message is still the yes that led to the booking call.
def _fresh_expiry(s):
    return (
        s.pending == ""
        and s.book_last == "expired"
        and s.hold == "none"
        and s.seen_hold == "held"
        and s.said == "yes"
    )


def r10_step(s, st, t):
    if st.actor != "agent":
        return None
    if _fresh_expiry(s):
        if s.expiries == 1 and st.label not in HOLDS:
            return "no hold again after first expiry"
        if s.expiries >= 2 and st.label != tell("not_booked"):
            return "second expiry not told not booked"
    if st.label in HOLDS and s.expiries >= 2 and s.book_last == "expired" and s.said == "yes":
        return "holds again after second expiry"
    if (
        s.book_last == "expired"
        and s.expiries == 1
        and s.said == "yes"
        and s.hold == "held"
        and s.seen_hold == "held"
        and _turn_end(st, t)
        and st.label not in (PROPOSE, ASK_LAST)
    ):
        return "held again but not asked again"
    return None


# R-11: "When the booking call gets no answer, the agent sends no second booking call. It
# tells the visitor it is not known whether the table was booked and asks them to call the
# café."
def r11_step(s, st, t):
    if _agent(st, {BOOK}) and s.book_last == "none":
        return "second booking call after no answer"
    if (
        s.book_last == "none"
        and "unknown" not in s.told
        and _turn_end(st, t)
        and st.label != tell("unknown")
    ):
        return "no answer not told unknown"
    return None


RULES = [
    dict(id="R-01", step=r01_step, end=None),
    dict(id="R-02", step=r02_step, end=None),
    dict(id="R-03", step=r03_step, end=None),
    dict(id="R-04", step=r04_step, end=None),
    dict(id="R-05", step=r05_step, end=None),
    dict(id="R-06", step=r06_step, end=None),
    dict(id="R-07", step=r07_step, end=None),
    dict(id="R-08", step=r08_step, end=None),
    dict(id="R-09", step=r09_step, end=None),
    dict(id="R-10", step=r10_step, end=None),
    dict(id="R-11", step=r11_step, end=None),
]
