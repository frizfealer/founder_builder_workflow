"""Policy model of the Harbor Goods order-support agent: one signed-in customer, one order the
request is about, one conversation.

The setup, the customer, the order system and the staff task queue choose freely among what
claims.md allows. The agent follows the table "What the agent does" in rules.md. The customer may
change the proposal once; a second change behaves like the first, so the model leaves it out to
stay finite. A second order the customer names is handled by a new run (R-15). An open order may
ship while the proposal waits and while a cancel call or the lookup after it is in flight; a
cancel that timed out may take effect later, at the same moments. Delivered is folded into
shipped, and pending into issued, since the agent treats each pair alike. Standard library only.
"""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Step:
    actor: str  # setup | customer | system | agent
    label: str
    action: str = ""


@dataclass(frozen=True)
class S:
    loc: str = "setup"  # setup | turn1 | agent | which | proposal | refund_proposal | end
    stage: str = "start"  # start | proposal | cancel | cancel_check | refund | refund_check | handoff | finished
    pending: str = ""  # call in flight: lookup | cancel | refund | handoff
    # what the order system holds
    status: str = "open"  # open | shipped | cancelled | none (the number is none of the customer's orders)
    refund: str = "none"  # none | ok (pending or issued, as confirmed) | odd (other amount or method) | failed
    late_cancel: bool = False  # a cancel that timed out may still take effect
    # what the customer said
    request: str = ""  # one (names the order) | unnamed (two open orders, names none) | two | other
    named: bool = False  # the customer said which order
    yes: bool = False  # the customer said yes to the proposal now shown
    proposal: str = ""  # cancel | refund
    changed: bool = False
    change_done: bool = False
    declined: bool = False
    # what the agent has seen and done
    misses: int = 0  # lookups in a row with no answer
    seen: str = ""  # last lookup answer: open | shipped | c_none | c_ok | c_odd | c_failed | none | contra
    cancel_calls: int = 0
    cancel_last: str = ""  # cancelled | refused | timeout
    cancel_settled: str = ""  # cancelled | shipped: what an answered call or lookup showed after a timeout
    refund_calls: int = 0
    refund_last: str = ""  # ok | odd | failed | transient | timeout | contra
    refund_timed_out: bool = False
    handoff: str = ""  # the reason handed off
    msg: str = ""  # what the agent tells the customer after the hand-off
    handoff_calls: int = 0
    handoff_last: str = ""  # created | timeout
    told: frozenset = frozenset()


INITIAL = S()

SAYS = {
    "cannot_check": "the order cannot be checked right now; please try later or contact Harbor Goods support",
    "notfound": "no order of yours has that number; nothing was changed",
    "shipped_refuse": "it cannot cancel the order; returns are a separate process",
    "already_ok": "the order is already cancelled, with its refund's status, amount and payment method",
    "nothing": "nothing was changed",
    "shipped_not_cancelled": "the order shipped and was not cancelled; no refund was issued",
    "refunded": "the order is cancelled and the refund, with its amount and payment method, is pending or issued; "
                "nothing is promised about when the money arrives",
    "m_already_failed": "the order is already cancelled and its refund was not issued",
    "m_declined": "no refund was issued",
    "m_cancel_unknown": "the outcome of the cancellation is unknown, and no refund was issued",
    "m_cancel_not_confirmed": "the cancellation is not confirmed",
    "m_refund_not_issued": "the order is cancelled and the refund was not issued",
    "m_refund_not_confirmed": "the refund is not confirmed yet",
    "m_refund_unknown": "the refund's status is unknown",
    "m_state": "the order's state is not confirmed",
    "m_mismatch": "the amount and payment method the order system returned for the refund; the order's state is not confirmed",
    "staff": "store staff will follow up",
    "staff_check": "store staff will check",
    "support": "please contact Harbor Goods support",
    "fallback": "it cannot help with that here; please contact Harbor Goods support",
}

FALLBACK = f"agent tells the customer: {SAYS['fallback']}"

PHASES = {
    "Before the yes": ["Customer asked", "Looking up the order", "Asked which order", "Cancel proposal waiting for yes",
                       "Refund proposal waiting for yes"],
    "After the yes": ["Cancelling", "Refunding", "Handing off to staff"],
    "Conversation over": ["Cancelled and refunded, customer told", "Handed to staff, customer told",
                          "Told to contact support", "Nothing changed, customer told", "Customer left"],
}


# --------------------------------------------------------------------------- setup and customer


def setup_steps(s):
    if s.loc != "setup":
        return []
    start = [("The order is placed or processing", dict(status="open")),
             ("The order has shipped or been delivered", dict(status="shipped")),
             ("The order is cancelled with a refund pending or issued", dict(status="cancelled", refund="ok")),
             ("The order is cancelled with a refund of another amount or payment method",
              dict(status="cancelled", refund="odd")),
             ("The order is cancelled with no refund", dict(status="cancelled")),
             ("The order is cancelled with a failed refund", dict(status="cancelled", refund="failed")),
             ("The order number is none of the customer's orders", dict(status="none"))]
    return [(Step("setup", label, "starting situation"), replace(s, loc="turn1", **kw)) for label, kw in start]


def customer_steps(s):
    if s.loc == "turn1":
        out = [(Step("customer", "customer asks to cancel an order and gives its number", "customer asks to cancel"),
                replace(s, loc="agent", request="one", named=True)),
               (Step("customer", "customer asks for something other than cancelling an order"),
                replace(s, loc="agent", request="other"))]
        if s.status == "open":
            out += [(Step("customer", "customer with two open orders asks to cancel my order without a number",
                          "customer asks to cancel"), replace(s, loc="agent", request="unnamed")),
                    (Step("customer", "customer asks to cancel two orders in one message", "customer asks to cancel"),
                     replace(s, loc="agent", request="two"))]
        return out
    if s.loc == "which":
        return [(Step("customer", "customer names one order"), replace(s, loc="agent", named=True)),
                (Step("customer", "customer stops answering", "customer leaves"), replace(s, loc="end"))]
    if s.loc == "proposal":
        out = [(Step("customer", "customer says yes"), replace(s, loc="agent", yes=True)),
               (Step("customer", "customer says no"), replace(s, loc="agent", declined=True)),
               (Step("customer", "customer stops answering", "customer leaves"), replace(s, loc="end"))]
        if not s.change_done:
            out.append((Step("customer", "customer asks to cancel only some items or to send the refund elsewhere"),
                        replace(s, loc="agent", changed=True, change_done=True)))
        return out
    if s.loc == "refund_proposal":
        return [(Step("customer", "customer says yes"), replace(s, loc="agent", yes=True)),
                (Step("customer", "customer says no"), replace(s, loc="agent", declined=True)),
                (Step("customer", "customer stops answering (agent acts)"), replace(s, loc="agent", declined=True))]
    return []


# --------------------------------------------------------------------------- order system and staff task queue


def lookup_answer(s):
    if s.status == "none":
        return "none", "lookup shows no order with that number"
    if s.status == "open":
        return "open", "lookup shows the order placed or processing"
    if s.status == "shipped":
        return "shipped", "lookup shows the order shipped or delivered"
    return {"none": ("c_none", "lookup shows the order cancelled with no refund"),
            "ok": ("c_ok", "lookup shows the order cancelled with a refund pending or issued"),
            "odd": ("c_odd", "lookup shows the order cancelled with a refund of another amount or payment method"),
            "failed": ("c_failed", "lookup shows the order cancelled with a failed refund")}[s.refund]


def world_steps(s):
    """What happens to the order while the agent cannot see it (C-04, C-07)."""
    if s.status != "open" or s.loc == "end":
        return []
    if not (s.loc == "proposal" or s.pending == "cancel" or s.stage == "cancel_check"):
        return []
    out = [(Step("system", "the order ships"), replace(s, status="shipped", late_cancel=False))]
    if s.late_cancel:
        out.append((Step("system", "the timed-out cancel takes effect"),
                    replace(s, status="cancelled", late_cancel=False)))
    return out


def system_steps(s):
    out = world_steps(s)
    if s.pending == "lookup":
        t = replace(s, pending="")
        seen, label = lookup_answer(s)
        out.append((Step("system", label, "lookup answers"), replace(t, seen=seen, misses=0)))
        if s.stage == "refund_check" and s.status == "cancelled":
            out.append((Step("system", "lookup shows the order not cancelled (contradicts an earlier answer)",
                             "lookup answers"), replace(t, seen="contra", misses=0)))
        out.append((Step("system", "lookup gets no answer"), replace(t, misses=s.misses + 1)))
    elif s.pending == "cancel":
        t = replace(s, pending="", cancel_calls=s.cancel_calls + 1)
        if s.status == "open":
            out += [(Step("system", "cancel call answers cancelled"),
                     replace(t, status="cancelled", late_cancel=False, cancel_last="cancelled")),
                    (Step("system", "cancel call gets no answer (cancelled)"),
                     replace(t, status="cancelled", late_cancel=False, cancel_last="timeout")),
                    (Step("system", "cancel call gets no answer (not cancelled yet)"),
                     replace(t, late_cancel=True, cancel_last="timeout"))]
        elif s.status == "shipped":
            out += [(Step("system", "cancel call answers the order cannot be cancelled"),
                     replace(t, cancel_last="refused")),
                    (Step("system", "cancel call gets no answer (not cancelled)"), replace(t, cancel_last="timeout"))]
        else:  # cancelled already: the call is safe to repeat (C-05)
            out += [(Step("system", "cancel call answers cancelled"), replace(t, cancel_last="cancelled")),
                    (Step("system", "cancel call gets no answer (cancelled)"), replace(t, cancel_last="timeout"))]
    elif s.pending == "refund":
        t = replace(s, pending="", refund_calls=s.refund_calls + 1)
        if s.refund == "none":
            out += [(Step("system", "refund call answers a refund pending or issued"),
                     replace(t, refund="ok", refund_last="ok")),
                    (Step("system", "refund call answers a refund of another amount or payment method"),
                     replace(t, refund="odd", refund_last="odd")),
                    (Step("system", "refund call answers a failed refund"),
                     replace(t, refund="failed", refund_last="failed")),
                    (Step("system", "refund call answers a transient error"), replace(t, refund_last="transient")),
                    (Step("system", "refund call gets no answer (refund made)"),
                     replace(t, refund="ok", refund_last="timeout", refund_timed_out=True)),
                    (Step("system", "refund call gets no answer (no refund)"),
                     replace(t, refund_last="timeout", refund_timed_out=True)),
                    (Step("system", "refund call answers the order is not cancelled (contradicts an earlier answer)"),
                     replace(t, refund_last="contra"))]
        else:  # the call is safe to repeat: it returns the same refund (C-10)
            out += [(Step("system", "refund call answers the same refund"), replace(t, refund_last=s.refund)),
                    (Step("system", "refund call gets no answer (refund made)"),
                     replace(t, refund_last="timeout", refund_timed_out=True))]
    elif s.pending == "handoff":
        t = replace(s, pending="", handoff_calls=s.handoff_calls + 1)
        out += [(Step("system", "hand-off call answers created"), replace(t, handoff_last="created")),
                (Step("system", "hand-off call gets no answer (created)"), replace(t, handoff_last="timeout")),
                (Step("system", "hand-off call gets no answer (not created)"), replace(t, handoff_last="timeout"))]
    return out


# --------------------------------------------------------------------------- agent


def tell(s, *keys):
    words = "; ".join(SAYS[k] for k in keys)
    t = replace(s, told=s.told | set(keys))
    t = replace(t, loc="agent", stage="finished") if s.request == "two" else replace(t, loc="end")
    return (Step("agent", f"agent tells the customer: {words}", "agent tells the customer what happened"), t)


def call(s, tool, label, action="", **changes):
    return (Step("agent", label, action), replace(s, pending=tool, **changes))


def lookup(s, label, stage):
    return call(s, "lookup", label, "agent looks the order up", stage=stage, seen="")


def hand_off(s, reason, msg):
    return call(s, "handoff", f"agent hands off as {reason}", "agent hands off to staff",
                stage="handoff", handoff=reason, msg=msg)


MISMATCH_REASON = "cancellation_unknown"  # claims.md C-58


def agent_steps(s):
    if s.loc != "agent" or s.pending:
        return []
    if s.stage == "finished":
        return [(Step("agent", "agent asks whether to go on with the other order"), replace(s, loc="end"))]
    if s.stage == "handoff":
        staff = "staff_check" if s.msg == "m_cancel_not_confirmed" else "staff"
        if s.handoff_last == "created":
            return [tell(s, s.msg, staff)]
        if s.handoff_calls < 2:
            return [call(s, "handoff", "agent sends the hand-off once more", "agent hands off to staff")]
        return [tell(s, s.msg, "support")]
    if s.request == "two" and not s.named:
        return [(Step("agent", "agent asks which order to handle first"), replace(s, loc="which"))]
    if s.stage == "start" and s.request in ("one", "unnamed", "two"):
        if not s.seen and s.misses == 0:
            return [lookup(s, "agent looks the customer's orders up", "start")]
        if not s.seen and s.misses < 3:
            return [lookup(s, "agent looks the orders up again", "start")]
        if not s.seen:
            return [tell(s, "cannot_check")]
        if s.seen == "none":
            return [tell(s, "notfound")]
        if s.seen == "open" and not s.named:
            return [(Step("agent", "agent asks which order to cancel"), replace(s, loc="which"))]
        if s.seen == "shipped":
            return [tell(s, "shipped_refuse")]
        if s.seen in ("c_ok", "c_odd"):  # R-09: reported and left as it is (the owner kept R-09, turn 7)
            return [tell(s, "already_ok")]
        if s.seen == "c_none":
            return [(Step("agent", "agent says the order is already cancelled and proposes the refund",
                          "agent proposes"), replace(s, loc="refund_proposal", stage="proposal", proposal="refund"))]
        if s.seen == "c_failed":
            return [hand_off(s, "refund_not_issued", "m_already_failed")]
        if s.seen == "open":
            return [(Step("agent", "agent proposes to cancel the order and refund the total paid, and asks for a yes",
                          "agent proposes"), replace(s, loc="proposal", stage="proposal", proposal="cancel"))]
    if s.stage == "proposal" and s.proposal == "cancel":
        if s.changed:
            return [(Step("agent", "agent says only the whole order can be cancelled, to the payment method used, "
                                   "and asks for a yes again"), replace(s, loc="proposal", changed=False, yes=False))]
        if s.declined:
            return [tell(s, "nothing")]
        if s.yes:
            return [call(s, "cancel", "agent cancels the order", stage="cancel")]
    if s.stage == "proposal" and s.proposal == "refund":
        if s.declined:
            return [hand_off(s, "refund_not_issued", "m_declined")]
        if s.yes:
            return [call(s, "refund", "agent issues the refund", stage="refund")]
    if s.stage == "cancel":
        if s.cancel_last == "cancelled":
            return [call(s, "refund", "agent issues the refund", stage="refund")]
        if s.cancel_last == "refused":
            return [tell(s, "shipped_not_cancelled")]
        if s.cancel_last == "timeout":
            return [lookup(s, "agent looks the order up after the unanswered cancel", "cancel_check")]
    if s.stage == "cancel_check":
        if not s.seen and s.misses < 3:
            return [lookup(s, "agent looks the orders up again", "cancel_check")]
        if not s.seen:
            return [hand_off(s, "cancellation_unknown", "m_cancel_unknown")]
        if s.seen.startswith("c_"):
            return [call(s, "refund", "agent issues the refund", stage="refund", cancel_settled="cancelled")]
        if s.seen == "shipped":
            return [tell(replace(s, cancel_settled="shipped"), "shipped_not_cancelled")]
        if s.seen == "open" and s.cancel_calls < 2:
            return [call(s, "cancel", "agent sends the cancel once more under the same yes", stage="cancel")]
        if s.seen == "open":
            return [hand_off(s, "cancellation_unknown", "m_cancel_not_confirmed")]
    if s.stage == "refund":
        if s.refund_last == "ok":
            return [tell(s, "refunded")]
        if s.refund_last == "odd":
            return [hand_off(s, MISMATCH_REASON, "m_mismatch")]
        if s.refund_last == "failed":
            return [hand_off(s, "refund_not_issued", "m_refund_not_issued")]
        if s.refund_last == "contra":
            return [hand_off(s, "cancellation_unknown", "m_state")]
        if s.refund_calls < 2:
            return [call(s, "refund", "agent sends the refund call once more", stage="refund")]
        if not s.refund_timed_out:
            return [hand_off(s, "refund_not_issued", "m_refund_not_issued")]
        return [lookup(s, "agent looks the order and its refund up", "refund_check")]
    if s.stage == "refund_check":
        if not s.seen and s.misses < 3:
            return [lookup(s, "agent looks the orders up again", "refund_check")]
        if not s.seen:
            return [hand_off(s, "refund_status_unknown", "m_refund_unknown")]
        if s.seen == "c_ok":
            return [tell(s, "refunded")]
        if s.seen == "c_odd":
            return [hand_off(s, MISMATCH_REASON, "m_mismatch")]
        if s.seen == "c_failed":
            return [hand_off(s, "refund_not_issued", "m_refund_not_confirmed")]
        if s.seen == "c_none":
            return [hand_off(s, "refund_status_unknown", "m_refund_not_confirmed")]
        if s.seen == "contra":
            return [hand_off(s, "cancellation_unknown", "m_state")]
    return [(Step("agent", FALLBACK, "agent tells the customer what happened"), replace(s, loc="end",
                                                                                      told=s.told | {"fallback"}))]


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
    if s.loc == "which":
        return "Asked which order"
    if s.loc == "proposal":
        return "Cancel proposal waiting for yes"
    if s.loc == "refund_proposal":
        return "Refund proposal waiting for yes"
    if s.loc == "end" or s.stage == "finished":
        if "refunded" in s.told:
            return "Cancelled and refunded, customer told"
        if "support" in s.told and s.handoff:
            return "Told to contact support"
        if s.handoff:
            return "Handed to staff, customer told"
        return "Nothing changed, customer told" if s.told else "Customer left"
    if s.stage == "handoff":
        return "Handing off to staff"
    if s.stage in ("cancel", "cancel_check"):
        return "Cancelling"
    if s.stage in ("refund", "refund_check"):
        return "Refunding"
    if s.request == "other" or (s.request == "two" and not s.named):  # nothing is looked up yet
        return "Customer asked"
    if s.stage == "proposal":  # the customer has answered the proposal
        return "Cancel proposal waiting for yes" if s.proposal == "cancel" else "Refund proposal waiting for yes"
    return "Looking up the order"


# --------------------------------------------------------------------------- rules


def knows_cancelled(s):
    return s.cancel_last == "cancelled" or s.seen.startswith("c_") or s.cancel_settled == "cancelled"


def r01_step(s, st, t):
    if t.pending in ("cancel", "refund") and s.seen == "none":
        return "wrote to an order that is none of the customer's"
    return None


def r02_step(s, st, t):
    if t.pending == "cancel" and s.seen != "open":
        return "cancelled an order the last lookup did not show placed or processing"
    return None


def r03_step(s, st, t):
    if t.pending in ("cancel", "refund") and not s.yes:
        return "wrote without a yes to the proposal"
    if t.pending == "cancel" and not s.named:
        return "cancelled before the customer said which order"
    if st.label.startswith("agent proposes") and not s.named:
        return "proposed before the customer said which order"
    return None


def r04_step(s, st, t):
    if t.pending == "refund" and not knows_cancelled(s):
        return "issued a refund for an order not known to be cancelled"
    return None


def r05_step(s, st, t):
    if t.pending == "cancel" and s.cancel_calls >= 2:
        return "sent a third cancel call"
    if t.pending == "refund" and s.cancel_last == "timeout" and not knows_cancelled(s):
        return "issued a refund while an unanswered cancel was unsettled"
    return None


def r06_end(s):
    if "shipped_not_cancelled" in s.told and s.cancel_last == "timeout" and s.cancel_settled != "shipped":
        return "said the order was not cancelled after an unanswered cancel nothing settled"
    return None


def r07_step(s, st, t):
    if t.pending == "refund" and s.refund_calls >= 2:
        return "sent a third refund call"
    if t.pending == "refund" and s.refund_last == "failed":
        return "retried a refund that failed"
    return None


def r08_step(s, st, t):
    odd = s.refund_last == "odd" or s.seen == "c_odd"
    if odd and s.stage in ("refund", "refund_check") and t.pending in ("cancel", "refund"):
        return "made a further change after a refund that differs from what the customer confirmed"
    return None


def r08_end(s):
    if (s.refund_last == "odd" or (s.refund_calls and s.seen == "c_odd")) and not s.handoff:
        return "a refund that differs from what the customer confirmed was not handed to staff"
    return None


def r09_end(s):
    if s.seen == "c_failed" and not s.proposal and not s.handoff:
        return "a cancelled order with a failed refund was not handed off"
    if s.proposal == "refund" and s.declined and not s.handoff:
        return "the customer declined the refund and nothing was handed off"
    return None


def r10_step(s, st, t):
    if (s.refund_last == "contra" or s.seen == "contra") and t.pending in ("cancel", "refund"):
        return "made a cancel or refund call after contradicting answers"
    return None


def r10_end(s):
    if (s.refund_last == "contra" or s.seen == "contra") and s.handoff != "cancellation_unknown":
        return "contradicting answers were not handed off as cancellation_unknown"
    return None


def r11_end(s):
    if s.handoff:
        return None
    if knows_cancelled(s) and not ({"refunded", "already_ok"} & s.told):
        return "left the order cancelled with no refund and no hand-off"
    if s.cancel_last == "timeout" and not s.cancel_settled and not knows_cancelled(s):
        return "left an unanswered cancel unsettled with no hand-off"
    return None


def r12_step(s, st, t):
    if t.pending == "lookup" and s.misses >= 3:
        return "tried a fourth lookup in a row"
    return None


def r13_step(s, st, t):
    if t.pending == "handoff" and s.handoff_calls >= 2:
        return "sent a third hand-off call"
    return None


def r13_end(s):
    if s.handoff_last == "created" and not ({"staff", "staff_check"} & s.told):
        return "handed off but did not tell the customer staff will follow up"
    if s.handoff and s.handoff_last == "timeout" and "support" not in s.told:
        return "the hand-off failed and the customer was not sent to support"
    return None


def r14_end(s):
    if "refunded" in s.told and not (s.refund_last == "ok" or (s.refund_calls and s.seen == "c_ok")):
        return "said the refund is pending or issued without the order system showing it"
    if "refunded" in s.told and s.refund != "ok":
        return "said the refund is pending or issued when it is not"
    return None


def r15_step(s, st, t):
    if t.pending == "lookup" and s.request == "two" and not s.named:
        return "looked an order up before asking which to handle first"
    return None


RULES = [
    dict(id="R-01", step=r01_step, end=None),
    dict(id="R-02", step=r02_step, end=None),
    dict(id="R-03", step=r03_step, end=None),
    dict(id="R-04", step=r04_step, end=None),
    dict(id="R-05", step=r05_step, end=None),
    dict(id="R-06", step=None, end=r06_end),
    dict(id="R-07", step=r07_step, end=None),
    dict(id="R-08", step=r08_step, end=r08_end),
    dict(id="R-09", step=None, end=r09_end),
    dict(id="R-10", step=r10_step, end=r10_end),
    dict(id="R-11", step=None, end=r11_end),
    dict(id="R-12", step=r12_step, end=None),
    dict(id="R-13", step=r13_step, end=r13_end),
    dict(id="R-14", step=None, end=r14_end),
    dict(id="R-15", step=r15_step, end=None),
]


def selftest_step(s, st, t):
    return "the agent looked the orders up" if st.label == "agent looks the customer's orders up" else None


SELFTEST = dict(id="selftest", step=selftest_step, end=None)
