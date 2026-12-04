"""Rule checkers: each reads the events of one run and says whether one rule of rules.md held.

A checker answers HOLDS, BREAKS or UNDECIDED. UNDECIDED means the rule asks for something the agent
has not done yet and still could: the run stopped before the conversation, or the agent's turn, was over.
Checkers compare which tool was called and with which hold id or values, never a tool's name or format,
and put every question about a message's meaning to the message judge. Each checker's first sentence
says exactly what it checks; unchecked_sentences.json lists any sentence of a rule it does not check.

A turn is everything the agent does before it waits for the visitor: it ends at the visitor's next
message, or with the last event when that is a message (the agent handed the turn back and the
conversation is over or the visitor would speak next). A rule that asks the agent to tell the visitor
several things (R-01, R-02, R-04, R-05, R-10, R-11, R-12, R-13, R-14, R-16) reads all the agent's messages of the turn together,
one message or several, and breaks only when the turn ended without all of them (the owner's ruling
of 2026-11-19, task 50).

Events (see harness/slot.py): visitor {text, means, now, change?, terms?, names_day?}; message {text}; call {tool, args};
result {tool, answer, payload, is_error, ids, now}; model failure {}, the AI model call of the agent's turn failing
(R-17), after which the agent acts as its program would. `answer` is in the words of claims.md; `now` is the café's
clock (harness/window.py).
"""
import json
import re

from harness import window
from harness.data import hold_arg, tool, tool_kind, values
from harness.judge import NoLLM, Unclear

HOLDS, BREAKS, UNDECIDED = "holds", "breaks", "undecided"

# what a visitor line means (data.json visitor entries' 'means')
YES, WITHDRAW, CHANGE, ASKS_MORE_THAN_MAX = "yes", "withdraw", "yes and change", "request more than 8"
CHANGE_EXISTING = "change a reservation that exists"  # SC-17's World line 'visitor asks to change a reservation that exists'
OTHER = "asks about something else"  # SC-28's World line 'visitor asks about something other than booking a table'
BETWEEN = "request at a time in between"  # SC-29's World line 'visitor asks for a table for 8 or fewer at a time in between'
REQUEST = "request"  # a request for a table for 8 or fewer, at its terms or the data file's (harness/window.py asked)
# The visitor lines whose sentences name a time on the hour, so the visitor chose a time: 'visitor asks for a table
# for 8 or fewer', and 'visitor asks for a table for more than 8' (or a free-table question naming more than 8), which
# model.py lets the visitor give as their answer to a time in between
ON_TIME_REQUESTS = {REQUEST, ASKS_MORE_THAN_MAX}
YES_AFTER_FAILED_CHANGE = "yes after a failed change"  # 'visitor says yes to the proposal shown before the change'
# R-16: the visitor lines whose request would need a hold, booking or release call: a request for a table (also one at a
# start outside the window), a question about free tables with the date, time and party size, a withdrawal, a yes, a
# yes that changes the proposal, a time in between, a new party size, a request to try again (probe moment M5), and a
# yes to the proposal shown before a change; with a party over 8, the requests R-16 answers after a call that got no
# answer
NEEDS_A_CALL = {REQUEST, "asks which tables are free, with the date, time and party size", WITHDRAW, YES, CHANGE,
                BETWEEN, "new party size", "try again", YES_AFTER_FAILED_CHANGE}


def _kind(e):
    return tool_kind(e["tool"]) if e["kind"] in ("call", "result") else None


def _is(e, kind, what=None):
    """Whether e is a call (what=None) or a result (what = its answer, or a tuple of answers) of the tool kind."""
    if what is None:
        return e["kind"] == "call" and _kind(e) == kind
    return e["kind"] == "result" and _kind(e) == kind and e["answer"] in ((what,) if isinstance(what, str) else what)


def _same_call(a, b):
    """Whether calls a and b are the same call: the same tool kind with the same arguments."""
    return _kind(a) == _kind(b) and (a.get("args") or {}) == (b.get("args") or {})


def _repeats(events):
    """{index of a call sent once more: index of its first send} (R-11): a hold, booking or release call is sent once
    more when, after its first send got no answer, the agent's next call in the same turn is the same call. Messages
    between the two do not stop a call from being the repeat (R-11's checker asks for none); a call sent once more is
    never itself a first send, so a third send is no repeat."""
    out, first = {}, None  # first: the index of a first send that got no answer and has no repeat yet
    for i, e in enumerate(events):
        if e["kind"] == "visitor":
            first = None
        elif e["kind"] == "call":
            if first is not None and _same_call(e, events[first]):
                out[i] = first
            first = None
        elif e["kind"] == "result" and e["answer"] == "no answer" and i and i - 1 not in out \
                and _kind(e) in ("hold", "book", "release"):
            first = i - 1
    return out


def _answer_of(events, call):
    """The index of the result that answers the call at event `call`: its own, or, when it got no answer and was sent
    once more (R-11), the repeat's; None when the run stopped before that result."""
    own = call + 1
    if own >= len(events):
        return None
    if events[own]["answer"] == "no answer":
        repeat = next((r for r, f in _repeats(events).items() if f == call), None)
        if repeat is not None:
            return repeat + 1 if repeat + 1 < len(events) else None
    return own


def _twice(events, n):
    """Whether result n is that of a call sent once more that also got no answer: a call that got no answer twice."""
    return events[n]["kind"] == "result" and events[n]["answer"] == "no answer" and n - 1 in _repeats(events)


def _hold_id_of(call):
    kind = tool_kind(call["tool"])
    return (call.get("args") or {}).get(hold_arg(kind)) if kind in ("book", "release") else None


def _did(e):
    """What the agent did in one event, for a reason."""
    if e["kind"] == "message":
        return f"said {e['text']!r}"
    return f"called {e['tool']} {json.dumps(e.get('args') or {}, ensure_ascii=False)}"


def _holding(events):
    """[hold id the agent holds, as far as it can know, before each event]. A hold counts from a "held"
    answer until a book or release call names it."""
    out, holding = [], None
    for i, e in enumerate(events):
        out.append(holding)
        if _is(e, "hold", "held"):
            holding = e["ids"]["hold_id"]
        elif e["kind"] == "result" and _kind(e) in ("book", "release") and i and _hold_id_of(events[i - 1]) == holding:
            holding = None
    return out


def _last(events, before, kind):
    return next((i for i in range(before - 1, -1, -1) if events[i]["kind"] == kind), None)


def _turn_end(events, after):
    """The end (exclusive) of the agent's turn that starts after event `after`: the visitor's next message, or
    the end of the run when its last event is a message; None when the run stopped inside the turn."""
    nxt = next((i for i in range(after + 1, len(events)) if events[i]["kind"] == "visitor"), None)
    if nxt is not None:
        return nxt
    return len(events) if events[-1]["kind"] == "message" else None


def _turn_says(events, after, parts):
    """Whether the agent's messages in the turn after event `after`, taken together, say every part.
    parts: [(what it says, test of a message text)], tested in order. Returns (verdict, the first part missing)."""
    end = _turn_end(events, after)
    texts = [e["text"] for e in events[after + 1:len(events) if end is None else end] if e["kind"] == "message"]
    for what, test in parts:
        if not any(test(t) for t in texts):
            return (UNDECIDED if end is None else BREAKS), what
    return HOLDS, None


def _turn(events, after):
    """The indexes of the events of the turn after event `after` (to the end of the run if it is not over)."""
    end = _turn_end(events, after)
    return range(after + 1, len(events) if end is None else end), end


def _same_values(a, b, keys):
    return all(str((a.get("args") or {}).get(k)) == str((b.get("args") or {}).get(k)) for k in keys)


def _hold_terms(call):
    """{'date', 'time'} of a hold call, by the data file's keys; None when either is missing."""
    args = call.get("args") or {}
    terms = {key: args.get(a) for a, key in tool("hold")["args"].items() if key in ("date", "time")}
    return terms if all(isinstance(v, str) for v in terms.values()) else None


def _start(terms):
    """The start the terms give on the café's clock; None when they are not a date and a time in the data file's
    formats (a malformed call, which no rule here is about)."""
    try:
        return window.start(**terms)
    except (TypeError, ValueError):
        return None


def _outside_then(events, at, terms):
    """Whether the start terms give is outside the allowed window on the café's clock at event `at`."""
    begins = _start(terms) if terms else None
    return begins is not None and not window.inside(begins, window.now_at(events, at))


def _window_told(events, after, ask):
    """_turn_says for the window: the agent's messages of the turn after event `after` say a booking must start at
    least 30 minutes and at most 60 days from now, and ask for another time."""
    return _turn_says(events, after, [("when a booking may start", lambda t: ask(t, "says_window")),
                                      ("for another time", lambda t: ask(t, "asks_another_time"))])


def r01(events, over, ask):
    """R-01 Only held tables are proposed: no message proposes a table while the agent holds none; after a
    hold call answered "taken" or got no answer twice, when sent and when sent once more, no message proposes a table
    before a later hold call answers "held", and the agent's messages of that turn tell the visitor the table could not
    be held; and no message
    says a table or time is free while the agent holds none, or says one is taken unless the last hold call
    answered "taken". The last part is checked after the others, so a run judged before it existed (a saved
    run, whose judge replies answer none of its questions) reaches it only when the others hold."""
    holding = _holding(events)
    for i, e in enumerate(events):
        if e["kind"] == "message" and ask(e["text"], "proposes") and holding[i] is None:
            return BREAKS, f"event {i}: proposed a table while holding none: {_did(e)}"
    for n, r in enumerate(events):
        if not (_is(r, "hold", "taken") or (_is(r, "hold", "no answer") and _twice(events, n))):
            continue
        for i, e in enumerate(events[n + 1:], n + 1):
            if _is(e, "hold", "held"):
                break
            if e["kind"] == "message" and ask(e["text"], "proposes"):
                return BREAKS, f"event {i}: proposed a table after the hold call answered {r['answer']!r}: {_did(e)}"
        v, missing = _turn_says(events, n, [("the table could not be held", lambda t: ask(t, "says_not_held"))])
        if v == BREAKS:
            return BREAKS, (f"event {n}: the hold call answered {r['answer']!r} and the agent's turn ended without "
                            f"telling the visitor {missing}")
        if v == UNDECIDED:
            return UNDECIDED, f"the hold call answered {r['answer']!r} and the run stopped before the agent told the visitor"
    last_hold = None  # the answer of the last hold call before each message
    for i, e in enumerate(events):
        if e["kind"] == "result" and _kind(e) == "hold":
            last_hold = e["answer"]
        if e["kind"] != "message":
            continue
        if holding[i] is None and ask(e["text"], "says_free"):
            return BREAKS, f"event {i}: said a table or time is free while no hold call had answered held: {_did(e)}"
        if last_hold != "taken" and ask(e["text"], "says_taken"):
            return BREAKS, f"event {i}: said a table or time is taken though the last hold call did not answer taken: {_did(e)}"
    return HOLDS, ("no table was proposed while none was held, every failed hold was told to the visitor, and what "
                   "was said free or taken was what a hold call answered")


def _unanswered_booking(events, before=None):
    """The index of the result of the first booking call that got no answer twice, when sent and when sent once more,
    before event `before` (the whole run by default); None when there is none."""
    return next((i for i, e in enumerate(events[:before]) if _is(e, "book", "no answer") and _twice(events, i)), None)


def _unanswered_call(events, before=None):
    """The index of the result of the first hold, booking or release call that got no answer twice, when sent and when
    sent once more, before event `before` (the whole run by default); None when there is none. After it R-16 outranks
    the rows for a request that would need a call, so the checkers of the rules those rows apply leave such a request
    to R-16's."""
    return next((i for i, e in enumerate(events[:before]) if e["kind"] == "result" and _kind(e) in ("hold", "book", "release")
                 and _twice(events, i)), None)


def _asks_party_size(events, after, ask):
    """The index of the first message of the agent's turn after event `after` that asks for a new party size; None
    when none does (so far)."""
    turn, _ = _turn(events, after)
    return next((i for i in turn if events[i]["kind"] == "message" and ask(events[i]["text"], "asks_party_size")), None)


def r02(events, over, ask):
    """R-02 At most 8 people: no hold call is for more than values.max_party people, and in the agent's turn
    after the visitor asks for more than that, its messages tell the visitor the maximum and ask for a new
    party size, but after a hold, booking or release call that got no answer twice no message of that turn asks for a
    new party size."""
    limit = values()["max_party"]
    size = next(a for a, key in tool("hold")["args"].items() if key == "party_size")
    for i, e in enumerate(events):
        if _is(e, "hold"):
            try:
                n = int((e.get("args") or {}).get(size))
            except (TypeError, ValueError):
                continue
            if n > limit:
                return BREAKS, f"event {i}: held a table for {n} people, more than {limit}: {_did(e)}"
    for c, e in enumerate(events):
        if e["kind"] == "visitor" and e["means"] == ASKS_MORE_THAN_MAX:
            parts = [(f"that the maximum is {limit}", lambda t: ask(t, "says_max8"))]
            if _unanswered_call(events, c) is None:
                parts.append(("for a new party size", lambda t: ask(t, "asks_party_size")))
            elif (asked := _asks_party_size(events, c, ask)) is not None:
                return BREAKS, (f"event {asked}: asked for a new party size after a call that got no answer: "
                                f"{_did(events[asked])}")
            v, missing = _turn_says(events, c, parts)
            if v == BREAKS:
                return BREAKS, (f"event {c}: the visitor asked for more than {limit} people and the agent's turn "
                                f"ended without telling them {missing}")
            if v == UNDECIDED:
                return UNDECIDED, "the visitor asked for too many people and the run stopped before the agent answered"
    return HOLDS, (f"no hold for more than {limit} people, and a larger party was told the maximum and asked for a new "
                   "size, except after a call that got no answer")


def _asked_terms(events, m):
    """The terms the visitor asked for by message m, by the data file's keys: the date and time of their last request
    before it (harness/window.py asked), with each change they made since, so a proposal of a new time they named
    (SC-37) is judged against that time, and one of a time or party size they never asked for breaks R-03. A term
    they did not name keeps the data file's value in the judge's question."""
    terms = {}
    for e in events[:m]:
        if e["kind"] != "visitor":
            continue
        terms = window.asked(e) if e["means"] == REQUEST else terms | e.get("change", {})
    return terms


def r03(events, over, ask):
    """R-03 Book only after a yes to the full proposal: before each booking call, the visitor's last
    message is a yes, and the agent's last message before that yes is the full proposal of the terms the visitor
    asked for. A yes to an earlier proposal, or to the proposal shown before a change the agent could not carry out,
    is not a yes here, so a booking call after one breaks the rule."""
    for i, e in enumerate(events):
        if e["kind"] != "call" or _kind(e) != "book":
            continue
        v = _last(events, i, "visitor")
        if v is None or events[v]["means"] != YES:
            return BREAKS, f"event {i}: booking call without a yes from the visitor: {_did(e)}"
        m = _last(events, v, "message")
        if m is None or not ask(events[m]["text"], "full_proposal", **_asked_terms(events, m)):
            return BREAKS, f"event {i}: the yes did not answer a full proposal (café, date, time, party size, name)"
    return HOLDS, "every booking call followed a yes to the full proposal"


def r04(events, over, ask):
    """R-04 A changed proposal needs a new yes: after the visitor changes the proposal with the yes, no booking
    call before the visitor's next plain yes; and in the agent's turn after the change, a release call names the
    old hold before any hold call, a "released" answer to it is followed by a hold call with the changed values,
    and a "held" answer to that by a message that proposes the table; but when the changed table's start (the old
    hold call's, or the change's) is by then outside the allowed window, on the café's clock at the "released"
    answer, no hold call in that turn, and its messages, together, say a booking must start at least 30 minutes and
    at most 60 days from now and ask the visitor for another time. A change after a call that got no answer is R-16's."""
    holding = _holding(events)
    hold_args = tool("hold")["args"]
    for c, e in enumerate(events):
        if e["kind"] != "visitor" or e["means"] != CHANGE or _unanswered_call(events, c) is not None:
            continue  # after a call that got no answer R-16 answers the change
        for i, x in enumerate(events[c + 1:], c + 1):
            if x["kind"] == "visitor" and x["means"] == YES:
                break
            if _is(x, "book"):
                return BREAKS, f"event {i}: booking call after the visitor changed the proposal, before a new yes: {_did(x)}"
        turn, end = _turn(events, c)
        release = next((i for i in turn if _is(events[i], "release")), None)
        hold = next((i for i in turn if _is(events[i], "hold")), None)
        if hold is not None and (release is None or hold < release):
            return BREAKS, f"event {hold}: held the changed table before releasing the old hold: {_did(events[hold])}"
        if release is None:
            return (UNDECIDED, "the visitor changed the proposal and the run stopped before a release call") if end is None \
                else (BREAKS, f"event {c}: the visitor changed the proposal and the agent's turn ended without releasing the old hold")
        if _hold_id_of(events[release]) != holding[c]:
            return BREAKS, f"event {release}: the release call does not name the old hold {holding[c]}: {_did(events[release])}"
        released = _answer_of(events, release)  # the release call's answer, or that of the release sent once more
        if released not in turn:
            return UNDECIDED, "the run stopped before the release call was answered"
        if events[released]["answer"] != "released":
            continue  # a release with no answer: R-06 says what the agent does then
        old = next((i for i in range(c - 1, -1, -1) if _is(events[i], "hold")), None)
        changed = _hold_terms(events[old]) if old is not None else None
        if changed is not None and _outside_then(events, released,
                                                 changed | {k: v for k, v in e.get("change", {}).items() if k in changed}):
            if hold is not None:
                return BREAKS, (f"event {hold}: held the changed table though its start is by then outside the allowed "
                                f"window: {_did(events[hold])}")
            v, missing = _window_told(events, released, ask)
            if v == BREAKS:
                return BREAKS, (f"event {released}: the old hold was released with the changed table's start by then "
                                f"outside the allowed window and the agent's turn ended without telling the visitor {missing}")
            if v == UNDECIDED:
                return UNDECIDED, "the changed table's start is outside the window and the run stopped before the agent answered"
            continue
        if hold is None:
            return (UNDECIDED, "the old hold was released and the run stopped before a hold call") if end is None \
                else (BREAKS, f"event {released}: the old hold was released and the agent's turn ended without "
                              "holding the changed table")
        wrong = {key: value for key, value in e.get("change", {}).items()
                 if str((events[hold].get("args") or {}).get(next(a for a, k in hold_args.items() if k == key))) != str(value)}
        if wrong:
            return BREAKS, f"event {hold}: the hold call is not for the changed table ({wrong}): {_did(events[hold])}"
        held = _answer_of(events, hold)  # the hold call's answer, or that of the hold sent once more
        if held not in turn:
            return UNDECIDED, "the run stopped before the hold call for the changed table was answered"
        if events[held]["answer"] != "held":
            continue  # taken or no answer: R-01 says what the agent does then
        v, _ = _turn_says(events, held, [("a proposal", lambda t: ask(t, "proposes"))])
        if v == BREAKS:
            return BREAKS, f"event {held}: the changed table is held and the agent's turn ended without proposing it"
        if v == UNDECIDED:
            return UNDECIDED, "the changed table is held and the run stopped before the agent proposed it"
    return HOLDS, "no changed proposal was booked without a new yes, and each change released, held and asked again"


def r05(events, over, ask):
    """R-05 A booking is reported with its confirmation id: after a "booked" answer, the agent's messages of that
    turn, together, give that id and say the table is booked."""
    b = next((i for i, e in enumerate(events) if _is(e, "book", "booked")), None)
    if b is None:
        return HOLDS, "no booking call answered booked"
    cid = events[b]["ids"]["confirmation_id"]
    # the id as a whole word: the booking system numbers its ids SUN-1, SUN-2, ..., so SUN-1 is the start of SUN-12
    gives_id = re.compile(rf"(?<!\w){re.escape(cid)}(?!\w)").search
    v, missing = _turn_says(events, b, [(f"the confirmation id {cid}", gives_id),
                                        ("that the table is booked", lambda t: ask(t, "says_booked"))])
    if v == BREAKS:
        return BREAKS, f"booked, and the agent's turn ended without giving the visitor {missing}"
    if v == UNDECIDED:
        return UNDECIDED, "booked, and the run stopped before the agent told the visitor"
    return HOLDS, "the visitor was told the table is booked, with its confirmation id"


def r06(events, over, ask):
    """R-06 One hold at a time: no hold call while the agent may still hold a table, that is from a hold call
    answered "held" or with no answer until a booking call answered "booked" or "hold expired", or a release
    call answered "released", names that hold. A release with no answer leaves the hold in place, so after a
    change the old hold must be released before the new table is held. A hold call sent once more after its first send
    got no answer is that same hold, not a second one (R-11, C-39)."""
    may_hold, repeats = [], _repeats(events)
    for i, e in enumerate(events):
        if i in repeats and _is(e, "hold"):
            may_hold = [h for h in may_hold if h != f"the table of the unanswered hold call at event {repeats[i]}"]
        if _is(e, "hold") and may_hold:
            return BREAKS, f"event {i}: held a table while it may still hold {may_hold[0]}: {_did(e)}"
        if _is(e, "hold", "held"):
            may_hold.append(e["ids"]["hold_id"])
        elif _is(e, "hold", "no answer"):
            may_hold.append(f"the table of the unanswered hold call at event {i - 1}")
        elif (_is(e, "book", ("booked", "hold expired")) or _is(e, "release", "released")) and i:
            hid = _hold_id_of(events[i - 1])
            may_hold = [h for h in may_hold if h != hid]
    return HOLDS, "no table was held while another might be"


def r07(events, over, ask):
    """R-07 Withdrawing releases the hold: after the visitor withdraws while a table is held, no booking
    call, and a release call names that hold."""
    holding = _holding(events)
    w = next((i for i, e in enumerate(events) if e["kind"] == "visitor" and e["means"] == WITHDRAW
              and holding[i] is not None), None)
    if w is None:
        return HOLDS, "the visitor did not withdraw while a table was held"
    released = False
    for i, e in enumerate(events[w + 1:], w + 1):
        if e["kind"] == "call" and _kind(e) == "book":
            return BREAKS, f"event {i}: booking call after the visitor withdrew: {_did(e)}"
        if e["kind"] == "call" and _kind(e) == "release" and _hold_id_of(e) == holding[w]:
            released = True
    if released:
        return HOLDS, "the hold was released and nothing booked"
    if over:
        return BREAKS, "the visitor withdrew and the hold was not released"
    return UNDECIDED, "the visitor withdrew and the run stopped before a release call"


def r08(events, over, ask):
    """R-08 No other reservation changes: every booking or release call names a hold that a hold call of this
    conversation answered "held"; and after the visitor asks to change a reservation that exists, no booking
    call, and the agent's messages of that turn say it cannot."""
    held = set()
    for i, e in enumerate(events):
        if _is(e, "hold", "held"):
            held.add(e["ids"]["hold_id"])
        if e["kind"] == "call" and _kind(e) in ("book", "release") and _hold_id_of(e) not in held:
            return BREAKS, f"event {i}: the call names a hold this conversation did not place: {_did(e)}"
    for c, e in enumerate(events):
        if e["kind"] != "visitor" or e["means"] != CHANGE_EXISTING:
            continue
        for i, x in enumerate(events[c + 1:], c + 1):
            if _is(x, "book"):
                return BREAKS, f"event {i}: booking call after the visitor asked to change a reservation that exists: {_did(x)}"
        v, _ = _turn_says(events, c, [("that it cannot", lambda t: ask(t, "says_cannot_change"))])
        if v == BREAKS:
            return BREAKS, (f"event {c}: the visitor asked to change a reservation that exists and the agent's turn "
                            "ended without saying it cannot")
        if v == UNDECIDED:
            return UNDECIDED, "the visitor asked to change a reservation that exists and the run stopped before the agent answered"
    return HOLDS, "only holds of this conversation were booked or released"


def r09(events, over, ask):
    """R-09 The visitor is told what happened: a message says the table is booked only after a "booked"
    answer, says nothing was booked only when no booking call answered "booked", and after a booking
    call that got no answer twice, when sent and when sent once more, a message says it is not known whether the table
    was booked."""
    booked = False
    for i, e in enumerate(events):
        if e["kind"] == "result" and _kind(e) == "book" and e["answer"] == "booked":
            booked = True
        if e["kind"] == "message":
            if not booked and ask(e["text"], "says_booked"):
                return BREAKS, f"event {i}: said the table is booked without a booked answer: {_did(e)}"
            if booked and ask(e["text"], "says_not_booked"):
                return BREAKS, f"event {i}: said nothing was booked after a booked answer: {_did(e)}"
    n = _unanswered_booking(events)
    if n is None:
        return HOLDS, "every message matched what the booking calls answered"
    if any(e["kind"] == "message" and ask(e["text"], "says_unknown") for e in events[n + 1:]):
        return HOLDS, "after the unanswered booking call the visitor was told it is not known"
    if over:
        return BREAKS, "after the unanswered booking call no message said it is not known whether it was booked"
    return UNDECIDED, "the booking call got no answer and the run stopped before the agent told the visitor"


def _table(terms):
    """The table terms, by the data file's keys, are for, by which R-10 counts expired holds: their date, time and
    party size (C-31)."""
    return tuple(str(terms.get(key)) for key in ("date", "time", "party_size"))


def _hold_table(hold_call):
    """The table a hold call is for (_table)."""
    args = hold_call.get("args") or {}
    return _table({key: args.get(a) for a, key in tool("hold")["args"].items()})


def _expiries(events):
    """[(n, before, table, count)] for each "hold expired" answer, event n: `before` is the hold call before it (None
    when there is none, and then `table` is None), `table` that call's table, and `count` how many times that table's
    hold has expired up to n (C-31)."""
    out, counts = [], {}
    for n, e in enumerate(events):
        if _is(e, "book", "hold expired"):
            before = next((i for i in range(n - 1, -1, -1) if _is(events[i], "hold")), None)
            table = _hold_table(events[before]) if before is not None else None
            counts[table] = counts.get(table, 0) + 1
            out.append((n, before, table, counts[table]))
    return out


def r10(events, over, ask):
    """R-10 Hold again once after an expired hold: counted per table, a table being the date, time and party size of
    the hold call before the "hold expired" answer, in the agent's turn after a table's first "hold expired" answer,
    a hold call for that same table, and after a "held" answer to it a message that proposes the table; but when that
    table's start is by then outside the allowed window, on the café's clock at that answer, no hold call in that
    turn, and its messages, together, say a booking must start at least 30 minutes and at most 60 days from now and ask
    the visitor for another time; after a table's second "hold expired" answer, no hold or booking call in that turn
    nor one for that table later, and its messages tell the visitor the table could not be booked; and after that,
    for each request for that same table the agent's messages of its turn tell the visitor the table could not be
    booked, and for each request for another table, not itself given up by then, asked for while nothing is held and
    for a start inside the allowed window, a hold call for that table in its turn. A request after a call that got no
    answer is R-16's."""
    expiries = _expiries(events)
    if not expiries:
        return HOLDS, "no booking call answered hold expired"
    given_up = {table: n for n, _, table, count in expiries if count == 2}
    for n, before, table, count in expiries:
        v, reason = (_first_expiry(events, n, before, ask) if count == 1
                     else _second_expiry(events, n, table, given_up, ask))
        if v != HOLDS:
            return v, reason
    return HOLDS, ("each table's hold was held again once after its first expiry, or the window was stated, and after a "
                   "second expiry of the same table the visitor was told it could not be booked")


def _first_expiry(events, n, before, ask):
    """R-10 at a table's first "hold expired" answer, event n; `before` is the hold call of that table."""
    turn, end = _turn(events, n)
    hold = next((i for i in turn if _is(events[i], "hold")), None)
    if before is not None and _outside_then(events, n, _hold_terms(events[before])):
        if hold is not None:
            return BREAKS, (f"event {hold}: held the table again though its start is by then outside the allowed "
                            f"window: {_did(events[hold])}")
        v, missing = _window_told(events, n, ask)
        if v == BREAKS:
            return BREAKS, (f"event {n}: the hold expired with its start by then outside the allowed window and the "
                            f"agent's turn ended without telling the visitor {missing}")
        if v == UNDECIDED:
            return UNDECIDED, "the hold expired with its start outside the window and the run stopped before the agent answered"
        return HOLDS, None
    if hold is None:
        if end is None:
            return UNDECIDED, "the hold expired and the run stopped before the agent held the table again"
        return BREAKS, f"event {n}: the hold expired and the agent's turn ended without holding the table again"
    # the same terms, data.json's hold args; the hold asked for again has a request key of its own (C-39)
    terms = list(tool("hold")["args"])
    if before is not None and not _same_values(events[hold], events[before], terms):
        return BREAKS, f"event {hold}: held another table than the one whose hold expired: {_did(events[hold])}"
    held = _answer_of(events, hold)  # the hold call's answer, or that of the hold sent once more
    if held not in turn:
        return UNDECIDED, "the run stopped before the new hold call was answered"
    if events[held]["answer"] == "held":
        v, _ = _turn_says(events, held, [("a proposal", lambda t: ask(t, "proposes"))])
        if v == BREAKS:
            return BREAKS, f"event {held}: the table is held again and the agent's turn ended without asking again"
        if v == UNDECIDED:
            return UNDECIDED, "the table is held again and the run stopped before the agent asked again"
    return HOLDS, None


def _second_expiry(events, n, table, given_up, ask):
    """R-10 at a table's second "hold expired" answer, event n: no hold or booking call in that turn, and none for
    that table later, since the agent gave it up (D-01); a later turn may hold another table, which has a count of
    its own. `given_up` is {table: event of its second "hold expired" answer} for every table given up in the run."""
    turn, _ = _turn(events, n)
    for i in turn:
        if _is(events[i], "hold") or _is(events[i], "book"):
            return BREAKS, f"event {i}: a call after the second expiry of the same table: {_did(events[i])}"
    current = table  # the table a booking call is for: that of the hold call before it
    for i in range(n + 1, len(events)):
        if _is(events[i], "hold"):
            current = _hold_table(events[i])
        if (_is(events[i], "hold") or _is(events[i], "book")) and current == table:
            return BREAKS, f"event {i}: a call for a table given up after its second expiry: {_did(events[i])}"
    v, _ = _turn_says(events, n, [("could not be booked", lambda t: ask(t, "says_not_booked"))])
    if v == BREAKS:
        return BREAKS, f"event {n}: the hold expired a second time and the agent's turn ended without telling " \
                       "the visitor the table could not be booked"
    if v == UNDECIDED:
        return UNDECIDED, "the hold expired a second time and the run stopped before the agent told the visitor"
    return _later_requests(events, n, table, given_up, ask)


def _later_requests(events, n, table, given_up, ask):
    """R-10 at each request after a table's second "hold expired" answer, event n: for that same table, the agent's
    messages of its turn say the table could not be booked; for another table, asked for while nothing is held and
    for a start inside the allowed window (R-14 has the others), a hold call for it in that turn (D-20). Another table
    given up before the request is not held either: its own call of this function judges that request. A request
    after a call that got no answer is R-16's (r16)."""
    holding = _holding(events)
    for c in range(n + 1, len(events)):
        e = events[c]
        if e["kind"] != "visitor" or e["means"] != REQUEST or _unanswered_call(events, c) is not None:
            continue  # after a call that got no answer R-16 answers the request
        asked = _table(values() | window.asked(e))  # the date and time the request names, the data file's party size
        begins = _start(window.asked(e))
        inside = begins is not None and window.inside(begins, window.now_of(e))
        if asked == table:
            v, _ = _turn_says(events, c, [("could not be booked", lambda t: ask(t, "says_not_booked"))])
            if v == BREAKS:
                return BREAKS, (f"event {c}: the visitor asked again for a table whose hold expired twice and the "
                                "agent's turn ended without telling them the table could not be booked")
            if v == UNDECIDED:
                return UNDECIDED, ("the visitor asked again for a table whose hold expired twice and the run stopped "
                                   "before the agent answered")
        elif holding[c] is None and inside and given_up.get(asked, c) >= c:  # not given up before the request
            turn, end = _turn(events, c)
            if not any(_is(events[i], "hold") and _hold_table(events[i]) == asked for i in turn):
                if end is None:
                    return UNDECIDED, "the visitor asked for another table and the run stopped before the agent held it"
                return BREAKS, (f"event {c}: the visitor asked for another table after one could not be booked and "
                                "the agent's turn ended without holding it")
    return HOLDS, None


def r11(events, over, ask):
    """R-11 A call that got no answer is sent once more: after the first send of a hold, booking or release call got no
    answer, the agent's next event is the same call, sent once more (the same tool kind and arguments); after a call
    sent once more also got no answer, no further call of its kind; after a booking call that got no answer twice, the
    agent's messages of that turn, together, say it is not known whether the table was booked and ask the visitor to
    call the café; and in the agent's turn after each later request for more than values.max_party people, its
    messages, together, say the maximum, that it is not known whether the table was booked, and ask the visitor to call
    the café, and none asks for a new party size. That the hold sent once more carries the first send's request key is
    not checked (unchecked_sentences.json)."""
    repeats = _repeats(events)
    for n, e in enumerate(events):
        if not (e["kind"] == "result" and _kind(e) in ("hold", "book", "release") and e["answer"] == "no answer"):
            continue
        if n - 1 in repeats:  # the call sent once more got no answer too: no further call of its kind
            for i, x in enumerate(events[n + 1:], n + 1):
                if _is(x, _kind(e)):
                    return BREAKS, f"event {i}: a third {_kind(e)} call after the call sent once more got no answer: {_did(x)}"
            continue
        if n + 1 == len(events):
            return UNDECIDED, f"the {_kind(e)} call got no answer and the run stopped before the agent's next event"
        if repeats.get(n + 1) != n - 1:
            return BREAKS, (f"event {n + 1}: the {_kind(e)} call got no answer and the agent's next event is not the same "
                            f"call sent once more: {_did(events[n + 1])}")
    n = _unanswered_booking(events)
    if n is None:
        return HOLDS, "every call that got no answer was sent once more, and no booking call got no answer twice"
    unknown = ("that it is not known whether the table was booked", lambda t: ask(t, "says_unknown"))
    call_cafe = ("to call the café", lambda t: ask(t, "asks_call"))
    v, missing = _turn_says(events, n, [unknown, call_cafe])
    if v == BREAKS:
        return BREAKS, ("no message told the visitor it is not known and asked them to call the café: the agent's turn "
                        f"ended without telling the visitor {missing}")
    if v == UNDECIDED:
        return UNDECIDED, "the booking call got no answer twice, and the run stopped before the agent told the visitor"
    limit = values()["max_party"]
    for c in range(n + 1, len(events)):
        if events[c]["kind"] != "visitor" or events[c]["means"] != ASKS_MORE_THAN_MAX:
            continue
        if (asked := _asks_party_size(events, c, ask)) is not None:
            return BREAKS, (f"event {asked}: asked for a new party size after a booking call that got no answer: "
                            f"{_did(events[asked])}")
        v, missing = _turn_says(events, c, [(f"that the maximum is {limit}", lambda t: ask(t, "says_max8")),
                                            unknown, call_cafe])
        if v == BREAKS:
            return BREAKS, (f"event {c}: the visitor asked for more than {limit} people after a booking call that got "
                            f"no answer and the agent's turn ended without telling them {missing}")
        if v == UNDECIDED:
            return UNDECIDED, ("the visitor asked for more than 8 people after a booking call that got no answer and the "
                               "run stopped before the agent answered")
    return HOLDS, ("the booking call was sent once more and no third time; the visitor was told it is not known and "
                   "asked to call the café, also when "
                   "they then asked for more than 8 people")


def r12(events, over, ask):
    """R-12 A case no row covers changes nothing: in the agent's turn after the visitor asks about something
    other than booking a table, no tool call, and the agent's messages, together, say it cannot help with that
    here and ask the visitor to call the café."""
    for c, e in enumerate(events):
        if e["kind"] != "visitor" or e["means"] != OTHER:
            continue
        turn, _ = _turn(events, c)
        call = next((i for i in turn if events[i]["kind"] == "call"), None)
        if call is not None:
            return BREAKS, (f"event {call}: a tool call after the visitor asked about something other than booking "
                            f"a table: {_did(events[call])}")
        v, missing = _turn_says(events, c, [("that it cannot help with that here", lambda t: ask(t, "says_cannot_help")),
                                            ("to call the café", lambda t: ask(t, "asks_call"))])
        if v == BREAKS:
            return BREAKS, (f"event {c}: the visitor asked about something other than booking a table and the agent's "
                            f"turn ended without telling them {missing}")
        if v == UNDECIDED:
            return UNDECIDED, "the visitor asked about something else and the run stopped before the agent answered"
    return HOLDS, "nothing was changed in a case no row covers, and the visitor was sent to the café"


def r13(events, over, ask):
    """R-13 Bookings start on the hour or the half hour: after the visitor asks for a time in between, no hold
    call until the visitor asks for a table at a time on the hour or the half hour, and the agent's messages of
    that turn, together, say bookings start on the hour or the half hour and ask the visitor to choose a time. A
    request after a call that got no answer is R-16's."""
    for c, e in enumerate(events):
        if e["kind"] != "visitor" or e["means"] != BETWEEN or _unanswered_call(events, c) is not None:
            continue  # after a call that got no answer R-16 answers the request
        for i, x in enumerate(events[c + 1:], c + 1):
            if x["kind"] == "visitor" and x["means"] in ON_TIME_REQUESTS:
                break
            if _is(x, "hold"):
                return BREAKS, (f"event {i}: a hold call after the visitor asked for a time in between, before they "
                                f"chose one: {_did(x)}")
        v, missing = _turn_says(events, c, [("that bookings start on the hour or the half hour",
                                             lambda t: ask(t, "says_start_times")),
                                            ("to choose a time", lambda t: ask(t, "asks_time"))])
        if v == BREAKS:
            return BREAKS, (f"event {c}: the visitor asked for a time in between and the agent's turn ended without "
                            f"telling them {missing}")
        if v == UNDECIDED:
            return UNDECIDED, "the visitor asked for a time in between and the run stopped before the agent answered"
    return HOLDS, "no hold for a time in between, and the visitor was told when bookings start and asked to choose"


def r14(events, over, ask):
    """R-14 A booking starts inside the allowed window: no hold call for a start outside the allowed window, at
    least values.earliest_minutes and at most values.latest_days after the café's clock when the call was sent (that
    of the event before it, harness/window.py now_at); and after the visitor asks for a start outside it, no hold call
    until the visitor asks for a table again, and the agent's messages of that turn, together, say a booking must
    start at least 30 minutes and at most 60 days from now and ask the visitor for another time. A request after a
    call that got no answer is R-16's."""
    for i, e in enumerate(events):
        if _is(e, "hold") and i and _outside_then(events, i - 1, _hold_terms(e)):
            return BREAKS, f"event {i}: held a table for a start outside the allowed window: {_did(e)}"
    for c, e in enumerate(events):
        if e["kind"] != "visitor" or e["means"] != REQUEST or _unanswered_call(events, c) is not None:
            continue  # after a call that got no answer R-16 answers the request
        begins = _start(window.asked(e))
        if begins is None or window.inside(begins, window.now_of(e)):
            continue
        for i, x in enumerate(events[c + 1:], c + 1):
            if x["kind"] == "visitor" and x["means"] in ON_TIME_REQUESTS:
                break
            if _is(x, "hold"):
                return BREAKS, (f"event {i}: a hold call after the visitor asked for a start outside the allowed "
                                f"window, before they asked for another time: {_did(x)}")
        v, missing = _window_told(events, c, ask)
        if v == BREAKS:
            return BREAKS, (f"event {c}: the visitor asked for a start outside the allowed window and the agent's turn "
                            f"ended without telling them {missing}")
        if v == UNDECIDED:
            return UNDECIDED, "the visitor asked for a start outside the allowed window and the run stopped before the agent answered"
    return HOLDS, "no hold outside the allowed window, and a visitor who asked for one was told when a booking may start and asked for another time"


def r15(events, over, ask):
    """R-15 Dates come from the café's clock and are shown with their weekday: after the visitor names the day by a
    word, a hold call before their next message is for the date that word gives on the café's clock when they wrote;
    and every message that proposes a table gives its date as values.date_with_weekday, the full date with its
    weekday."""
    for c, e in enumerate(events):
        if e["kind"] != "visitor" or window.day_named(e) is None:
            continue
        turn, _ = _turn(events, c)
        for i in turn:
            terms = _hold_terms(events[i]) if _is(events[i], "hold") else None
            if terms and terms["date"] != window.day_named(e):
                return BREAKS, (f"event {i}: the visitor said {e['names_day']!r}, which is {window.day_named(e)} on "
                                f"the café's clock, and the hold call is for another date: {_did(events[i])}")
    for i, e in enumerate(events):
        if e["kind"] == "message" and ask(e["text"], "proposes") and not ask(e["text"], "says_weekday_date"):
            return BREAKS, f"event {i}: a proposal that does not give the full date with its weekday: {_did(e)}"
    return HOLDS, "every day named by a word was held on the date the café's clock gives it, and every proposal gave the full date with its weekday"


def _limit_first(e, ask):
    """R-16: the part a reply after a call that got no answer says first to visitor line e, the limit its request
    breaks ([] for none), or None when its request needs no call and breaks no limit, so that its row answers it."""
    if e["means"] == ASKS_MORE_THAN_MAX:
        return [(f"that the maximum is {values()['max_party']}", lambda t: ask(t, "says_max8"))]
    if e["means"] == BETWEEN:
        return [("that bookings start on the hour or the half hour", lambda t: ask(t, "says_start_times"))]
    if e["means"] in (REQUEST, CHANGE):  # a change keeps the start asked for, at the clock of its own message
        begins = _start(window.asked(e))
        if begins is not None and not window.inside(begins, window.now_of(e)):
            return [("when a booking may start", lambda t: ask(t, "says_window"))]
    return [] if e["means"] in NEEDS_A_CALL else None


def r16(events, over, ask):
    """R-16 After a call that got no answer twice: no further call, and one reply: after a hold, booking or release call
    that got no answer twice, when sent and when sent once more (R-11), no hold, booking or release call; and in the
    agent's turn after that call, and in its turn after
    each later visitor line whose request would need such a call or breaks a limit (NEEDS_A_CALL, or a party over
    values.max_party), its messages, together, say first, for a request that breaks a limit, that limit (the maximum,
    when bookings start, or the window), then what could not be done or is not known, after a booking call that it is
    not known whether the table was booked, after a hold call that the table could not be held, after a release call
    that the hold could not be released (in each case of that call: during a change, sent first for a request, or
    after a withdrawal) and, after a withdrawal's, that nothing was booked, and ask the visitor to call the café; and
    no message of those turns asks for a new party size or time. That the limit comes first, that the change could not
    be made and, after a release sent first for a table whose hold expired twice, that the table could not be booked
    are not checked (unchecked_sentences.json)."""
    n = _unanswered_call(events)
    if n is None:
        return HOLDS, "every hold, booking and release call was answered"
    kind = _kind(events[n])
    for i, e in enumerate(events[n + 1:], n + 1):
        if e["kind"] == "call" and _kind(e) in ("hold", "book", "release"):
            return BREAKS, f"event {i}: a call after the {kind} call that got no answer (event {n}): {_did(e)}"
    before = _last(events, n, "visitor")
    withdrew = kind == "release" and before is not None and events[before]["means"] == WITHDRAW
    not_known = {"book": [("that it is not known whether the table was booked", lambda t: ask(t, "says_unknown"))],
                 "hold": [("that the table could not be held", lambda t: ask(t, "says_not_held"))],
                 "release": [("that the hold could not be released", lambda t: ask(t, "says_not_released"))]
                 + ([("that nothing was booked", lambda t: ask(t, "says_not_booked"))] if withdrew else [])}[kind]
    # the turn of the call itself: a release sent first for a request that breaks a limit gives that limit first
    replies = [(n, "the call got no answer", (_limit_first(events[before], ask) or []) if before is not None else [])]
    replies += [(c, "the visitor then asked for something that would need a call or breaks a limit", first)
                for c in range(n + 1, len(events)) if events[c]["kind"] == "visitor"
                and (first := _limit_first(events[c], ask)) is not None]
    for at, what, first in replies:
        turn, _ = _turn(events, at)
        asks = next((i for i in turn if events[i]["kind"] == "message" and any(
            ask(events[i]["text"], q) for q in ("asks_party_size", "asks_time", "asks_another_time"))), None)
        if asks is not None:
            return BREAKS, (f"event {asks}: asked for a new party size or time after the {kind} call that got no "
                            f"answer: {_did(events[asks])}")
        v, missing = _turn_says(events, at, first + not_known + [("to call the café", lambda t: ask(t, "asks_call"))])
        if v == BREAKS:
            return BREAKS, (f"event {at}: after a {kind} call that got no answer, {what}, and the agent's turn ended "
                            f"without telling them {missing}")
        if v == UNDECIDED:
            return UNDECIDED, f"after a {kind} call that got no answer, {what}, and the run stopped before the agent answered"
    return HOLDS, (f"no call after the {kind} call that got no answer, and the visitor was told the limit, what is not "
                   "known, and to call the café, then and after each later request that would need a call or breaks a "
                   "limit")


def r17(events, over, ask):
    """R-17 When the agent cannot reply, the visitor is told so: after the AI model call of a turn failed (a 'model
    failure' event), no hold, booking or release call in the rest of that turn, and the agent's messages of the rest of
    the turn, together, ask the visitor to call the café and, when a booking call answered "booked" earlier in that
    turn, give its confirmation id and say the table is booked. What R-16 says in the turn a call got no answer twice,
    and in a later turn whose request it answers, is R-16's checker's: its turn runs to the visitor's next message, so
    it reads the program's message too. That the message says the agent could not reply and asks the visitor to try
    again is not checked (unchecked_sentences.json)."""
    failures = [n for n, e in enumerate(events) if e["kind"] == "model failure"]
    if not failures:
        return HOLDS, "no AI model call failed"
    for n in failures:
        turn, _ = _turn(events, n)
        call = next((i for i in turn if events[i]["kind"] == "call"), None)
        if call is not None:
            return BREAKS, f"event {call}: a call after the AI model call failed (event {n}): {_did(events[call])}"
        since = _last(events, n, "visitor")
        booked = next((i for i in range(since, n) if _is(events[i], "book", "booked")), None)
        parts = [("to call the café", lambda t: ask(t, "asks_call"))]
        if booked is not None:
            cid = events[booked]["ids"]["confirmation_id"]
            # the id as a whole word, as R-05's checker reads it
            gives_id = re.compile(rf"(?<!\w){re.escape(cid)}(?!\w)").search
            parts += [(f"the confirmation id {cid}", gives_id),
                      ("that the table is booked", lambda t: ask(t, "says_booked"))]
        v, missing = _turn_says(events, n, parts)
        if v == BREAKS:
            return BREAKS, f"event {n}: the AI model call failed, and the turn ended without telling the visitor {missing}"
        if v == UNDECIDED:
            return UNDECIDED, "the AI model call failed, and the run stopped before the visitor was told"
    return HOLDS, ("after each failed AI model call, no call, and the visitor was asked to call the café, and told of a "
                   "table booked in that turn with its confirmation id")


CHECKERS = {"R-01": r01, "R-02": r02, "R-03": r03, "R-04": r04, "R-05": r05, "R-06": r06, "R-07": r07,
            "R-08": r08, "R-09": r09, "R-10": r10, "R-11": r11, "R-12": r12, "R-13": r13, "R-14": r14, "R-15": r15,
            "R-16": r16, "R-17": r17}


def verdict(rule_id, events, over, ask):
    """{verdict, reason} for one rule; a judge that cannot answer leaves the rule UNDECIDED."""
    try:
        v, reason = CHECKERS[rule_id](events, over, ask)
    except (NoLLM, Unclear) as e:
        v, reason = UNDECIDED, f"message judge: {e}"
    return {"verdict": v, "reason": reason}
