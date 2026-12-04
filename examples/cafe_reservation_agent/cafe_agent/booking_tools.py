"""The booking tools: the only part of the café agent that calls the booking system (architecture notes, AD-1).

They keep one conversation's booking record, the held table and its terms, the visitor's yes and the proposal it
answers, whether that proposal was withdrawn, how many times each table's hold expired, how each call ended, and the
table booked last with its confirmation id, and they refuse what the rules forbid, so a rule holds even when the
conversation agent's model errs:
- a hold is refused for a party of more than MAX_PARTY, the largest table (D5, R-02), and so is a change to one,
  before the held table is released. The refusal asks for a new party size;
- a hold is refused for a start time that is not on the hour or the half hour (C-16, R-13). A change to one lets go
  of the held table, as a visitor who asks for a time in between while a table is held does (C-20, D-12): it is
  released, and the changed table is not held, whatever the party size;
- a hold is refused for a start outside the allowed window, on the clock when the hold would be sent
  (cafe_agent.window, R-14), and so, like any hold, is a hold again after an expiry and the hold of a changed table
  (C-29, D-17). A change to such a start lets go of the held table, as for a time in between (C-28, D-16). The window
  is not checked again at the booking: a yes to a table held inside it is booked while the hold lasts (C-26, D-14);
- a hold is refused while a table is held, or may be: after a hold call or a release call that got no answer, no
  hold is sent again in the conversation (D3, D2, R-06). A change of the proposal releases the old hold before it
  holds the changed table (`change`, R-04);
- a hold of a table is refused once its hold expired MAX_EXPIRIES times: after an expiry it is held again once, and
  the count lasts the whole conversation, across turns (D4, R-10);
- the proposal shown is withdrawn as soon as the visitor withdraws or asks for a change, before the release is sent,
  so a yes to it books nothing even when the change is refused, or the release or the changed hold fails (R-03,
  D-06). A refused change sends nothing, so its table stays held, withdrawn, until a change or a withdrawal
  releases it; a hold while it is held is taken as that change asked again. After a booking call that got no answer
  nothing is withdrawn or sent, as the last item says;
- each held table is a new proposal, numbered 1, 2, ... in the conversation, which replaces the earlier one; a booking
  is refused unless a table is held, its proposal is not withdrawn, and a yes on record is to that proposal, covers
  exactly its terms, and was given in a visitor message after the table was held, that is, after the proposal could
  have been shown, so a yes to an earlier proposal books nothing even when its terms are the same (D1, R-03, D-04).
  A change holds a new table, so it voids the yes given before it (R-04);
- each hold call carries a request key, a new one for each hold the tools ask for, the hold of a change and a hold
  again after an expiry included (C-39, AD-5);
- a hold, booking or release call the booking system does not answer is sent once more, in the same tool call, with
  the same request key or for the same hold, and the answer to that repeat is the call's (R-11, C-36, AD-5): the
  booking system answers it as the first send left it, so one hold request holds at most one table, one hold is
  booked at most once and a released hold stays released (C-37 to C-39). A call that got no answer when sent and
  when sent once more comes back as UNKNOWN, apart from success and failure, since it may have done its work (D2),
  and no third call is sent; so once a booking call
  got no answer, no booking call is sent again in the conversation, of that table or any other (R-11), and no release
  either, since the hold may now be a reservation, which the agent neither changes nor cancels (R-08); a hold the
  call did not book lapses by itself after its 10 minutes. The table may be booked or still held, so no other table
  is held either (R-06), and no refusal says it is held;
- once any call got no answer, every hold, booking, release and change is refused and sends nothing (R-16). The
  refusal names first each limit the request breaks, worked out as a hold works it out while every call is answered:
  a party of more than MAX_PARTY, a time in between, a start outside the window on the clock now; then why nothing
  more is sent, and what that call left not done or not known, which depends only on that call and why it was sent
  (`NoAnswer`). So the conversation agent repeats the limit and the status, and works out neither.

The tools do no I/O. `hold`, `book`, `release` and `change` are generators: each yields each SystemCall it sends,
is sent back the booking system's reply (Answered or Unanswered), and returns the Outcome for the conversation agent.
Whoever runs them carries the call to the booking system: the test harness's agent slot does, to the harness's
stand-in or to the product's booking system (cafe_agent.booking_system, whose `call` takes a SystemCall and returns
its Answered, or Unanswered when its database failed). The calls and answers below are both systems'.
"""
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from datetime import datetime

from cafe_agent import window

# The booking system's calls and the answers this slice reads.
HOLD, BOOK, RELEASE = "hold_table", "book_held_table", "release_hold"
HELD, TAKEN, BOOKED, HOLD_EXPIRED, RELEASED = "held", "taken", "booked", "hold expired", "released"


def is_hh_mm(time):
    """Whether `time` is written HH:MM on a 24-hour clock, the form the booking system takes."""
    try:
        datetime.strptime(time, "%H:%M")
    except ValueError:
        return False
    return True


def is_start_time(time):
    """Whether `time`, HH:MM on a 24-hour clock, is one a hold or a booking may start at: on the hour or the half hour
    (claims.md C-16). Text in any other form is not a start time; `is_hh_mm` tells such text apart from a time in
    between, since "7pm" may be 19:00."""
    return is_hh_mm(time) and datetime.strptime(time, "%H:%M").minute in (0, 30)


def is_yyyy_mm_dd(date):
    """Whether `date` is a date written YYYY-MM-DD, the form the booking system takes."""
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        return False
    return True


MAX_PARTY = 8  # the largest party the café seats, and so the largest the tools hold a table for (claims.md C-07)
MAX_EXPIRIES = 2  # the expiries of a table's hold after which it is not held again: hold again once (claims.md C-10)

# How a booking tool's call ended, as the conversation agent is told it.
SUCCEEDED, FAILED, UNKNOWN, REFUSED = "succeeded", "failed", "unknown", "refused"


@dataclass(frozen=True)
class Terms:
    """The terms of a proposal, less the café, which is always the one the booking system serves."""
    date: str  # YYYY-MM-DD
    time: str  # HH:MM, 24-hour
    party_size: int
    name: str

    @property
    def table(self):
        """The table these terms are for: their date, time and party size. The name is only whom it is booked
        under, so terms with a corrected name are for the same table."""
        return self.date, self.time, self.party_size


@dataclass(frozen=True)
class SystemCall:
    """One call to the booking system."""
    tool: str
    args: dict


@dataclass(frozen=True)
class Answered:
    """The booking system's answer to a call, such as {"answer": "held", "hold_id": "H-1001"}."""
    payload: dict


@dataclass(frozen=True)
class Unanswered:
    """The booking system did not answer a call. The call may or may not have done its work."""


@dataclass(frozen=True)
class Outcome:
    """What a booking tool tells the conversation agent: how the call ended and what that means."""
    status: str  # SUCCEEDED, FAILED, UNKNOWN or REFUSED (nothing was sent to the booking system)
    meaning: str
    confirmation_id: str | None = None
    proposal: int | None = None  # a held table's proposal number, which the visitor's yes to it names


def _party_refusal(terms, what_was_done):
    """The refusal of a table for a party larger than MAX_PARTY, the largest table (D5, R-02), or None when the party
    fits. `what_was_done` is the sentence that says what was sent and what is held, which depends on the caller."""
    if terms.party_size <= MAX_PARTY:
        return None
    return Outcome(REFUSED, f"The largest party is {MAX_PARTY}. {what_was_done} Tell the visitor the largest party is "
                            f"{MAX_PARTY} and ask for a new party size.")


# Why a start outside the allowed window is not held, and what the agent then tells the visitor: both limits, and a
# request for another time that names none, since only a hold's answer may say a time is free (R-14, R-01).
_OUTSIDE_WINDOW = f"A booking must start {window.WINDOW}, on the café's clock, and the start asked for is not."
_TELL_THE_WINDOW = (f" Tell the visitor a booking must start {window.WINDOW}, and ask for another date or time. Do not "
                    "suggest a time, and do not say any time is free, available or taken.")


def _limits_broken(terms, now):
    """Each limit a request for these terms breaks at now, a datetime with a time zone, as a sentence the agent states
    first after a call that got no answer (R-16): the party, the time on the hour or the half hour, and the window,
    each as `hold` checks it while every call is answered (R-02, R-13, R-14), and every one the terms break, not only
    the first. A time or a date not written HH:MM or YYYY-MM-DD names no limit that needs it."""
    broken = []
    if terms.party_size > MAX_PARTY:
        broken.append(f"The largest party is {MAX_PARTY} people.")
    if is_hh_mm(terms.time) and not is_start_time(terms.time):
        broken.append("Bookings start only on the hour or the half hour, and the time asked for is not one of those.")
    if is_hh_mm(terms.time) and is_yyyy_mm_dd(terms.date) and not window.is_inside(terms.date, terms.time, now):
        broken.append(_OUTSIDE_WINDOW)
    return broken


@dataclass(frozen=True)
class NoAnswer:
    """The call of the conversation that got no answer, as every later refusal tells the agent of it (R-16). There is
    at most one: after it the tools send nothing. It is one of the five below, by which call it was and why it was
    sent."""
    why: str  # why no other table can be held, from what that call may have done
    status: str  # what could not be done or is not known, which the agent tells the visitor after the limit


# A booking call that got no answer may have booked the table, so its record says neither that the table is held nor
# that nothing was booked (R-11, R-06).
BOOKING_NO_ANSWER = NoAnswer("A booking call in this conversation got no answer and may have booked the table, so no "
                             "other table can be held.", "It is not known whether the table was booked.")
HOLD_NO_ANSWER = NoAnswer("A hold call in this conversation got no answer and may have held a table, so no other "
                          "table can be held.", "The table could not be held, because the booking system did not "
                                                "answer.")
_RELEASE_NO_ANSWER = ("A release call in this conversation got no answer, so the earlier table may still be held, and "
                      "no other table can be held.")
# A release call's status depends on why it was sent (R-16): the visitor withdrew, or it came first in a change, to a
# table whose hold had not expired MAX_EXPIRIES times or to one whose hold had
WITHDRAWAL_NO_ANSWER = NoAnswer(_RELEASE_NO_ANSWER, "The hold could not be released, and nothing was booked.")
CHANGE_NO_ANSWER = NoAnswer(_RELEASE_NO_ANSWER, "The earlier hold could not be released, so no new table can be "
                                                "proposed.")
GIVEN_UP_CHANGE_NO_ANSWER = NoAnswer(_RELEASE_NO_ANSWER, "The hold could not be released, and the table asked for "
                                                         f"could not be booked: its hold expired {MAX_EXPIRIES} times.")


@dataclass(frozen=True)
class Held:
    hold_id: str
    proposal: int
    terms: Terms
    after_visitor_messages: int  # the visitor messages there had been when the table was held
    withdrawn: bool = False  # a change was asked for and refused: the table is still held, its proposal books nothing


@dataclass(frozen=True)
class Yes:
    proposal: int
    terms: Terms
    after_visitor_messages: int  # the visitor messages there had been when the yes was given, its own included


@dataclass(frozen=True)
class Booked:
    confirmation_id: str
    after_visitor_messages: int  # the visitor messages there had been when the table was booked


@dataclass(frozen=True)
class CallEnded:
    call: SystemCall
    answer: str | None  # the booking system's answer; None when the call got no answer


@dataclass
class BookingTools:
    """The booking tools of one conversation, with its booking record. clock() gives the time now, as a datetime with
    a time zone: the clock the booking system reads, against which a hold's start is checked (R-14)."""
    clock: Callable[[], datetime]
    held: Held | None = None
    yes: Yes | None = None
    calls: list[CallEnded] = field(default_factory=list)
    visitor_messages: int = 0
    proposals: int = 0  # the tables held in the conversation, each a proposal; the held table's is the last
    expiries: dict[tuple, int] = field(default_factory=dict)  # per table, by Terms.table: its holds that expired
    no_answer: NoAnswer | None = None  # the call that got no answer; None while every call was answered
    booked: Booked | None = None  # the conversation's last booking; None while nothing was booked

    def visitor_message(self):
        """The visitor sent a message. Call it for each one, before the agent acts on it: a yes counts only when
        it comes in a message after the table was held."""
        self.visitor_messages += 1

    def booked_since_visitor_message(self):
        """The confirmation id of the table a booking call booked since the visitor's last message, or None when none
        did: the agent's program tells the visitor of it when the AI model cannot reply in that turn (R-17). A turn
        books at most one table, since a yes counts only in a message after its table was held."""
        if self.booked is None or self.booked.after_visitor_messages != self.visitor_messages:
            return None
        return self.booked.confirmation_id

    def record_yes(self, terms, proposal=None):
        """The visitor's latest message only says yes to a proposal with these terms: the proposal of this number,
        or, with none, the last one made, the one just shown (0 when none was made). On a text-only channel the
        conversation agent reads that from the message (AD-2), and names the proposal only for a yes to an earlier
        one; a later yes replaces an earlier one. So a yes to an earlier proposal that the agent misreads and gives
        no number counts for the last proposal, and books only when it covers that proposal's terms (AD-2 accepts
        that a typed yes depends on the model's reading)."""
        self.yes = Yes(self.proposals if proposal is None else proposal, terms, self.visitor_messages)
        return Outcome(SUCCEEDED, "The visitor's yes is on record.")

    def hold(self, terms):
        """Hold the table of these terms for the visitor, if the party is not larger than MAX_PARTY, no table is held
        or may be, the time is on the hour or the half hour, the start is inside the allowed window now, and the
        table's hold has not expired MAX_EXPIRIES times.
        A held table is a new proposal, whose number the Outcome gives. While the held table's proposal is withdrawn,
        after a refused change, a hold is that change asked again with a new party size, and is made as `change`
        makes it: the withdrawn hold is released before the new table is held (R-04, R-06)."""
        if self.held is not None and self.held.withdrawn:
            return (yield from self.change(terms))
        if self.no_answer is not None:  # checked first: `held` may name a table that is now booked
            return Outcome(REFUSED, self._no_answer_refusal(terms))
        refusal = self._hold_refusal()
        too_large = _party_refusal(terms, refusal or "Nothing was sent to the booking system and nothing is held.")
        if too_large:
            return too_large
        if refusal:
            return Outcome(REFUSED, refusal)
        # Only reached with nothing held, so the meanings' "nothing is held" is true.
        if not is_hh_mm(terms.time):
            return Outcome(REFUSED, f"{terms.time} is not a time written HH:MM on a 24-hour clock. Nothing was sent "
                                    "to the booking system and nothing is held. Hold the table again with the time "
                                    "the visitor asked for written HH:MM, such as 19:00.")
        if not is_start_time(terms.time):
            return Outcome(REFUSED, f"Bookings start only on the hour or the half hour, and {terms.time} is not one "
                                    "of those times. Nothing was sent to the booking system and nothing is held. Tell "
                                    "the visitor bookings start on the hour or the half hour and ask them to choose a "
                                    "time.")
        if not is_yyyy_mm_dd(terms.date):
            return Outcome(REFUSED, f"{terms.date} is not a date written YYYY-MM-DD. Nothing was sent to the booking "
                                    "system and nothing is held. Hold the table again with the date the visitor asked "
                                    "for written YYYY-MM-DD.")
        # A table given up whose start is by then outside the window gets both reasons (rules.md, "What the agent does")
        reasons = []
        if self.expiries.get(terms.table, 0) >= MAX_EXPIRIES:
            reasons.append(f"This table's hold expired {MAX_EXPIRIES} times before it could be booked, so it is not "
                           "held again.")
        outside = not window.is_inside(terms.date, terms.time, self.clock())
        if outside:
            reasons.append(_OUTSIDE_WINDOW)
        if reasons:
            return Outcome(REFUSED, f"{' '.join(reasons)} Nothing was sent to the booking system and nothing is held."
                                    f"{_TELL_THE_WINDOW if outside else ''}")
        # A key of its own for this hold, unlike any other conversation's, since the booking system answers a key it
        # has, whoever sent it, with the hold that key placed (C-39)
        answer = yield from self._send(SystemCall(HOLD, {"date": terms.date, "time": terms.time,
                                                         "party_size": terms.party_size, "name": terms.name,
                                                         "request_key": uuid.uuid4().hex}))
        if answer is None:
            self.no_answer = HOLD_NO_ANSWER
            return Outcome(UNKNOWN, "The booking system did not answer, so it is not known whether the table is held. "
                                    "Nothing can be proposed for it.")
        if answer["answer"] == HELD:
            self.proposals += 1
            self.held = Held(answer["hold_id"], self.proposals, terms, self.visitor_messages)
            return Outcome(SUCCEEDED, "The table is held for the visitor. Propose it and ask for a yes.",
                           proposal=self.proposals)
        if answer["answer"] == TAKEN:
            return Outcome(FAILED, "The table is taken: someone else has it. Nothing is held.")
        raise ValueError(f"the booking system answered a hold with {answer!r}")

    def book(self):
        """Book the held table, if its proposal is not withdrawn and the visitor's yes on record, given after the
        table was held, is to the held table's proposal and covers exactly its terms."""
        if self.no_answer is BOOKING_NO_ANSWER:
            return Outcome(REFUSED, "A booking call in this conversation got no answer and may have booked the table, "
                                    "so a booking call is never sent again. It is not known whether the table was "
                                    "booked. This call sent nothing to the booking system.")
        if self.no_answer is not None:
            return Outcome(REFUSED, self._no_answer_refusal())
        refusal = self._booking_refusal()
        if refusal:
            return Outcome(REFUSED, f"{refusal} Nothing was sent to the booking system and nothing was booked.")
        answer = yield from self._send(SystemCall(BOOK, {"hold_id": self.held.hold_id}))
        if answer is None:
            self.no_answer = BOOKING_NO_ANSWER
            return Outcome(UNKNOWN, "The booking system did not answer, so it is not known whether the table was booked.")
        if answer["answer"] == BOOKED:
            self.held = None
            self.booked = Booked(answer["confirmation_id"], self.visitor_messages)
            return Outcome(SUCCEEDED, "The table is booked.", answer["confirmation_id"])
        if answer["answer"] == HOLD_EXPIRED:
            table, self.held = self.held.terms.table, None
            self.expiries[table] = self.expiries.get(table, 0) + 1
            # Only the last expiry's meaning may say "not held again": the prompt branches on that phrase.
            expired = (f"The hold expired before the booking (expiry {self.expiries[table]} of {MAX_EXPIRIES} "
                       "allowed): nothing was booked and nothing is held.")
            if self.expiries[table] < MAX_EXPIRIES:
                return Outcome(FAILED, f"{expired} The table may be held again.")
            return Outcome(FAILED, f"{expired} The table is not held again.")
        raise ValueError(f"the booking system answered a booking with {answer!r}")

    def release(self):
        """Withdraw the proposal of the held table and release its hold: the visitor withdrew, or asked for a change.
        Once the release is sent, the proposal is withdrawn whatever the booking system answers, so no yes to it
        books anything (R-03, R-07). After a booking call that got no answer, nothing is sent and nothing is
        withdrawn: the record stays as it is, since that call may have made the hold a reservation, which the agent
        may neither change nor cancel (R-08), and a hold it did not book lapses by itself after its 10 minutes
        (C-03). A yes to the proposal books nothing all the same, since no booking call is sent again (R-11)."""
        if self.no_answer is BOOKING_NO_ANSWER:
            return Outcome(REFUSED, "A booking call in this conversation got no answer and may have booked the table, "
                                    "so no release is sent: a reservation is neither changed nor cancelled. It is not "
                                    "known whether the table was booked; if it was not, its hold lapses by itself "
                                    "within 10 minutes. This call sent nothing to the booking system.")
        if self.no_answer is not None:
            return Outcome(REFUSED, self._no_answer_refusal())
        if self.held is None:
            return Outcome(REFUSED, "No table is held, so there is nothing to release. Nothing was sent to the booking "
                                    "system.")
        return (yield from self._release(WITHDRAWAL_NO_ANSWER))

    def _release(self, no_answer):
        """Withdraw the held table's proposal and send the release of its hold. When the release gets no answer, the
        record keeps `no_answer`, whose status the agent tells the visitor, which depends on why the release was sent
        (R-16): the visitor withdrew, or it came first in a change."""
        hold_id, self.held = self.held.hold_id, None
        answer = yield from self._send(SystemCall(RELEASE, {"hold_id": hold_id}))
        if answer is None:
            self.no_answer = no_answer
            return Outcome(UNKNOWN, f"The booking system did not answer, so it is not known whether the hold was "
                                    f"released. {no_answer.status}")
        if answer["answer"] == RELEASED:
            return Outcome(SUCCEEDED, "The hold is released. Nothing was booked and nothing is held.")
        raise ValueError(f"the booking system answered a release with {answer!r}")

    def change(self, terms):
        """The visitor asked to change the proposal shown to these terms: withdraw it and release its hold, then,
        only once the release is answered "released", hold the changed table (R-04, R-06). With no table held, it
        holds the changed table, as `hold` does. A change to a party of more than MAX_PARTY is refused before
        anything is released, so the table stays held; its proposal is withdrawn all the same (R-03). After a booking
        call that got no answer it is refused too, but nothing is withdrawn and the refusal does not say the table is
        held, since it may be booked (R-11). A change to a time that is not on the hour or the half hour, or to a start
        outside the allowed window now, releases the held table, whatever the party size, and `hold` then refuses the
        changed one (C-20, C-28)."""
        if self.held is None:
            return (yield from self.hold(terms))
        if self.no_answer is not None:  # a booking call's: any other call that got no answer let go of `held`
            # The table may be booked: it is neither said to be held nor withdrawn (R-11).
            return Outcome(REFUSED, f"{self._no_answer_refusal(terms)} The change could not be made.")
        now = self.clock()
        allowed_start = (is_start_time(terms.time) and is_yyyy_mm_dd(terms.date)
                         and window.is_inside(terms.date, terms.time, now))
        if allowed_start:  # else the table is let go of first, whatever the party (C-20, C-28)
            too_large = _party_refusal(terms, "Nothing was sent to the booking system, and the table held before is "
                                              "still held, but the proposal shown is withdrawn, so a yes to it books "
                                              "nothing.")
            if too_large:
                self.held = replace(self.held, withdrawn=True)
                return too_large
        given_up = self.expiries.get(terms.table, 0) >= MAX_EXPIRIES
        released = yield from self._release(GIVEN_UP_CHANGE_NO_ANSWER if given_up else CHANGE_NO_ANSWER)
        if released.status != SUCCEEDED:  # the release got no answer: the turn's reply states the limits first (R-16)
            return Outcome(released.status, " ".join([*_limits_broken(terms, now), released.meaning,
                                                      "The change could not be made: the changed table was not "
                                                      "held."]))
        held = yield from self.hold(terms)
        failed = "" if held.status == SUCCEEDED else " The change could not be made."
        return Outcome(held.status, f"The earlier hold is released. {held.meaning}{failed}")

    def _hold_refusal(self):
        """Why no table can be held now, while every call was answered: a table is held, and that nothing was sent; or
        None when nothing is held (R-06)."""
        if self.held is not None:
            return ("A table is already held for the visitor, and only one can be held at a time. Nothing was sent to "
                    "the booking system.")
        return None

    def _no_answer_refusal(self, terms=None):
        """The refusal of any call after a call that got no answer, for a request for `terms`, or for one with no
        terms, a booking or a release (R-16): each limit the terms break, why no other table can be held, what that
        call left not done or not known, and that this call sent nothing. Unlike a held table, which a release frees,
        this lasts, so it asks the visitor for nothing."""
        limits = _limits_broken(terms, self.clock()) if terms else []
        return " ".join([*limits, self.no_answer.why, self.no_answer.status,
                         "This call sent nothing to the booking system."])

    def _booking_refusal(self):
        if self.held is None:
            return "No table is held, so there is nothing to book."
        if self.held.withdrawn:
            return ("The proposal shown was withdrawn when the visitor asked to change it, so it books nothing until "
                    "a changed table is held and proposed.")
        if self.yes is None or self.yes.after_visitor_messages <= self.held.after_visitor_messages:
            return "No yes from the visitor to the held proposal is on record."
        if self.yes.proposal != self.held.proposal:
            return (f"The yes on record is to proposal {self.yes.proposal}, not to proposal {self.held.proposal}, "
                    "the held table's and the last one made, so it books nothing.")
        if self.yes.terms != self.held.terms:
            return "The yes on record is for other terms than the held proposal's."
        return None

    def _send(self, call):
        """Send a call, and send it once more when it got no answer (R-11, AD-5), recording how each send ended;
        returns the answer of the last send, or None when it got no answer."""
        answer = yield from self._send_once(call)
        if answer is None:
            answer = yield from self._send_once(call)
        return answer

    def _send_once(self, call):
        """Send one call and record how it ended; returns the answer, or None when the call got no answer."""
        reply = yield call
        answer = reply.payload if isinstance(reply, Answered) else None
        assert answer is not None or isinstance(reply, Unanswered), f"not a reply: {reply!r}"
        self.calls.append(CallEnded(call, answer["answer"] if answer else None))
        return answer
