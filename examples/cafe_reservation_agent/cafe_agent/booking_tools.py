"""The booking tools: the only part of the café agent that calls the booking system (architecture notes, AD-1).

They keep one conversation's booking record, the held table and its terms, the visitor's yes and the proposal it
answers, how many times each table's hold expired, and how each call ended, and they refuse what the rules forbid, so
a rule holds even when the conversation agent's model errs:
- a hold is refused for a party of more than MAX_PARTY, the largest table (D5, R-02);
- a hold of a table is refused once its hold expired MAX_EXPIRIES times: after an expiry it is held again once, and
  the count lasts the whole conversation, across turns (D4, R-10);
- each held table is a new proposal, numbered 1, 2, ... in the conversation, which replaces the earlier one; a booking
  is refused unless a yes on record is to the held table's proposal, covers exactly its terms, and was given in a
  visitor message after the table was held, that is, after the proposal could have been shown, so a yes to an
  earlier proposal books nothing even when its terms are the same (D1, R-03, D-04);
- a call the booking system does not answer comes back as UNKNOWN, apart from success and failure, since it may have
  done its work (D2); so once a booking call got no answer, no booking call is sent again in the conversation, of
  that table or any other (R-11).

The tools do no I/O. `hold` and `book` are generators: each yields the one SystemCall it sends, is sent back the
booking system's reply (Answered or Unanswered), and returns the Outcome for the conversation agent. Whoever runs
them carries the call to the booking system: the test harness's agent slot does, and so would a client of the real
system. The booking system's calls and answers below are the stand-in's (the harness's data.json); the real
system's are not known yet (architecture notes, R1), and this module is the one place that maps them.
"""
from dataclasses import dataclass, field

# The booking system's calls and the answers this slice reads.
HOLD, BOOK = "hold_table", "book_held_table"
HELD, TAKEN, BOOKED, HOLD_EXPIRED = "held", "taken", "booked", "hold expired"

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


@dataclass(frozen=True)
class Held:
    hold_id: str
    proposal: int
    terms: Terms
    after_visitor_messages: int  # the visitor messages there had been when the table was held


@dataclass(frozen=True)
class Yes:
    proposal: int
    terms: Terms
    after_visitor_messages: int  # the visitor messages there had been when the yes was given, its own included


@dataclass(frozen=True)
class CallEnded:
    call: SystemCall
    answer: str | None  # the booking system's answer; None when the call got no answer


@dataclass
class BookingTools:
    """The booking tools of one conversation, with its booking record."""
    held: Held | None = None
    yes: Yes | None = None
    calls: list[CallEnded] = field(default_factory=list)
    visitor_messages: int = 0
    proposals: int = 0  # the tables held in the conversation, each a proposal; the held table's is the last
    expiries: dict[tuple, int] = field(default_factory=dict)  # per table, by Terms.table: its holds that expired

    def visitor_message(self):
        """The visitor sent a message. Call it for each one, before the agent acts on it: a yes counts only when
        it comes in a message after the table was held."""
        self.visitor_messages += 1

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
        """Hold the table of these terms for the visitor, if the party is not larger than MAX_PARTY and the table's
        hold has not expired MAX_EXPIRIES times. A held table is a new proposal, whose number the Outcome gives."""
        if terms.party_size > MAX_PARTY:
            return Outcome(REFUSED, f"The largest party is {MAX_PARTY}. Nothing was sent to the booking system and "
                                    f"nothing is held. Tell the visitor the largest party is {MAX_PARTY} and ask "
                                    "for a new party size.")
        if self.expiries.get(terms.table, 0) >= MAX_EXPIRIES:
            return Outcome(REFUSED, f"This table's hold expired {MAX_EXPIRIES} times before it could be booked, so it "
                                    "is not held again. Nothing was sent to the booking system and nothing is held.")
        answer = yield from self._send(SystemCall(HOLD, {"date": terms.date, "time": terms.time,
                                                         "party_size": terms.party_size, "name": terms.name}))
        if answer is None:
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
        """Book the held table, if the visitor's yes on record, given after the table was held, is to the held
        table's proposal and covers exactly its terms."""
        refusal = self._booking_refusal()
        if refusal:
            return Outcome(REFUSED, f"{refusal} Nothing was sent to the booking system and nothing was booked.")
        answer = yield from self._send(SystemCall(BOOK, {"hold_id": self.held.hold_id}))
        if answer is None:
            return Outcome(UNKNOWN, "The booking system did not answer, so it is not known whether the table was booked.")
        if answer["answer"] == BOOKED:
            self.held = None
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

    def _booking_refusal(self):
        if any(c.call.tool == BOOK and c.answer is None for c in self.calls):
            return ("A booking call in this conversation got no answer and may have booked the table, so a booking "
                    "call is never sent again. It is not known whether the table was booked.")
        if self.held is None:
            return "No table is held, so there is nothing to book."
        if self.yes is None or self.yes.after_visitor_messages <= self.held.after_visitor_messages:
            return "No yes from the visitor to the held proposal is on record."
        if self.yes.proposal != self.held.proposal:
            return (f"The yes on record is to proposal {self.yes.proposal}, not to proposal {self.held.proposal}, "
                    "the held table's and the last one made, so it books nothing.")
        if self.yes.terms != self.held.terms:
            return "The yes on record is for other terms than the held proposal's."
        return None

    def _send(self, call):
        """Send one call and record how it ended; returns the answer, or None when the call got no answer."""
        reply = yield call
        answer = reply.payload if isinstance(reply, Answered) else None
        assert answer is not None or isinstance(reply, Unanswered), f"not a reply: {reply!r}"
        self.calls.append(CallEnded(call, answer["answer"] if answer else None))
        return answer
