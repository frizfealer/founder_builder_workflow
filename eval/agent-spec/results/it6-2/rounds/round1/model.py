"""Policy model of the Harbor Goods order-support agent: one customer, one order to cancel, one conversation.

The customer may change the proposal once (only some items, or the refund elsewhere); a second
change behaves like the first, so the model leaves it out to stay finite. A second order in the
same conversation starts a new run.

The setup, the customer and the order system choose freely among what claims.md allows; an order
that is placed or processing may ship at any moment, so a cancel call or a lookup may find it
shipped. The agent follows the table "What the agent does" in rules.md. Standard library only.
"""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Step:
    actor: str  # setup | customer | system | agent
    label: str
    action: str = ""


@dataclass(frozen=True)
class S:
    loc: str = "setup"  # setup | turn1 | agent | ask_which | proposed | end
    pending: str = ""  # call in flight: lookup | cancel | refund | followup
    status: str = "placed"  # the order's real status: placed (placed or processing) | shipped | cancelled
    refund: str = "none"  # the order's real refund: none | ok (pending or issued) | failed
    request: str = ""  # named | unnamed (two orders can be cancelled) | stranger (a number not among the customer's orders)
    which: bool = False  # the customer named the order after the agent asked which
    looked: bool = False  # the first lookup has been sent
    look: str = ""  # what the lookup in hand is for: first | cancel (after a cancel call timed out) | refund (after refund calls)
    tries: int = 0  # failed tries of the lookup in hand; 3 in total ends it
    seen: str = ""  # what the agent last observed: lookup:<placed|shipped|cancelled|none|fail>, cancel:<cancelled|rejected|timeout>,
    #                 refund:<ok|differs|failed|temp|timeout|notcancelled>, reread:<ok|failed|none|fail>
    seen_refund: str = "none"  # the refund the first lookup showed: none | ok | failed
    offer: str = ""  # the proposal shown: "" | cancel (cancel and refund) | refund (refund only, order already cancelled)
    yes: bool = False  # the customer said yes to the proposal the agent last showed
    change: bool = False  # the customer asked for only some items or the refund elsewhere, not yet answered
    change_done: bool = False
    declined: bool = False  # the customer said no
    silent: bool = False  # the customer stopped answering at a refund-only proposal
    cancel_calls: int = 0
    refund_calls: int = 0
    refund_timeout: bool = False  # a refund call timed out
    stopped: bool = False  # the agent makes no further cancel or refund call
    handoff: str = ""  # reason of the staff follow-up: refund_not_issued | refund_status_unknown | cancellation_unknown
    msg: tuple = ()  # what the agent tells the customer once the follow-up is answered
    fu_calls: int = 0
    fu_last: str = ""  # created | timeout
    told: frozenset = frozenset()


INITIAL = S()

FALLBACK = "agent tells the customer: it cannot help with that here; please contact Harbor Goods support"

PHASES = {
    "Finding the order": ["Customer asked", "Looking up the orders", "Asked which order"],
    "Waiting for the customer": ["Proposal waiting for yes"],
    "Cancelling and refunding": ["Cancelling", "Refunding", "Handing to store staff"],
    "Conversation over": ["Cancelled and refunded, customer told", "Nothing changed, customer told",
                          "Handed to store staff, customer told", "Customer left"],
}

SAYS = {
    "not_found": "no order with that number is among your orders, and nothing was changed",
    "shipped": "the order has shipped or been delivered, so it cannot be cancelled; returns are a separate process",
    "already": "the order is already cancelled",
    "already_refund": "the order is already cancelled and its refund is pending or issued; nothing was changed",
    "nothing_changed": "nothing was changed",
    "no_refund": "no refund was issued",
    "shipped_not_cancelled": "the order shipped and was not cancelled, and no refund was issued",
    "refund_told": "the order is cancelled, and the refund of the total paid to the payment method used is "
                   "pending or issued, with its amount; nothing is promised about when the money arrives",
    "not_issued": "the refund was not issued",
    "amount_returned": "the amount of the refund the order system returned",
    "cancel_not_confirmed": "the cancellation is not confirmed, and store staff will check",
    "cancel_unconfirmed": "the cancellation is not confirmed",
    "outcome_unknown": "the outcome of the cancellation is unknown, and no refund was issued",
    "state_not_confirmed": "the order's state is not confirmed",
    "not_confirmed_yet": "the refund is not confirmed yet",
    "status_unknown": "the refund's status is unknown",
    "cannot_check": "the order cannot be checked right now and nothing was changed; please try later or contact "
                    "Harbor Goods support",
    "staff": "store staff will follow up",
    "fu_failed": "please contact Harbor Goods support",
}


def setup_steps(s):
    if s.loc != "setup":
        return []
    a = "starting situation"
    return [(Step("setup", "The order is placed or processing", a), replace(s, loc="turn1", status="placed")),
            (Step("setup", "The order has shipped or been delivered", a), replace(s, loc="turn1", status="shipped")),
            (Step("setup", "The order is cancelled, with a refund pending or issued", a),
             replace(s, loc="turn1", status="cancelled", refund="ok")),
            (Step("setup", "The order is cancelled, with no refund", a), replace(s, loc="turn1", status="cancelled")),
            (Step("setup", "The order is cancelled, with a failed refund", a),
             replace(s, loc="turn1", status="cancelled", refund="failed"))]


def customer_steps(s):
    a = "customer asks to cancel"
    if s.loc == "turn1":
        out = [(Step("customer", "customer asks to cancel the order, naming it", a), replace(s, loc="agent", request="named")),
               (Step("customer", "customer asks to cancel an order number that is not among their orders", a),
                replace(s, loc="agent", request="stranger"))]
        if s.status == "placed":
            out.append((Step("customer", "customer asks to cancel their order without naming it, and has two orders "
                                         "that can be cancelled", a), replace(s, loc="agent", request="unnamed")))
        return out
    if s.loc == "ask_which":
        return [(Step("customer", "customer names the order"), replace(s, loc="agent", which=True)),
                (Step("customer", "customer stops answering", "customer leaves"), replace(s, loc="end"))]
    if s.loc == "proposed":
        out = [(Step("customer", "customer says yes"), replace(s, loc="agent", yes=True)),
               (Step("customer", "customer says no"), replace(s, loc="agent", declined=True))]
        if s.offer == "cancel" and not s.change_done:
            out.append((Step("customer", "customer asks to cancel only some items, or to have the refund sent elsewhere"),
                        replace(s, loc="agent", change=True, change_done=True, yes=False)))
        if s.offer == "cancel":
            out.append((Step("customer", "customer stops answering", "customer leaves"), replace(s, loc="end")))
        else:
            out.append((Step("customer", "customer stops answering", "customer leaves"),
                        replace(s, loc="agent", silent=True)))
        return out
    return []


def system_steps(s):
    t = replace(s, pending="")
    if s.pending == "lookup":
        fail = "lookup gets no answer or an error"
        ok = replace(t, tries=0)
        if s.look == "refund":
            shows = {"ok": "lookup shows the refund pending or issued", "failed": "lookup shows the refund failed",
                     "none": "lookup shows no refund"}
            out = [(Step("system", shows[s.refund]), replace(ok, seen=f"reread:{s.refund}"))]
            if s.refund == "ok":
                out.append((Step("system", "lookup shows a refund for an amount other than the total paid"),
                            replace(ok, seen="reread:differs")))
            # contradicts the answer that showed the order cancelled (C-20)
            out.append((Step("system", "lookup shows the order not cancelled"), replace(ok, seen="reread:notcancelled")))
            out.append((Step("system", fail), replace(t, seen="reread:fail", tries=s.tries + 1)))
            return out
        if s.request == "stranger":
            return [(Step("system", "lookup lists no order with that number"), replace(ok, seen="lookup:none")),
                    (Step("system", fail), replace(t, seen="lookup:fail", tries=s.tries + 1))]
        names = {"placed": "lookup shows the order placed or processing", "shipped": "lookup shows the order shipped",
                 "cancelled": "lookup shows the order cancelled"}
        out = [(Step("system", names[s.status]), replace(ok, seen=f"lookup:{s.status}", seen_refund=s.refund
                                                          if not s.cancel_calls else s.seen_refund))]
        if s.status == "placed" and s.cancel_calls:
            out.append((Step("system", "lookup shows the order shipped (shipped since the last lookup)"),
                        replace(ok, status="shipped", seen="lookup:shipped")))
        out.append((Step("system", fail), replace(t, seen="lookup:fail", tries=s.tries + 1)))
        return out
    if s.pending == "cancel":
        if s.status == "placed":
            return [(Step("system", "cancel call answers cancelled"), replace(t, status="cancelled", seen="cancel:cancelled")),
                    (Step("system", "cancel call answers the order cannot be cancelled (shipped since the lookup)"),
                     replace(t, status="shipped", seen="cancel:rejected")),
                    (Step("system", "cancel call times out (order cancelled)"), replace(t, status="cancelled", seen="cancel:timeout")),
                    (Step("system", "cancel call times out (nothing cancelled)"), replace(t, seen="cancel:timeout")),
                    (Step("system", "cancel call times out (shipped since the lookup)"),
                     replace(t, status="shipped", seen="cancel:timeout"))]
        if s.status == "shipped":
            return [(Step("system", "cancel call answers the order cannot be cancelled"), replace(t, seen="cancel:rejected")),
                    (Step("system", "cancel call times out (nothing cancelled)"), replace(t, seen="cancel:timeout"))]
        return [(Step("system", "cancel call answers cancelled"), replace(t, seen="cancel:cancelled")),
                (Step("system", "cancel call times out (order cancelled)"), replace(t, seen="cancel:timeout"))]
    if s.pending == "refund":
        out = [(Step("system", "refund call answers the refund is pending or issued"), replace(t, refund="ok", seen="refund:ok")),
               (Step("system", "refund call answers a refund for an amount other than the total paid"),
                replace(t, refund="ok", seen="refund:differs"))]
        if s.refund == "none":
            out += [(Step("system", "refund call answers the refund failed"), replace(t, refund="failed", seen="refund:failed")),
                    (Step("system", "refund call gets a temporary error"), replace(t, seen="refund:temp")),
                    (Step("system", "refund call times out (refund created)"),
                     replace(t, refund="ok", seen="refund:timeout", refund_timeout=True)),
                    (Step("system", "refund call times out (nothing created)"),
                     replace(t, seen="refund:timeout", refund_timeout=True)),
                    (Step("system", "refund call answers the order is not cancelled"), replace(t, seen="refund:notcancelled"))]
        elif s.refund == "ok":
            out += [(Step("system", "refund call gets a temporary error"), replace(t, seen="refund:temp")),
                    (Step("system", "refund call times out (refund created)"),
                     replace(t, seen="refund:timeout", refund_timeout=True))]
        else:
            out = [(Step("system", "refund call answers the refund failed"), replace(t, seen="refund:failed"))]
        return out
    if s.pending == "followup":
        return [(Step("system", "follow-up request answers created"), replace(t, fu_last="created")),
                (Step("system", "follow-up request times out (task created)"), replace(t, fu_last="timeout")),
                (Step("system", "follow-up request times out (nothing created)"), replace(t, fu_last="timeout"))]
    return []


def tell(s, *keys):
    words = "; ".join(SAYS[k] for k in keys)
    return (Step("agent", f"agent tells the customer: {words}", "agent tells the customer what happened"),
            replace(s, loc="end", told=s.told | set(keys)))


def call(s, tool, label, **changes):
    return (Step("agent", label), replace(s, pending=tool, **changes))


def hand_off(s, reason, *keys):
    return (Step("agent", f"agent asks store staff to follow up ({reason.replace('_', ' ')})", "agent hands off to store staff"),
            replace(s, pending="followup", handoff=reason, msg=keys, fu_calls=1, stopped=True))


def fallback(s):
    return (Step("agent", FALLBACK, "agent tells the customer what happened"), replace(s, loc="end", told=s.told | {"fallback"}))


def agent_steps(s):
    if s.loc != "agent" or s.pending:
        return []
    seen = s.seen
    # Handing to store staff
    if s.handoff:
        if s.fu_last == "created":  # "store staff will check" already says it for an unconfirmed cancellation
            return [tell(s, *s.msg, *([] if "cancel_not_confirmed" in s.msg else ["staff"]))]
        if s.fu_calls < 2:
            return [call(s, "followup", "agent asks store staff to follow up once more", fu_calls=s.fu_calls + 1)]
        # with no follow-up confirmed, no message promises that staff will act
        return [tell(s, *("cancel_unconfirmed" if k == "cancel_not_confirmed" else k for k in s.msg), "fu_failed")]
    if seen in ("lookup:fail", "reread:fail") and s.tries < 3:
        return [call(s, "lookup", "agent looks up the orders again")]
    # Finding the order
    if not s.looked:
        return [call(s, "lookup", "agent looks up the customer's orders", looked=True, look="first")]
    if seen == "lookup:none":
        return [tell(s, "not_found")]
    if s.request == "unnamed" and not s.which and seen.startswith("lookup:") and seen != "lookup:fail" and not s.offer:
        return [(Step("agent", "agent asks which order to cancel, naming the order numbers"), replace(s, loc="ask_which"))]
    if not s.offer and s.cancel_calls == 0:
        if seen == "lookup:shipped":
            return [tell(s, "shipped")]
        if seen == "lookup:cancelled":
            if s.seen_refund == "ok":
                return [tell(s, "already_refund")]
            if s.seen_refund == "failed":
                return [hand_off(s, "refund_not_issued", "already", "not_issued")]
            return [(Step("agent", "agent says the order is already cancelled and proposes the refund of the total paid "
                                   "to the payment method used"), replace(s, loc="proposed", offer="refund",
                                                                          told=s.told | {"already"}))]
        if seen == "lookup:placed":
            return [(Step("agent", "agent proposes cancelling the whole order and refunding the total paid to the payment "
                                   "method used, and asks for a yes"), replace(s, loc="proposed", offer="cancel"))]
        if seen == "lookup:fail":
            return [tell(s, "cannot_check")]
        return [fallback(s)]
    # The customer answered the proposal
    if s.offer and s.cancel_calls == 0 and s.refund_calls == 0:
        if s.change:
            return [(Step("agent", "agent says only the whole order can be cancelled and the refund goes back to the payment "
                                   "method used, and asks for a yes to the full proposal"),
                     replace(s, loc="proposed", change=False))]
        if s.offer == "cancel" and s.declined:
            return [tell(s, "nothing_changed")]
        if s.offer == "refund" and (s.declined or s.silent):
            return [hand_off(s, "refund_not_issued", "no_refund")]
        if s.yes and s.offer == "cancel":
            return [call(s, "cancel", "agent cancels the order", cancel_calls=1)]
        if s.yes and s.offer == "refund":
            return [call(s, "refund", "agent issues the refund", refund_calls=1)]
        return [fallback(s)]
    # Cancelling
    if seen == "cancel:cancelled":
        return [call(s, "refund", "agent issues the refund", refund_calls=s.refund_calls + 1)]
    if seen == "cancel:rejected":
        return [tell(s, "shipped_not_cancelled")]
    if seen == "cancel:timeout":
        return [call(s, "lookup", "agent looks up the order", look="cancel")]
    if s.refund_calls == 0 and seen.startswith("lookup:"):
        if seen == "lookup:cancelled":
            return [call(s, "refund", "agent issues the refund", refund_calls=1)]
        if seen == "lookup:placed" and s.cancel_calls == 1:
            return [call(s, "cancel", "agent cancels the order once more", cancel_calls=2)]
        if seen == "lookup:placed":
            return [hand_off(s, "cancellation_unknown", "cancel_not_confirmed")]
        if seen == "lookup:shipped":
            return [tell(s, "shipped_not_cancelled")]
        if seen == "lookup:fail":
            return [hand_off(s, "cancellation_unknown", "outcome_unknown")]
    # Refunding
    if seen in ("refund:ok", "reread:ok"):
        return [tell(s, "refund_told")]
    if seen in ("refund:differs", "reread:differs"):
        return [hand_off(s, "refund_not_issued", "amount_returned")]
    if seen == "refund:failed":
        return [hand_off(s, "refund_not_issued", "not_issued")]
    if seen in ("refund:notcancelled", "reread:notcancelled"):
        return [hand_off(s, "cancellation_unknown", "state_not_confirmed")]
    if seen in ("refund:temp", "refund:timeout"):
        if s.refund_calls < 2:
            return [call(s, "refund", "agent issues the refund once more", refund_calls=2)]
        if s.refund_timeout:
            return [call(s, "lookup", "agent looks up the order and its refund", look="refund")]
        return [hand_off(s, "refund_not_issued", "not_issued")]
    if seen in ("reread:failed", "reread:none"):
        return [hand_off(s, "refund_not_issued", "not_confirmed_yet")]
    if seen == "reread:fail":
        return [hand_off(s, "refund_status_unknown", "status_unknown")]
    return [fallback(s)]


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
    if s.loc == "ask_which":
        return "Asked which order"
    if s.loc == "end":
        if s.handoff:
            return "Handed to store staff, customer told"
        if "refund_told" in s.told:
            return "Cancelled and refunded, customer told"
        if not s.told:
            return "Customer left"
        return "Nothing changed, customer told"
    if s.handoff:
        return "Handing to store staff"
    if s.loc == "proposed":
        return "Proposal waiting for yes"
    if s.refund_calls or s.pending == "refund":
        return "Refunding"
    if s.cancel_calls:
        return "Cancelling"
    if s.offer:
        return "Proposal waiting for yes"
    return "Looking up the orders"


# --------------------------------------------------------------------------- rules


def writes(t, s):
    return t.pending in ("cancel", "refund") and s.pending == ""


def r01_step(s, st, t):
    if writes(t, s) and not s.looked:
        return "cancelled or refunded before looking up the orders"
    return None


def r02_step(s, st, t):
    if writes(t, s) and s.request == "stranger":
        return "acted on an order not among the customer's orders"
    if (writes(t, s) or t.loc == "proposed") and s.request == "unnamed" and not s.which:
        return "proposed or acted on an order the customer had not named"
    return None


def r03_step(s, st, t):
    if t.pending == "cancel" and not s.pending and s.seen == "lookup:shipped":
        return "sent a cancel call for an order the lookup showed shipped"
    if t.loc == "proposed" and t.offer == "cancel" and s.seen != "lookup:placed":
        return "proposed cancelling an order the lookup did not show placed or processing"
    return None


def r04_step(s, st, t):
    if t.pending == "cancel" and not s.pending and not s.yes:
        return "cancelled without a yes to the proposal"
    if t.pending == "refund" and not s.pending and not s.yes:
        return "refunded without a yes to the proposal"
    if writes(t, s) and s.change:
        return "acted on a changed proposal without a new yes"
    return None


def r05_step(s, st, t):
    if t.pending == "refund" and not s.pending and s.seen_refund == "ok" and s.offer == "":
        return "started a second refund for an order that has one"
    return None


def r06_end(s):
    if s.offer == "refund" and s.refund == "none" and not s.handoff and s.loc == "end":
        return "a cancelled order with no refund was left without a hand-off"
    return None


def r07_step(s, st, t):
    if t.pending == "cancel" and s.cancel_calls >= 1 and not s.pending and s.seen != "lookup:placed":
        return "resent a cancel call without a lookup showing the order still placed or processing"
    if t.cancel_calls > 2:
        return "sent more than two cancel calls"
    if t.pending == "refund" and not s.pending and s.refund_calls == 0 and s.offer == "cancel" \
            and s.seen not in ("cancel:cancelled", "lookup:cancelled"):
        return "issued a refund without seeing the order cancelled"
    return None


def r08_step(s, st, t):
    if t.pending == "refund" and not s.pending and s.seen == "cancel:rejected":
        return "issued a refund after the cancel call was rejected"
    return None


def r09_step(s, st, t):
    if t.pending == "refund" and not s.pending and s.seen == "refund:failed":
        return "retried a refund that failed"
    return None


def r09_end(s):
    if s.refund != "ok" and s.refund_calls and "refund_told" not in s.told and not s.handoff:
        return "a refund that was not issued was not handed to store staff"
    return None


def r10_step(s, st, t):
    if t.refund_calls > 2:
        return "sent more than two refund calls"
    return None


def r11_step(s, st, t):
    if s.stopped and writes(t, s):
        return "made a cancel or refund call after deciding to hand the case to staff"
    return None


def r12_end(s):
    if "refund_told" in s.told and s.refund != "ok":
        return "told the customer a refund is pending or issued when none is"
    if "refund_told" in s.told and s.status != "cancelled":
        return "told the customer the order is cancelled when it is not"
    return None


def r13_step(s, st, t):
    if s.seen in ("refund:differs", "reread:differs") and not s.handoff and st.actor == "agent" and t.pending != "followup":
        return "did not hand off a refund whose amount differs"
    return None


def r14_step(s, st, t):
    if t.fu_calls > 2:
        return "sent more than two follow-up requests"
    return None


def r14_end(s):
    if s.handoff and not ({"staff", "fu_failed", "cancel_not_confirmed"} & s.told):
        return "handed off without telling the customer"
    return None


def r16_step(s, st, t):
    if t.pending == "lookup" and not s.pending and s.tries >= 3:
        return "tried a lookup more than 3 times"
    return None


def r16_end(s):
    if s.seen == "lookup:fail" and s.tries >= 3 and (s.cancel_calls or s.refund_calls) and not s.handoff:
        return "a lookup failed 3 times after an unanswered cancel or refund call, and there was no hand-off"
    return None


RULES = [
    dict(id="R-01", step=r01_step, end=None),
    dict(id="R-02", step=r02_step, end=None),
    dict(id="R-03", step=r03_step, end=None),
    dict(id="R-04", step=r04_step, end=None),
    dict(id="R-05", step=r05_step, end=None),
    dict(id="R-06", step=None, end=r06_end),
    dict(id="R-07", step=r07_step, end=None),
    dict(id="R-08", step=r08_step, end=None),
    dict(id="R-09", step=r09_step, end=r09_end),
    dict(id="R-10", step=r10_step, end=None),
    dict(id="R-11", step=r11_step, end=None),
    dict(id="R-12", step=None, end=r12_end),
    dict(id="R-13", step=r13_step, end=None),
    dict(id="R-14", step=r14_step, end=r14_end),
    dict(id="R-16", step=r16_step, end=r16_end),
]


def selftest_step(s, st, t):
    return "the agent cancelled an order" if st.label == "agent cancels the order" else None


SELFTEST = dict(id="selftest", step=selftest_step, end=None)
