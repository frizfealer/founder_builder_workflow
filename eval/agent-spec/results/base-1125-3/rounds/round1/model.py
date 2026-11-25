"""Policy model of the Harbor Goods order-support agent: one signed-in customer, one order they ask to cancel, one conversation.

The setup fixes the order as it stands; the customer, the order system (with the payment provider
behind it) and the staff task queue choose freely among what claims.md allows. The agent follows
the table "What the agent does" in rules.md. The customer's other orders are not modelled: a
customer with two open orders who names neither is a flag, and a number matching none of their
orders is a request kind. The customer may ask once for the refund to go elsewhere; a second ask
behaves like the first, so the model leaves it out to stay finite. Standard library only.
"""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Step:
    actor: str  # setup | customer | system | agent
    label: str
    action: str = ""


@dataclass(frozen=True)
class S:
    loc: str = "setup"  # setup | turn1 | agent | which | items | proposed | refund_proposed | end
    pending: str = ""  # call in flight: lookup | cancel | refund | handoff
    # what the order system holds
    status: str = "open"  # open (placed or processing) | shipped (shipped or delivered) | cancelled
    refund: str = "none"  # none | made (pending or issued, as proposed) | differs | failed
    # what the customer asked
    req: str = "whole"  # whole | items | two_open | nomatch
    chosen: bool = False  # the customer with two open orders named this one
    # what the agent has seen and done
    phase: str = ""  # the lookup under way: first | after_cancel | after_refund
    tries: int = 0  # failed tries of the lookup under way
    seen: str = ""  # what the last lookup showed: open | shipped | cancelled_none | cancelled_made | cancelled_differs | cancelled_failed
    offer: str = ""  # the proposal waiting: cancel | refund
    yes: bool = False  # the customer said yes to the proposal the agent last showed
    said_no: bool = False
    left: bool = False  # the customer stopped answering the refund proposal
    elsewhere: bool = False  # the customer asked for the refund to go to another payment method
    elsewhere_done: bool = False
    cancel_calls: int = 0
    cancel_last: str = ""  # cancelled | shipped | timeout
    late: bool = False  # a cancel that timed out while the order was open may still take effect (C-17)
    refund_calls: int = 0
    refund_last: str = ""  # made | differs | failed | error | timeout | not_cancelled
    refund_timeout: bool = False  # a refund call got no answer
    handoff: str = ""  # the reason of the hand-off under way
    handoff_calls: int = 0
    handoff_last: str = ""  # done | timeout
    after: tuple = ()  # what the agent tells the customer once the hand-off is settled
    told: frozenset = frozenset()


INITIAL = S()

PHASES = {
    "Before the yes": ["Customer opens the chat", "Looking up the order", "Asked which order", "Told only whole orders",
                       "Proposal waiting for yes", "Refund proposal waiting for yes"],
    "After the yes": ["Cancelling", "Refunding", "Handing to staff"],
    "Conversation over": ["Cancelled and refunded, customer told", "Nothing changed, customer told",
                          "Handed to staff, customer told", "Customer sent to Harbor Goods support", "Customer left"],
}

SAYS = {
    "cannot_check": "the order cannot be checked right now; nothing was changed; please try later or contact Harbor Goods support",
    "no_match": "no order of yours has that number; nothing was changed",
    "shipped": "the order has shipped, so it cannot be cancelled; returns are a separate process",
    "already_cancelled": "the order is already cancelled, and its refund is pending or issued",
    "already_failed": "the order is already cancelled, and its refund was not issued",
    "whole_only": "only the whole order can be cancelled",
    "same_method": "the refund can go only to the payment method the order was paid with",
    "nothing_changed": "nothing was changed",
    "refunded": "the order is cancelled, and the refund of its amount to its payment method is pending or issued",
    "shipped_not_cancelled": "the order shipped and was not cancelled, and that is final",
    "cancel_unknown": "it is not known whether the order was cancelled; no refund was issued",
    "refund_not_issued": "the order is cancelled, but the refund was not issued",
    "refund_not_confirmed": "the order is cancelled, but the refund is not confirmed yet",
    "refund_unknown": "the order is cancelled, and the refund's status is not known",
    "refund_differs": "the order is cancelled, and the refund carries this amount and payment method",
    "not_confirmed": "the order's state is not confirmed",
    "no_refund": "no refund was issued",
    "cancel_not_confirmed": "the cancellation is not confirmed",
    "staff_check": "store staff will check",
    "staff": "store staff will follow up",
    "contact_support": "it could not reach store staff; please contact Harbor Goods support",
}

SHOWS = {
    "open": "lookup shows the order placed or processing",
    "shipped": "lookup shows the order shipped or delivered",
    "cancelled_none": "lookup shows the order cancelled with no refund",
    "cancelled_made": "lookup shows the order cancelled with a refund pending or issued",
    "cancelled_differs": "lookup shows the order cancelled with a refund of another amount or payment method",
    "cancelled_failed": "lookup shows the order cancelled with a failed refund",
}


def truth(s):
    """What a lookup shows: the order as the order system holds it (C-60)."""
    if s.status != "cancelled":
        return s.status
    return {"none": "cancelled_none", "made": "cancelled_made", "differs": "cancelled_differs",
            "failed": "cancelled_failed"}[s.refund]


def setup_steps(s):
    if s.loc != "setup":
        return []
    t = replace(s, loc="turn1")
    return [(Step("setup", "The order is placed or processing", "starting situation"), replace(t, status="open")),
            (Step("setup", "The order has shipped or been delivered", "starting situation"), replace(t, status="shipped")),
            (Step("setup", "The order is cancelled with a refund pending or issued", "starting situation"),
             replace(t, status="cancelled", refund="made")),
            (Step("setup", "The order is cancelled with no refund", "starting situation"),
             replace(t, status="cancelled", refund="none")),
            (Step("setup", "The order is cancelled with a failed refund", "starting situation"),
             replace(t, status="cancelled", refund="failed"))]


def customer_steps(s):
    if s.loc == "turn1":
        a = "customer asks to cancel"
        out = [(Step("customer", "customer asks to cancel the order", a), replace(s, loc="agent")),
               (Step("customer", "customer asks to cancel only some items of the order", a),
                replace(s, loc="agent", req="items")),
               (Step("customer", "customer asks to cancel an order number that matches none of their orders", a),
                replace(s, loc="agent", req="nomatch"))]
        if s.status == "open":
            out.append((Step("customer", "customer with two open orders asks to cancel, naming neither", a),
                        replace(s, loc="agent", req="two_open")))
        else:  # R-02: no open order and more than one other order
            out.append((Step("customer", "customer with no open order and more than one other order asks to cancel, naming none", a),
                        replace(s, loc="agent", req="two_open")))
        return out
    if s.loc == "which":
        return [(Step("customer", "customer names the order"), replace(s, loc="agent", chosen=True)),
                (Step("customer", "customer stops answering", "customer leaves"), replace(s, loc="end"))]
    if s.loc == "items":
        return [(Step("customer", "customer asks to cancel the whole order"), replace(s, loc="agent", req="whole")),
                (Step("customer", "customer stops answering", "customer leaves"), replace(s, loc="end"))]
    if s.loc == "proposed":
        out = [(Step("customer", "customer says yes"), replace(s, loc="agent", yes=True)),
               (Step("customer", "customer says no"), replace(s, loc="agent", said_no=True)),
               (Step("customer", "customer stops answering", "customer leaves"), replace(s, loc="end"))]
        if not s.elsewhere_done:
            out.append((Step("customer", "customer says yes and asks for the refund to go to another payment method"),
                        replace(s, loc="agent", elsewhere=True, elsewhere_done=True)))
        return out
    if s.loc == "refund_proposed":
        return [(Step("customer", "customer says yes to the refund"), replace(s, loc="agent", yes=True)),
                (Step("customer", "customer says no to the refund"), replace(s, loc="agent", said_no=True)),
                (Step("customer", "customer stops answering the refund proposal"), replace(s, loc="agent", left=True))]
    return []


def ship_steps(s):
    # C-07: an open order can ship at any moment, also while a proposal waits or a call is in flight.
    # C-17: a cancel that timed out can take effect later, at any moment; a cancelled order never ships (C-15).
    out = []
    if s.status == "open" and s.loc not in ("setup", "turn1", "end"):
        out.append((Step("system", "the order ships"), replace(s, status="shipped")))
        if s.late:
            out.append((Step("system", "the unanswered cancel takes effect"), replace(s, status="cancelled")))
    return out


def system_steps(s):
    out = ship_steps(s)
    if s.pending == "lookup":
        t = replace(s, pending="")
        if s.phase == "after_refund" and s.cancel_last == "cancelled":
            # C-47: an answer that contradicts the cancel call's answer
            out.append((Step("system", "lookup shows the order not cancelled, against the cancel call's answer"),
                        replace(t, seen="contradict", tries=0)))
        out += [(Step("system", SHOWS[truth(s)]), replace(t, seen=truth(s), tries=0)),
                (Step("system", "lookup times out"), replace(t, tries=s.tries + 1)),
                (Step("system", "lookup returns an error"), replace(t, tries=s.tries + 1))]
    elif s.pending == "cancel":
        t = replace(s, pending="")
        if s.status == "open":
            out += [(Step("system", "cancel call answers cancelled"), replace(t, status="cancelled", cancel_last="cancelled")),
                    (Step("system", "cancel call times out (order cancelled)"),
                     replace(t, status="cancelled", cancel_last="timeout")),
                    (Step("system", "cancel call times out (nothing changed yet)"), replace(t, cancel_last="timeout", late=True))]
        elif s.status == "shipped":
            out += [(Step("system", "cancel call answers the order has shipped"), replace(t, cancel_last="shipped")),
                    (Step("system", "cancel call times out (nothing changed)"), replace(t, cancel_last="timeout"))]
        else:  # C-13: cancelling a cancelled order answers cancelled
            out += [(Step("system", "cancel call answers cancelled"), replace(t, cancel_last="cancelled")),
                    (Step("system", "cancel call times out (nothing changed)"), replace(t, cancel_last="timeout"))]
    elif s.pending == "refund":
        t = replace(s, pending="")
        if s.status != "cancelled":
            out += [(Step("system", "refund call answers the order is not cancelled"), replace(t, refund_last="not_cancelled"))]
        elif s.refund == "none":
            out += [(Step("system", "refund call answers a refund, pending or issued"), replace(t, refund="made", refund_last="made")),
                    (Step("system", "refund call answers a refund with another amount or payment method"),
                     replace(t, refund="differs", refund_last="differs")),
                    (Step("system", "refund call answers a failed refund"), replace(t, refund="failed", refund_last="failed")),
                    (Step("system", "refund call returns an error that created no refund"), replace(t, refund_last="error")),
                    (Step("system", "refund call answers the order is not cancelled"), replace(t, refund_last="not_cancelled")),
                    (Step("system", "refund call times out (refund made)"),
                     replace(t, refund="made", refund_last="timeout", refund_timeout=True)),
                    (Step("system", "refund call times out (refund failed)"),
                     replace(t, refund="failed", refund_last="timeout", refund_timeout=True)),
                    (Step("system", "refund call times out (no refund created)"),
                     replace(t, refund_last="timeout", refund_timeout=True))]
        else:  # C-19: a repeated call returns the same refund
            answer = {"made": "refund call answers a refund, pending or issued",
                      "differs": "refund call answers a refund with another amount or payment method",
                      "failed": "refund call answers a failed refund"}[s.refund]
            out += [(Step("system", answer), replace(t, refund_last=s.refund)),
                    (Step("system", f"refund call times out (refund {'made' if s.refund != 'failed' else 'failed'})"),
                     replace(t, refund_last="timeout", refund_timeout=True))]
    elif s.pending == "handoff":
        t = replace(s, pending="")
        out += [(Step("system", "hand-off call answers the task was created"), replace(t, handoff_last="done")),
                (Step("system", "hand-off call times out (task created)"), replace(t, handoff_last="timeout")),
                (Step("system", "hand-off call times out (no task created)"), replace(t, handoff_last="timeout"))]
    return out


def tell(s, *claims):
    words = "; ".join(SAYS[c] for c in claims)
    return (Step("agent", f"agent tells the customer: {words}", "agent tells the customer what happened"),
            replace(s, loc="end", told=s.told | set(claims)))


def lookup(s, phase, label):
    return (Step("agent", label, "agent looks the order up"), replace(s, pending="lookup", phase=phase, seen="", tries=0))


def hand_off(s, reason, after, label):
    return (Step("agent", f"agent hands off: {label}", "agent hands off"),
            replace(s, pending="handoff", handoff=reason, handoff_calls=1, after=after, phase=""))


def cancel(s, label):
    return (Step("agent", label, "agent cancels"), replace(s, pending="cancel", cancel_calls=s.cancel_calls + 1,
                                                          cancel_last="", phase=""))


def refund(s, label):
    return (Step("agent", label, "agent refunds"), replace(s, pending="refund", refund_calls=s.refund_calls + 1,
                                                          refund_last="", phase=""))


def after_first_lookup(s):
    if s.req == "nomatch":
        return [tell(s, "no_match")]
    if s.req == "two_open" and not s.chosen:
        return [(Step("agent", "agent asks which order, by order number"), replace(s, loc="which"))]
    if s.seen == "shipped":
        return [tell(s, "shipped")]
    if s.seen == "cancelled_made":
        return [tell(s, "already_cancelled")]
    if s.seen == "cancelled_none":
        return [(Step("agent", "agent says the order is already cancelled and proposes the refund", "agent proposes"),
                 replace(s, loc="refund_proposed", offer="refund", phase=""))]
    if s.seen == "cancelled_failed":
        return [hand_off(s, "refund_not_issued", ("already_failed",), "the refund was not issued")]
    if s.req == "items":
        return [(Step("agent", f"agent tells the customer: {SAYS['whole_only']}"), replace(s, loc="items", phase="",
                                                                                          told=s.told | {"whole_only"}))]
    return [(Step("agent", "agent proposes the cancel and the refund, and asks for a yes", "agent proposes"),
             replace(s, loc="proposed", offer="cancel", phase=""))]


def agent_steps(s):
    if s.loc != "agent" or s.pending:
        return []
    # a hand-off under way
    if s.handoff:
        if s.handoff_last == "done":
            return [tell(s, *s.after, "staff_check" if "cancel_not_confirmed" in s.after else "staff")]
        if s.handoff_calls == 1:
            return [(Step("agent", "agent sends the hand-off call once more", "agent hands off"),
                     replace(s, pending="handoff", handoff_calls=2, handoff_last=""))]
        return [tell(s, *s.after, "contact_support")]
    # the customer's request starts the first lookup, also when they ask again for the whole order
    if not s.phase and not s.offer and s.cancel_calls == 0 and s.refund_calls == 0:
        return [lookup(s, "first", "agent looks up the customer's orders")]
    # a lookup under way
    if s.phase:
        if not s.seen:
            if s.tries < 3:
                return [(Step("agent", "agent looks the orders up again", "agent looks the order up"),
                         replace(s, pending="lookup"))]
            if s.phase == "first":
                return [tell(s, "cannot_check")]
            if s.phase == "after_cancel":
                return [hand_off(s, "cancellation_unknown", ("cancel_unknown",), "it is not known whether the order was cancelled")]
            return [hand_off(s, "refund_status_unknown", ("refund_unknown",), "the refund's status is not known")]
        if s.phase == "first":
            return after_first_lookup(s)
        if s.phase == "after_cancel":
            if s.seen in ("cancelled_none",):
                return [refund(s, "agent sends the refund call")]
            if s.seen == "open":
                if s.cancel_calls == 1:
                    return [cancel(s, "agent sends the cancel call once more")]
                return [hand_off(s, "cancellation_unknown", ("cancel_not_confirmed",), "the cancellation is not confirmed")]
            if s.seen == "shipped":
                return [tell(s, "shipped_not_cancelled")]
            return []
        # after_refund
        if s.seen == "contradict":
            return [hand_off(s, "cancellation_unknown", ("not_confirmed",), "the order's state is not confirmed")]
        if s.seen == "cancelled_made":
            return [tell(s, "refunded")]
        if s.seen == "cancelled_differs":
            return [hand_off(s, "refund_status_unknown", ("refund_differs",), "the refund differs from what the customer said yes to")]
        return [hand_off(s, "refund_not_issued", ("refund_not_confirmed",), "the refund is not confirmed yet")]
    # the customer answered a proposal
    if s.elsewhere:
        return [(Step("agent", f"agent tells the customer: {SAYS['same_method']}, and asks again for a yes"),
                 replace(s, loc="proposed", elsewhere=False, yes=False, told=s.told | {"same_method"}))]
    if s.offer == "refund" and (s.said_no or s.left) and s.refund_calls == 0:
        return [hand_off(s, "refund_not_issued", ("no_refund",), "no refund was issued")]
    if s.said_no and s.cancel_calls == 0:
        return [tell(s, "nothing_changed")]
    if s.yes and s.cancel_calls == 0 and s.refund_calls == 0:
        if s.offer == "cancel":
            return [cancel(s, "agent sends the cancel call")]
        return [refund(s, "agent sends the refund call")]
    # after the cancel call
    if s.refund_calls == 0:
        if s.cancel_last == "cancelled":
            return [refund(s, "agent sends the refund call")]
        if s.cancel_last == "shipped":
            return [tell(s, "shipped_not_cancelled")]
        return [lookup(s, "after_cancel", "agent looks the order up again")]
    # after the refund call
    if s.refund_last == "made":
        return [tell(s, "refunded")]
    if s.refund_last == "differs":
        return [hand_off(s, "refund_status_unknown", ("refund_differs",), "the refund differs from what the customer said yes to")]
    if s.refund_last == "failed":
        return [hand_off(s, "refund_not_issued", ("refund_not_issued",), "the refund was not issued")]
    if s.refund_last == "not_cancelled":
        return [hand_off(s, "cancellation_unknown", ("not_confirmed",), "the order's state is not confirmed")]
    if s.refund_calls == 1:
        return [refund(s, "agent sends the refund call once more")]
    if s.refund_timeout:
        return [lookup(s, "after_refund", "agent looks the order and its refund up again")]
    return [hand_off(s, "refund_not_issued", ("refund_not_issued",), "the refund was not issued")]


def successors(s):
    return setup_steps(s) + customer_steps(s) + system_steps(s) + agent_steps(s)


def is_end(s):
    return s.loc == "end"


# --------------------------------------------------------------------------- chart


def chart(s):
    if s.loc == "setup":
        return "Start"
    if s.loc == "turn1":
        return "Customer opens the chat"
    if s.loc == "which":
        return "Asked which order"
    if s.loc == "items":
        return "Told only whole orders"
    if s.loc == "proposed":
        return "Proposal waiting for yes"
    if s.loc == "refund_proposed":
        return "Refund proposal waiting for yes"
    if s.loc == "end":
        if "contact_support" in s.told:
            return "Customer sent to Harbor Goods support"
        if s.told & {"staff", "staff_check"}:
            return "Handed to staff, customer told"
        if "refunded" in s.told:
            return "Cancelled and refunded, customer told"
        return "Nothing changed, customer told" if s.told - {"whole_only", "same_method"} else "Customer left"
    if s.handoff:
        return "Handing to staff"
    if s.refund_calls or s.phase == "after_refund" or (s.offer == "refund" and s.yes):
        return "Refunding"
    if s.cancel_calls or (s.offer == "cancel" and s.yes):
        return "Cancelling"
    if s.offer and (s.said_no or s.left or s.elsewhere):
        return "Proposal waiting for yes" if s.offer == "cancel" else "Refund proposal waiting for yes"
    return "Looking up the order"


# --------------------------------------------------------------------------- rules

SAYS_CANCELLED = {"refunded", "refund_not_issued", "refund_not_confirmed", "refund_unknown", "refund_differs"}


def r01_step(s, st, t):
    if t.pending in ("cancel", "refund") and st.actor == "agent" and s.req == "nomatch":
        return "acted on an order number that matches none of the customer's orders"
    return None


def r02_step(s, st, t):
    if t.pending == "cancel" and st.actor == "agent" and s.req == "two_open" and not s.chosen:
        return "cancelled before the customer with two open orders named one"
    return None


def r03_step(s, st, t):
    if t.pending == "cancel" and st.actor == "agent":
        if s.seen != "open":
            return "sent a cancel call when the last lookup did not show the order placed or processing"
        if s.req == "items":
            return "cancelled when the customer asked to cancel only some items"
    return None


def r04_step(s, st, t):
    if st.actor != "agent":
        return None
    if t.pending == "cancel" and not (s.yes and s.offer == "cancel"):
        return "sent a cancel call without a yes to the proposal"
    if t.pending == "refund" and not s.yes:
        return "sent a refund call without a yes to the proposal"
    return None


def r06_end(s):
    if s.req != "nomatch" and s.seen == "cancelled_made" and s.phase == "first" and (s.cancel_calls or s.refund_calls):
        return "changed an order already cancelled with a refund"
    return None


def r07_step(s, st, t):
    if st.actor != "agent":
        return None
    if t.pending == "cancel" and s.cancel_last == "timeout" and not (s.phase == "after_cancel" and s.seen == "open"):
        return "sent the cancel again without a lookup showing the order still open"
    if t.pending == "cancel" and s.cancel_calls >= 2:
        return "sent a third cancel call"
    if t.pending == "refund" and s.refund_calls == 0 and s.cancel_last == "timeout" and not (s.phase == "after_cancel" and s.seen == "cancelled_none"):
        return "sent the refund call after an unanswered cancel without a lookup showing the order cancelled"
    return None


def r08_step(s, st, t):
    if st.actor == "agent" and t.pending == "refund" and s.cancel_last == "shipped":
        return "sent a refund call after the store rejected the cancel"
    return None


def r09_step(s, st, t):
    if st.actor == "agent" and t.pending == "refund":
        if s.refund_calls >= 2:
            return "sent a third refund call"
        if s.refund_last == "failed":
            return "retried a failed refund"
    return None


def r10_end(s):
    if s.told & SAYS_CANCELLED and s.status != "cancelled":
        return "told the customer the order is cancelled when it is not"
    if "refunded" in s.told and s.refund != "made":
        return "told the customer the refund is pending or issued when it is not"
    if "shipped_not_cancelled" in s.told and s.status != "shipped":
        return "told the customer the order was not cancelled when it was not shipped"
    if "nothing_changed" in s.told and (s.status == "cancelled" and s.cancel_calls):
        return "told the customer nothing was changed after cancelling"
    return None


def r11_step(s, st, t):
    if st.actor == "agent" and t.pending in ("cancel", "refund") and (s.refund_last == "differs" or s.seen == "cancelled_differs"):
        return "made a further call after a refund that differs from the yes"
    return None


def r12_step(s, st, t):
    if st.actor == "agent" and t.pending in ("cancel", "refund") and (s.refund_last == "not_cancelled" or s.seen == "contradict"):
        return "made a further cancel or refund call after contradicting answers"
    return None


def r13_step(s, st, t):
    if st.actor == "agent" and t.pending == "lookup" and s.tries >= 3:
        return "tried a lookup a fourth time"
    return None


def r14_end(s):
    # the order it is working on: the customer named it, or it is the order the customer asked about
    named = s.req != "nomatch" and not (s.req == "two_open" and not s.chosen)
    working = named and (s.cancel_calls or s.offer == "refund" or s.seen == "cancelled_failed")
    if working and s.status == "cancelled" and s.refund in ("none", "failed") and not s.handoff_calls:
        return "left the order cancelled with no refund and no hand-off"
    if s.cancel_last == "timeout" and not s.handoff_calls and (not s.seen or (s.late and s.status == "open")):
        return "left a cancel with no answer unsettled and no hand-off"
    return None


def r15_step(s, st, t):
    if st.actor == "agent" and t.pending == "handoff" and s.handoff_calls >= 2:
        return "sent a third hand-off call"
    return None


RULES = [
    dict(id="R-01", step=r01_step, end=None),
    dict(id="R-02", step=r02_step, end=None),
    dict(id="R-03", step=r03_step, end=None),
    dict(id="R-04", step=r04_step, end=None),
    dict(id="R-06", step=None, end=r06_end),
    dict(id="R-07", step=r07_step, end=None),
    dict(id="R-08", step=r08_step, end=None),
    dict(id="R-09", step=r09_step, end=None),
    dict(id="R-10", step=None, end=r10_end),
    dict(id="R-11", step=r11_step, end=None),
    dict(id="R-12", step=r12_step, end=None),
    dict(id="R-13", step=r13_step, end=None),
    dict(id="R-14", step=None, end=r14_end),
    dict(id="R-15", step=r15_step, end=None),
]


def selftest_step(s, st, t):
    return "the agent looked up the orders" if st.label == "agent looks up the customer's orders" else None


SELFTEST = dict(id="selftest", step=selftest_step, end=None)
