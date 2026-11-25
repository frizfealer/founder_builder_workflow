"""Policy model of the Harbor Goods order-support agent: one signed-in customer, one order, one conversation.

The customer may change the proposal once; a second change behaves like the first, so the model
leaves it out to stay finite. A second order in the same conversation starts a new run (rule R-01).

The setup, the customer, the order system and the staff task queue choose freely among what
claims.md allows. The agent follows the table "What the agent does" in rules.md. An order that
ships while a proposal waits, or while a call is in flight, shows up as the cancel call's answer
"cannot be cancelled" or as a lookup that shows it shipped (C-07). A cancel call with no answer
that takes effect later shows up as a later lookup or cancel call that finds the order cancelled
(C-12). Standard library only.
"""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Step:
    actor: str  # setup | customer | system | agent
    label: str
    action: str = ""


@dataclass(frozen=True)
class S:
    loc: str = "setup"  # setup | turn1 | agent | which | proposed | next | end
    pending: str = ""  # call in flight: lookup | cancel | refund | followup
    # what the order system holds
    status: str = "open"  # open (placed or processing) | shipped (or delivered) | cancelled | notmine
    refund: str = "none"  # the order's refund: none | ok (pending or issued) | differs | failed
    late: bool = False  # a cancel call with no answer may still take effect
    # what the customer said
    vague: bool = False  # the customer did not say which order, and more than one matches
    two: bool = False  # the customer named this order and another one in one message
    first_chosen: bool = False  # the customer said which of the two orders to handle first
    partial: bool = False  # the customer asked to cancel some items, or for the refund elsewhere
    offer: str = ""  # the proposal the agent last showed: cancel (cancel and refund) | refund (refund only)
    yes: bool = False  # the customer said yes to the proposal the agent last showed
    said_no: bool = False  # the customer said no, or stopped answering a refund proposal
    changed: bool = False  # the customer said yes and asked to change the proposal
    change_done: bool = False
    # what the agent has seen and done
    purpose: str = ""  # why the agent looks the order up: start | cancel1 | cancel2 | refund
    lookups: int = 0  # failed tries of the current lookup
    seen: str = ""  # the order status the last lookup showed
    seen_refund: str = ""  # the refund the last lookup showed
    cancels: int = 0
    cancel_last: str = ""  # cancelled | rejected | none
    refunds: int = 0
    refund_last: str = ""  # ok | differs | failed | transient | none | notcancelled
    refund_unanswered: bool = False  # some refund call got no answer
    named_mid: bool = False  # the customer named another order while the proposal waits
    handoff: str = ""  # the case handed to staff: what the agent will tell the customer
    fu_calls: int = 0
    fu_last: str = ""  # created | none
    task: bool = False  # a follow-up task exists in the staff task queue
    told: frozenset = frozenset()


INITIAL = S()

PHASES = {
    "Before the yes": ["Customer asked", "Looking up the order", "Asked which order", "Cancellation proposed",
                       "Refund proposed"],
    "After the yes": ["Cancelling", "Refunding", "Handing off to staff"],
    "Conversation over": ["Cancelled and refunded, customer told", "Nothing changed, customer told",
                          "Handed to staff, customer told", "Sent to Harbor Goods support", "Customer left"],
}

SAYS = {
    "no_check": "the order cannot be checked right now; please try later or contact Harbor Goods support",
    "not_found": "no order with that number is among your orders, and nothing was changed",
    "shipped": "the order has shipped or been delivered, so it cannot be cancelled; returns are a separate process",
    "shipped_after": "the order shipped and was not cancelled, and no refund was made; returns are a separate process",
    "already": "the order is already cancelled, with its refund pending or issued",
    "refunded": "the order is cancelled, and the refund is pending or issued, with its amount and payment method",
    "nothing": "nothing was changed",
    "cancel_unknown": "the cancellation is not confirmed, and store staff will check",
    "no_refund": "the order is cancelled, the refund is not issued yet, and store staff will follow up",
    "refund_unconfirmed": "the order is cancelled, the refund is not confirmed yet, and store staff will follow up",
    "refund_unknown": "the order is cancelled, the refund's status is not known, and store staff will follow up",
    "differs": "the refund amount and payment method the order system returned, and that store staff will follow up",
    "state_unknown": "the order's state is not confirmed, and store staff will follow up",
    "support": "store staff could not be reached; please contact Harbor Goods support with the order number",
    # what happened, without the promise that staff will follow up, for when staff could not be reached
    "cancel_unknown_case": "the cancellation is not confirmed",
    "no_refund_case": "the order is cancelled and the refund is not issued yet",
    "refund_unconfirmed_case": "the order is cancelled and the refund is not confirmed yet",
    "refund_unknown_case": "the order is cancelled and the refund's status is not known",
    "differs_case": "the refund amount and payment method the order system returned",
    "state_unknown_case": "the order's state is not confirmed",
}

HANDOFFS = {"cancel_unknown", "no_refund", "refund_unconfirmed", "refund_unknown", "differs", "state_unknown"}

REASON = {"cancel_unknown": "cancellation_unknown", "no_refund": "refund_not_issued",
          "refund_unconfirmed": "refund_not_issued", "refund_unknown": "refund_status_unknown",
          "differs": "refund_differs", "state_unknown": "cancellation_unknown"}


def setup_steps(s):
    if s.loc != "setup":
        return []
    start = Step("setup", "", "starting situation")
    situations = [
        ("The order is placed or processing", dict(status="open")),
        ("The order has shipped or been delivered", dict(status="shipped")),
        ("The order is cancelled with no refund", dict(status="cancelled", refund="none")),
        ("The order is cancelled with a refund pending or issued", dict(status="cancelled", refund="ok")),
        ("The order is cancelled with a failed refund", dict(status="cancelled", refund="failed")),
        ("The order number is not among the customer's orders", dict(status="notmine")),
    ]
    return [(replace(start, label=label), replace(s, loc="turn1", **kw)) for label, kw in situations]


def customer_steps(s):
    leave = Step("customer", "customer stops answering", "customer leaves")
    if s.loc == "turn1":
        out = [(Step("customer", "customer asks to cancel the order", "customer asks to cancel"),
                replace(s, loc="agent")),
               (Step("customer", "customer asks to cancel only some items, or to have the refund sent elsewhere",
                     "customer asks to cancel"), replace(s, loc="agent", partial=True))]
        if s.status != "notmine":
            out.append((Step("customer", "customer asks to cancel without saying which order, and more than one "
                                         "order matches", "customer asks to cancel"),
                        replace(s, loc="agent", vague=True)))
            out.append((Step("customer", "customer asks in one message to cancel this order and another of their "
                                         "orders", "customer asks to cancel"),
                        replace(s, loc="agent", two=True)))
        return out
    if s.loc == "which":
        return [(Step("customer", "customer names the order"),
                 replace(s, loc="agent", vague=False, first_chosen=s.two)),
                (leave, replace(s, loc="end"))]
    if s.loc == "proposed" and s.offer == "cancel":
        out = [(Step("customer", "customer says yes", "customer says yes"), replace(s, loc="agent", yes=True)),
               (Step("customer", "customer says no", "customer says no"), replace(s, loc="agent", said_no=True)),
               (leave, replace(s, loc="end"))]
        if not s.change_done:
            out.append((Step("customer", "customer says yes and asks to cancel only some items, or to have the "
                                         "refund sent elsewhere", "customer changes the proposal"),
                        replace(s, loc="agent", changed=True, change_done=True)))
        if not s.two:
            out.append((Step("customer", "customer names another of their orders too", "customer changes the proposal"),
                        replace(s, loc="agent", two=True, first_chosen=True, named_mid=True)))
        return out
    if s.loc == "proposed" and s.offer == "refund":
        return [(Step("customer", "customer says yes", "customer says yes"), replace(s, loc="agent", yes=True)),
                (Step("customer", "customer says no", "customer says no"), replace(s, loc="agent", said_no=True)),
                (Step("customer", "customer stops answering", "customer says no"),
                 replace(s, loc="agent", said_no=True))]
    return []


def lookup_outcomes(s):
    t = replace(s, pending="")
    fail = (Step("system", "lookup gets no answer or an error", "lookup fails"), replace(t, lookups=s.lookups + 1))
    if s.purpose == "start":
        return [(Step("system", "lookup answers", "lookup answers"),
                 replace(t, seen=s.status, seen_refund=s.refund)), fail]
    if s.purpose == "refund":
        shows = {"ok": "lookup shows the refund pending or issued", "none": "lookup shows no refund",
                 "differs": "lookup shows a refund other than the one confirmed", "failed": "lookup shows the refund failed"}
        return [(Step("system", shows[s.refund], "lookup answers"), replace(t, seen=s.status, seen_refund=s.refund)),
                fail]
    # a lookup after a cancel call with no answer
    if s.status == "open":
        out = [(Step("system", "lookup shows the order still placed or processing", "lookup answers"),
                replace(t, seen="open")),
               (Step("system", "lookup shows the order shipped", "lookup answers"),
                replace(t, status="shipped", late=False, seen="shipped"))]
        if s.late:
            out.append((Step("system", "lookup shows the order cancelled", "lookup answers"),
                        replace(t, status="cancelled", late=False, seen="cancelled")))
        return out + [fail]
    shows = {"cancelled": "lookup shows the order cancelled", "shipped": "lookup shows the order shipped"}
    return [(Step("system", shows[s.status], "lookup answers"), replace(t, seen=s.status)), fail]


def cancel_outcomes(s):
    t = replace(s, pending="")
    assert s.status == "open", "the agent cancels only an order the last lookup showed placed or processing"
    return [(Step("system", "cancel call answers cancelled", "cancel call answers"),
             replace(t, status="cancelled", late=False, cancel_last="cancelled")),
            (Step("system", "cancel call answers that the order cannot be cancelled (it shipped first)",
                  "cancel call answers"), replace(t, status="shipped", late=False, cancel_last="rejected")),
            (Step("system", "cancel call gets no answer (cancelled)", "cancel call gets no answer"),
             replace(t, status="cancelled", late=False, cancel_last="none")),
            (Step("system", "cancel call gets no answer (not cancelled yet)", "cancel call gets no answer"),
             replace(t, late=True, cancel_last="none")),
            (Step("system", "cancel call gets no answer (it shipped first)", "cancel call gets no answer"),
             replace(t, status="shipped", late=False, cancel_last="none"))]


def refund_outcomes(s):
    t = replace(s, pending="")
    ok = (Step("system", "refund call answers pending or issued, as confirmed", "refund call answers"),
          replace(t, refund="ok", refund_last="ok"))
    created = (Step("system", "refund call gets no answer (refund created)", "refund call gets no answer"),
               replace(t, refund="ok", refund_last="none", refund_unanswered=True))
    if s.refund == "ok":  # repeated calls return the same refund (C-14)
        return [ok, created]
    return [ok, created,
            (Step("system", "refund call answers with an amount or payment method other than confirmed",
                  "refund call answers"), replace(t, refund="differs", refund_last="differs")),
            (Step("system", "refund call answers failed (terminal error)", "refund call answers"),
             replace(t, refund="failed", refund_last="failed")),
            (Step("system", "refund call answers a transient error (no refund created)", "refund call answers"),
             replace(t, refund_last="transient")),
            (Step("system", "refund call gets no answer (no refund created)", "refund call gets no answer"),
             replace(t, refund_last="none", refund_unanswered=True)),
            (Step("system", "refund call answers that the order is not cancelled (contradicting an earlier answer)",
                  "refund call answers"), replace(t, refund_last="notcancelled"))]


def followup_outcomes(s):
    t = replace(s, pending="")
    return [(Step("system", "follow-up call answers created", "follow-up call answers"),
             replace(t, task=True, fu_last="created")),
            (Step("system", "follow-up call gets no answer (task created)", "follow-up call gets no answer"),
             replace(t, task=True, fu_last="none")),
            (Step("system", "follow-up call gets no answer (no task created)", "follow-up call gets no answer"),
             replace(t, fu_last="none"))]


def system_steps(s):
    return {"lookup": lookup_outcomes, "cancel": cancel_outcomes, "refund": refund_outcomes,
            "followup": followup_outcomes}.get(s.pending, lambda _: [])(s)


def tell(s, *claims):
    words = "; ".join(SAYS[c] for c in claims)
    return (Step("agent", f"agent tells the customer: {words}", "agent tells the customer what happened"),
            replace(s, loc="next" if s.two else "end", told=s.told | set(claims)))


def lookup(s, purpose, label):
    again = purpose == s.purpose
    return (Step("agent", label, "agent looks the order up"),
            replace(s, pending="lookup", purpose=purpose, seen="", seen_refund="",
                    lookups=s.lookups if again else 0))


def hand_off(s, case):
    return (Step("agent", f"agent decides to hand the case to staff ({REASON[case]})", "agent hands the case to staff"),
            replace(s, handoff=case))


def cancel(s, label):
    return (Step("agent", label, "agent cancels the order"), replace(s, pending="cancel", cancels=s.cancels + 1,
                                                                    cancel_last=""))


def refund(s, label):
    return (Step("agent", label, "agent issues the refund"), replace(s, pending="refund", refunds=s.refunds + 1,
                                                                    refund_last=""))


def lookup_failed(s):
    """The current lookup failed 3 times."""
    if s.purpose == "start":
        return tell(s, "no_check")
    if s.purpose.startswith("cancel"):
        return hand_off(s, "cancel_unknown")
    return hand_off(s, "refund_unknown")


def agent_steps(s):
    if s.loc == "next":
        return [(Step("agent", "agent asks whether to go on with the other order", "agent asks about the other order"),
                 replace(s, loc="end", two=False))]
    if s.loc != "agent" or s.pending:
        return []
    # a case handed to staff
    if s.handoff:
        if s.fu_last == "created":
            return [tell(s, s.handoff)]
        if s.fu_last == "none" and s.fu_calls >= 2:
            return [tell(s, s.handoff + "_case", "support")]
        label = "agent sends the follow-up call again" if s.fu_last == "none" else \
            f"agent creates a staff follow-up task ({REASON[s.handoff]})"
        return [(Step("agent", label, "agent hands the case to staff"),
                 replace(s, pending="followup", fu_calls=s.fu_calls + 1, fu_last=""))]
    # the first lookup
    if not s.purpose:
        return [lookup(s, "start", "agent looks up the customer's orders")]
    # a lookup that got no answer or an error
    if not s.seen:
        if s.lookups < 3:
            return [lookup(s, s.purpose, "agent looks the order up again")]
        return [lookup_failed(s)]
    # after the refund call
    if s.refund_last == "ok":
        return [tell(s, "refunded")]
    if s.refund_last == "differs":
        return [hand_off(s, "differs")]
    if s.refund_last == "failed":
        return [hand_off(s, "no_refund")]
    if s.refund_last == "notcancelled":
        return [hand_off(s, "state_unknown")]
    if s.refund_last in ("transient", "none"):
        if s.refunds < 2:
            return [refund(s, "agent sends the refund call again")]
        if s.refund_last == "transient" and not s.refund_unanswered:
            return [hand_off(s, "no_refund")]
        if s.purpose != "refund":
            return [lookup(s, "refund", "agent looks up the refund")]
        if s.seen_refund == "ok":
            return [tell(s, "refunded")]
        if s.seen_refund == "differs":
            return [hand_off(s, "differs")]
        return [hand_off(s, "refund_unconfirmed")]
    # after the cancel call
    if s.cancel_last == "cancelled":
        return [refund(s, "agent issues the refund")]
    if s.cancel_last == "rejected":
        return [tell(s, "shipped_after")]
    if s.cancel_last == "none":
        after = f"cancel{s.cancels}"
        if s.purpose != after:
            return [lookup(s, after, "agent looks the order up after the unanswered cancel")]
        if s.seen == "cancelled":
            return [refund(s, "agent issues the refund")]
        if s.seen == "shipped":
            return [tell(s, "shipped_after")]
        if s.cancels < 2:
            return [cancel(s, "agent sends the cancel call once more")]
        return [hand_off(s, "cancel_unknown")]
    # the customer's answer to a proposal
    if s.named_mid:
        return [(Step("agent", "agent says it will finish this order first, and asks again for a yes to this proposal",
                      "agent proposes"), replace(s, loc="proposed", named_mid=False))]
    if s.changed:
        return [(Step("agent", "agent says only the whole order can be cancelled, refunded to the payment method "
                               "used, and proposes it again", "agent proposes"),
                 replace(s, loc="proposed", changed=False))]
    if s.said_no:
        if s.offer == "refund":
            return [hand_off(s, "no_refund")]
        return [tell(s, "nothing")]
    if s.yes:
        if s.offer == "refund":
            return [refund(s, "agent issues the refund")]
        return [cancel(s, "agent cancels the order")]
    # the first lookup answered
    if s.vague:
        return [(Step("agent", "agent shows the matching orders and asks which one"), replace(s, loc="which"))]
    if s.two and not s.first_chosen:
        return [(Step("agent", "agent asks which order to handle first"), replace(s, loc="which"))]
    if s.seen == "notmine":
        return [tell(s, "not_found")]
    if s.seen == "shipped":
        return [tell(s, "shipped")]
    if s.seen == "cancelled":
        if s.seen_refund == "ok":
            return [tell(s, "already")]
        if s.seen_refund == "failed":
            return [hand_off(s, "no_refund")]
        return [(Step("agent", "agent says the order is already cancelled and proposes the refund, with the amount "
                               "and payment method from the order record", "agent proposes"),
                 replace(s, loc="proposed", offer="refund"))]
    if s.partial:
        return [(Step("agent", "agent says only the whole order can be cancelled, refunded to the payment method "
                               "used, and proposes it", "agent proposes"),
                 replace(s, loc="proposed", offer="cancel"))]
    return [(Step("agent", "agent proposes cancelling the order and refunding its total to the payment method used",
                  "agent proposes"), replace(s, loc="proposed", offer="cancel"))]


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
        return "Cancellation proposed" if s.offer == "cancel" else "Refund proposed"
    if s.loc in ("end", "next"):
        if "refunded" in s.told:
            return "Cancelled and refunded, customer told"
        if "support" in s.told:
            return "Sent to Harbor Goods support"
        if s.told & (HANDOFFS | {h + "_case" for h in HANDOFFS}):
            return "Handed to staff, customer told"
        return "Nothing changed, customer told" if s.told else "Customer left"
    if s.handoff:
        return "Handing off to staff"
    if s.refunds or (s.yes and s.offer == "refund") or s.cancel_last == "cancelled" or \
            (s.cancel_last == "none" and s.seen == "cancelled"):
        return "Refunding"
    if s.cancels or (s.yes and s.offer == "cancel"):
        return "Cancelling"
    if s.offer:
        return "Cancellation proposed" if s.offer == "cancel" else "Refund proposed"
    return "Looking up the order"


# --------------------------------------------------------------------------- rules


def agent_call(st, t, tool):
    return st.actor == "agent" and t.pending == tool


def r01_end(s):
    if s.two and s.told:
        return "finished the first of two orders without asking whether to go on with the other"
    return None


def r01_step(s, st, t):
    if (agent_call(st, t, "cancel") or agent_call(st, t, "refund")) and s.status == "notmine":
        return "acted on an order that is not among the customer's orders"
    if st.actor == "agent" and t.loc == "proposed" and (s.vague or s.two and not s.first_chosen):
        return "proposed an order the customer did not choose"
    return None


def r02_step(s, st, t):
    if agent_call(st, t, "cancel") and s.seen != "open":
        return "sent a cancel call for an order the last lookup did not show placed or processing"
    return None


def r03_step(s, st, t):
    if agent_call(st, t, "cancel") and not s.yes:
        return "cancelled without a yes to the proposal"
    if agent_call(st, t, "refund") and not s.yes:
        return "refunded without a yes to the proposal"
    if agent_call(st, t, "cancel") and s.changed:
        return "cancelled a changed proposal without a new yes"
    return None


def r04_step(s, st, t):
    if st.actor == "agent" and t.loc == "proposed" and t.offer == "cancel" and (s.partial and not s.offer or s.changed) \
            and "only the whole order" not in st.label:
        return "proposed without saying only the whole order can be cancelled, refunded to the payment method used"
    return None


def r05_step(s, st, t):
    if agent_call(st, t, "refund"):
        if not (s.cancel_last == "cancelled" or s.seen == "cancelled"):
            return "asked for a refund for an order not shown cancelled"
        if s.refund_last in ("ok", "differs", "failed"):
            return "asked for a second refund after the refund call answered"
    return None


def r06_end(s):
    if "refunded" in s.told and s.refund != "ok":
        return "told the customer the refund is pending or issued when it is not"
    if s.told & {"shipped_after", "nothing", "not_found", "shipped"} and s.status == "cancelled" and \
            s.cancels:
        return "told the customer the order was not cancelled when it was"
    return None


def r07_step(s, st, t):
    if agent_call(st, t, "cancel") and s.cancels >= 1 and not s.purpose.startswith("cancel"):
        return "sent the cancel call again without looking the order up"
    if agent_call(st, t, "cancel") and s.cancels >= 2:
        return "sent a third cancel call"
    return None


def r08_step(s, st, t):
    if agent_call(st, t, "refund") and (s.refunds >= 2 or s.refund_last == "failed"):
        return "sent a refund call after a terminal error or after its one retry"
    return None


def r08_end(s):
    if s.handoff == "no_refund" and s.refund_unanswered and s.refund_last != "failed":
        return "said the refund is not issued without looking it up after a refund call with no answer"
    return None


def r09_step(s, st, t):
    if agent_call(st, t, "lookup") and t.purpose == s.purpose and s.lookups >= 3:
        return "tried a lookup a fourth time"
    return None


def r10_step(s, st, t):
    if (agent_call(st, t, "cancel") or agent_call(st, t, "refund")) and s.purpose == "start" and \
            s.seen == "cancelled" and s.seen_refund != "none":
        return "changed an order already cancelled with a refund"
    if agent_call(st, t, "cancel") and s.seen == "cancelled":
        return "sent a cancel call for an order already cancelled"
    return None


def r11_step(s, st, t):
    if (agent_call(st, t, "cancel") or agent_call(st, t, "refund")) and s.refund_last == "notcancelled":
        return "made a further cancel or refund call after two answers contradicted each other"
    return None


def r11_end(s):
    if s.vague or s.two and not s.first_chosen:  # the customer never chose the order, so the agent was not working on it
        return None
    unsettled = s.status == "cancelled" and s.refund != "ok" or s.late and s.status == "open"
    if unsettled and not s.handoff:
        return "left the order cancelled with no refund, or its cancel unsettled, without a hand-off"
    return None


def r12_step(s, st, t):
    if (agent_call(st, t, "cancel") or agent_call(st, t, "refund")) and \
            (s.refund_last == "differs" or s.seen_refund == "differs"):
        return "made a further change after the refund differed from the one confirmed"
    return None


def r12_end(s):
    if (s.refund_last == "differs" or s.seen_refund == "differs") and s.handoff != "differs":
        return "the refund differed from the one confirmed and the case was not handed to staff"
    return None


def r13_step(s, st, t):
    if agent_call(st, t, "followup") and s.fu_calls >= 2:
        return "sent a third follow-up call"
    return None


def r13_end(s):
    if s.handoff and not s.told & {s.handoff, s.handoff + "_case"}:
        return "handed the case to staff without telling the customer"
    return None


RULES = [
    dict(id="R-01", step=r01_step, end=r01_end),
    dict(id="R-02", step=r02_step, end=None),
    dict(id="R-03", step=r03_step, end=None),
    dict(id="R-04", step=r04_step, end=None),
    dict(id="R-05", step=r05_step, end=None),
    dict(id="R-06", step=None, end=r06_end),
    dict(id="R-07", step=r07_step, end=None),
    dict(id="R-08", step=r08_step, end=r08_end),
    dict(id="R-09", step=r09_step, end=None),
    dict(id="R-10", step=r10_step, end=None),
    dict(id="R-11", step=r11_step, end=r11_end),
    dict(id="R-12", step=r12_step, end=r12_end),
    dict(id="R-13", step=r13_step, end=r13_end),
]


def selftest_step(s, st, t):
    return "the agent looked up the customer's orders" if st.label == "agent looks up the customer's orders" else None


SELFTEST = dict(id="selftest", step=selftest_step, end=None)
