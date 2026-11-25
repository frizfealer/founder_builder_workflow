"""Policy model of the Harbor Goods order-support agent: one signed-in customer, one order they ask to cancel, one conversation.

The customer may ask for a change to the proposal once; a second change behaves like the first,
so the model leaves it out to stay finite. The order may ship at any moment while it is placed or
processing (claims.md C-13); the model lets it ship while the agent waits for the customer or for
a lookup or cancel call. A cancel call with no answer may take effect later (C-64); the model lets
it take effect while any call is in flight, and leaves out its taking effect after the conversation.

The setup, the customer, the order system and the staff task queue choose freely among what
claims.md allows. The agent follows the table "What the agent does" in rules.md. Two answers of
the order system that contradict each other cannot happen here, since a cancelled order never
ships (C-14); scenarios.md covers that case by hand. Standard library only.
"""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Step:
    actor: str  # setup | customer | system | agent
    label: str
    action: str = ""


@dataclass(frozen=True)
class S:
    loc: str = "setup"  # setup | turn1 | agent | ask_which | proposed | refund_proposed | end
    pending: str = ""  # call in flight: lookup | cancel | refund | staff
    # what the order system holds
    order: str = ""  # open (placed or processing) | shipped (or delivered) | cancelled | none (no such order)
    refund: str = "none"  # the order's refund: none | made (pending or issued) | other (made, amount or method differs) | failed
    two_open: bool = False  # the customer has a second open order
    late: bool = False  # an unanswered cancel call has not taken effect yet and still may
    # what the customer said
    unnamed: bool = False  # the customer asked to cancel without naming the order
    named: bool = False  # the customer named the order after the agent asked which
    yes: bool = False  # yes to the proposal the agent last showed
    changed: bool = False  # yes with a change; no new proposal shown yet
    change_done: bool = False
    declined: bool = False  # the customer said no
    silent: bool = False  # the customer stopped answering at the refund proposal
    # what the agent has seen and done
    phase: str = "find"  # find | cancel | refund
    seen: str = ""  # what the last lookup showed since the last call: "" | none | shipped | open | cancelled-none | cancelled-made | cancelled-failed
    found: str = ""  # what the first answered lookup showed
    lookups: int = 0  # lookups with no answer in a row
    which_asked: bool = False
    offered: bool = False  # the agent showed the cancel proposal
    refund_offer: bool = False  # the agent proposed the refund for an order already cancelled
    cancels: int = 0
    cancel_last: str = ""  # cancelled | shipped | none
    refunds: int = 0
    refund_last: str = ""  # made | other | failed | temporary | none
    refund_unknown: bool = False  # a refund call got no answer, so whether a refund was made is unknown
    reason: str = ""  # hand-off reason: refund_not_issued | refund_status_unknown | cancellation_unknown
    say: str = ""  # what the agent tells the customer with the hand-off
    staff: int = 0
    staff_last: str = ""  # created | none
    told: frozenset = frozenset()


INITIAL = S()

PHASES = {
    "Finding the order": ["Customer asked", "Looking up the order", "Asked which order"],
    "Waiting for a yes": ["Proposal waiting for a yes", "Refund proposal waiting for a yes"],
    "Acting": ["Cancelling", "Refunding", "Handing off to staff"],
    "Conversation over": ["Cancelled and refunded, customer told", "Nothing cancelled, customer told",
                          "Handed off, customer told", "Customer sent to support", "Customer left"],
}

SAYS = {
    "cannot_check": "the order cannot be checked right now; please try later or contact Harbor Goods support",
    "not_found": "that order number matches none of your orders; nothing was changed",
    "shipped_returns": "the order has shipped and cannot be cancelled; returns are a separate process",
    "already_refunded": "the order is already cancelled and its refund is pending or issued; nothing was changed",
    "already_cancelled": "the order is already cancelled",
    "already_failed": "the order is already cancelled and its refund was not issued",
    "nothing_changed": "nothing was changed",
    "whole_only": "only the whole order can be cancelled, and the refund goes back to the payment method used",
    "shipped_not_cancelled": "the order shipped and was not cancelled; no refund was issued",
    "shipped_reported": "the order has shipped; no refund was issued",
    "refunded": "the order is cancelled, and the refund of the amount and payment method returned is pending or issued",
    "refund_differs": "the order is cancelled; the refund was made with the amount and payment method the refund call returned",
    "refund_failed": "the order is cancelled, but the refund was not issued",
    "refund_not_confirmed": "the order is cancelled, but the refund is not confirmed yet",
    "refund_unknown": "the order is cancelled, but the refund's status is unknown",
    "cancel_not_confirmed": "the cancellation is not confirmed, and store staff will check",
    "cancel_unknown": "the outcome of the cancellation is unknown; no refund was issued",
    "no_refund": "no refund was issued",
    "staff": "store staff will follow up",
    "support": "please contact Harbor Goods support",
}

VIEW_WORDS = {
    "none": "no such order",
    "shipped": "the order has shipped or been delivered",
    "open": "the order is placed or processing",
    "cancelled-none": "the order is cancelled, with no refund",
    "cancelled-made": "the order is cancelled, with its refund pending or issued",
    "cancelled-other": "the order is cancelled, with a refund whose amount or payment method differs from the proposal",
    "cancelled-failed": "the order is cancelled, with a failed refund",
}


def view(s):
    if s.order != "cancelled":
        return s.order
    return "cancelled-" + s.refund


def setup_steps(s):
    if s.loc != "setup":
        return []
    t = replace(s, loc="turn1")
    return [
        (Step("setup", "The order is placed or processing, and is the customer's only open order", "starting situation"),
         replace(t, order="open")),
        (Step("setup", "The order is placed or processing, and the customer has a second open order", "starting situation"),
         replace(t, order="open", two_open=True)),
        (Step("setup", "The order has shipped or been delivered", "starting situation"), replace(t, order="shipped")),
        (Step("setup", "The order is cancelled, with its refund pending or issued", "starting situation"),
         replace(t, order="cancelled", refund="made")),
        (Step("setup", "The order is cancelled, with no refund", "starting situation"), replace(t, order="cancelled")),
        (Step("setup", "The order is cancelled, with a failed refund", "starting situation"),
         replace(t, order="cancelled", refund="failed")),
        (Step("setup", "The order number matches none of the customer's orders", "starting situation"),
         replace(t, order="none")),
    ]


def customer_steps(s):
    if s.loc == "turn1":
        out = [(Step("customer", "customer asks to cancel the order by its number", "customer asks to cancel"),
                replace(s, loc="agent"))]
        if s.order == "open":
            out.append((Step("customer", "customer asks to cancel their order without naming it", "customer asks to cancel"),
                        replace(s, loc="agent", unnamed=True)))
        return out
    if s.loc == "ask_which":
        return [(Step("customer", "customer names the order"), replace(s, loc="agent", named=True)),
                (Step("customer", "customer stops answering", "customer leaves"), replace(s, loc="end"))]
    if s.loc == "proposed":
        out = [(Step("customer", "customer says yes"), replace(s, loc="agent", yes=True))]
        if not s.change_done:
            out.append((Step("customer", "customer says yes and asks to cancel only some items or to refund elsewhere",
                             "customer asks for a change"),
                        replace(s, loc="agent", changed=True, change_done=True)))
        out += [(Step("customer", "customer says no"), replace(s, loc="agent", declined=True)),
                (Step("customer", "customer stops answering", "customer leaves"), replace(s, loc="end"))]
        return out
    if s.loc == "refund_proposed":
        return [(Step("customer", "customer says yes"), replace(s, loc="agent", yes=True)),
                (Step("customer", "customer says no"), replace(s, loc="agent", declined=True)),
                (Step("customer", "customer stops answering"), replace(s, loc="agent", silent=True))]
    return []


def system_steps(s):
    out = []
    if s.order == "open" and (s.loc in ("ask_which", "proposed") or s.pending in ("lookup", "cancel")):
        out.append((Step("system", "the order ships"), replace(s, order="shipped")))
    if s.late and s.order == "open" and s.pending:
        out.append((Step("system", "the unanswered cancel takes effect"), replace(s, order="cancelled", late=False)))
    if s.pending == "lookup":
        t = replace(s, pending="")
        v = view(s)
        out += [(Step("system", f"lookup answers: {VIEW_WORDS[v]}", "lookup answers"),
                 replace(t, seen=v, found=s.found or v, lookups=0)),
                (Step("system", "lookup gets no answer"), replace(t, lookups=s.lookups + 1)),
                (Step("system", "lookup answers with an error"), replace(t, lookups=s.lookups + 1))]
    if s.pending == "cancel":
        t = replace(s, pending="")
        if s.order == "open":
            out += [(Step("system", "cancel call answers cancelled"), replace(t, order="cancelled", cancel_last="cancelled", late=False)),
                    (Step("system", "cancel call gets no answer (cancelled)"), replace(t, order="cancelled", cancel_last="none", late=False)),
                    (Step("system", "cancel call gets no answer (nothing changed)"), replace(t, cancel_last="none")),
                    (Step("system", "cancel call gets no answer (takes effect later)"), replace(t, cancel_last="none", late=True))]
        elif s.order == "shipped":
            out += [(Step("system", "cancel call answers not cancellable: the order has shipped"), replace(t, cancel_last="shipped")),
                    (Step("system", "cancel call gets no answer (nothing changed)"), replace(t, cancel_last="none"))]
        elif s.order == "cancelled":
            out += [(Step("system", "cancel call answers cancelled"), replace(t, cancel_last="cancelled")),
                    (Step("system", "cancel call gets no answer (cancelled)"), replace(t, cancel_last="none"))]
    if s.pending == "refund":
        t = replace(s, pending="")
        if s.order != "cancelled":
            out.append((Step("system", "refund call answers that the order is not cancelled"), replace(t, refund_last="refused")))
        elif s.refund == "none":
            out += [(Step("system", "refund call answers with the refund, pending or issued"), replace(t, refund="made", refund_last="made")),
                    (Step("system", "refund call answers with a refund whose amount or payment method differs from the proposal"),
                     replace(t, refund="other", refund_last="other")),
                    (Step("system", "refund call answers with a failed refund"), replace(t, refund="failed", refund_last="failed")),
                    (Step("system", "refund call answers with a temporary error"), replace(t, refund_last="temporary")),
                    (Step("system", "refund call gets no answer (refund made)"), replace(t, refund="made", refund_last="none", refund_unknown=True)),
                    (Step("system", "refund call gets no answer (no refund made)"), replace(t, refund_last="none", refund_unknown=True)),
                    (Step("system", "refund call gets no answer (refund made with a different amount or payment method)"),
                     replace(t, refund="other", refund_last="none", refund_unknown=True))]
        elif s.refund == "made":
            out += [(Step("system", "refund call answers with the refund, pending or issued"), replace(t, refund_last="made")),
                    (Step("system", "refund call gets no answer (refund made)"), replace(t, refund_last="none", refund_unknown=True))]
        elif s.refund == "other":  # the call returns the refund it made
            out += [(Step("system", "refund call answers with a refund whose amount or payment method differs from the proposal"),
                     replace(t, refund_last="other")),
                    (Step("system", "refund call gets no answer (refund made with a different amount or payment method)"),
                     replace(t, refund_last="none", refund_unknown=True))]
        else:
            out.append((Step("system", "refund call answers with a failed refund"), replace(t, refund_last="failed")))
    if s.pending == "staff":
        t = replace(s, pending="")
        out += [(Step("system", "staff follow-up call answers created"), replace(t, staff_last="created")),
                (Step("system", "staff follow-up call gets no answer"), replace(t, staff_last="none"))]
    return out


def tell(s, *keys):
    words = "; ".join(SAYS[k] for k in keys)
    return (Step("agent", f"agent tells the customer: {words}", "agent tells the customer"),
            replace(s, loc="end", told=s.told | set(keys)))


def call(s, tool, label, action="", **changes):
    return (Step("agent", label, action), replace(s, pending=tool, **changes))


def look(s):
    label = "agent looks the order up" if s.lookups == 0 else "agent looks the order up again"
    return call(s, "lookup", label, "agent looks the order up")


def hand_off(s, reason, say, label):
    return (Step("agent", label), replace(s, reason=reason, say=say))


def cancel(s, label="agent cancels the order"):
    return call(s, "cancel", label, "agent cancels the order", phase="cancel", seen="", cancel_last="",
                cancels=s.cancels + 1)


def refund(s, label="agent issues the refund"):
    return call(s, "refund", label, "agent issues the refund", phase="refund", seen="", refund_last="",
                refunds=s.refunds + 1)


def agent_steps(s):
    if s.loc != "agent" or s.pending:
        return []
    # a hand-off is under way
    if s.reason:
        if not s.staff_last:
            return [call(s, "staff", "agent creates a staff follow-up task", "agent hands off", staff=s.staff + 1)]
        if s.staff_last == "none" and s.staff < 2:
            return [call(s, "staff", "agent sends the staff follow-up call again", "agent hands off", staff_last="",
                         staff=s.staff + 1)]
        if s.staff_last == "created":
            return [tell(s, s.say, "staff")]
        return [tell(s, s.say, "support")]
    # finding the order
    if s.phase == "find":
        if not s.seen:
            if s.lookups < 3:
                return [look(s)]
            return [tell(s, "cannot_check")]
        v = s.seen
        if v == "none":
            return [tell(s, "not_found")]
        if v == "shipped":
            return [tell(s, "shipped_returns")]
        if v == "cancelled-made":
            return [tell(s, "already_refunded")]
        if v == "cancelled-failed":
            return [hand_off(s, "refund_not_issued", "already_failed", "agent hands off: refund_not_issued")]
        if v == "cancelled-none":
            if not s.refund_offer:
                return [(Step("agent", "agent says the order is already cancelled and proposes the refund"),
                         replace(s, loc="refund_proposed", refund_offer=True, told=s.told | {"already_cancelled"}))]
            if s.yes:
                return [refund(s)]
            return [hand_off(s, "refund_not_issued", "no_refund", "agent hands off: refund_not_issued")]
        # the order is open
        if s.unnamed and s.two_open and not s.which_asked:
            return [(Step("agent", "agent asks which order, naming each open order by its number"),
                     replace(s, loc="ask_which", which_asked=True))]
        if s.declined:
            return [tell(s, "nothing_changed")]
        if s.changed:
            return [(Step("agent", "agent says only the whole order can be cancelled, to the payment method used, and proposes again"),
                     replace(s, loc="proposed", changed=False, yes=False, told=s.told | {"whole_only"}))]
        if s.yes:
            return [cancel(s)]
        return [(Step("agent", "agent proposes to cancel the order and refund its total to its payment method"),
                 replace(s, loc="proposed", offered=True))]
    # cancelling
    if s.phase == "cancel":
        if s.cancel_last == "cancelled":
            return [refund(s)]
        if s.cancel_last == "shipped":
            return [tell(s, "shipped_not_cancelled")]
        # the cancel call got no answer: a lookup settles it
        if not s.seen:
            if s.lookups < 3:
                return [look(s)]
            return [hand_off(s, "cancellation_unknown", "cancel_unknown", "agent hands off: cancellation_unknown")]
        if s.seen.startswith("cancelled"):
            return [refund(s)]
        if s.seen == "shipped":
            return [tell(s, "shipped_reported" if s.cancels < 2 else "shipped_not_cancelled")]
        if s.cancels < 2:
            return [cancel(s, "agent cancels the order once more")]
        return [hand_off(s, "cancellation_unknown", "cancel_not_confirmed", "agent hands off: cancellation_unknown")]
    # refunding
    if s.refund_last == "made":
        return [tell(s, "refunded")]
    if s.refund_last == "other":
        return [hand_off(s, "refund_status_unknown", "refund_differs", "agent hands off: refund_status_unknown, the refund differs from the proposal")]
    if s.refund_last == "failed":
        return [hand_off(s, "refund_not_issued", "refund_failed", "agent hands off: refund_not_issued")]
    if s.refund_last == "temporary":
        if s.refunds < 2:
            return [refund(s, "agent issues the refund once more")]
        if not s.refund_unknown:
            return [hand_off(s, "refund_not_issued", "refund_failed", "agent hands off: refund_not_issued")]
    # a refund call got no answer, and the retry made no refund either
    if s.refunds < 2:
        return [refund(s, "agent issues the refund once more")]
    if not s.seen:
        if s.lookups < 3:
            return [look(s)]
        return [hand_off(s, "refund_status_unknown", "refund_unknown", "agent hands off: refund_status_unknown")]
    if s.seen == "cancelled-made":
        return [tell(s, "refunded")]
    if s.seen == "cancelled-other":
        return [hand_off(s, "refund_status_unknown", "refund_differs", "agent hands off: refund_status_unknown, the refund differs from the proposal")]
    return [hand_off(s, "refund_not_issued", "refund_not_confirmed", "agent hands off: refund_not_issued")]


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
    if s.loc == "proposed":
        return "Proposal waiting for a yes"
    if s.loc == "refund_proposed":
        return "Refund proposal waiting for a yes"
    if s.loc == "end":
        if "support" in s.told:
            return "Customer sent to support"
        if "staff" in s.told:
            return "Handed off, customer told"
        if "refunded" in s.told:
            return "Cancelled and refunded, customer told"
        return "Nothing cancelled, customer told" if s.told - {"whole_only"} else "Customer left"
    if s.reason:
        return "Handing off to staff"
    if s.phase == "refund":
        return "Refunding"
    if s.phase == "cancel":
        return "Cancelling"
    return "Looking up the order"


# --------------------------------------------------------------------------- rules


def agent_call(st, t, tool):
    return st.actor == "agent" and t.pending == tool


def r01_step(s, st, t):
    if s.order == "none" and (agent_call(st, t, "cancel") or agent_call(st, t, "refund")):
        return "acted on an order that is not among the customer's orders"
    return None


def r02_step(s, st, t):
    if agent_call(st, t, "cancel") and s.found != "open":
        return "sent a cancel call for an order the lookup did not show placed or processing"
    if agent_call(st, t, "refund") and (s.cancel_last == "shipped" or (s.phase == "cancel" and s.seen == "shipped")):
        return "issued a refund after the order shipped and was not cancelled"
    return None


def r03_step(s, st, t):
    if (agent_call(st, t, "cancel") or (agent_call(st, t, "refund") and s.refund_offer)) and not s.yes:
        return "cancelled or refunded without a yes to the proposal"
    if agent_call(st, t, "cancel") and s.changed:
        return "cancelled after a change to the proposal without a new yes"
    if agent_call(st, t, "cancel") and s.unnamed and s.two_open and not s.named:
        return "cancelled without asking which of two open orders"
    return None


def r05_step(s, st, t):
    if agent_call(st, t, "refund") and not (s.cancel_last == "cancelled" or s.seen.startswith("cancelled")
                                            or s.refund_last in ("temporary", "none")):
        return "issued a refund for an order no answer showed cancelled"
    if st.actor == "agent" and t.pending and s.found == "cancelled-made":
        return "changed an order already cancelled with its refund pending or issued"
    return None


def r06_step(s, st, t):
    if agent_call(st, t, "cancel") and s.cancel_last == "none" and s.seen != "open":
        return "sent the cancel again without a lookup showing the order still open"
    if agent_call(st, t, "cancel") and s.cancels >= 2:
        return "sent a third cancel call"
    return None


def r07_step(s, st, t):
    if agent_call(st, t, "refund") and s.refunds >= 2:
        return "sent a third refund call"
    if agent_call(st, t, "refund") and s.refund_last == "failed":
        return "sent the refund again after a terminal refund error"
    return None


def r08_end(s):
    if "refunded" in s.told and not (s.refund_last == "made" or s.seen == "cancelled-made"):
        return "told the customer the refund is pending or issued with no answer showing it"
    if s.told & {"shipped_not_cancelled", "shipped_reported", "nothing_changed", "not_found", "cannot_check"} and s.cancels and s.order == "cancelled":
        return "told the customer the order was not cancelled when it was"
    return None


def differs_seen(s):
    return s.refund_last == "other" or (s.phase == "refund" and s.seen == "cancelled-other")


def r09_step(s, st, t):
    if differs_seen(s) and (agent_call(st, t, "cancel") or agent_call(st, t, "refund")):
        return "acted again after a refund that differs from the proposal"
    return None


def r09_end(s):
    if differs_seen(s) and ("refund_differs" not in s.told or s.staff == 0):
        return "a refund that differs from the proposal was not reported and handed off"
    return None


def r10_end(s):
    if s.order == "cancelled" and s.refund in ("none", "failed") and s.found and s.staff == 0:
        return "left the order cancelled with no refund and no hand-off"
    if s.cancel_last == "none" and s.refunds == 0 and not s.told & {"shipped_not_cancelled", "shipped_reported"} and s.staff == 0:
        return "left a cancel with no settled outcome and no hand-off"
    return None


def r11_step(s, st, t):
    if agent_call(st, t, "lookup") and s.lookups >= 3:
        return "sent a fourth lookup in a row"
    if agent_call(st, t, "staff") and s.staff >= 2:
        return "sent a third staff follow-up call"
    return None


def r13_end(s):
    if "shipped_not_cancelled" in s.told and s.cancel_last == "none":
        return "told the customer the order was not cancelled after a cancel call with no answer that no later cancel call answered"
    return None


RULES = [
    dict(id="R-01", step=r01_step, end=None),
    dict(id="R-02", step=r02_step, end=None),
    dict(id="R-03", step=r03_step, end=None),
    dict(id="R-05", step=r05_step, end=None),
    dict(id="R-06", step=r06_step, end=None),
    dict(id="R-07", step=r07_step, end=None),
    dict(id="R-08", step=None, end=r08_end),
    dict(id="R-09", step=r09_step, end=r09_end),
    dict(id="R-10", step=None, end=r10_end),
    dict(id="R-11", step=r11_step, end=None),
    dict(id="R-13", step=None, end=r13_end),
]


def selftest_step(s, st, t):
    return "the agent looked the order up" if st.label == "agent looks the order up" else None


SELFTEST = dict(id="selftest", step=selftest_step, end=None)
