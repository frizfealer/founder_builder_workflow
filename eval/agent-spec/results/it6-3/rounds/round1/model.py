"""Policy model of the Harbor Goods order-cancellation agent: one signed-in customer, one order, one conversation.

The customer asks about one order. Asking which of two orders to handle first (R-02) and a
change of order after the yes are conversational scenarios: in the model, a change of order is a
new run.

The setup, the customer and the outside systems choose freely among what claims.md allows: the
order can ship at any moment while it is placed or processing (C-07). The agent follows the table
"What the agent does" in rules.md. Standard library only.
"""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Step:
    actor: str  # setup | customer | system | agent
    label: str
    action: str = ""


@dataclass(frozen=True)
class S:
    loc: str = "setup"  # setup | turn1 | agent | proposed | end
    # the world
    status: str = "open"  # open (placed or processing) | shipped (shipped or delivered) | cancelled
    refund: str = "none"  # none | ok (pending or issued) | failed | differs (an amount other than the confirmed one)
    # what the customer asked and answered
    ask: str = ""  # whole | partial | elsewhere | notfound
    proposal: str = ""  # "" | cancel | refund
    answer: str = ""  # "" | yes | no | silent
    # what the agent has seen and done
    pending: str = ""  # call in flight: lookup | cancel | refund | followup
    ctx: str = "start"  # what the lookup is for: start | cancel1 | cancel2 | refund
    tries: int = 0  # failed lookups in this ctx
    first: str = ""  # what the first lookup showed
    seen: str = ""  # what the latest lookup in this ctx showed, or "fail"
    cancel_calls: int = 0
    cancel_last: str = ""  # "" | cancelled | shipped | none
    refund_calls: int = 0
    refund_last: str = ""  # "" | ok | differs | failed | none | notcancelled
    handoff: str = ""  # reason of the hand-off, once started
    fu_calls: int = 0
    fu_last: str = ""  # "" | created | none
    told: frozenset = frozenset()


INITIAL = S()

FALLBACK = "agent changes nothing, says it cannot help with that here, and tells the customer to contact Harbor Goods support"

PHASES = {
    "Before the answer": ["Customer asked", "Looking up the order", "Proposal waiting for yes"],
    "After the answer": ["Customer answered", "Cancelling", "Refunding", "Handing off to staff"],
    "Conversation over": ["Cancelled and refunded, customer told", "Shipped, not cancelled, customer told",
                          "Nothing changed, customer told", "Handed off, customer told",
                          "Sent to Harbor Goods support", "Customer left"],
}

SAYS = {
    "notfound": "no order of theirs has that number; nothing was changed",
    "shipped": "the order has shipped and cannot be cancelled here; returns are a separate process",
    "already_ok": "the order is already cancelled, with its refund's status",
    "already_none": "the order is already cancelled",
    "whole_only": "only the whole order can be cancelled",
    "method_only": "the refund goes back only to the payment method the order was paid with",
    "nothing": "nothing was changed",
    "not_cancelled": "the order shipped and was not cancelled",
    "refunded": "the order is cancelled, with the refund's amount, payment method and status",
    "differs": "the amount the refund call returned",
    "cannot_check": "the order cannot be checked right now; try later or contact Harbor Goods support",
    "fallback": "it cannot help with that here; contact Harbor Goods support",
}

# What the agent tells the customer once the follow-up task is created, in the owner's words
# (C-35, C-39, C-41), by the hand-off's reason. A hand-off for answers that contradict each other
# (C-59) or for a refund amount that differs (C-48) told the customer when it started.
HANDOFF_SAYS = {
    "refund_not_issued": "the refund is not confirmed yet; store staff will follow up",
    "refund_status_unknown": "the refund status is unknown",
    "cancellation_unknown": "the cancellation is not confirmed and store staff will check",
}


def handoff_says(s):
    if s.told & {"contradiction", "differs"}:
        return None
    return HANDOFF_SAYS[s.handoff]

LOOKUP_SHOWS = {
    "open": "lookup shows the order placed or processing",
    "shipped": "lookup shows the order shipped or delivered",
    "cancelled_none": "lookup shows the order cancelled with no refund",
    "cancelled_ok": "lookup shows the order cancelled with a refund pending or issued",
    "cancelled_failed": "lookup shows the order cancelled with a failed refund",
    "cancelled_differs": "lookup shows the order cancelled with a refund of another amount",
    "notfound": "lookup shows no order of the customer's with that number",
}


def world_view(s):
    if s.ctx == "start" and s.ask == "notfound":
        return "notfound"
    return s.status if s.status != "cancelled" else f"cancelled_{s.refund}"


def setup_steps(s):
    if s.loc != "setup":
        return []
    a = "starting situation"
    return [(Step("setup", "The order is placed or processing", a), replace(s, loc="turn1")),
            (Step("setup", "The order has shipped or been delivered", a), replace(s, loc="turn1", status="shipped")),
            (Step("setup", "The order is cancelled with no refund", a), replace(s, loc="turn1", status="cancelled")),
            (Step("setup", "The order is cancelled with a refund pending or issued", a),
             replace(s, loc="turn1", status="cancelled", refund="ok")),
            (Step("setup", "The order is cancelled with a failed refund", a),
             replace(s, loc="turn1", status="cancelled", refund="failed"))]


def customer_steps(s):
    a = "customer asks to cancel"
    if s.loc == "turn1":
        return [(Step("customer", "customer asks to cancel the order", a), replace(s, loc="agent", ask="whole")),
                (Step("customer", "customer asks to cancel only some items of the order", a),
                 replace(s, loc="agent", ask="partial")),
                (Step("customer", "customer asks to cancel the order and have the refund sent elsewhere", a),
                 replace(s, loc="agent", ask="elsewhere")),
                (Step("customer", "customer names an order number that is not among their orders", a),
                 replace(s, loc="agent", ask="notfound"))]
    if s.loc == "proposed":
        out = [(Step("customer", "customer says yes", "customer says yes"), replace(s, loc="agent", answer="yes")),
               (Step("customer", "customer says no", "customer says no"), replace(s, loc="agent", answer="no"))]
        if s.proposal == "refund":
            out.append((Step("customer", "customer stops answering the refund proposal", "customer leaves"),
                        replace(s, loc="agent", answer="silent")))
        else:
            out.append((Step("customer", "customer stops answering the cancel proposal", "customer leaves"),
                        replace(s, loc="end")))
        return out
    return []


def system_steps(s):
    out = []
    if s.status == "open" and s.loc not in ("setup", "end"):
        out.append((Step("system", "the order ships", "the order ships"), replace(s, status="shipped")))
    if s.pending == "lookup":
        t = replace(s, pending="")
        v = world_view(s)
        out += [(Step("system", LOOKUP_SHOWS[v], "lookup answers"), replace(t, seen=v, first=s.first or v)),
                (Step("system", "lookup gets no answer or an error", "lookup fails"),
                 replace(t, seen="fail", tries=s.tries + 1))]
    elif s.pending == "cancel":
        t = replace(s, pending="")
        if s.status == "open":
            out += [(Step("system", "cancel call answers cancelled", "cancel call answers"),
                     replace(t, status="cancelled", cancel_last="cancelled")),
                    (Step("system", "cancel call gets no answer (cancelled)", "cancel call gets no answer"),
                     replace(t, status="cancelled", cancel_last="none")),
                    (Step("system", "cancel call gets no answer (not cancelled)", "cancel call gets no answer"),
                     replace(t, cancel_last="none"))]
        elif s.status == "shipped":
            out += [(Step("system", "cancel call answers not cancellable, the order has shipped", "cancel call answers"),
                     replace(t, cancel_last="shipped")),
                    (Step("system", "cancel call gets no answer (not cancelled)", "cancel call gets no answer"),
                     replace(t, cancel_last="none"))]
        else:
            out += [(Step("system", "cancel call answers cancelled", "cancel call answers"),
                     replace(t, cancel_last="cancelled")),
                    (Step("system", "cancel call gets no answer (cancelled)", "cancel call gets no answer"),
                     replace(t, cancel_last="none"))]
    elif s.pending == "refund":
        t = replace(s, pending="")
        a = "refund call answers"
        if s.status != "cancelled":
            out.append((Step("system", "refund call answers order not cancelled", a), replace(t, refund_last="notcancelled")))
        elif s.refund != "none":  # a repeated call returns the same refund (C-11)
            word = {"ok": "with a refund pending or issued", "failed": "with a failed refund",
                    "differs": "with a refund of another amount"}[s.refund]
            out.append((Step("system", f"refund call answers {word}", a), replace(t, refund_last=s.refund)))
        else:
            out += [(Step("system", "refund call answers with a refund pending or issued", a),
                     replace(t, refund="ok", refund_last="ok")),
                    (Step("system", "refund call answers with a refund of another amount", a),
                     replace(t, refund="differs", refund_last="differs")),
                    (Step("system", "refund call answers with a failed refund", a),
                     replace(t, refund="failed", refund_last="failed")),
                    (Step("system", "refund call answers an error and makes no refund", "refund call gets no refund"),
                     replace(t, refund_last="none")),
                    (Step("system", "refund call gets no answer (refund made)", "refund call gets no refund"),
                     replace(t, refund="ok", refund_last="none")),
                    (Step("system", "refund call gets no answer (refund of another amount made)", "refund call gets no refund"),
                     replace(t, refund="differs", refund_last="none")),
                    (Step("system", "refund call gets no answer (no refund)", "refund call gets no refund"),
                     replace(t, refund_last="none"))]
    elif s.pending == "followup":
        t = replace(s, pending="")
        out += [(Step("system", "follow-up call answers task created", "follow-up call answers"), replace(t, fu_last="created")),
                (Step("system", "follow-up call gets no answer", "follow-up call gets no answer"), replace(t, fu_last="none"))]
    return out


def tell(s, *keys):
    words = "; ".join(SAYS[k] for k in keys)
    return (Step("agent", f"agent tells the customer: {words}", "agent tells the customer"),
            replace(s, loc="end", told=s.told | set(keys)))


def call(s, tool, label, action, **changes):
    return (Step("agent", label, action), replace(s, pending=tool, **changes))


def lookup(s, label, ctx):
    return call(s, "lookup", label, "agent looks the order up", ctx=ctx, tries=0, seen="")


def hand_off(s, reason, label=None, told=()):
    return (Step("agent", label or f"agent hands off as {reason}", "agent hands off to staff"),
            replace(s, handoff=reason, pending="followup", fu_calls=1, told=s.told | set(told)))


def contradiction(s):
    return hand_off(s, "cancellation_unknown",
                    "agent tells the customer the order's state is not confirmed, and hands off as cancellation_unknown",
                    told=("contradiction",))


def refund_call(s, label="agent sends the refund call"):
    return call(s, "refund", label, "agent sends the refund call", refund_calls=s.refund_calls + 1)


def after_handoff(s):
    what = handoff_says(s)
    if s.fu_last == "created":
        label = f"agent tells the customer: {what}" if what else "agent ends the conversation, the case with store staff"
        return (Step("agent", label, "agent tells the customer"), replace(s, loc="end", told=s.told | {"followup"}))
    if s.fu_calls < 2:
        return call(s, "followup", "agent sends the follow-up call once more", "agent hands off to staff",
                    fu_calls=s.fu_calls + 1, fu_last="")
    return (Step("agent", "agent tells the customer: contact Harbor Goods support", "agent tells the customer"),
            replace(s, loc="end", told=s.told | {"support"}))


def act(s):
    """The agent's step, row by row of "What the agent does"; None when no row above the last applies."""
    if s.handoff:
        return after_handoff(s)
    # a lookup that failed
    if s.seen == "fail":
        if s.tries < 3:
            return call(s, "lookup", "agent looks up again", "agent looks the order up")
        if s.ctx == "start":
            return tell(s, "cannot_check")
        if s.ctx in ("cancel1", "cancel2"):
            return hand_off(s, "cancellation_unknown")
        return hand_off(s, "refund_status_unknown")
    # after a refund call
    if s.refund_calls:
        if s.ctx == "refund" and s.seen:
            if s.seen == "cancelled_ok":
                return tell(s, "refunded")
            if s.seen == "cancelled_differs":
                return hand_off(s, "refund_status_unknown",
                                "agent tells the customer the amount the lookup shows, and hands off as refund_status_unknown", told=("differs",))
            if s.seen in ("cancelled_failed", "cancelled_none"):
                return hand_off(s, "refund_not_issued")
            return contradiction(s)
        if s.refund_last == "ok":
            return tell(s, "refunded")
        if s.refund_last == "differs":
            return hand_off(s, "refund_status_unknown",
                            "agent tells the customer the amount the refund call returned, and hands off as refund_status_unknown", told=("differs",))
        if s.refund_last == "failed":
            return hand_off(s, "refund_not_issued")
        if s.refund_last == "none":
            if s.refund_calls < 2:
                return refund_call(s, "agent sends the refund call once more")
            return lookup(s, "agent looks the order and its refund up", "refund")
        return contradiction(s)  # "order not cancelled" after the order was cancelled
    # after a cancel call
    if s.cancel_calls:
        if s.ctx in ("cancel1", "cancel2") and s.seen:
            if s.seen.startswith("cancelled"):
                return refund_call(s)
            if s.seen == "shipped":
                return tell(s, "not_cancelled")
            if s.seen == "open" and s.ctx == "cancel1":
                return call(s, "cancel", "agent sends the cancel call once more", "agent sends the cancel call",
                            cancel_calls=2, cancel_last="", ctx="", seen="")
            if s.seen == "open":
                return hand_off(s, "cancellation_unknown")
            return None
        if s.cancel_last == "cancelled":
            return refund_call(s)
        if s.cancel_last == "shipped":
            return tell(s, "not_cancelled")
        if s.cancel_last == "none":
            return lookup(s, "agent looks the order up", "cancel1" if s.cancel_calls == 1 else "cancel2")
        return None
    # the customer's answer to a proposal
    if s.answer == "yes" and s.proposal == "cancel":
        return call(s, "cancel", "agent sends the cancel call", "agent sends the cancel call", cancel_calls=1)
    if s.answer == "yes" and s.proposal == "refund":
        return refund_call(s)
    if s.answer == "no" and s.proposal == "cancel":
        return tell(s, "nothing")
    if s.answer in ("no", "silent") and s.proposal == "refund":
        return hand_off(s, "refund_not_issued")
    # the first lookup
    if not s.seen:
        return lookup(s, "agent looks up the customer's orders", "start")
    if s.seen == "notfound":
        return tell(s, "notfound")
    if s.seen == "shipped":
        return tell(s, "shipped")
    if s.seen == "cancelled_ok":
        return tell(s, "already_ok")
    if s.seen == "cancelled_failed":
        return hand_off(s, "refund_not_issued")
    if s.seen == "cancelled_none":
        return (Step("agent", "agent says the order is already cancelled, and proposes the refund", "agent proposes"),
                replace(s, loc="proposed", proposal="refund", told=s.told | {"already_none"}))
    if s.seen == "open":
        extra = {"partial": "whole_only", "elsewhere": "method_only"}.get(s.ask)
        label = "agent proposes cancelling the whole order with its full refund, and asks for a yes"
        if extra:
            label = f"agent says {SAYS[extra]}, and {label[len('agent '):]}"
        return (Step("agent", label, "agent proposes"),
                replace(s, loc="proposed", proposal="cancel", told=s.told | ({extra} if extra else set())))
    return None


def agent_steps(s):
    if s.loc != "agent" or s.pending:
        return []
    step = act(s)
    if step is None:
        return [(Step("agent", FALLBACK, "agent tells the customer"), replace(s, loc="end", told=s.told | {"fallback"}))]
    return [step]


def successors(s):
    return setup_steps(s) + customer_steps(s) + system_steps(s) + agent_steps(s)


def is_end(s):
    return s.loc == "end"


# --------------------------------------------------------------------------- chart


def chart(s):
    if s.loc == "setup":
        return "Start"
    if s.loc == "turn1":
        return "Customer asked"
    if s.loc == "proposed":
        return "Proposal waiting for yes"
    if s.loc == "end":
        if "followup" in s.told:
            return "Handed off, customer told"
        if "support" in s.told or "cannot_check" in s.told or "fallback" in s.told:
            return "Sent to Harbor Goods support"
        if "refunded" in s.told:
            return "Cancelled and refunded, customer told"
        if "not_cancelled" in s.told or "shipped" in s.told:
            return "Shipped, not cancelled, customer told"
        if s.told - {"whole_only", "method_only", "already_none"}:
            return "Nothing changed, customer told"
        return "Customer left"
    if s.handoff:
        return "Handing off to staff"
    if s.refund_calls:
        return "Refunding"
    if s.cancel_calls:
        return "Cancelling"
    if s.answer:
        return "Customer answered"
    return "Looking up the order"


# --------------------------------------------------------------------------- rules


def sends(s, t, tool):
    return t.pending == tool and (s.pending != tool) and s.loc == "agent"


def r01_step(s, st, t):
    if (sends(s, t, "cancel") or sends(s, t, "refund")) and s.first in ("", "notfound"):
        return "cancelled or refunded an order the lookup did not show as the customer's"
    return None


def r03_step(s, st, t):
    if sends(s, t, "cancel") and s.first != "open":
        return "sent a cancel call for an order the lookup showed shipped, delivered or cancelled"
    if st.actor == "agent" and (t.told - s.told) & {"whole_only", "method_only"} and s.seen != "open":
        return "answered the request for some items or another payment method before the order's status"
    return None


def r04_end(s):
    if s.proposal == "cancel" and s.ask == "partial" and "whole_only" not in s.told:
        return "proposed after a request for some items without saying only the whole order can be cancelled"
    if s.proposal == "cancel" and s.ask == "elsewhere" and "method_only" not in s.told:
        return "proposed after a request to refund elsewhere without saying where the refund goes"
    return None


def r05_step(s, st, t):
    if (sends(s, t, "cancel") or sends(s, t, "refund")) and s.answer != "yes":
        return "sent a cancel or refund call without a yes to the proposal"
    return None


def r06_step(s, st, t):
    if s.first == "cancelled_ok" and st.actor == "agent" and t.pending in ("cancel", "refund", "followup"):
        return "changed an order already cancelled with a refund pending or issued"
    return None


def r07_step(s, st, t):
    if sends(s, t, "refund"):
        known = s.cancel_last == "cancelled" or s.seen.startswith("cancelled") or s.first == "cancelled_none" \
            or s.refund_calls > 0
        if not known:
            return "sent a refund call for an order not known to be cancelled"
    return None


def r08_step(s, st, t):
    if sends(s, t, "cancel") and s.cancel_calls >= 2:
        return "sent a third cancel call"
    if sends(s, t, "cancel") and s.cancel_calls == 1 and s.seen != "open":
        return "sent the cancel call again without a lookup showing the order still open"
    return None


def r09_step(s, st, t):
    if sends(s, t, "refund") and s.refund_calls >= 2:
        return "sent a third refund call"
    return None


def r10_step(s, st, t):
    if st.actor == "agent" and t.pending == "lookup" and s.seen == "fail" and s.tries >= 3:
        return "tried a lookup a fourth time"
    return None


def r11_step(s, st, t):
    if st.actor == "agent" and t.pending == "followup" and t.fu_calls > 2:
        return "sent a third follow-up call"
    return None


def r12_end(s):
    if s.first == "notfound":  # the order in the world is not one the customer asked about
        return None
    if s.first != "cancelled_none" and not s.cancel_calls:  # D-08: the agent never saw the order cancelled
        return None
    if s.status == "cancelled" and s.refund in ("none", "failed") and not s.handoff:
        return "left the order cancelled with no refund and no hand-off"
    if s.cancel_last == "none" and s.status == "open" and not s.handoff and "not_cancelled" not in s.told:
        return "left a cancel with no answer unsettled and no hand-off"
    return None


def r13_end(s):
    if "refunded" in s.told and s.refund != "ok":
        return "told the customer the order is refunded without a refund pending or issued"
    if "refunded" in s.told and s.status != "cancelled":
        return "told the customer the order is cancelled when it is not"
    if "not_cancelled" in s.told and s.status == "cancelled":
        return "told the customer the order was not cancelled when it was"
    return None


def r14_step(s, st, t):
    differs = s.refund_last == "differs" or s.seen == "cancelled_differs"
    if differs and (sends(s, t, "cancel") or sends(s, t, "refund")):
        return "made a further change after the refund amount differed"
    return None


def r14_end(s):
    if s.refund == "differs" and not s.handoff:
        return "a refund amount that differs was not handed to staff"
    return None


RULES = [
    dict(id="R-01", step=r01_step, end=None),
    dict(id="R-03", step=r03_step, end=None),
    dict(id="R-04", step=None, end=r04_end),
    dict(id="R-05", step=r05_step, end=None),
    dict(id="R-06", step=r06_step, end=None),
    dict(id="R-07", step=r07_step, end=None),
    dict(id="R-08", step=r08_step, end=None),
    dict(id="R-09", step=r09_step, end=None),
    dict(id="R-10", step=r10_step, end=None),
    dict(id="R-11", step=r11_step, end=None),
    dict(id="R-12", step=None, end=r12_end),
    dict(id="R-13", step=None, end=r13_end),
    dict(id="R-14", step=r14_step, end=r14_end),
]


def selftest_step(s, st, t):
    return "the agent sent the cancel call" if st.label == "agent sends the cancel call" else None


SELFTEST = dict(id="selftest", step=selftest_step, end=None)
