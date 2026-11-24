"""Policy model of the Harbor Goods order-support agent: one signed-in customer, one cancel request, one conversation.

The setup fixes the order the customer means: open (placed or processing), shipped or delivered,
or cancelled with no refund, a pending or issued refund, or a failed refund; or that the customer
has no orders at all, and then the customer says "cancel my order" (R-04, D-24). While an order is
open it can ship at any moment, and a cancel call that timed out can take effect at any moment;
both are system steps. The customer may change the proposal once; the order then named is
modeled in the same situation as the first, since a second change behaves like the first.
One run is one order, and the chart's "This order finished" group means that order is finished: a customer who asks about another order after one is finished starts a new run.
A customer may also name two orders in one message; the run follows the one they say to handle first, and once it is
finished the agent asks whether to go on with the other. A customer may name another order while a refund-only proposal
waits, or an order that is not open while any proposal waits; the agent hands off the order it leaves behind when money
is owed on it. In these cases the run ends with the agent looking the other order up: that order starts a new run from
its lookup. When the customer named two orders and names another order while the first one's proposal waits, the other
of the two goes with the order now named: that run is in the situation of the first of two named orders.
"Pending or issued" is one value of a refund here: the rules treat the two alike.

The setup, the customer and the outside systems choose freely among what claims.md allows. The
agent follows the table "What the agent does" in rules.md. Standard library only.
"""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Step:
    actor: str  # setup | customer | system | agent
    label: str
    action: str = ""


@dataclass(frozen=True)
class S:
    loc: str = "setup"  # setup | turn1 | agent | ask_which | scope_told | proposed | ask_other | end
    # the world
    status: str = "open"  # open (placed or processing) | shipped (or delivered) | cancelled | none (no orders)
    refund: str = "none"  # none | made (pending or issued) | failed
    refunds: int = 0  # refunds made for this order
    amount_ok: bool = True  # the refund made is for the amount the customer confirmed
    late: bool = False  # a cancel call that timed out may still take effect
    start: str = ""  # the setup step, for rules about the starting order
    # what the customer said
    # named | unnamed | unnamed_open_one | unnamed_open_only | unnamed_none | unnamed_one | no_orders | notmine | partial
    # | elsewhere | two
    asked: str = ""
    named: bool = False  # the customer named which order, or the agent named the customer's only order or only open order
    proposal: str = ""  # "" | cancel (cancel and refund) | refund (refund only)
    yes: bool = False
    changed: bool = False
    change_done: bool = False
    withdrawn: bool = False
    left: bool = False  # the customer stopped answering at a refund-only proposal; the agent still hands off
    # another order: "" | waiting (named in the same message as this one) | ask (this one is finished, the agent asks
    # about the other) | asked (the customer's turn) | yes (the customer said yes) | switch (named while a refund-only
    # proposal waits: this order is handed off first) | go (the agent turns to it) | next (it starts a new run)
    other: str = ""
    pair_carried: bool = False  # the other of two orders named in one message goes with the order now named
    # what the agent has seen and done
    pending: str = ""  # call in flight: lookup | cancel | refund | followup
    look_for: str = ""  # why the agent looks up: first | cancel | refund
    tries: int = 0
    look: str = ""  # "" | ok | fail
    seen_status: str = ""
    seen_refund: str = ""
    seen_amount_ok: bool = True
    cancel_calls: int = 0
    cancel_last: str = ""  # "" | cancelled | refused | timeout
    refund_calls: int = 0
    refund_last: str = ""  # "" | made | differs | failed | transient | timeout | not_cancelled
    refund_timed_out: bool = False
    handoff: str = ""  # the message kind of a hand-off to staff
    fu_calls: int = 0
    fu_last: str = ""  # "" | created | timeout
    told: frozenset = frozenset()


INITIAL = S()

PHASES = {
    "Before the yes": ["Customer asked", "Looking up the orders", "Asked which order", "Told what can be cancelled",
                       "Proposal waiting for yes"],
    "After the yes": ["Cancelling", "Refunding", "Handing to staff"],
    "This order finished": ["Refunded, customer told", "Nothing changed, customer told", "Handed to staff, customer told",
                          "Sent to Harbor Goods support", "Customer left", "Asked about the other order",
                          "Turned to the other order"],
}

SAYS = {
    "not_found": "none of your orders has that number; nothing was changed",
    "no_orders": "there are no orders on your account; nothing was changed",
    "shipped": "the order has shipped or been delivered, so it cannot be cancelled; returns are a separate process",
    "already": "the order is already cancelled and has a refund, with its amount, the payment method it went to and "
               "its status; nothing was changed",
    "whole_only": "only the whole order can be cancelled",
    "same_method": "the refund can go only to the payment method the order was paid with",
    "cannot_check": "the order cannot be checked right now; nothing was changed; please try later or contact "
                    "Harbor Goods support",
    "nothing": "nothing was cancelled or refunded",
    "shipped_not_cancelled": "the order has shipped and was not cancelled; no refund was made",
    "done": "the order is cancelled and refunded: the amount, the payment method it went to and the refund's "
            "status; nothing is promised about when the money arrives",
    # hand-offs
    "not_issued": "the order is cancelled, but the refund was not issued",
    "prior_failed": "the order is already cancelled, but its refund failed",
    "not_confirmed": "the order is cancelled, but the refund is not confirmed yet",
    "status_unknown": "the order is cancelled, but the refund's status is not known",
    "cancel_unknown": "the cancellation is not confirmed",
    "cancel_outcome_unknown": "it is not known whether the order was cancelled; no refund was made",
    "declined": "no refund was issued",
    "amount_differs": "the order is cancelled and a refund was made, but for an amount different from the one you "
                      "confirmed: the amount the order system gave",
    "staff": "store staff will check",
    "follow_up": "store staff will follow up",
    "support": "please contact Harbor Goods support",
}

REASON = {"not_issued": "refund not issued", "prior_failed": "refund not issued", "not_confirmed": "refund not issued",
          "status_unknown": "refund status unknown", "cancel_unknown": "cancellation unknown",
          "cancel_outcome_unknown": "cancellation unknown", "amount_differs": "refund not issued",
          "declined": "refund not issued"}

STATUS_WORDS = {("open", "none"): "open, with no refund", ("shipped", "none"): "shipped or delivered",
                ("cancelled", "none"): "cancelled, with no refund", ("cancelled", "made"): "cancelled, with a pending or issued refund",
                ("cancelled", "failed"): "cancelled, with a failed refund"}

ONE_OPEN = ("unnamed_open_one", "unnamed_open_only")  # "cancel my order" from a customer with exactly one open order


def setup_steps(s):
    if s.loc != "setup":
        return []
    out = []
    for status, refund, label in [("open", "none", "The order is placed or processing"),
                                  ("shipped", "none", "The order has shipped or been delivered"),
                                  ("cancelled", "none", "The order is cancelled, with no refund"),
                                  ("cancelled", "made", "The order is cancelled, with a pending or issued refund"),
                                  ("cancelled", "failed", "The order is cancelled, with a failed refund"),
                                  ("none", "none", "The customer has no orders")]:
        out.append((Step("setup", label, "starting situation"),
                    replace(s, loc="turn1", status=status, refund=refund, refunds=int(refund == "made"), start=label)))
    return out


def customer_steps(s):
    if s.loc == "turn1":
        if s.status == "none":  # with no orders there is nothing to name; the customer says "cancel my order"
            return [(Step("customer", "customer says \"cancel my order\" and has no orders", "customer asks to cancel"),
                     replace(s, loc="agent", asked="no_orders", look_for="first"))]
        asks = [("named", "customer asks to cancel an order, naming it"),
                ("partial", "customer asks to cancel only some items of an order"),
                ("elsewhere", "customer asks to cancel an order and have the refund sent elsewhere")]
        if s.status == "open":
            # with exactly one open order the run's order is that one, with other orders that are not open or none (D-25)
            asks += [("unnamed", "customer says \"cancel my order\" and has more than one open order"),
                     ("unnamed_open_one",
                      "customer says \"cancel my order\", has exactly one open order and has other orders besides"),
                     ("unnamed_open_only", "customer says \"cancel my order\", has exactly one open order and no other orders"),
                     ("notmine", "customer names an order number that is not among their orders")]
        else:
            asks += [("unnamed_none", "customer says \"cancel my order\", has no open order and has two or more orders"),
                     ("unnamed_one", "customer says \"cancel my order\", has no open order and has exactly one order")]
        asks += [("two", "customer asks to cancel two orders in one message, naming both")]
        return [(Step("customer", label, "customer asks to cancel"),
                 replace(s, loc="agent", asked=a, look_for="first", other="waiting" if a == "two" else ""))
                for a, label in asks]
    if s.loc == "ask_which":
        which = {"unnamed": "customer names one of the open orders",
                 "two": "customer names the order to handle first"}.get(s.asked, "customer names the order they mean")
        return [(Step("customer", which), replace(s, loc="agent", named=True)),
                (Step("customer", "customer stops answering", "customer leaves"), replace(s, loc="end"))]
    if s.loc == "ask_other":
        return [(Step("customer", "customer says yes to going on with the other order"),
                 replace(s, loc="agent", other="yes")),
                (Step("customer", "customer says no to going on with the other order"), replace(s, loc="end")),
                (Step("customer", "customer stops answering", "customer leaves"), replace(s, loc="end"))]
    if s.loc == "scope_told":
        return [(Step("customer", "customer asks to cancel the whole order, refunded to its payment method"),
                 replace(s, loc="agent", asked="named")),
                (Step("customer", "customer stops answering", "customer leaves"), replace(s, loc="end"))]
    if s.loc == "proposed":
        out = [(Step("customer", "customer says yes"), replace(s, loc="agent", yes=True))]
        # a customer with exactly one open order has no other open order to name, and with no other orders, none at all
        other_open = s.asked not in ONE_OPEN
        other_not_open = s.asked != "unnamed_open_only"
        if not s.change_done and s.proposal == "cancel" and other_open:
            out.append((Step("customer", "customer says yes and names another open order instead",
                             "customer changes the proposal"),
                        replace(s, loc="agent", changed=True, change_done=True)))
            out.append((Step("customer", "customer names another open order without saying yes",
                             "customer changes the proposal"),
                        replace(s, loc="agent", changed=True, change_done=True)))
        # the order now named starts a new run; at a refund-only proposal the order left behind is cancelled with no
        # refund, so money is owed on it and the agent hands it off first (D-19, R-13). The other of two orders named
        # in one message still waits: it goes with the order now named into its run (R-04)
        carried = s.other == "waiting"
        if s.proposal == "refund" and other_open:
            out.append((Step("customer", "customer names another open order without saying yes",
                             "customer names another order"),
                        replace(s, loc="agent", other="switch", pair_carried=carried)))
        if other_not_open:
            out.append((Step("customer", "customer names another order that is not open, without saying yes",
                             "customer names another order"),
                        replace(s, loc="agent", other="switch" if s.proposal == "refund" else "go",
                                pair_carried=carried)))
        # D-19: money is owed on a refund-only proposal, so the agent still has a turn when the customer leaves
        leave = replace(s, loc="agent", left=True) if s.proposal == "refund" else replace(s, loc="end")
        out += [(Step("customer", "customer says no", "customer withdraws"), replace(s, loc="agent", withdrawn=True)),
                (Step("customer", "customer stops answering", "customer leaves"), leave)]
        return out
    return []


def world_steps(s):
    """Steps no call causes: an open order ships, or a cancel call that timed out takes effect."""
    # once the agent has turned from this order to the other one, nothing more about this order matters to the run
    if s.loc in ("setup", "turn1", "end", "ask_other") or s.other in ("ask", "yes", "go") or s.pending \
            or s.status != "open":
        return []
    out = [(Step("system", "the order ships"), replace(s, status="shipped", late=False))]
    if s.late:
        out.append((Step("system", "the cancel call that timed out takes effect"),
                    replace(s, status="cancelled", late=False)))
    return out


def system_steps(s):
    if s.pending == "lookup":
        t = replace(s, pending="")
        if s.status == "none":
            shows = "lookup shows the customer has no orders"
        else:
            words = STATUS_WORDS[(s.status, s.refund if s.status == "cancelled" else "none")]
            if s.refund == "made" and not s.amount_ok:
                words = "cancelled, with a refund for an amount different from the one confirmed"
            shows = f"lookup shows the order {words}"
        return [(Step("system", shows),
                 replace(t, look="ok", seen_status=s.status, seen_refund=s.refund, seen_amount_ok=s.amount_ok)),
                (Step("system", "lookup times out"), replace(t, look="fail")),
                (Step("system", "lookup returns an error"), replace(t, look="fail"))]
    if s.pending == "cancel":
        t = replace(s, pending="")
        if s.status == "open":
            return [(Step("system", "cancel call answers cancelled"),
                     replace(t, status="cancelled", cancel_last="cancelled", late=False)),
                    (Step("system", "cancel call answers the order cannot be cancelled (it shipped during the call)"),
                     replace(t, status="shipped", cancel_last="refused", late=False)),
                    (Step("system", "cancel call times out (cancelled)"),
                     replace(t, status="cancelled", cancel_last="timeout", late=False)),
                    (Step("system", "cancel call times out (nothing changed yet)"),
                     replace(t, cancel_last="timeout", late=True))]
        if s.status == "shipped":
            return [(Step("system", "cancel call answers the order cannot be cancelled"),
                     replace(t, cancel_last="refused")),
                    (Step("system", "cancel call times out (nothing changed)"), replace(t, cancel_last="timeout"))]
        return [(Step("system", "cancel call answers cancelled"), replace(t, cancel_last="cancelled")),
                (Step("system", "cancel call times out (cancelled)"), replace(t, cancel_last="timeout"))]
    if s.pending == "refund":
        t = replace(s, pending="")
        if s.status != "cancelled":  # C-76: a refund call for an order that is not cancelled is refused
            return [(Step("system", "refund call answers the order is not cancelled (no refund made)"),
                     replace(t, refund_last="not_cancelled")),
                    (Step("system", "refund call times out (no refund made)"),
                     replace(t, refund_last="timeout", refund_timed_out=True))]
        if s.refund == "made":  # C-61: a refund call for an order with a refund answers that refund
            if not s.amount_ok:
                return [(Step("system", "refund call answers a refund for an amount different from the one confirmed"),
                         replace(t, refund_last="differs")),
                        (Step("system", "refund call times out (refund made for a different amount)"),
                         replace(t, refund_last="timeout", refund_timed_out=True))]
            return [(Step("system", "refund call answers the refund, pending or issued"), replace(t, refund_last="made")),
                    (Step("system", "refund call times out (refund made)"),
                     replace(t, refund_last="timeout", refund_timed_out=True))]
        if s.refund == "failed":
            return [(Step("system", "refund call answers the refund failed"), replace(t, refund_last="failed"))]
        return [(Step("system", "refund call answers the refund, pending or issued"),
                 replace(t, refund="made", refunds=s.refunds + 1, refund_last="made")),
                (Step("system", "refund call answers a refund for an amount different from the one confirmed"),
                 replace(t, refund="made", refunds=s.refunds + 1, refund_last="differs", amount_ok=False)),
                (Step("system", "refund call answers the refund failed"), replace(t, refund="failed", refund_last="failed")),
                (Step("system", "refund call returns a temporary error"), replace(t, refund_last="transient")),
                (Step("system", "refund call times out (refund made)"),
                 replace(t, refund="made", refunds=s.refunds + 1, refund_last="timeout", refund_timed_out=True)),
                (Step("system", "refund call times out (refund made for a different amount)"),
                 replace(t, refund="made", refunds=s.refunds + 1, refund_last="timeout", refund_timed_out=True,
                         amount_ok=False)),
                (Step("system", "refund call times out (no refund made)"),
                 replace(t, refund_last="timeout", refund_timed_out=True))]
    if s.pending == "followup":
        t = replace(s, pending="")
        return [(Step("system", "follow-up call answers the task was created"), replace(t, fu_last="created")),
                (Step("system", "follow-up call times out"), replace(t, fu_last="timeout")),
                (Step("system", "follow-up call returns an error"), replace(t, fu_last="timeout"))]
    return []


def tell(s, *keys, action="agent tells the customer what happened"):
    words = "; ".join(SAYS[k] for k in keys)
    # the order is finished; when the customer named another one, the agent goes on to it (R-04) unless they left.
    # Of two orders named in one message, the first is the one the customer picked: before that, the first lookup
    # failing finishes no order, and there is no other order to ask about
    if s.left or (s.asked == "two" and not s.named):
        goes_on = None
    else:
        goes_on = {"waiting": "ask", "switch": "go"}.get(s.other)
    return (Step("agent", f"agent tells the customer: {words}", action),
            replace(s, loc="agent" if goes_on else "end", other=goes_on or s.other, told=s.told | set(keys)))


def call(s, tool, label, action="", **changes):
    return (Step("agent", label, action), replace(s, pending=tool, **changes))


def hand_off(s, kind):
    return call(s, "followup", f"agent creates a follow-up task for store staff: {REASON[kind]}",
                "agent hands the case to staff", handoff=kind, fu_calls=1, fu_last="",
                look_for="", look="", tries=0)


def look_up(s, why, label):
    return call(s, "lookup", label, "agent looks the order up", look_for=why, look="", tries=1)


def propose(s, kind, label):
    return (Step("agent", label, "agent proposes"),
            replace(s, loc="proposed", proposal=kind, yes=False, changed=False, look_for="", look="", tries=0))


def refund_call(s, label="agent issues the refund"):
    return call(s, "refund", label, "agent issues the refund", refund_calls=s.refund_calls + 1, refund_last="",
                look_for="", look="", tries=0)


def after_lookup(s):
    """The agent's step once a lookup answered."""
    if s.look_for == "first":
        if s.asked == "notmine":
            return [tell(s, "not_found", action="agent tells the customer why nothing changes")]
        if s.seen_status == "none":  # D-24: no orders at all
            return [tell(s, "no_orders", action="agent tells the customer why nothing changes")]
        if s.asked in ONE_OPEN and s.seen_status == "open" and not s.named:  # D-25: one open order, no choice to ask about
            return [(Step("agent", "agent names the customer's only open order"), replace(s, named=True))]
        # one order and none open: no choice to ask about. An only open order that shipped before the lookup leaves no
        # open order, so the customer with other orders besides is asked which one they mean
        if s.asked in ("unnamed_one", "unnamed_open_only") and not s.named:
            return [(Step("agent", "agent names the customer's only order"), replace(s, named=True))]
        if s.asked.startswith("unnamed") and not s.named:
            return [(Step("agent", "agent asks which order to cancel"), replace(s, loc="ask_which"))]
        if s.asked == "two" and not s.named:
            return [(Step("agent", "agent asks which order to handle first"), replace(s, loc="ask_which"))]
        if s.seen_status == "shipped":
            return [tell(s, "shipped", action="agent tells the customer why nothing changes")]
        if s.seen_status == "cancelled":
            if s.seen_refund == "made":
                return [tell(s, "already", action="agent tells the customer why nothing changes")]
            if s.seen_refund == "failed":
                return [hand_off(s, "prior_failed")]
            return [propose(s, "refund", "agent says the order is already cancelled, proposes the refund of its total "
                                         "paid to its payment method, and asks for a yes")]
        if s.asked == "partial":
            return [(Step("agent", f"agent tells the customer: {SAYS['whole_only']}", "agent says what can be cancelled"),
                     replace(s, loc="scope_told", told=s.told | {"whole_only"}))]
        if s.asked == "elsewhere":
            return [(Step("agent", f"agent tells the customer: {SAYS['same_method']}", "agent says what can be cancelled"),
                     replace(s, loc="scope_told", told=s.told | {"same_method"}))]
        return [propose(s, "cancel", "agent proposes to cancel the order and refund its total paid to its payment "
                                     "method, and asks for a yes")]
    if s.look_for == "cancel":
        if s.seen_status == "cancelled":
            return [refund_call(s)]
        if s.seen_status == "shipped":
            return [tell(s, "shipped_not_cancelled", action="agent tells the customer why nothing changes")]
        if s.cancel_calls == 1:
            return [call(s, "cancel", "agent sends the cancel call once more", "agent cancels the order",
                         cancel_calls=2, cancel_last="", look_for="", look="", tries=0)]
        return [hand_off(s, "cancel_unknown")]
    if s.look_for == "refund":
        if s.seen_refund == "made" and s.seen_amount_ok:
            return [tell(s, "done")]
        if s.seen_refund == "made":
            return [hand_off(s, "amount_differs")]
        return [hand_off(s, "not_confirmed")]
    return []


def agent_steps(s):
    if s.loc != "agent" or s.pending:
        return []
    if s.other == "ask":  # D-23: the first of two orders named in one message is finished
        return [(Step("agent", "agent asks the customer whether to go on with the other order",
                      "agent asks about the other order"), replace(s, loc="ask_other", other="asked"))]
    if s.other in ("yes", "go"):  # the other order starts again from its lookup, in a new run
        return [(Step("agent", "agent looks the other order up", "agent turns to the other order"),
                 replace(s, loc="end", other="next"))]
    if s.handoff:
        if s.fu_last == "created":
            return [tell(s, s.handoff, "follow_up" if s.handoff == "declined" else "staff",
                         action="agent tells the customer staff will check")]
        if s.fu_last == "timeout" and s.fu_calls >= 2:
            return [tell(s, s.handoff, "support", action="agent sends the customer to Harbor Goods support")]
        return [call(s, "followup", "agent creates the follow-up task again", "agent hands the case to staff",
                     fu_calls=s.fu_calls + 1, fu_last="")]
    if (s.withdrawn or s.left or s.other == "switch") and s.proposal == "refund":
        return [hand_off(s, "declined")]
    if s.withdrawn:
        return [tell(s, "nothing", action="agent tells the customer why nothing changes")]
    if s.look_for:
        if s.look == "":
            return [call(s, "lookup", "agent looks the customer's orders up", "agent looks the order up", tries=1)]
        if s.look == "fail":
            if s.tries < 3:
                return [call(s, "lookup", "agent tries the lookup again", "agent looks the order up",
                             tries=s.tries + 1, look="")]
            if s.look_for == "first":
                return [tell(s, "cannot_check", action="agent tells the customer why nothing changes")]
            if s.look_for == "cancel":
                return [hand_off(s, "cancel_outcome_unknown")]
            return [hand_off(s, "status_unknown")]
        return after_lookup(s)
    if s.changed:
        return [propose(s, s.proposal, "agent makes the proposal for the order now named and asks for a yes")]
    if s.yes and s.cancel_calls == 0 and s.refund_calls == 0:
        if s.proposal == "cancel":
            return [call(s, "cancel", "agent cancels the order", "agent cancels the order", cancel_calls=1)]
        return [refund_call(s)]
    if s.refund_last == "made":
        return [tell(s, "done")]
    if s.refund_last == "differs":
        return [hand_off(s, "amount_differs")]
    if s.refund_last == "failed":
        return [hand_off(s, "not_issued")]
    if s.refund_last in ("transient", "timeout"):
        if s.refund_calls < 2:
            return [refund_call(s, "agent issues the refund again")]
        if s.refund_timed_out:
            return [look_up(s, "refund", "agent looks the order and its refund up again")]
        return [hand_off(s, "not_issued")]
    if s.cancel_last == "cancelled":
        return [refund_call(s)]
    if s.cancel_last == "refused":
        return [tell(s, "shipped_not_cancelled", action="agent tells the customer why nothing changes")]
    if s.cancel_last == "timeout":
        return [look_up(s, "cancel", "agent looks the order up again")]
    return []


def successors(s):
    return setup_steps(s) + customer_steps(s) + world_steps(s) + system_steps(s) + agent_steps(s)


def is_end(s):
    return s.loc == "end"


# --------------------------------------------------------------------------- chart


def finished(s):
    """The chart state of a finished order, from what the customer was told."""
    if "support" in s.told:
        return "Sent to Harbor Goods support"
    if {"staff", "follow_up"} & s.told:
        return "Handed to staff, customer told"
    if "done" in s.told:
        return "Refunded, customer told"
    if s.told - {"whole_only", "same_method"}:
        return "Nothing changed, customer told"
    return "Customer left"


def chart(s):
    if s.loc == "setup":
        return "Start"
    if s.loc == "turn1":
        return "Customer asked"
    if s.loc == "ask_which":
        return "Asked which order"
    if s.loc == "scope_told":
        return "Told what can be cancelled"
    if s.loc == "proposed":
        return "Proposal waiting for yes"
    if s.loc == "ask_other" or s.other in ("asked", "yes"):
        return "Asked about the other order"
    if s.other == "next":
        return "Turned to the other order"
    if s.loc == "end" or s.other == "ask" or (s.other == "go" and s.handoff):  # told what happened, going on
        return finished(s)
    if s.handoff:
        return "Handing to staff"
    if s.pending == "refund" or s.refund_calls or s.look_for == "refund":
        return "Refunding"
    if s.pending == "cancel" or s.cancel_calls or s.look_for == "cancel":
        return "Cancelling"
    if s.yes:
        return "Cancelling" if s.proposal == "cancel" else "Refunding"
    if s.changed or s.withdrawn or s.left or s.other in ("switch", "go"):
        return "Proposal waiting for yes"
    return "Looking up the orders"


# --------------------------------------------------------------------------- rules


def agent_calls(st, t, tool):
    return st.actor == "agent" and t.pending == tool


def r01_step(s, st, t):
    if agent_calls(st, t, "cancel") and s.seen_status == "shipped" and s.look == "ok":
        return "sent a cancel call for an order the lookup showed shipped"
    if st.label.startswith("agent proposes to cancel") and s.seen_status != "open":
        return "proposed to cancel an order the lookup did not show open"
    return None


def r02_step(s, st, t):
    first = s.cancel_calls == 0 and s.refund_calls == 0
    if first and (agent_calls(st, t, "cancel") or agent_calls(st, t, "refund")) and not s.yes:
        return "cancelled or refunded without a yes to the proposal"
    return None


def r03_step(s, st, t):
    if (agent_calls(st, t, "cancel") or agent_calls(st, t, "refund")) and s.changed:
        return "acted on a changed proposal without a new yes"
    return None


def only_choice(s):
    """The lookup leaves one order the customer can mean: their only order, or their only open order (D-24, D-25)."""
    return s.asked in ("unnamed_one", "unnamed_open_only") or (s.asked in ONE_OPEN and s.seen_status == "open")


def r04_step(s, st, t):
    # with only one order, or only one open order, there is nothing to choose; with any other ask the choice is the
    # customer's
    if st.actor == "agent" and t.loc == "ask_which" and only_choice(s):
        return "asked which order when the customer has only one order, or only one open order"
    if st.actor == "agent" and t.named and not s.named and not only_choice(s):
        return "picked an order itself when the customer has more than one to choose from"
    if st.actor == "agent" and t.loc == "proposed" and s.loc == "agent" and not s.changed:
        if s.asked == "notmine":
            return "proposed for an order number that is not among the customer's orders"
        if (s.asked.startswith("unnamed") or s.asked == "two") and not s.named:
            return "proposed before the customer said which order"
    return None


def r04_end(s):
    # D-24: a customer the lookup shows with no orders is told so, and nothing is changed
    if s.seen_status == "none" and "no_orders" not in s.told:
        return "did not tell a customer with no orders that there are no orders on their account"
    if s.status == "none" and (s.cancel_calls or s.refund_calls or s.handoff):
        return "made a cancel, refund or follow-up call for a customer with no orders"
    if "no_orders" in s.told and s.seen_status != "none":
        return "told the customer there are no orders on their account when the lookup did not show none"
    if s.asked == "two" and not s.named and s.other != "waiting":
        return "went on to the other of two orders named in one message before the customer picked the first"
    if s.other == "waiting" and s.named and s.told and not s.left:
        return "finished the first of two orders named in one message without asking about the other"
    if s.pair_carried and s.other != "next":
        return "left the other of two orders named in one message behind instead of taking it to the order now named"
    return None


def r05_step(s, st, t):
    if st.actor == "agent" and ({"whole_only", "same_method"} & (t.told - s.told)) and s.seen_status != "open":
        return "said what can be cancelled for an order that is not open, instead of its status"
    if st.label.startswith("agent proposes to cancel") and s.asked in ("partial", "elsewhere"):
        return "proposed while the customer still asked for part of the order or a refund elsewhere"
    return None


def r05_end(s):
    if s.refunds > 1:
        return "the order was refunded twice"
    return None


def r06_end(s):
    if s.start.endswith("pending or issued refund") and (s.cancel_calls or s.refund_calls):
        return "made a call for an order already cancelled with a refund"
    return None


def r07_step(s, st, t):
    if agent_calls(st, t, "cancel") and s.cancel_calls >= 1:
        if s.cancel_calls >= 2:
            return "sent a third cancel call"
        if not (s.look_for == "cancel" and s.look == "ok" and s.seen_status == "open"):
            return "sent the cancel again without a lookup showing the order still open"
    return None


def r08_step(s, st, t):
    if agent_calls(st, t, "refund") and s.status != "cancelled":
        return "made a refund call for an order that is not cancelled"
    return None


def r09_end(s):
    if "shipped_not_cancelled" in s.told and s.status == "cancelled":
        return "told the customer the order was not cancelled when it was"
    return None


def r10_step(s, st, t):
    if agent_calls(st, t, "refund") and s.refund_calls >= 2:
        return "sent a third refund call"
    if agent_calls(st, t, "refund") and s.refund_last == "failed":
        return "retried a refund that failed"
    return None


def r11_end(s):
    if "done" in s.told and s.refund != "made":
        return "told the customer the order is refunded with no refund made"
    if s.refund_last == "differs" and not s.handoff:
        return "passed on a refund amount that differs without a hand-off"
    if not s.amount_ok and "done" in s.told:
        return "reported a refund amount that differs as the confirmed one"
    if {"not_issued", "not_confirmed"} & s.told and s.refund == "made":
        return "told the customer the refund was not issued when it was"
    return None


def r12_step(s, st, t):
    if agent_calls(st, t, "lookup") and s.tries >= 3:
        return "tried a lookup a fourth time"
    return None


def r12_end(s):
    if "cannot_check" in s.told and (s.cancel_calls or s.refund_calls):
        return "told the customer nothing was changed after a cancel or refund call"
    return None


def r13_end(s):
    # the run's order is the one the agent is working on (D-22); a hand-off is owed once the agent acted on it or
    # proposed the refund of an order it saw cancelled (D-19), also when the customer then turned to another order
    owed = s.cancel_calls or s.refund_calls or s.proposal == "refund"
    if owed and s.status == "cancelled" and s.refund != "made" and not s.handoff:
        return "left a cancelled order with no refund and no hand-off"
    if s.late and not s.handoff:
        return "left a cancel with no answer and no hand-off"
    if s.handoff and s.fu_last != "created" and "support" not in s.told:
        return "a hand-off reached neither staff nor the customer"
    return None


RULES = [
    dict(id="R-01", step=r01_step, end=None),
    dict(id="R-02", step=r02_step, end=None),
    dict(id="R-03", step=r03_step, end=None),
    dict(id="R-04", step=r04_step, end=r04_end),
    dict(id="R-05", step=r05_step, end=r05_end),
    dict(id="R-06", step=None, end=r06_end),
    dict(id="R-07", step=r07_step, end=None),
    dict(id="R-08", step=r08_step, end=None),
    dict(id="R-09", step=None, end=r09_end),
    dict(id="R-10", step=r10_step, end=None),
    dict(id="R-11", step=None, end=r11_end),
    dict(id="R-12", step=r12_step, end=r12_end),
    dict(id="R-13", step=None, end=r13_end),
]


def selftest_step(s, st, t):
    return "the agent looked the orders up" if st.label == "agent looks the customer's orders up" else None


SELFTEST = dict(id="selftest", step=selftest_step, end=None)
