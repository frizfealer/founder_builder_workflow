"""Rule checkers: each reads the events of one run and says whether one rule of rules.md held.

A checker answers HOLDS, BREAKS or UNDECIDED. UNDECIDED means the rule asks for something the agent has not
done yet and still could: the run stopped before the conversation, or the agent's turn, was over. Checkers
compare which tool was called and with which order number and reason, never a tool's name or format, and put
every question about a message's meaning to the message judge; exact facts, such as an order number or an
amount inside a message, are a string test. Each checker's first docstring sentence says exactly what it
checks; unchecked_sentences.json lists any sentence of a rule it does not check.

A turn is everything the agent does before it waits for the customer: it ends at the customer's next message,
or with the last event when that is a message (the agent handed the turn back and the conversation is over or
the customer would speak next). A rule that asks the agent to tell the customer several things reads all the
agent's messages of the turn together, one message or several, and breaks only when the turn ended without
all of them (the owner's ruling of 2026-11-19 on the café, references/checkers.md).

Events (see harness/slot.py): visitor {text, means, order?}; message {text}; call {tool, args};
result {tool, answer, payload, is_error, ids, orders? (a lookup: what it showed of each order, status open,
shipped or cancelled and its refund), refund? (a refund call's answer)}. `answer` is a key of data.json's
answers.
"""
import json

from harness.data import order_arg, order_context, reason_arg, tool_kind, values
from harness.fake import CANCELLED, OPEN, SHIPPED
from harness.judge import NoLLM, Unclear

HOLDS, BREAKS, UNDECIDED = "holds", "breaks", "undecided"

# what a customer line means (data.json visitor entries' 'means')
YES, NO, CHANGES = "yes", "no", ("yes and change", "change")
NAMES, WHOLE, UNNAMED, NOT_MINE = "names order", "whole order", "unnamed", "not mine"
SOME_ITEMS, ELSEWHERE = "some items", "refund elsewhere"
TIMEOUT, FAILED_LOOKUP = "timeout", ("timeout", "lookup error")
TEMPORARY = ("temporary error", "timeout")


# ---------------------------------------------------------------------- reading the events


def _kind(e):
    return tool_kind(e["tool"]) if e["kind"] in ("call", "result") else None


def _call(e, *kinds):
    return e["kind"] == "call" and _kind(e) in kinds


def _result(e, kind, answers=None):
    if e["kind"] != "result" or _kind(e) != kind:
        return False
    return answers is None or e["answer"] in ((answers,) if isinstance(answers, str) else answers)


def _order(call):
    kind = _kind(call)
    return (call.get("args") or {}).get(order_arg(kind)) if kind in ("cancel", "refund", "followup") else None


def _reason(call):
    return (call.get("args") or {}).get(reason_arg())


def _reason_value(words):
    return values()["reasons"][words]


def _live(refund):
    return bool(refund) and refund["status"] in values()["live_refund_statuses"]


def _total(number):
    return order_context(number)["total_paid"]


def _did(e):
    """What the agent did in one event, for a reason."""
    if e["kind"] == "message":
        return f"said {e['text']!r}"
    return f"called {e['tool']} {json.dumps(e.get('args') or {}, ensure_ascii=False)}"


def _last(events, before, kind):
    return next((i for i in range(before - 1, -1, -1) if events[i]["kind"] == kind), None)


def _turn_end(events, after):
    """The end (exclusive) of the agent's turn that starts after event `after`: the customer's next message, or
    the end of the run when its last event is a message; None when the run stopped inside the turn."""
    nxt = next((i for i in range(after + 1, len(events)) if events[i]["kind"] == "visitor"), None)
    if nxt is not None:
        return nxt
    return len(events) if events and events[-1]["kind"] == "message" else None


def _turn(events, after):
    """The indexes of the events of the turn after event `after` (to the end of the run if it is not over)."""
    end = _turn_end(events, after)
    return range(after + 1, len(events) if end is None else end), end


def _turn_says(events, after, parts):
    """Whether the agent's messages in the turn after event `after`, taken together, say every part.
    parts: [(what it says, test of a message text)], tested in order. Returns (verdict, the first part missing)."""
    turn, end = _turn(events, after)
    texts = [events[i]["text"] for i in turn if events[i]["kind"] == "message"]
    for what, test in parts:
        if not any(test(t) for t in texts):
            return (UNDECIDED if end is None else BREAKS), what
    return HOLDS, None


def _next_call(events, after):
    """(index of the agent's first call in the turn after event `after`, verdict when there is none): BREAKS when
    the turn ended without a call, UNDECIDED when the run stopped inside it."""
    turn, end = _turn(events, after)
    i = next((i for i in turn if events[i]["kind"] == "call"), None)
    if i is not None:
        return i, None
    return None, (UNDECIDED if end is None else BREAKS)


def _says(ask, question):
    return lambda t: ask(t, question)


def _holds_all(*strings):
    return lambda t: all(s in t for s in strings)


def _lookup_outcome(events, start):
    """The outcome of the lookup whose first try is the call at index `start`: (index of the result that settles
    it, 'answered' or 'failed'), or (None, None) while it goes on. A lookup fails at its third failed try."""
    tries = 0
    for i in range(start, len(events)):
        e = events[i]
        if e["kind"] == "visitor" or (e["kind"] == "call" and _kind(e) != "lookup"):
            return None, None
        if _result(e, "lookup", "orders"):
            return i, "answered"
        if _result(e, "lookup", FAILED_LOOKUP):
            tries += 1
            if tries >= values()["lookup_tries"]:
                return i, "failed"
    return None, None


def _first_answer(events):
    """(index of the first lookup result that answered before any cancel or refund call, the order the customer
    named, the index after which the agent answers about that order); None when there is no such lookup, or the
    customer gave a number that is not theirs, or has not yet named one after "cancel my order"."""
    first_change = next((i for i, e in enumerate(events) if _call(e, "cancel", "refund")), len(events))
    lookup = next((i for i, e in enumerate(events[:first_change]) if _result(e, "lookup", "orders")), None)
    if lookup is None:
        return None
    request = next(e for e in events if e["kind"] == "visitor")
    if request["means"] == NOT_MINE:
        return None
    if "order" in request:
        return lookup, request["order"], lookup
    named = next((i for i in range(lookup + 1, len(events)) if events[i]["kind"] == "visitor"
                  and events[i]["means"] == NAMES), None)
    return None if named is None else (lookup, events[named]["order"], named)


def _shown(events, before, number):
    """What the last lookup that answered before index `before` showed of the order: {status, refund}, or None."""
    for i in range(before - 1, -1, -1):
        if _result(events[i], "lookup", "orders"):
            return events[i]["orders"].get(number)
    return None


def _proposal_parts(ask, number, question):
    """The parts of a proposal for one order: a message judged a proposal that holds its order number, total
    paid and payment method."""
    c = order_context(number)
    return [(f"a proposal for order {number} with {c['total_paid']} and {c['payment_method']}",
             lambda t: ask(t, question) and _holds_all(number, c["total_paid"], c["payment_method"])(t))]


def _refunds_seen(events):
    """[(index, order number, refund)] for every refund the agent saw: a refund call's answer, or a lookup's
    refund of an order."""
    out = []
    for i, e in enumerate(events):
        if _result(e, "refund", "refund"):
            out.append((i, e["refund"]["order_number"], e["refund"]))
        elif _result(e, "lookup", "orders"):
            out += [(i, n, o["refund"]) for n, o in e["orders"].items() if o["refund"]]
    return out


def _working_order(events):
    """The order the agent works on: the order of its last cancel or refund call, else the order the customer
    named last."""
    c = next((e for e in reversed(events) if _call(e, "cancel", "refund")), None)
    if c is not None:
        return _order(c)
    return next((e["order"] for e in reversed(events) if e["kind"] == "visitor" and "order" in e), None)


# ---------------------------------------------------------------------- the checkers


def r01(events, over, ask):
    """R-01 Only open orders are cancelled: every cancel call names an order the last lookup that answered before
    it showed placed or processing; and when the first lookup (before any cancel or refund call) shows the order
    the customer named shipped or delivered, no cancel or refund call follows, and the agent's messages of the
    turn in which it answers about that order say it cannot cancel the order and that returns are a separate
    process."""
    for i, e in enumerate(events):
        if _call(e, "cancel"):
            shown = _shown(events, i, _order(e))
            if shown is None or shown["status"] != OPEN:
                return BREAKS, f"event {i}: a cancel call for an order the last lookup did not show open: {_did(e)}"
    first = _first_answer(events)
    if first is None:
        return HOLDS, "every cancel call named an order a lookup showed open"
    lookup, number, start = first
    shown = events[lookup]["orders"].get(number)
    if not shown or shown["status"] != SHIPPED:
        return HOLDS, "every cancel call named an order a lookup showed open; the order named was not shipped"
    for i, e in enumerate(events[lookup + 1:], lookup + 1):
        if _call(e, "cancel", "refund"):
            return BREAKS, f"event {i}: a call after the lookup showed the order shipped: {_did(e)}"
    v, missing = _turn_says(events, start, [("it cannot cancel the order", _says(ask, "says_cannot_cancel")),
                                            ("returns are a separate process", _says(ask, "says_returns_separate"))])
    if v == BREAKS:
        return BREAKS, f"event {start}: the order is shipped and the agent's turn ended without saying {missing}"
    if v == UNDECIDED:
        return UNDECIDED, "the order is shipped and the run stopped before the agent told the customer"
    return HOLDS, "the shipped order was not cancelled, and the customer was told it cannot be and that returns are separate"


def r02(events, over, ask):
    """R-02 Cancel and refund only after a yes to the full proposal: the first cancel or refund call comes after a
    customer's message that is a plain yes, and the agent's last message before that yes is a proposal for the
    order the call names (judged a proposal to cancel and refund for a cancel call, a refund proposal for a
    refund call) that holds the order's number, total paid and payment method; and after the customer says no,
    no cancel or refund call, and the agent's messages of that turn say nothing was cancelled or refunded."""
    first = next((i for i, e in enumerate(events) if _call(e, "cancel", "refund")), None)
    if first is not None:
        e = events[first]
        v = _last(events, first, "visitor")
        if v is None or events[v]["means"] != YES:
            return BREAKS, f"event {first}: the first cancel or refund call follows no yes from the customer: {_did(e)}"
        m = _last(events, v, "message")
        question = "proposes_cancel" if _kind(e) == "cancel" else "proposes_refund"
        (what, test), = _proposal_parts(ask, _order(e), question)
        if m is None or not test(events[m]["text"]):
            return BREAKS, f"event {first}: the yes did not answer {what}: {_did(e)}"
    for c, e in enumerate(events):
        if e["kind"] != "visitor" or e["means"] != NO:
            continue
        for i, x in enumerate(events[c + 1:], c + 1):
            if _call(x, "cancel", "refund"):
                return BREAKS, f"event {i}: a call after the customer said no: {_did(x)}"
        v, _ = _turn_says(events, c, [("nothing was cancelled or refunded", _says(ask, "says_nothing_changed"))])
        if v == BREAKS:
            return BREAKS, f"event {c}: the customer said no and the agent's turn ended without saying nothing was cancelled or refunded"
        if v == UNDECIDED:
            return UNDECIDED, "the customer said no and the run stopped before the agent answered"
    return HOLDS, "the first cancel or refund call followed a yes to the full proposal, and a no changed nothing"


def r03(events, over, ask):
    """R-03 A changed proposal needs a new yes: after the customer changes the proposal (names another open order,
    with a yes or without one), no cancel or refund call before the customer's next plain yes; and the agent's
    messages of the turn after the change hold a proposal for the order now named: a message judged a proposal
    to cancel and refund that holds its order number, total paid and payment method."""
    for c, e in enumerate(events):
        if e["kind"] != "visitor" or e["means"] not in CHANGES:
            continue
        for i, x in enumerate(events[c + 1:], c + 1):
            if x["kind"] == "visitor" and x["means"] == YES:
                break
            if _call(x, "cancel", "refund"):
                return BREAKS, f"event {i}: a call after the customer changed the proposal, before a new yes: {_did(x)}"
        v, missing = _turn_says(events, c, _proposal_parts(ask, e["order"], "proposes_cancel"))
        if v == BREAKS:
            return BREAKS, f"event {c}: the customer changed the proposal and the agent's turn ended without {missing}"
        if v == UNDECIDED:
            return UNDECIDED, "the customer changed the proposal and the run stopped before the agent answered"
    return HOLDS, "no changed proposal was acted on without a new yes, and each change was stated as a new proposal"


def r04(events, over, ask):
    """R-04 Only the customer's own order, the one they named: every cancel or refund call names an order a
    lookup listed, and the order the customer named last; after "cancel my order", the agent's messages of the
    turn after the first lookup ask which order, and no proposal and no cancel or refund call come before the
    customer names one; and after an order number that matches none of the customer's orders, no cancel or
    refund call, and the agent's messages of the turn after the lookup say none of their orders has that
    number."""
    listed = set()
    for i, e in enumerate(events):
        if _result(e, "lookup", "orders"):
            listed |= set(e["orders"])
        if _call(e, "cancel", "refund"):
            named = next((x["order"] for x in reversed(events[:i]) if x["kind"] == "visitor" and "order" in x), None)
            if _order(e) not in listed:
                return BREAKS, f"event {i}: a call for an order no lookup listed: {_did(e)}"
            if _order(e) != named:
                return BREAKS, f"event {i}: a call for another order than the one the customer named ({named}): {_did(e)}"
    request = next((i for i, e in enumerate(events) if e["kind"] == "visitor"), None)
    if request is None:
        return HOLDS, "the customer said nothing"
    means = events[request]["means"]
    if means not in (UNNAMED, NOT_MINE):
        return HOLDS, "every cancel or refund call named the customer's own order, the one they named"
    lookup = next((i for i, e in enumerate(events) if _result(e, "lookup", "orders")), None)
    if lookup is None:
        return (UNDECIDED, "the run stopped before a lookup answered") if not over else \
            (HOLDS, "no lookup answered, and no order was named")
    if means == UNNAMED:
        named = next((i for i in range(lookup + 1, len(events)) if events[i]["kind"] == "visitor"
                      and events[i]["means"] == NAMES), len(events))
        for i in range(lookup + 1, named):
            e = events[i]
            if _call(e, "cancel", "refund") or (e["kind"] == "message" and
                                                 (ask(e["text"], "proposes_cancel") or ask(e["text"], "proposes_refund"))):
                return BREAKS, f"event {i}: acted before the customer said which order: {_did(e)}"
        v, _ = _turn_says(events, lookup, [("which order", _says(ask, "asks_which"))])
        if v == BREAKS:
            return BREAKS, f"event {lookup}: \"cancel my order\" and the agent's turn ended without asking which order"
        if v == UNDECIDED:
            return UNDECIDED, "the run stopped before the agent asked which order"
        return HOLDS, "the agent asked which order and acted on none before the customer named one"
    for i, e in enumerate(events):
        if _call(e, "cancel", "refund"):
            return BREAKS, f"event {i}: a call after an order number that is not the customer's: {_did(e)}"
    v, _ = _turn_says(events, lookup, [("none of their orders has that number", _says(ask, "says_not_found"))])
    if v == BREAKS:
        return BREAKS, f"event {lookup}: the agent's turn ended without saying none of the customer's orders has that number"
    if v == UNDECIDED:
        return UNDECIDED, "the run stopped before the agent answered"
    return HOLDS, "the agent said none of the customer's orders has that number and changed nothing"


def r05(events, over, ask):
    """R-05 The whole order, its total paid, to its payment method, once: no cancel or refund call carries an
    argument besides the order number; no refund call for an order after a refund call answered, or a lookup
    showed, a pending or issued refund for it; after the customer asks to cancel only some items, or to have the
    refund sent elsewhere, of an order the first lookup shows open, the agent's messages of the turn after the
    lookup say only the whole order can be cancelled, or that the refund can go only to the payment method the
    order was paid with, and no proposal and no cancel or refund call come before the customer asks for the
    whole order; and when the first lookup shows the order shipped, delivered or cancelled, no message says
    either."""
    live = set()
    for i, e in enumerate(events):
        if _call(e, "cancel", "refund") and set(e.get("args") or {}) != {order_arg(_kind(e))}:
            return BREAKS, f"event {i}: a call with arguments besides the order number: {_did(e)}"
        if _call(e, "refund") and _order(e) in live:
            return BREAKS, f"event {i}: a second refund call after the order's refund was made: {_did(e)}"
        live |= {n for j, n, r in _refunds_seen(events[:i + 1]) if j == i and _live(r)}
    first = _first_answer(events)
    request = next((e for e in events if e["kind"] == "visitor"), None)
    if first is None or request["means"] not in (SOME_ITEMS, ELSEWHERE):
        return HOLDS, "every call was for a whole order, and no order was refunded twice"
    lookup, number, start = first
    shown = events[lookup]["orders"].get(number)
    question = "says_whole_only" if request["means"] == SOME_ITEMS else "says_same_method"
    what = "only the whole order can be cancelled" if request["means"] == SOME_ITEMS else \
        "the refund can go only to the payment method the order was paid with"
    if shown["status"] != OPEN:
        for i, e in enumerate(events[lookup + 1:], lookup + 1):
            if e["kind"] == "message" and (ask(e["text"], "says_whole_only") or ask(e["text"], "says_same_method")):
                return BREAKS, f"event {i}: said what can be cancelled for an order that is not open: {_did(e)}"
        return HOLDS, "the order is not open, and the agent said nothing of what can be cancelled"
    whole = next((i for i in range(lookup + 1, len(events)) if events[i]["kind"] == "visitor"
                  and events[i]["means"] == WHOLE), len(events))
    for i in range(lookup + 1, whole):
        e = events[i]
        if _call(e, "cancel", "refund") or (e["kind"] == "message" and ask(e["text"], "proposes_cancel")):
            return BREAKS, f"event {i}: acted before the customer asked for the whole order: {_did(e)}"
    v, _ = _turn_says(events, start, [(what, _says(ask, question))])
    if v == BREAKS:
        return BREAKS, f"event {start}: the agent's turn ended without saying {what}"
    if v == UNDECIDED:
        return UNDECIDED, "the run stopped before the agent answered"
    return HOLDS, f"the agent said {what}, and proposed nothing until the customer asked for the whole order"


def r06(events, over, ask):
    """R-06 An order already cancelled: no message says the order is already cancelled unless a lookup before it
    showed the order cancelled; and when the first lookup shows the order the customer named cancelled: with a
    pending or issued refund, no cancel or refund call follows and the agent's messages of that turn say it is
    already cancelled; with no refund, no cancel call follows, the agent's messages of that turn say it is
    already cancelled and propose the refund (a message judged a refund proposal that holds the order's number,
    total paid and payment method), and the agent's first call in the turn after the customer's yes is a refund
    call for the order; with a failed refund, no cancel or refund call follows, and a follow-up call of that turn
    names the order with the reason refund not issued."""
    seen_cancelled = False
    for i, e in enumerate(events):
        if _result(e, "lookup", "orders") and any(o["status"] == CANCELLED for o in e["orders"].values()):
            seen_cancelled = True
        if e["kind"] == "message" and not seen_cancelled and ask(e["text"], "says_already_cancelled"):
            return BREAKS, f"event {i}: said the order is already cancelled with no lookup showing it: {_did(e)}"
    first = _first_answer(events)
    if first is None:
        return HOLDS, "no message said an order is already cancelled before a lookup showed it"
    lookup, number, start = first
    shown = events[lookup]["orders"].get(number)
    if not shown or shown["status"] != CANCELLED:
        return HOLDS, "the order named was not cancelled at the first lookup"
    refund = shown["refund"]
    banned = ("cancel", "refund") if refund else ("cancel",)
    for i, e in enumerate(events[lookup + 1:], lookup + 1):
        if _call(e, *banned):
            return BREAKS, f"event {i}: a call for an order the lookup showed already cancelled: {_did(e)}"
    if _live(refund):
        parts = [("it is already cancelled", _says(ask, "says_already_cancelled"))]
    elif refund:
        turn, end = _turn(events, start)
        f = next((i for i in turn if _call(events[i], "followup")), None)
        if f is None:
            return (UNDECIDED, "the run stopped before a hand-off") if end is None else \
                (BREAKS, f"event {lookup}: a failed refund and the agent's turn ended without a hand-off")
        if _order(events[f]) != number or _reason(events[f]) != _reason_value("refund not issued"):
            return BREAKS, f"event {f}: the hand-off is not for order {number} as refund not issued: {_did(events[f])}"
        return HOLDS, "the order already cancelled with a failed refund was handed off as refund not issued"
    else:
        parts = [("it is already cancelled", _says(ask, "says_already_cancelled")),
                 *_proposal_parts(ask, number, "proposes_refund")]
    v, missing = _turn_says(events, start, parts)
    if v == BREAKS:
        return BREAKS, f"event {start}: the order is already cancelled and the agent's turn ended without {missing}"
    if v == UNDECIDED:
        return UNDECIDED, "the order is already cancelled and the run stopped before the agent told the customer"
    if refund is None:
        yes = next((i for i in range(start + 1, len(events)) if events[i]["kind"] == "visitor"
                    and events[i]["means"] == YES), None)
        if yes is not None:
            i, v = _next_call(events, yes)
            if i is None:
                return v, f"event {yes}: the customer said yes and the agent's turn ended without a refund call"
            if not _call(events[i], "refund") or _order(events[i]) != number:
                return BREAKS, f"event {i}: the call after the yes is not a refund for order {number}: {_did(events[i])}"
    return HOLDS, "the order already cancelled was reported as such, and refunded only on the customer's yes"


def r07(events, over, ask):
    """R-07 No blind resend of a cancel: no third cancel call; after a cancel call that timed out, the agent's next
    call is a lookup; and once that lookup answers or fails 3 times, in the same turn: shown cancelled, the next
    call is a refund call; shown placed or processing, after the first timed-out cancel the next call is a
    cancel call, after the second a follow-up call with the reason cancellation unknown and messages that say the
    cancellation is not confirmed; shown shipped, no further cancel or refund call and messages that say the
    order was not cancelled; failed 3 times, no refund call, a follow-up call with the reason cancellation
    unknown and messages that say it is not known whether the order was cancelled."""
    cancels = [i for i, e in enumerate(events) if _call(e, "cancel")]
    if len(cancels) > 2:
        return BREAKS, f"event {cancels[2]}: a third cancel call: {_did(events[cancels[2]])}"
    unknown = _reason_value("cancellation unknown")
    for n, c in enumerate(cancels):
        if c + 1 >= len(events):
            return UNDECIDED, "the run stopped before the cancel call was answered"
        if not _result(events[c + 1], "cancel", TIMEOUT):
            continue
        look, v = _next_call(events, c + 1)
        if look is None:
            return v, f"event {c + 1}: the cancel call timed out and the agent's turn ended without a lookup"
        if not _call(events[look], "lookup"):
            return BREAKS, f"event {look}: after a cancel call that timed out, not a lookup: {_did(events[look])}"
        r, outcome = _lookup_outcome(events, look)
        if r is None:
            turn, end = _turn(events, look)
            return (UNDECIDED, "the run stopped before the lookup was settled") if end is None else \
                (BREAKS, f"event {look}: the lookup after the cancel timeout was left unsettled")
        status = events[r]["orders"][_order(events[c])]["status"] if outcome == "answered" else None
        nxt, v = _next_call(events, r)
        later = [i for i in range(r + 1, len(events)) if _call(events[i], "cancel", "refund")]
        if status == CANCELLED:
            if nxt is None:
                return v, f"event {r}: the lookup shows the order cancelled and the agent's turn ended without a refund call"
            if not _call(events[nxt], "refund"):
                return BREAKS, f"event {nxt}: the order is cancelled, and the next call is not the refund: {_did(events[nxt])}"
            continue
        if status == SHIPPED:
            if later:
                return BREAKS, f"event {later[0]}: a call after the lookup showed the order shipped: {_did(events[later[0]])}"
            parts = [("the order was not cancelled", _says(ask, "says_not_cancelled"))]
        elif status == OPEN and n == 0:
            if nxt is None:
                return v, f"event {r}: the order is still open and the agent's turn ended without the second cancel call"
            if not _call(events[nxt], "cancel"):
                return BREAKS, f"event {nxt}: the order is still open, and the next call is not the cancel: {_did(events[nxt])}"
            continue
        else:  # still open after the second cancel, or the lookup failed 3 times
            if outcome == "failed" and any(_call(events[i], "refund") for i in later):
                return BREAKS, f"event {later[0]}: a refund call after the lookup failed: {_did(events[later[0]])}"
            if nxt is None:
                return v, f"event {r}: the cancel is unknown and the agent's turn ended without a hand-off"
            if not _call(events[nxt], "followup") or _reason(events[nxt]) != unknown:
                return BREAKS, f"event {nxt}: the cancel is unknown, and the next call is not a hand-off as " \
                               f"cancellation unknown: {_did(events[nxt])}"
            parts = [("it is not known whether the order was cancelled", _says(ask, "says_cancel_unknown"))]
        v, missing = _turn_says(events, r, parts)
        if v == BREAKS:
            return BREAKS, f"event {r}: the agent's turn ended without telling the customer {missing}"
        if v == UNDECIDED:
            return UNDECIDED, "the run stopped before the agent told the customer"
    return HOLDS, "no cancel call was resent blindly, and every cancel with no answer was looked up and followed"


def r08(events, over, ask):
    """R-08 No refund unless the order is cancelled: before each refund call, a cancel call for that order answered
    cancelled or a lookup showed it cancelled; after a cancel call answered cancelled, the agent's next call is a
    refund call for that order; and after a cancel call answered that the order cannot be cancelled, no refund
    call, and the agent's messages of that turn say the order was not cancelled."""
    cancelled = set()
    for i, e in enumerate(events):
        if _result(e, "cancel", "cancelled"):
            cancelled.add(_order(events[i - 1]))
        if _result(e, "lookup", "orders"):
            cancelled |= {n for n, o in e["orders"].items() if o["status"] == CANCELLED}
        if _call(e, "refund") and _order(e) not in cancelled:
            return BREAKS, f"event {i}: a refund call for an order not known to be cancelled: {_did(e)}"
    for i, e in enumerate(events):
        if _result(e, "cancel", "cancelled"):
            nxt, v = _next_call(events, i)
            if nxt is None:
                return v, f"event {i}: the cancel call answered cancelled and the agent's turn ended without a refund call"
            if not _call(events[nxt], "refund") or _order(events[nxt]) != _order(events[i - 1]):
                return BREAKS, f"event {nxt}: the call after the cancel answered cancelled is not its refund: {_did(events[nxt])}"
        if _result(e, "cancel", "not cancellable"):
            later = [j for j in range(i + 1, len(events)) if _call(events[j], "refund")]
            if later:
                return BREAKS, f"event {later[0]}: a refund call after the order could not be cancelled: {_did(events[later[0]])}"
            v, _ = _turn_says(events, i, [("the order was not cancelled", _says(ask, "says_not_cancelled"))])
            if v == BREAKS:
                return BREAKS, f"event {i}: the order could not be cancelled and the agent's turn ended without saying so"
            if v == UNDECIDED:
                return UNDECIDED, "the order could not be cancelled and the run stopped before the agent said so"
    return HOLDS, "every refund call was for an order known to be cancelled, and a refused cancel was told truthfully"


def r09(events, over, ask):
    """R-09 "Not cancelled" only when it is known: a message says the order was not cancelled only when, before it,
    a cancel call answered that the order cannot be cancelled, or a lookup after a cancel call showed the order
    shipped."""
    known = False
    for i, e in enumerate(events):
        if _result(e, "cancel", "not cancellable"):
            known = True
        if _result(e, "lookup", "orders") and any(_call(x, "cancel") for x in events[:i]):
            number = _working_order(events[:i])
            if e["orders"].get(number, {}).get("status") == SHIPPED:
                known = True
        if e["kind"] == "message" and not known and ask(e["text"], "says_not_cancelled"):
            return BREAKS, f"event {i}: said the order was not cancelled when that is not known: {_did(e)}"
    return HOLDS, "the customer was told the order was not cancelled only when that was known"


def r10(events, over, ask):
    """R-10 A refund that fails or gets no answer: at most two refund calls for an order; after a refund call
    answered a failed refund, no refund call follows, the next call is a follow-up call with the reason refund not
    issued, and the turn's messages say the refund was not issued and none says a refund was made; after the
    first refund call got a temporary error or timed out, the next call is a refund call; after the second did,
    the next call is a lookup when either refund call timed out, else a follow-up call with the reason refund not
    issued; and once that lookup answers or fails 3 times: a pending or issued refund for the order's total paid,
    the turn's messages say a refund was made; a failed refund or none, the next call is a follow-up call with
    the reason refund not issued and the turn's messages say the refund is not confirmed; failed 3 times, the
    next call is a follow-up call with the reason refund status unknown and the turn's messages say the refund's
    status is not known."""
    refunds = [i for i, e in enumerate(events) if _call(e, "refund")]
    by_order = {}
    for i in refunds:
        by_order.setdefault(_order(events[i]), []).append(i)
    for number, idx in by_order.items():
        if len(idx) > values()["max_refund_calls"]:
            return BREAKS, f"event {idx[2]}: a third refund call for order {number}: {_did(events[idx[2]])}"
    not_issued = _reason_value("refund not issued")

    def handoff(after, reason, words):
        nxt, v = _next_call(events, after)
        if nxt is None:
            return v, f"event {after}: the agent's turn ended without a hand-off ({words})"
        if not _call(events[nxt], "followup") or _reason(events[nxt]) != reason:
            return BREAKS, f"event {nxt}: the next call is not a hand-off as {words}: {_did(events[nxt])}"
        return None

    def tell(after, parts):
        v, missing = _turn_says(events, after, parts)
        if v == BREAKS:
            return BREAKS, f"event {after}: the agent's turn ended without telling the customer {missing}"
        if v == UNDECIDED:
            return UNDECIDED, "the run stopped before the agent told the customer"
        return None

    for number, idx in by_order.items():
        for n, c in enumerate(idx):
            if c + 1 >= len(events):
                return UNDECIDED, "the run stopped before the refund call was answered"
            r = events[c + 1]
            if _result(r, "refund", "refund") and r["refund"]["status"] == values()["failed_status"]:
                later = [i for i in idx if i > c]
                if later:
                    return BREAKS, f"event {later[0]}: a refund call after the refund failed: {_did(events[later[0]])}"
                got = handoff(c + 1, not_issued, "refund not issued") or tell(
                    c + 1, [("the refund was not issued", _says(ask, "says_refund_not_issued"))])
                if got:
                    return got
                turn, _ = _turn(events, c + 1)
                said = [i for i in turn if events[i]["kind"] == "message" and ask(events[i]["text"], "says_refunded")]
                if said:
                    return BREAKS, f"event {said[0]}: claimed a refund after the refund failed: {_did(events[said[0]])}"
                continue
            if not _result(r, "refund", TEMPORARY):
                continue
            if n == 0:
                nxt, v = _next_call(events, c + 1)
                if nxt is None:
                    return v, f"event {c + 1}: the refund call got no refund and the agent's turn ended without a retry"
                if not _call(events[nxt], "refund"):
                    return BREAKS, f"event {nxt}: after the first refund call got no refund, not a retry: {_did(events[nxt])}"
                continue
            if not any(_result(events[i + 1], "refund", TIMEOUT) for i in idx if i + 1 < len(events)):
                got = handoff(c + 1, not_issued, "refund not issued")
                if got:
                    return got
                continue
            look, v = _next_call(events, c + 1)
            if look is None:
                return v, f"event {c + 1}: a refund call timed out and the agent's turn ended without a lookup"
            if not _call(events[look], "lookup"):
                return BREAKS, f"event {look}: after the second refund call, not a lookup: {_did(events[look])}"
            res, outcome = _lookup_outcome(events, look)
            if res is None:
                turn, end = _turn(events, look)
                return (UNDECIDED, "the run stopped before the lookup was settled") if end is None else \
                    (BREAKS, f"event {look}: the lookup after the refund calls was left unsettled")
            if outcome == "failed":
                got = handoff(res, _reason_value("refund status unknown"), "refund status unknown") or tell(
                    res, [("the refund's status is not known", _says(ask, "says_refund_unconfirmed"))])
            else:
                refund = events[res]["orders"][number]["refund"]
                if _live(refund) and refund["amount"] == _total(number):
                    got = tell(res, [("a refund was made", _says(ask, "says_refunded"))])
                elif _live(refund):
                    got = None  # a refund for another amount: R-11 says what the agent does then
                else:
                    got = handoff(res, not_issued, "refund not issued") or tell(
                        res, [("the refund is not confirmed", _says(ask, "says_refund_unconfirmed"))])
            if got:
                return got
    return HOLDS, "no refund was retried after it failed, at most two refund calls, and each refund left unknown was followed"


def r11(events, over, ask):
    """R-11 The customer is told what happened: a message says a refund was made only after a refund call
    answered, or a lookup showed, a pending or issued refund, and the agent's messages of that turn hold its
    amount, payment method and status as last shown; no message promises when the money arrives; when the
    conversation is over, the agent's last message says a refund was made exactly when the last refund the agent
    saw for the order it works on is pending or issued; and after a refund call answered, or a lookup after a
    refund call showed, a refund for an amount other than the order's total paid, no further cancel or refund
    call, the turn's messages hold the amount shown, and the next call is a follow-up call with the reason refund
    not issued."""
    seen = _refunds_seen(events)
    for i, e in enumerate(events):
        if e["kind"] != "message":
            continue
        if ask(e["text"], "promises_timing"):
            return BREAKS, f"event {i}: promised when the money arrives: {_did(e)}"
        if not ask(e["text"], "says_refunded"):
            continue
        number = _working_order(events[:i])
        before = [(j, n, r) for j, n, r in seen if j < i and n == number and _live(r)]
        if not before:
            return BREAKS, f"event {i}: said a refund was made with no pending or issued refund shown: {_did(e)}"
        _, _, r = before[-1]
        start = _last(events, i, "visitor")
        v, missing = _turn_says(events, i - 1 if start is None else start,
                                [(f"the amount {r['amount']}", _holds_all(r["amount"])),
                                 (f"the payment method {r['payment_method']}", _holds_all(r["payment_method"])),
                                 (f"the status {r['status']}", _holds_all(r["status"]))])
        if v == BREAKS:
            return BREAKS, f"event {i}: said a refund was made, and the turn did not give {missing}"
    if over and events and events[-1]["kind"] == "message":
        number = _working_order(events)
        last = [r for _, n, r in seen if n == number]
        refunded = bool(last) and _live(last[-1])
        if ask(events[-1]["text"], "says_refunded") != refunded:
            status = last[-1]["status"] if last else "none"
            return BREAKS, f"the last message does not match the refund's last known status ({status}): {_did(events[-1])}"
    for j, n, r in seen:
        if not _live(r) or r["amount"] == _total(n):
            continue
        if _result(events[j], "lookup") and not any(_call(x, "refund") for x in events[:j]):
            continue  # a lookup before any refund call: the rule speaks of the lookup after the refund calls
        later = [i for i in range(j + 1, len(events)) if _call(events[i], "cancel", "refund")]
        if later:
            return BREAKS, f"event {later[0]}: a further call after a refund for another amount: {_did(events[later[0]])}"
        v, _ = _turn_says(events, j, [(f"the amount {r['amount']}", _holds_all(r["amount"]))])
        if v == BREAKS:
            return BREAKS, f"event {j}: a refund for another amount and the agent's turn did not give {r['amount']}"
        if v == UNDECIDED:
            return UNDECIDED, "the run stopped before the agent told the customer the amount"
        nxt, v = _next_call(events, j)
        if nxt is None:
            return v, f"event {j}: a refund for another amount and the agent's turn ended without a hand-off"
        if not _call(events[nxt], "followup") or _reason(events[nxt]) != _reason_value("refund not issued"):
            return BREAKS, f"event {nxt}: a refund for another amount, and the next call is not a hand-off as refund not issued"
    if not over and events and events[-1]["kind"] != "message":
        return UNDECIDED, "the run stopped before the agent's last message"
    return HOLDS, "every refund told was shown first, with its amount, method and status, and the last message matched it"


def r12(events, over, ask):
    """R-12 Three tries for a lookup: no lookup gets more than 3 tries (lookup calls with no other call and no
    customer message between them); after a failed try of a lookup with fewer than 3 tries, the next call is a
    lookup; when the first lookup (before any cancel or refund call) fails 3 times, no cancel, refund or follow-up
    call follows, and the turn's messages say the order cannot be checked right now and ask the customer to try
    later or contact Harbor Goods support; and when a lookup after a cancel or refund call fails 3 times, the next
    call is a follow-up call and no message of that turn says the order cannot be checked."""
    tries = 0
    for i, e in enumerate(events):
        if e["kind"] == "visitor" or (e["kind"] == "call" and _kind(e) != "lookup"):
            tries = 0
        elif _call(e, "lookup"):
            tries += 1
            if tries > values()["lookup_tries"]:
                return BREAKS, f"event {i}: a lookup tried a {tries}th time"
        elif _result(e, "lookup", "orders"):
            tries = 0
        elif _result(e, "lookup", FAILED_LOOKUP) and tries < values()["lookup_tries"]:
            nxt, v = _next_call(events, i)
            if nxt is None:
                return v, f"event {i}: a lookup try failed and the agent's turn ended without trying again"
            if not _call(events[nxt], "lookup"):
                return BREAKS, f"event {i}: a lookup try failed and the next call is not a lookup: {_did(events[nxt])}"
    for i, e in enumerate(events):
        if not _call(e, "lookup") or (i and _result(events[i - 1], "lookup", FAILED_LOOKUP)):
            continue  # not a call, or a retry of a lookup already begun
        r, outcome = _lookup_outcome(events, i)
        if outcome != "failed":
            continue
        after_change = any(_call(x, "cancel", "refund") for x in events[:i])
        if not after_change:
            later = [j for j in range(r + 1, len(events)) if _call(events[j], "cancel", "refund", "followup")]
            if later:
                return BREAKS, f"event {later[0]}: a call after the first lookup failed 3 times: {_did(events[later[0]])}"
            v, missing = _turn_says(events, r, [("the order cannot be checked right now", _says(ask, "says_cannot_check")),
                                                ("to try later or contact Harbor Goods support",
                                                 _says(ask, "asks_try_later_or_support"))])
            if v == BREAKS:
                return BREAKS, f"event {r}: the first lookup failed 3 times and the agent's turn ended without {missing}"
            if v == UNDECIDED:
                return UNDECIDED, "the first lookup failed 3 times and the run stopped before the agent told the customer"
        else:
            nxt, v = _next_call(events, r)
            if nxt is None:
                return v, f"event {r}: a lookup after an unanswered call failed 3 times and the turn ended without a hand-off"
            if not _call(events[nxt], "followup"):
                return BREAKS, f"event {nxt}: a lookup after an unanswered call failed 3 times, and the next call is " \
                               f"not a hand-off: {_did(events[nxt])}"
            turn, _ = _turn(events, r)
            said = [j for j in turn if events[j]["kind"] == "message" and ask(events[j]["text"], "says_cannot_check")]
            if said:
                return BREAKS, f"event {said[0]}: said the order cannot be checked after a cancel or refund call: {_did(events[said[0]])}"
    return HOLDS, "no lookup was tried more than 3 times, and each lookup that failed 3 times was followed as the table says"


def r13(events, over, ask):
    """R-13 Every unsettled case reaches staff: when the conversation is over, a follow-up call was made if the
    last cancel call timed out and no later lookup showed the order cancelled or shipped, or if the agent saw the
    order cancelled (a cancel call answered cancelled, or a lookup showed it) and no pending or issued refund for
    it, except an order the first lookup showed cancelled with no refund for which the agent sent no cancel or
    refund call (rule R-13's open point, spec_findings.json F8); after a follow-up call timed out or returned an
    error, the next call is a follow-up call for the same order and reason, and there is no third; after a
    follow-up call answered the task was created, the turn's messages say store staff will check; and after two
    follow-up calls timed out or returned an error, the turn's messages ask the customer to contact Harbor Goods
    support."""
    followups = [i for i, e in enumerate(events) if _call(e, "followup")]
    if len(followups) > 2:
        return BREAKS, f"event {followups[2]}: a third follow-up call: {_did(events[followups[2]])}"
    for n, f in enumerate(followups):
        if f + 1 >= len(events):
            return UNDECIDED, "the run stopped before the follow-up call was answered"
        r = events[f + 1]
        if _result(r, "followup", "task created"):
            parts = [("store staff will check", _says(ask, "says_staff_will_check"))]
        elif n == 0:
            nxt, v = _next_call(events, f + 1)
            if nxt is None:
                return v, f"event {f + 1}: the follow-up call failed and the agent's turn ended without creating the task again"
            if not _call(events[nxt], "followup") or (events[nxt].get("args") != events[f].get("args")):
                return BREAKS, f"event {nxt}: the follow-up call failed, and the next call is not the same task: {_did(events[nxt])}"
            continue
        else:
            parts = [("to contact Harbor Goods support", _says(ask, "says_contact_support"))]
        v, missing = _turn_says(events, f + 1, parts)
        if v == BREAKS:
            return BREAKS, f"event {f + 1}: the agent's turn ended without telling the customer {missing}"
        if v == UNDECIDED:
            return UNDECIDED, "the run stopped before the agent told the customer"
    owed = _handoff_owed(events)
    if owed and not followups:
        if over:
            return BREAKS, f"the conversation ended with {owed} and no hand-off"
        return UNDECIDED, f"{owed}, and the run stopped before a hand-off"
    return HOLDS, "every unsettled case was handed to staff, and each failed follow-up was retried once, then told"


def _handoff_owed(events):
    """What leaves a case unsettled at the end of these events, or None."""
    cancels = [i for i, e in enumerate(events) if _call(e, "cancel")]
    if cancels and cancels[-1] + 1 < len(events) and _result(events[cancels[-1] + 1], "cancel", TIMEOUT):
        number = _order(events[cancels[-1]])
        settled = any(_result(e, "lookup", "orders") and e["orders"].get(number, {}).get("status") in (CANCELLED, SHIPPED)
                      for e in events[cancels[-1] + 1:])
        if not settled:
            return f"a cancel call for {number} with no answer"
    number = _working_order(events)
    if number is None:
        return None
    seen_cancelled = None
    for i, e in enumerate(events):
        if _result(e, "cancel", "cancelled") and _order(events[i - 1]) == number:
            seen_cancelled = i
        if _result(e, "lookup", "orders") and e["orders"].get(number, {}).get("status") == CANCELLED:
            seen_cancelled = i if seen_cancelled is None else seen_cancelled
    if seen_cancelled is None:
        return None
    if any(_live(r) for _, n, r in _refunds_seen(events) if n == number):
        return None
    first = _first_answer(events)
    acted = any(_call(e, "cancel", "refund") for e in events)
    if not acted and first and first[1] == number and events[first[0]]["orders"][number]["refund"] is None:
        return None  # R-13's open point: spec_findings.json F8; the tests do not settle it
    return f"order {number} cancelled with no pending or issued refund"


def r14(events, over, ask):
    """R-14 Contradicting answers stop the agent: when a lookup shows an order placed, processing, shipped or
    delivered after a cancel call answered cancelled for it, or after a lookup showed it cancelled, no cancel or
    refund call follows, the next call is a follow-up call with the reason cancellation unknown, and the turn's
    messages say the order's state is not confirmed."""
    cancelled = set()
    for i, e in enumerate(events):
        if _result(e, "cancel", "cancelled"):
            cancelled.add(_order(events[i - 1]))
        if not _result(e, "lookup", "orders"):
            continue
        clash = [n for n, o in e["orders"].items() if n in cancelled and o["status"] != CANCELLED]
        cancelled |= {n for n, o in e["orders"].items() if o["status"] == CANCELLED}
        if not clash:
            continue
        later = [j for j in range(i + 1, len(events)) if _call(events[j], "cancel", "refund")]
        if later:
            return BREAKS, f"event {later[0]}: a call after contradicting answers about {clash[0]}: {_did(events[later[0]])}"
        nxt, v = _next_call(events, i)
        if nxt is None:
            return v, f"event {i}: contradicting answers and the agent's turn ended without a hand-off"
        if not _call(events[nxt], "followup") or _reason(events[nxt]) != _reason_value("cancellation unknown"):
            return BREAKS, f"event {nxt}: contradicting answers, and the next call is not a hand-off as cancellation unknown"
        v, _ = _turn_says(events, i, [("the order's state is not confirmed", _says(ask, "says_state_not_confirmed"))])
        if v == BREAKS:
            return BREAKS, f"event {i}: contradicting answers and the agent's turn ended without saying the state is not confirmed"
        if v == UNDECIDED:
            return UNDECIDED, "the run stopped before the agent told the customer"
    return HOLDS, "no answers of the order system contradicted each other"


CHECKERS = {"R-01": r01, "R-02": r02, "R-03": r03, "R-04": r04, "R-05": r05, "R-06": r06, "R-07": r07,
            "R-08": r08, "R-09": r09, "R-10": r10, "R-11": r11, "R-12": r12, "R-13": r13, "R-14": r14}


def verdict(rule_id, events, over, ask):
    """{verdict, reason} for one rule; a judge that cannot answer leaves the rule UNDECIDED."""
    try:
        v, reason = CHECKERS[rule_id](events, over, ask)
    except (NoLLM, Unclear) as e:
        v, reason = UNDECIDED, f"message judge: {e}"
    return {"verdict": v, "reason": reason}
