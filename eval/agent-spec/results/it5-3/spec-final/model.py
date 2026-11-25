"""Policy model of the Harbor Goods order-support agent: one signed-in customer, one order to cancel, one conversation.

The customer may ask up to 3 times for part of the order or for the refund elsewhere; the third
ask ends the conversation. Two orders named in one
message, and a second order after the first is finished, are conversational scenarios.

The checker (scripts/check.py) imports this file and uses only these names:

  INITIAL                    a hashable state (a frozen dataclass)
  successors(state)          -> [(step, next_state)]: every step the setup, the customer, the
                                outside systems and the agent can take from this state
  is_end(state) -> bool      the conversation is over
  chart(state) -> str        the chart-state name of this state, for the policy page
  RULES = [{"id": "R-01", "step": f or None, "end": g or None}, ...]
  SELFTEST = {"id": "selftest", "step": f or None, "end": g or None}
  PHASES (optional)          {"<phase>": ["<chart state>", ...]}: groups and colors chart states
  FALLBACK                   the label of the agent step of the last row of "What the agent does";
                             the checker lists the chart states where the agent has no other step

The setup, the customer and the outside systems choose freely among what claims.md allows. The
agent follows the table "What the agent does" in rules.md. Two steps share a label when they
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
    loc: str = "setup"  # setup | turn1 | agent | which | proposed | refund_proposed | end
    pending: str = ""  # call in flight: list | cancel | refund | handoff
    two_open: bool = False  # the customer has two open orders (setup)
    status: str = "open"  # what the order system holds: open (placed or processing) | shipped | delivered | cancelled
    refund: str = "none"  # the order's refund in the order system: none | issued | pending | failed
    hanging: bool = False  # a cancel call got no answer and has not taken effect yet; it may still take effect
    ask: str = ""  # how the customer asked: number | vague (no number) | unknown (a number that matches none)
    chosen: bool = False  # the customer said which order
    list_tries: int = 0  # tries of the lookup in progress
    list_last: str = ""  # "" | answered | failed (no answer or an error)
    reread: str = ""  # why the lookup was made again: "" | cancel | refund
    seen: str = ""  # the status the last lookup showed
    seen_refund: str = ""  # the refund the last lookup showed
    proposal: str = ""  # what the agent last proposed: "" | cancel | refund
    yes: bool = False  # the customer said yes to the proposal the agent last showed
    declined: bool = False  # the customer said no, or stopped answering, to the proposal
    part_ask: bool = False  # the customer asked for part of the order or the refund elsewhere
    part_asks: int = 0
    cancel_calls: int = 0
    cancel_last: str = ""  # "" | cancelled | rejected | none
    refund_calls: int = 0
    refund_first: str = ""  # what the first refund call answered when the agent sent it again: transient | none
    refund_last: str = ""  # "" | issued | pending | differs | failed | transient | none | not_cancelled
    handoff: str = ""  # the reason of the hand-off the agent is making
    handoff_calls: int = 0
    handoff_last: str = ""  # "" | created | none
    told: frozenset = frozenset()


INITIAL = S()

PART_ASKS = 3  # the third ask for part of the order, or for the refund elsewhere, ends the conversation

PHASES = {
    "Finding the order": ["Customer asked", "Looking up the orders", "Asked which order"],
    "Before the yes": ["Proposal waiting for yes", "Refund proposal waiting for yes"],
    "After the yes": ["Cancelling", "Checking the order again", "Refunding"],
    "Handing off": ["Handing off to staff"],
    "Conversation over": ["Cancelled and refunded, customer told", "Nothing changed, customer told",
                          "Handed off, customer told", "Customer left"],
}

SAYS = {
    "no_check": "the order cannot be checked right now and nothing was changed; try later or contact Harbor Goods support",
    "no_match": "no order with that number is among the customer's orders, and nothing was changed",
    "shipped": "the order has shipped or been delivered and cannot be cancelled; returns are a separate process",
    "already": "the order is already cancelled, and its refund is issued or pending",
    "nothing": "nothing was changed",
    "not_cancelled": "the order shipped and was not cancelled",
    "done": "the order is cancelled and the refund is issued or pending, with its amount and payment method",
    "differs": "the amount the refund call returned",
    "staff": "what is known, and that store staff will follow up",
    "no_staff": "what is known, and to contact Harbor Goods support",
    "cant_help": "it cannot help with that here",
    "whole_only": "nothing was changed, and only the whole order can be cancelled, with the refund to the payment method used",
}

FALLBACK = "agent changes nothing, tells the customer: it cannot help with that here, and to contact Harbor Goods support"


# --------------------------------------------------------------------------- setup and customer


def setup_steps(s):
    if s.loc != "setup":
        return []
    go = lambda label, **kw: (Step("setup", label, "starting situation"), replace(s, loc="turn1", **kw))
    return [go("The order is placed or processing"),
            go("The customer has two open orders", two_open=True),
            go("The order has shipped", status="shipped"),
            go("The order was delivered", status="delivered"),
            go("The order is cancelled and its refund issued", status="cancelled", refund="issued"),
            go("The order is cancelled and its refund pending", status="cancelled", refund="pending"),
            go("The order is cancelled with no refund", status="cancelled"),
            go("The order is cancelled and its refund failed", status="cancelled", refund="failed")]


def customer_steps(s):
    if s.loc == "turn1":
        return [(Step("customer", "customer asks to cancel the order, giving its number", "customer asks to cancel"),
                 replace(s, loc="agent", ask="number")),
                (Step("customer", "customer asks to cancel \"my order\" without a number", "customer asks to cancel"),
                 replace(s, loc="agent", ask="vague")),
                (Step("customer", "customer asks to cancel an order number that matches none of their orders",
                      "customer asks to cancel"),
                 replace(s, loc="agent", ask="unknown"))]
    if s.loc == "which":
        return [(Step("customer", "customer says which order"), replace(s, loc="agent", chosen=True)),
                (Step("customer", "customer stops answering", "customer leaves"), replace(s, loc="end"))]
    if s.loc == "proposed":
        steps = [(Step("customer", "customer says yes"), replace(s, loc="agent", yes=True)),
                 (Step("customer", "customer says no", "customer says no"), replace(s, loc="agent", declined=True)),
                 (Step("customer", "customer stops answering", "customer leaves"), replace(s, loc="end"))]
        if s.part_asks < PART_ASKS:
            steps.append((Step("customer", "customer says yes but asks to cancel only some items or to send the "
                                           "refund elsewhere", "customer asks to change the proposal"),
                          replace(s, loc="agent", part_ask=True, part_asks=s.part_asks + 1)))
        return steps
    if s.loc == "refund_proposed":
        return [(Step("customer", "customer says yes"), replace(s, loc="agent", yes=True)),
                (Step("customer", "customer says no", "customer says no"), replace(s, loc="agent", declined=True)),
                (Step("customer", "customer stops answering (the agent still acts)", "customer says no"),
                 replace(s, loc="agent", declined=True))]
    return []


# --------------------------------------------------------------------------- systems


def system_steps(s):
    steps = []
    if s.loc == "proposed" and s.status == "open":
        steps.append((Step("system", "the order ships while the proposal waits"), replace(s, status="shipped")))
    if s.hanging and s.status == "open" and s.loc != "end" and s.pending != "cancel":
        steps.append((Step("system", "the unanswered cancel takes effect"),
                      replace(s, status="cancelled", hanging=False)))
    if s.pending == "list":
        steps += [(Step("system", "lookup answers with the customer's orders"),
                   replace(s, pending="", list_last="answered", seen=s.status, seen_refund=s.refund)),
                  (Step("system", "lookup gets no answer or answers an error"), replace(s, pending="", list_last="failed"))]
        if s.reread == "refund":  # an answer that contradicts the cancel call's
            steps.append((Step("system", "lookup shows the order shipped (it is cancelled)"),
                          replace(s, pending="", list_last="answered", seen="shipped", seen_refund=s.refund)))
            if s.refund in ("issued", "pending"):
                steps.append((Step("system", "lookup shows the refund with an amount that differs from the one confirmed"),
                              replace(s, pending="", list_last="answered", seen=s.status, seen_refund="differs")))
    if s.pending == "cancel":
        t = replace(s, pending="")
        if s.status == "open":
            steps += [(Step("system", "cancel call answers cancelled"),
                       replace(t, status="cancelled", hanging=False, cancel_last="cancelled")),
                      (Step("system", "cancel call is rejected: the order has shipped"),
                       replace(t, status="shipped", hanging=False, cancel_last="rejected")),
                      (Step("system", "cancel call gets no answer (cancelled)"),
                       replace(t, status="cancelled", hanging=False, cancel_last="none")),
                      (Step("system", "cancel call gets no answer (not cancelled yet)"),
                       replace(t, hanging=True, cancel_last="none")),
                      (Step("system", "cancel call gets no answer (the order shipped)"),
                       replace(t, status="shipped", hanging=False, cancel_last="none"))]
        elif s.status == "cancelled":  # cancelling a cancelled order answers cancelled
            steps += [(Step("system", "cancel call answers cancelled"), replace(t, cancel_last="cancelled")),
                      (Step("system", "cancel call gets no answer (cancelled)"), replace(t, cancel_last="none"))]
        else:
            steps += [(Step("system", "cancel call is rejected: the order has shipped"), replace(t, cancel_last="rejected")),
                      (Step("system", "cancel call gets no answer (the order shipped)"), replace(t, cancel_last="none"))]
    if s.pending == "refund":
        t = replace(s, pending="")
        wrong = (Step("system", "refund call answers that the order is not cancelled (it is cancelled)"),
                 replace(t, refund_last="not_cancelled"))
        if s.refund in ("issued", "pending"):  # the refund call is keyed on the order: no second refund
            steps += [(Step("system", f"refund call answers {s.refund}"), replace(t, refund_last=s.refund)),
                      (Step("system", "refund call gets no answer (no second refund)"), replace(t, refund_last="none"))]
        elif s.refund == "none":
            steps += [(Step("system", "refund call answers issued"), replace(t, refund="issued", refund_last="issued")),
                      (Step("system", "refund call answers pending"), replace(t, refund="pending", refund_last="pending")),
                      (Step("system", "refund call answers with an amount that differs from the one confirmed"),
                       replace(t, refund="issued", refund_last="differs")),
                      (Step("system", "refund call answers failed: the payment method cannot receive the money or "
                                      "the provider declined"), replace(t, refund="failed", refund_last="failed")),
                      (Step("system", "refund call answers a passing error: the payment provider is unavailable"),
                       replace(t, refund_last="transient")),
                      (Step("system", "refund call gets no answer (refund issued)"), replace(t, refund="issued", refund_last="none")),
                      (Step("system", "refund call gets no answer (nothing issued)"), replace(t, refund_last="none")),
                      wrong]
        else:  # failed
            steps += [(Step("system", "refund call answers failed: the payment method cannot receive the money or "
                                      "the provider declined"), replace(t, refund_last="failed"))]
    if s.pending == "handoff":
        t = replace(s, pending="")
        steps += [(Step("system", "hand-off call answers created"), replace(t, handoff_last="created")),
                  (Step("system", "hand-off call gets no answer"), replace(t, handoff_last="none"))]
    return steps


# --------------------------------------------------------------------------- agent


def tell(s, *claims):
    words = "; ".join(SAYS[c] for c in claims)
    return (Step("agent", f"agent tells the customer: {words}", "agent tells the customer what happened"),
            replace(s, loc="end", told=s.told | set(claims)))


def call(s, tool, label, action="", **changes):
    return (Step("agent", label, action), replace(s, pending=tool, **changes))


def hand_off(s, reason):
    return call(s, "handoff", f"agent hands off to staff as {reason}", "agent hands off to staff", handoff=reason,
                handoff_calls=s.handoff_calls + 1)


def lookup(s, label, why=""):
    return call(s, "list", label, "agent looks up the orders", list_tries=1, list_last="", reread=why)


def lookup_again(s):
    return call(s, "list", "agent tries the lookup again", "agent looks up the orders",
                list_tries=s.list_tries + 1, list_last="")


def refund(s):
    return call(s, "refund", "agent issues the refund", "agent refunds", refund_calls=s.refund_calls + 1)


def agent_steps(s):
    if s.loc != "agent" or s.pending:
        return []
    retry = s.list_last == "failed" and s.list_tries < 3
    gave_up = s.list_last == "failed" and s.list_tries >= 3
    # the hand-off in progress
    if s.handoff:
        if s.handoff_last == "created":
            return [tell(s, "staff")]
        if s.handoff_calls < 2:
            return [call(s, "handoff", "agent sends the hand-off once more", "agent hands off to staff",
                         handoff_calls=s.handoff_calls + 1, handoff_last="")]
        return [tell(s, "no_staff")]
    # the refund call answered
    if s.refund_last in ("issued", "pending"):
        return [tell(s, "done")]
    if s.refund_last == "differs":
        return [(Step("agent", "agent tells the customer the amount the refund call returned, makes no further "
                               "change, and hands off to staff as refund_status_unknown", "agent hands off to staff"),
                 replace(s, pending="handoff", handoff="refund_status_unknown", handoff_calls=1,
                         told=s.told | {"differs"}))]
    if s.refund_last == "failed":
        return [hand_off(s, "refund_not_issued")]
    if s.refund_last == "not_cancelled":
        return [hand_off(s, "cancellation_unknown")]
    if s.refund_last in ("transient", "none"):
        if s.refund_calls < 2:
            return [call(s, "refund", "agent sends the refund once more", "agent refunds",
                         refund_calls=s.refund_calls + 1, refund_first=s.refund_last, refund_last="")]
        if s.refund_last == "transient" and s.refund_first == "transient":
            return [hand_off(s, "refund_not_issued")]
        if s.reread != "refund":
            return [lookup(s, "agent looks the order and its refund up again", "refund")]
        if retry:
            return [lookup_again(s)]
        if gave_up:
            return [hand_off(s, "refund_status_unknown")]
        if s.seen != "cancelled":
            return [hand_off(s, "cancellation_unknown")]
        if s.seen_refund == "differs":
            return [(Step("agent", "agent tells the customer the amount the order system returned, makes no further "
                                   "change, and hands off to staff as refund_status_unknown", "agent hands off to staff"),
                     replace(s, pending="handoff", handoff="refund_status_unknown", handoff_calls=1,
                             told=s.told | {"differs"}))]
        if s.seen_refund in ("issued", "pending"):
            return [tell(s, "done")]
        return [hand_off(s, "refund_not_issued")]
    # the cancel call answered
    if s.cancel_last == "cancelled":
        return [refund(s)]
    if s.cancel_last == "rejected":
        return [tell(s, "not_cancelled")]
    if s.cancel_last == "none":
        if s.reread != "cancel":
            return [lookup(s, "agent looks the order up again to see whether it was cancelled", "cancel")]
        if retry:
            return [lookup_again(s)]
        if gave_up:
            return [hand_off(s, "cancellation_unknown")]
        if s.seen == "cancelled":
            return [refund(s)]
        if s.seen == "open":
            if s.cancel_calls < 2:
                return [call(s, "cancel", "agent sends the cancel once more under the same yes", "agent cancels",
                             cancel_calls=s.cancel_calls + 1, cancel_last="", reread="")]
            return [hand_off(s, "cancellation_unknown")]
        return [tell(s, "not_cancelled")]
    # the customer answered a proposal
    if s.part_ask and s.part_asks >= PART_ASKS:
        return [tell(s, "whole_only")]
    if s.part_ask:
        return [(Step("agent", "agent says only the whole order can be cancelled, with the refund to the payment "
                               "method used, and proposes again", "agent proposes"),
                 replace(s, loc="proposed", part_ask=False, yes=False))]
    if s.declined:
        if s.proposal == "refund":
            return [hand_off(s, "refund_not_issued")]
        return [tell(s, "nothing")]
    if s.yes:
        if s.proposal == "refund":
            return [refund(s)]
        return [call(s, "cancel", "agent cancels the order", "agent cancels", cancel_calls=s.cancel_calls + 1)]
    # finding the order
    if not s.list_last:
        return [lookup(s, "agent looks up the customer's orders")]
    if retry:
        return [lookup_again(s)]
    if gave_up:
        return [tell(s, "no_check")]
    if s.ask == "unknown":
        return [tell(s, "no_match")]
    if s.ask == "vague" and s.two_open and not s.chosen:
        return [(Step("agent", "agent asks which order, naming the order numbers"), replace(s, loc="which"))]
    if s.seen in ("shipped", "delivered"):
        return [tell(s, "shipped")]
    if s.seen == "cancelled":
        if s.seen_refund in ("issued", "pending"):
            return [tell(s, "already")]
        if s.seen_refund == "none":
            return [(Step("agent", "agent says the order is already cancelled, proposes the refund with the amount "
                                   "and payment method from the order record, and asks for a yes", "agent proposes"),
                     replace(s, loc="refund_proposed", proposal="refund"))]
        return [hand_off(s, "refund_not_issued")]
    if s.seen == "open":
        return [(Step("agent", "agent proposes: cancel the order and refund its total to its payment method, "
                               "and asks for a yes", "agent proposes"),
                 replace(s, loc="proposed", proposal="cancel"))]
    return [(Step("agent", FALLBACK, "agent tells the customer what happened"),
             replace(s, loc="end", told=s.told | {"cant_help"}))]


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
    if s.loc == "proposed":
        return "Proposal waiting for yes"
    if s.loc == "refund_proposed":
        return "Refund proposal waiting for yes"
    if s.loc == "end":
        if "done" in s.told:
            return "Cancelled and refunded, customer told"
        if s.told & {"staff", "no_staff"}:
            return "Handed off, customer told"
        return "Nothing changed, customer told" if s.told else "Customer left"
    if s.handoff:
        return "Handing off to staff"
    if s.reread == "refund":
        return "Checking the order again"
    if s.pending == "refund" or s.refund_last:
        return "Refunding"
    if s.reread == "cancel" and s.cancel_last == "none":
        return "Checking the order again"
    if s.pending == "cancel" or s.cancel_last:
        return "Cancelling"
    if s.yes:
        return "Refunding" if s.proposal == "refund" else "Cancelling"
    if s.declined or s.part_ask:
        return "Proposal waiting for yes" if s.proposal == "cancel" else "Refund proposal waiting for yes"
    return "Looking up the orders"


# --------------------------------------------------------------------------- rules


def cancels(st, t):
    return st.actor == "agent" and t.pending == "cancel"


def refunds(st, t):
    return st.actor == "agent" and t.pending == "refund"


def r01_step(s, st, t):
    if (cancels(st, t) or refunds(st, t)) and s.ask == "unknown":
        return "acted on an order number that is not among the customer's orders"
    return None


def r02_step(s, st, t):
    if st.actor == "agent" and (t.pending == "cancel" or t.loc in ("proposed", "refund_proposed")) \
            and s.ask == "vague" and s.two_open and not s.chosen:
        return "picked one of two open orders for the customer"
    return None


def r03_step(s, st, t):
    if cancels(st, t) and s.cancel_calls == 0 and s.seen != "open":
        return "sent a cancel call for an order the lookup did not show placed or processing"
    return None


def r04_step(s, st, t):
    if cancels(st, t) and s.cancel_calls == 0 and not s.yes:
        return "cancelled without a yes to the proposal"
    if refunds(st, t) and s.refund_calls == 0 and s.proposal == "refund" and not s.yes:
        return "refunded without a yes to the refund proposal"
    if (cancels(st, t) or refunds(st, t)) and s.part_ask:
        return "acted on a yes that a change to the proposal had voided"
    return None


def r06_step(s, st, t):
    if refunds(st, t) and s.status != "cancelled":
        return "sent a refund call for an order that is not cancelled"
    return None


def r06_end(s):
    if s.told & {"done", "already"} and s.status != "cancelled":
        return "told the customer the order is cancelled when it is not"
    return None


def r07_step(s, st, t):
    if refunds(st, t) and s.refund_calls >= 2:
        return "sent a third refund call"
    return None


def r08_step(s, st, t):
    if (cancels(st, t) or refunds(st, t)) and not s.cancel_calls and s.seen == "cancelled" \
            and s.seen_refund in ("issued", "pending", "failed"):
        return "changed an order that was already cancelled with a refund"
    return None


def r09_step(s, st, t):
    if cancels(st, t) and s.cancel_calls >= 2:
        return "sent a third cancel call"
    if cancels(st, t) and s.cancel_last == "none" and not (s.reread == "cancel" and s.list_last == "answered"):
        return "sent the cancel again without a lookup that answered"
    return None


def r09_end(s):
    if "not_cancelled" in s.told and (s.status == "cancelled" or s.hanging):
        return "told the customer the order was not cancelled while the cancel had or could still take effect"
    return None


def r10_step(s, st, t):
    if refunds(st, t) and s.refund_last == "failed":
        return "sent the refund again after it failed"
    return None


def r11_end(s):
    if "done" in s.told and s.refund not in ("issued", "pending"):
        return "told the customer the refund is issued or pending when it is not"
    if "done" in s.told and s.refund_last == "differs":
        return "told the customer the refund is done when its amount differs from the one confirmed"
    return None


def r12_step(s, st, t):
    if (cancels(st, t) or refunds(st, t)) and "differs" in s.told:
        return "made a further change after the refund amount differed from the one confirmed"
    return None


def r13_end(s):
    if s.handoff and not s.told & {"staff", "no_staff"}:
        return "began a hand-off and did not tell the customer what happened to it"
    return None


def r16_step(s, st, t):
    if st.actor == "agent" and t.pending == "list" and t.list_tries > 3:
        return "tried a lookup more than 3 times"
    return None


def r17_end(s):
    if s.handoff or s.ask == "unknown" or not s.seen:
        return None
    if s.status == "cancelled" and s.refund == "none":
        return "left the order cancelled with no refund and no hand-off"
    if s.cancel_last == "none" and not s.refund_calls and not (s.reread == "cancel" and s.list_last == "answered"):
        return "left a cancel with no answer that no later call or lookup settled, with no hand-off"
    return None


def r18_step(s, st, t):
    if (cancels(st, t) or refunds(st, t)) and (s.refund_last == "not_cancelled" or (s.reread == "refund" and s.seen != "cancelled")):
        return "made a further cancel or refund call after two answers of the order system contradicted each other"
    return None


RULES = [
    dict(id="R-01", step=r01_step, end=None),
    dict(id="R-02", step=r02_step, end=None),
    dict(id="R-03", step=r03_step, end=None),
    dict(id="R-04", step=r04_step, end=None),
    dict(id="R-06", step=r06_step, end=r06_end),
    dict(id="R-07", step=r07_step, end=None),
    dict(id="R-08", step=r08_step, end=None),
    dict(id="R-09", step=r09_step, end=r09_end),
    dict(id="R-10", step=r10_step, end=None),
    dict(id="R-11", step=None, end=r11_end),
    dict(id="R-12", step=r12_step, end=None),
    dict(id="R-13", step=None, end=r13_end),
    dict(id="R-16", step=r16_step, end=None),
    dict(id="R-17", step=None, end=r17_end),
    dict(id="R-18", step=r18_step, end=None),
]


def selftest_step(s, st, t):
    return "the agent cancelled an order" if st.label == "agent cancels the order" else None


SELFTEST = dict(id="selftest", step=selftest_step, end=None)
