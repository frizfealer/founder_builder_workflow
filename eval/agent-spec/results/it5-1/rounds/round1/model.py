"""Policy model of the Harbor Goods order-support agent: one signed-in customer, one order to cancel and refund, one conversation.

The customer may change the proposal once; a second change behaves like the first, so the model
leaves it out to stay finite. A second order named in the same message starts a new run of the
model (C-40, C-41). A cancel call with no answer that takes effect after the conversation (C-15)
and a refund that fails at the bank after the conversation (C-23, C-24) happen after the agent's
last turn, so they are claims, not steps.

The setup, the customer and the outside systems choose freely among what claims.md allows. The
agent follows the table "What the agent does" in rules.md. Two steps may share a label when they
differ only in what the agent cannot see; such a label ends in a parenthetical naming the hidden
part. Standard library only.
"""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Step:
    actor: str  # setup | customer | system | agent
    label: str
    action: str = ""


@dataclass(frozen=True)
class S:
    loc: str = "setup"  # setup | turn1 | agent | ask_which | proposed | refund_proposed | ask_go_on | end
    pending: str = ""  # call in flight: lookup | cancel | refund | handoff
    # what the order system holds for the order the customer asks about
    status: str = "open"  # open (placed or processing) | shipped (shipped or delivered) | cancelled
    refund: str = "none"  # none | pending (pending or issued) | failed
    # what the customer asked
    request: str = ""  # number | unnamed | two | not_theirs | other
    go_on: str = ""  # two orders named in one message: "" | finished (the first order) | asked | yes (a new run handles the other order) | no
    named: bool = False  # the customer said which of two open orders
    yes: bool = False
    said_no: bool = False
    silent: bool = False  # the customer stopped answering where the agent still has a turn
    change: bool = False  # the customer asked for part of the order, or the refund elsewhere, and the agent has not answered
    change_done: bool = False
    # what the agent has seen and done
    purpose: str = ""  # what the lookup in flight is for: start | after_cancel | after_refund
    tries: int = 0  # lookups in a row that got no answer or an error (3 tries in total, C-59)
    seen: str = ""  # first lookup: "" | open | shipped | cancelled_pending | cancelled_none | cancelled_failed | not_found | none
    proposed: bool = False
    cancels: int = 0
    cancel_last: str = ""  # cancelled | rejected | none
    recheck: str = ""  # lookup after the cancel with no answer: open | shipped | cancelled | none
    refunds: int = 0
    refund_last: str = ""  # ok | differs | failed | passing | none | contradicts
    refund_check: str = ""  # lookup after the second refund call: pending | differs | contradicts | failed | none_seen | none
    handoff: str = ""  # reason: refund_not_issued | refund_status_unknown | cancellation_unknown | other (the last row)
    handoff_says: str = ""  # what the agent tells the customer after the hand-off: a HANDOFF_SAYS key
    handoffs: int = 0
    handoff_last: str = ""  # created | none
    task: bool = False  # the staff task exists
    told: frozenset = frozenset()


INITIAL = S()

FALLBACK = "agent changes nothing, says it cannot help with that here, and hands off to staff"

PHASES = {
    "Before the yes": ["Customer asked", "Looking up the orders", "Asked which order", "Proposal waiting for yes",
                       "Refund proposal waiting for yes"],
    "After the yes": ["Cancelling", "Checking the order again", "Refunding", "Handing off to staff"],
    "Conversation over": ["Cancelled and refunded, customer told", "Nothing changed, customer told",
                          "Handed off, customer told", "Customer left"],
}

SAYS = {
    "not_found": "no order with that number is among your orders; nothing was changed",
    "shipped": "the order has shipped, so it cannot be cancelled here; returns are a separate process",
    "already": "the order is already cancelled, and its refund is pending or issued",
    "refunded": "the order is cancelled and the refund is pending or issued, as its status says, with its amount and payment method",
    "nothing": "nothing was changed",
    "whole_only": "only the whole order can be cancelled, or the refund goes back to the payment method you paid with",
    "cannot_help": "it cannot help with that here, and staff will follow up",
    "cannot_check": "the order cannot be checked right now and nothing was changed; please try later or contact Harbor Goods support",
}

HANDOFF_SAYS = {
    "refund_not_issued": "the refund was not issued; store staff will follow up",
    "refund_status_unknown": "it is not known whether the refund was issued; store staff will follow up",
    "cancellation_unknown": "it is not known whether the order was cancelled, and no refund was issued; store staff will follow up",
    "amount_differs": "the refund call returned a different amount, which it states; store staff will follow up",
    "not_confirmed": "the order's state is not confirmed; store staff will follow up",
    "cancel_not_confirmed": "the cancellation is not confirmed; store staff will check",
    "refund_not_confirmed": "the refund is not confirmed yet; store staff will follow up",
}


def setup_steps(s):
    if s.loc != "setup":
        return []
    start = "starting situation"
    return [(Step("setup", "The order is placed or processing", start), replace(s, loc="turn1")),
            (Step("setup", "The order has shipped or been delivered", start), replace(s, loc="turn1", status="shipped")),
            (Step("setup", "The order is cancelled with a refund pending or issued", start),
             replace(s, loc="turn1", status="cancelled", refund="pending")),
            (Step("setup", "The order is cancelled with no refund", start), replace(s, loc="turn1", status="cancelled")),
            (Step("setup", "The order is cancelled with a refund that failed", start),
             replace(s, loc="turn1", status="cancelled", refund="failed"))]


def customer_steps(s):
    ask = "customer asks to cancel"
    if s.loc == "turn1":
        out = [(Step("customer", "customer asks to cancel the order, naming its number", ask),
                replace(s, loc="agent", request="number"))]
        if s.status == "open":  # the other requests are not about the order of the setup, so one setup suffices
            out += [(Step("customer", "customer with two open orders asks to cancel \"my order\" without saying which", ask),
                     replace(s, loc="agent", request="unnamed")),
                    (Step("customer", "customer names two of their orders in one message", ask),
                     replace(s, loc="agent", request="two")),
                    (Step("customer", "customer gives an order number that is not among their orders", ask),
                     replace(s, loc="agent", request="not_theirs")),
                    (Step("customer", "customer asks for something other than cancelling an order", ask),
                     replace(s, loc="agent", request="other"))]
        return out
    if s.loc == "ask_go_on":
        return [(Step("customer", "customer says yes to going on with the other order"), replace(s, loc="end", go_on="yes")),
                (Step("customer", "customer says no", "customer says no"), replace(s, loc="end", go_on="no")),
                (Step("customer", "customer stops answering", "customer leaves"), replace(s, loc="end"))]
    if s.loc == "ask_which":
        return [(Step("customer", "customer names the order"), replace(s, loc="agent", named=True)),
                (Step("customer", "customer stops answering", "customer leaves"), replace(s, loc="end"))]
    if s.loc == "proposed":
        out = [(Step("customer", "customer says yes"), replace(s, loc="agent", yes=True)),
               (Step("customer", "customer says no", "customer says no"), replace(s, loc="agent", said_no=True)),
               (Step("customer", "customer stops answering", "customer leaves"), replace(s, loc="end"))]
        if not s.change_done:
            out.append((Step("customer", "customer asks to cancel only some items or to have the refund sent elsewhere"),
                        replace(s, loc="agent", change=True, change_done=True)))
        return out
    if s.loc == "refund_proposed":
        return [(Step("customer", "customer says yes"), replace(s, loc="agent", yes=True)),
                (Step("customer", "customer says no", "customer says no"), replace(s, loc="agent", said_no=True)),
                (Step("customer", "customer stops answering", "customer says no"), replace(s, loc="agent", silent=True))]
    return []


def view(s):
    """What a lookup that answers shows about the order."""
    if s.status == "open":
        return "open"
    if s.status == "shipped":
        return "shipped"
    return {"pending": "cancelled_pending", "none": "cancelled_none", "failed": "cancelled_failed"}[s.refund]


def system_steps(s):
    out = []
    if s.loc == "proposed" and s.status == "open":
        out.append((Step("system", "the order ships while the proposal waits"), replace(s, status="shipped")))
    if s.pending == "lookup":
        t = replace(s, pending="", purpose="")
        a, n = replace(t, tries=0), replace(t, tries=s.tries + 1)
        answer, none = "lookup answers with the customer's orders", "lookup gets no answer or an error"
        if s.purpose == "start":
            shown = "not_found" if s.request == "not_theirs" else view(s)
            return out + [(Step("system", answer), replace(a, seen=shown)), (Step("system", none), replace(n, seen="none"))]
        if s.purpose == "after_cancel":
            return out + [(Step("system", answer), replace(a, recheck=s.status)),
                          (Step("system", none), replace(n, recheck="none"))]
        shown = {"pending": "pending", "failed": "failed", "none": "none_seen"}[s.refund]
        more = [(Step("system", "lookup shows the order shipped or not cancelled"), replace(a, refund_check="contradicts"))]
        if s.refund == "pending":
            more.append((Step("system", "lookup shows the refund for a different amount"), replace(a, refund_check="differs")))
        return out + [(Step("system", answer), replace(a, refund_check=shown))] + more + [
            (Step("system", none), replace(n, refund_check="none"))]
    if s.pending == "cancel":
        t = replace(s, pending="")
        if s.status == "open":
            return out + [
                (Step("system", "cancel call answers cancelled"), replace(t, status="cancelled", cancel_last="cancelled")),
                (Step("system", "cancel call answers that the order cannot be cancelled"),
                 replace(t, status="shipped", cancel_last="rejected")),
                (Step("system", "cancel call gets no answer (order cancelled)"),
                 replace(t, status="cancelled", cancel_last="none")),
                (Step("system", "cancel call gets no answer (nothing cancelled)"), replace(t, cancel_last="none")),
                (Step("system", "cancel call gets no answer (order shipped first)"),
                 replace(t, status="shipped", cancel_last="none"))]
        if s.status == "shipped":
            return out + [(Step("system", "cancel call answers that the order cannot be cancelled"),
                           replace(t, cancel_last="rejected")),
                          (Step("system", "cancel call gets no answer (nothing cancelled)"), replace(t, cancel_last="none"))]
        return out + [(Step("system", "cancel call answers cancelled"), replace(t, cancel_last="cancelled"))]
    if s.pending == "refund":
        t = replace(s, pending="")
        if s.status != "cancelled":
            return out + [(Step("system", "refund call answers that the order is not cancelled"),
                           replace(t, refund_last="contradicts"))]
        if s.refund == "pending":  # a refund exists: the call returns it (C-17)
            return out + [(Step("system", "refund call returns the refund for the amount the customer said yes to"),
                           replace(t, refund_last="ok")),
                          (Step("system", "refund call returns a refund for a different amount"),
                           replace(t, refund_last="differs")),
                          (Step("system", "refund call gets no answer (refund created)"), replace(t, refund_last="none"))]
        steps = [(Step("system", "refund call returns the refund for the amount the customer said yes to"),
                  replace(t, refund="pending", refund_last="ok")),
                 (Step("system", "refund call returns a refund for a different amount"),
                  replace(t, refund="pending", refund_last="differs")),
                 (Step("system", "refund call returns a refund with status failed"),
                  replace(t, refund="failed", refund_last="failed")),
                 (Step("system", "refund call meets a passing error"), replace(t, refund_last="passing")),
                 (Step("system", "refund call gets no answer (refund created)"),
                  replace(t, refund="pending", refund_last="none")),
                 (Step("system", "refund call gets no answer (no refund created)"), replace(t, refund_last="none"))]
        if s.refunds == 1 and s.cancel_last == "cancelled":
            steps.append((Step("system", "refund call answers that the order is not cancelled"),
                          replace(t, refund_last="contradicts")))
        return out + steps
    if s.pending == "handoff":
        t = replace(s, pending="")
        return out + [(Step("system", "hand-off call creates the staff task"),
                       replace(t, handoff_last="created", task=True)),
                      (Step("system", "hand-off call gets no answer (task created)"),
                       replace(t, handoff_last="none", task=True)),
                      (Step("system", "hand-off call gets no answer (no task created)"), replace(t, handoff_last="none"))]
    return out


def tell(s, key, words=None):
    return (Step("agent", f"agent tells the customer: {words or SAYS[key]}", "agent tells the customer what happened"),
            replace(s, loc="end", told=s.told | {key}))


def call(s, tool, label, action="", **changes):
    return (Step("agent", label, action), replace(s, pending=tool, **changes))


def hand_off(s, reason, says=""):
    return call(s, "handoff", "agent hands the case to staff", "agent hands off to staff", handoff=reason,
                handoff_says=says or reason, handoffs=1)


def fallback(s):
    return (Step("agent", FALLBACK, "agent cannot help with that here"),
            replace(s, loc="end", handoff=s.handoff or "other", told=s.told | {"cannot_help"}))


def refund_flow(s):
    """The order is cancelled and the customer said yes: rows from 'sends the refund call' on."""
    if s.refunds == 0:
        return [call(s, "refund", "agent sends the refund call", refunds=1)]
    last = s.refund_last
    if last == "ok":
        return [tell(s, "refunded")]
    if last == "differs":
        return [hand_off(s, "other", "amount_differs")]
    if last == "contradicts":
        return [hand_off(s, "cancellation_unknown", "not_confirmed")]
    if last == "failed":
        return [hand_off(s, "refund_not_issued")]
    if s.refunds == 1 and last in ("passing", "none"):
        return [call(s, "refund", "agent sends the refund call once more", refunds=2)]
    if last == "passing":
        return [hand_off(s, "refund_not_issued")]
    if not s.refund_check:
        return [call(s, "lookup", "agent looks up the order again", "agent looks up the order again", purpose="after_refund")]
    if s.refund_check == "pending":
        return [tell(s, "refunded")]
    if s.refund_check == "differs":
        return [hand_off(s, "other", "amount_differs")]
    if s.refund_check == "contradicts":
        return [hand_off(s, "cancellation_unknown", "not_confirmed")]
    if s.refund_check in ("failed", "none_seen"):
        return [hand_off(s, "refund_not_issued", "refund_not_confirmed")]
    if s.tries < 3:
        return [retry_lookup(s, "after_refund", refund_check="")]
    return [hand_off(s, "refund_status_unknown")]


def retry_lookup(s, purpose, **changes):
    return call(s, "lookup", "agent tries the lookup again", "agent looks up the order again", purpose=purpose, **changes)


def agent_steps(s):
    if s.loc != "agent" or s.pending:
        return []
    if s.go_on == "finished":
        return [(Step("agent", "agent asks whether to go on with the other order"), replace(s, loc="ask_go_on", go_on="asked"))]
    if s.handoff:
        if s.handoff_last == "created":
            words = HANDOFF_SAYS[s.handoff_says]
            return [(Step("agent", f"agent tells the customer: {words}", "agent tells the customer what happened"),
                     replace(s, loc="end", told=s.told | {"handoff"}))]
        if s.handoff_last == "none" and s.handoffs == 1:
            return [call(s, "handoff", "agent sends the hand-off call once more", "agent hands off to staff",
                         handoffs=2, handoff_last="")]
        known = HANDOFF_SAYS[s.handoff_says].split(";")[0]
        return [(Step("agent", f"agent tells the customer: {known}; it could not reach store staff, so please contact Harbor Goods support",
                      "agent tells the customer what happened"), replace(s, loc="end", told=s.told | {"no_staff"}))]
    if s.request == "other":
        return [fallback(s)]
    if not s.seen:
        return [call(s, "lookup", "agent looks up the customer's orders", purpose="start")]
    if s.seen == "none":
        if s.tries < 3:
            return [call(s, "lookup", "agent tries the lookup again", "agent looks up the orders", purpose="start", seen="")]
        return [tell(s, "cannot_check")]
    if s.seen == "not_found":
        return [tell(s, "not_found")]
    if s.request == "unnamed" and not s.named:
        return [(Step("agent", "agent asks which order to cancel"), replace(s, loc="ask_which"))]
    if s.request == "two" and not s.named:
        return [(Step("agent", "agent asks which order to handle first"), replace(s, loc="ask_which"))]
    if s.seen == "shipped":
        return [tell(s, "shipped")]
    if s.seen == "cancelled_pending":
        return [tell(s, "already")]
    if s.seen == "cancelled_failed":
        return [hand_off(s, "refund_not_issued")]
    if s.seen == "cancelled_none":
        if not s.proposed:
            return [(Step("agent", "agent says the order is already cancelled and proposes the refund"),
                     replace(s, loc="refund_proposed", proposed=True))]
        if s.said_no or s.silent:
            return [hand_off(s, "refund_not_issued")]
        if s.yes:
            return refund_flow(s)
        return [fallback(s)]
    if s.seen == "open":
        if s.change:
            return [(Step("agent", f"agent tells the customer: {SAYS['whole_only']}, and asks again for a yes to the full proposal"),
                     replace(s, loc="proposed", change=False, told=s.told | {"whole_only"}))]
        if not s.proposed:
            return [(Step("agent", "agent proposes cancelling the whole order and refunding the total paid to the order's payment method"),
                     replace(s, loc="proposed", proposed=True))]
        if s.said_no:
            return [tell(s, "nothing")]
        if not s.yes:
            return [fallback(s)]
        if s.cancels == 0:
            return [call(s, "cancel", "agent sends the cancel call", cancels=1)]
        if s.cancel_last == "cancelled":
            return refund_flow(s)
        if s.cancel_last == "rejected":
            return [tell(s, "shipped")]
        # the cancel call got no answer
        if not s.recheck:
            return [call(s, "lookup", "agent looks up the order again", "agent looks up the order again",
                         purpose="after_cancel")]
        if s.recheck == "none":
            if s.tries < 3:
                return [retry_lookup(s, "after_cancel", recheck="")]
            return [hand_off(s, "cancellation_unknown")]
        if s.recheck == "cancelled":
            return refund_flow(s)
        if s.recheck == "shipped":
            return [tell(s, "shipped")]
        if s.cancels == 1:
            return [call(s, "cancel", "agent sends the cancel call once more", cancels=2, recheck="", tries=0)]
        return [hand_off(s, "cancellation_unknown", "cancel_not_confirmed")]
    return [fallback(s)]


def next_order(steps):
    """Two orders named in one message: when the first is finished, the agent asks about the other (R-02)."""
    out = []
    for st, t in steps:
        if t.loc == "end" and t.request == "two" and not t.go_on:
            t = replace(t, loc="agent", go_on="finished")
        out.append((st, t))
    return out


def successors(s):
    return setup_steps(s) + customer_steps(s) + system_steps(s) + next_order(agent_steps(s))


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
    if s.loc == "proposed":
        return "Proposal waiting for yes"
    if s.loc == "refund_proposed":
        return "Refund proposal waiting for yes"
    if s.loc in ("end", "ask_go_on") or s.go_on == "finished":  # the question about the other order closes the first order's conversation
        if "refunded" in s.told:
            return "Cancelled and refunded, customer told"
        if s.handoff:
            return "Handed off, customer told"
        return "Nothing changed, customer told" if s.told - {"whole_only"} else "Customer left"
    if s.change or (s.said_no and s.seen == "open"):
        return "Proposal waiting for yes"
    if (s.said_no or s.silent) and not s.handoff:
        return "Refund proposal waiting for yes"
    if s.handoff:
        return "Handing off to staff"
    if s.refunds or (s.yes and s.seen == "cancelled_none"):
        return "Refunding"
    if s.purpose == "after_cancel" or s.recheck:
        return "Checking the order again"
    if s.cancels or s.yes:
        return "Cancelling"
    return "Looking up the orders"


# --------------------------------------------------------------------------- rules


def writes(st, t, tool):
    return st.actor == "agent" and t.pending == tool


def r01_step(s, st, t):
    if (writes(st, t, "cancel") or writes(st, t, "refund")) and s.seen == "not_found":
        return "cancelled or refunded an order that is not the customer's"
    return None


def r02_step(s, st, t):
    if st.label.startswith("agent proposes") and s.request in ("unnamed", "two") and not s.named:
        return "proposed a cancellation before the customer said which of two orders"
    return None


def r03_step(s, st, t):
    if writes(st, t, "cancel"):
        open_now = s.seen == "open" and (s.cancels == 0 or s.recheck == "open")
        if not open_now:
            return "sent a cancel call for an order the agent last saw shipped, delivered or cancelled"
    return None


def r05_step(s, st, t):
    if (writes(st, t, "cancel") or writes(st, t, "refund")) and not s.yes:
        return "sent a cancel or refund call without the customer's yes"
    return None


def r06_end(s):
    if s.seen == "cancelled_failed" and s.handoff != "refund_not_issued":
        return "an order cancelled with a failed refund was not handed off as refund not issued"
    if s.seen == "cancelled_none" and (s.said_no or s.silent) and s.handoff != "refund_not_issued":
        return "the customer declined the refund and the case was not handed off as refund not issued"
    return None


def r07_step(s, st, t):
    if writes(st, t, "refund") and (s.cancel_last == "rejected" or s.recheck == "shipped"):
        return "sent a refund call after the order was found shipped"
    return None


def r08_step(s, st, t):
    if writes(st, t, "cancel") and s.cancel_last == "none" and s.recheck != "open":
        return "sent the cancel call again without a lookup showing the order still open"
    if writes(st, t, "cancel") and s.cancels >= 2:
        return "sent a third cancel call"
    return None


def r09_step(s, st, t):
    if writes(st, t, "refund") and (s.refunds >= 2 or s.refund_last == "failed"):
        return "sent a refund call after a failed refund or a second try"
    return None


def r10_end(s):
    if "refunded" in s.told and (s.status != "cancelled" or s.refund != "pending"):
        return "told the customer the order is cancelled and refunded when it is not"
    if "nothing" in s.told and s.status == "cancelled" and s.seen == "open":
        return "told the customer nothing was changed when the order was cancelled"
    if "shipped" in s.told and s.status != "shipped":
        return "told the customer the order shipped when it did not"
    if "already" in s.told and s.refund != "pending":
        return "told the customer the refund is pending or issued when it is not"
    return None


def r11_step(s, st, t):
    if s.refund_last == "differs" and (writes(st, t, "cancel") or writes(st, t, "refund")):
        return "made a further call after the refund amount differed"
    return None


def r11_end(s):
    if s.refund_last == "differs" and s.handoff_says != "amount_differs":
        return "a refund amount that differed was not handed to staff"
    return None


def r12_step(s, st, t):
    if s.refund_last == "contradicts" and (writes(st, t, "cancel") or writes(st, t, "refund")):
        return "made a further call after contradicting answers"
    return None


def r13_end(s):
    if s.request in ("not_theirs", "other") or s.seen in ("", "none"):
        return None  # the rule covers the order the customer asked about and the agent is working on (C-66, C-67)
    if s.status == "cancelled" and s.refund != "pending" and not s.handoff:
        return "the order is cancelled with no refund and the case was not handed to staff"
    if s.cancel_last == "none" and s.recheck not in ("cancelled", "shipped") and not s.handoff:
        return "a cancel with no answer was left unsettled and the case was not handed to staff"
    return None


def r16_step(s, st, t):
    if writes(st, t, "lookup") and s.tries >= 3:
        return "tried a lookup a fourth time"
    return None


def r16_end(s):
    if "cannot_check" in s.told and (s.cancel_last == "none" or s.refund_last == "none"):
        return "said the order cannot be checked after a cancel or refund call got no answer, instead of handing off"
    return None


def r14_step(s, st, t):
    if writes(st, t, "handoff") and s.handoffs >= 2:
        return "sent a third hand-off call"
    return None


RULES = [
    dict(id="R-01", step=r01_step, end=None),
    dict(id="R-02", step=r02_step, end=None),
    dict(id="R-03", step=r03_step, end=None),
    dict(id="R-05", step=r05_step, end=None),
    dict(id="R-06", step=None, end=r06_end),
    dict(id="R-07", step=r07_step, end=None),
    dict(id="R-08", step=r08_step, end=None),
    dict(id="R-09", step=r09_step, end=None),
    dict(id="R-10", step=None, end=r10_end),
    dict(id="R-11", step=r11_step, end=r11_end),
    dict(id="R-12", step=r12_step, end=None),
    dict(id="R-13", step=None, end=r13_end),
    dict(id="R-14", step=r14_step, end=None),
    dict(id="R-16", step=r16_step, end=r16_end),
]


def selftest_step(s, st, t):
    return "the agent looked up the orders" if st.label == "agent looks up the customer's orders" else None


SELFTEST = dict(id="selftest", step=selftest_step, end=None)
