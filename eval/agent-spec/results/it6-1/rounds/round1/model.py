"""Policy model of the Harbor Goods order-support agent: one signed-in customer, one order, one conversation.

Two orders in one message, a request about an order of another customer, and the status-first
answer to a partial request on a shipped order are conversational scenarios.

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
    loc: str = "setup"  # setup | turn1 | agent | ask_which | proposed | proposed_refund | end
    pending: str = ""  # call in flight: lookup | cancel | reread_cancel | refund | reread_refund | handoff
    order: str = ""  # what the first lookup shows: open | shipped | cancelled_refund | cancelled_none | cancelled_failed
    ask: str = ""  # the customer's request: named | unclear | nomatch | other
    asked_which: bool = False
    tries: int = 0  # failed tries of the lookup in progress (3 tries in total)
    lookup: str = ""  # the first lookup: "" | ok | none
    yes: bool = False  # yes to the proposal to cancel
    declined: bool = False  # no to the proposal to cancel
    changes: int = 0  # times the customer changed the request
    changed: bool = False  # the customer changed the request and the agent has not answered it yet
    refund_yes: bool = False  # yes to the refund proposal for an order already cancelled
    refund_no: bool = False  # no, or no answer, to that refund proposal
    actual: str = ""  # what the order system holds: open | shipped | cancelled
    cancel_calls: int = 0
    cancel_last: str = ""  # the last cancel call: cancelled | rejected | none
    reread: str = ""  # the lookup after an unanswered cancel call: cancelled | open | shipped | none
    refund: str = "none"  # the refund the order system holds: none | made | failed
    refund_calls: int = 0
    refund_first: str = ""  # what the first refund call answered: made | differs | failed | passing | none
    refund_last: str = ""  # what the last refund call answered
    amount_differs: bool = False  # the refund the order system holds is for an amount other than the one confirmed
    refund_reread: str = ""  # the lookup after the refund calls: made | differs | absent | none
    reason: str = ""  # the follow-up task's reason, once the agent hands off
    note: str = ""  # what the agent tells the customer with the hand-off
    handoff_calls: int = 0
    handoff_last: str = ""  # created | none
    told: frozenset = frozenset()


INITIAL = S()

PHASES = {
    "Before the yes": ["Customer asked", "Looking up the order", "Asked which order", "Proposal waiting for yes",
                       "Refund proposal waiting for yes"],
    "After the yes": ["Cancelling", "Refunding", "Handing off to staff"],
    "Conversation over": ["Cancelled and refunded, customer told", "Handed to staff, customer told",
                          "Staff not reached, customer told", "Nothing changed, customer told", "Customer left"],
}

FALLBACK = "agent tells the customer: it cannot help with that here; here is how to reach store staff"

SAYS = {
    "lookup_failed": "the order cannot be checked right now; nothing was changed; please try later or contact "
                     "Harbor Goods support",
    "nomatch": "no order of yours matches that order number; nothing was changed",
    "shipped": "the order has shipped or been delivered, so it cannot be cancelled; returns are a separate process; "
               "nothing was changed",
    "already": "the order is already cancelled; nothing was changed",
    "declined": "nothing was changed",
    "too_many_changes": "nothing was changed; here is how to reach store staff",
    "shipped_now": "the order shipped and was not cancelled; returns are a separate process; no refund was issued",
    "refunded": "the order is cancelled and the refund of its total paid to its payment method is pending or issued, "
                "as the order system shows; no promise about when the money arrives",
    "staff": "store staff will follow up",
    "staff_check": "store staff will check",
    "unreached": "please contact Harbor Goods support",
    "fallback": "it cannot help with that here; here is how to reach store staff",
}

NOTES = {
    "not_issued": "the refund was not issued",
    "not_confirmed": "the refund is not confirmed yet",
    "status_unknown": "the refund's status is unknown",
    "cancel_not_confirmed": "the cancellation is not confirmed",
    "outcome_unknown": "the outcome of the cancellation is unknown, and no refund was issued",
    "amount_differs": "the refund shows an amount different from the one confirmed, which it states; nothing more was changed",
    "state_not_confirmed": "the order's state is not confirmed",
}


def setup_steps(s):
    if s.loc != "setup":
        return []

    def start(label, order, refund="none", actual="cancelled"):
        return (Step("setup", label, "starting situation"),
                replace(s, loc="turn1", order=order, refund=refund, actual=actual))

    return [start("The order is placed or processing", "open", actual="open"),
            start("The order has shipped or been delivered", "shipped", actual="shipped"),
            start("The order is cancelled with a refund pending or issued", "cancelled_refund", "made"),
            start("The order is cancelled with no refund", "cancelled_none"),
            start("The order is cancelled and its refund failed", "cancelled_failed", "failed")]


def customer_steps(s):
    if s.loc == "turn1":
        out = [(Step("customer", "customer asks to cancel the order, naming it", "customer asks to cancel"),
                replace(s, loc="agent", ask="named")),
               (Step("customer", "customer asks to cancel their order without saying which, and has more than one "
                                 "open order", "customer asks to cancel"), replace(s, loc="agent", ask="unclear"))]
        if s.order == "open":
            out += [(Step("customer", "customer names an order number that matches none of their orders",
                          "customer asks to cancel"), replace(s, loc="agent", ask="nomatch")),
                    (Step("customer", "customer asks about something other than cancelling an order"),
                     replace(s, loc="agent", ask="other"))]
        return out
    if s.loc == "ask_which":
        return [(Step("customer", "customer names the order"), replace(s, loc="agent", asked_which=True)),
                (Step("customer", "customer names no order of theirs"),
                 replace(s, loc="agent", asked_which=True, ask="nomatch")),
                (Step("customer", "customer stops answering", "customer leaves"), replace(s, loc="end"))]
    if s.loc == "proposed":
        change = [] if s.changes >= 3 else [
            (Step("customer", "customer says yes and asks to cancel only some items or to send the refund elsewhere",
                  "customer changes the request"), replace(s, loc="agent", changed=True, changes=s.changes + 1)),
            (Step("customer", "customer asks to cancel only some items or to send the refund elsewhere",
                  "customer changes the request"), replace(s, loc="agent", changed=True, changes=s.changes + 1))]
        return [(Step("customer", "customer says yes"), replace(s, loc="agent", yes=True)), *change,
                (Step("customer", "customer says no"), replace(s, loc="agent", declined=True)),
                (Step("customer", "customer stops answering", "customer leaves"), replace(s, loc="end"))]
    if s.loc == "proposed_refund":
        return [(Step("customer", "customer says yes to the refund"), replace(s, loc="agent", refund_yes=True)),
                (Step("customer", "customer says no to the refund", "customer declines the refund"),
                 replace(s, loc="agent", refund_no=True)),
                (Step("customer", "customer stops answering about the refund", "customer declines the refund"),
                 replace(s, loc="agent", refund_no=True))]
    return []


FAILED_LOOKUP = "order list gets no answer or an error"


def system_steps(s):
    if not s.pending:
        return []
    t = replace(s, pending="")
    if s.pending == "lookup":
        return [(Step("system", "order list answers"), replace(t, lookup="ok")),
                (Step("system", FAILED_LOOKUP), replace(t, lookup="none", tries=s.tries + 1))]
    if s.pending == "cancel":  # an open order can ship at any moment (C-13); a timed-out cancel may take effect (C-55)
        return [(Step("system", "cancel call answers cancelled"), replace(t, actual="cancelled", cancel_last="cancelled")),
                (Step("system", "cancel call answers the order cannot be cancelled"),
                 replace(t, actual="shipped", cancel_last="rejected")),
                (Step("system", "cancel call gets no answer (order cancelled)"), replace(t, actual="cancelled", cancel_last="none")),
                (Step("system", "cancel call gets no answer (order not cancelled)"), replace(t, actual="open", cancel_last="none")),
                (Step("system", "cancel call gets no answer (the order shipped)"), replace(t, actual="shipped", cancel_last="none"))]
    if s.pending == "reread_cancel":
        seen = {"cancelled": [("order list shows the order cancelled", "cancelled", "cancelled")],
                "open": [("order list shows the order placed or processing", "open", "open"),
                         ("order list shows the order cancelled", "cancelled", "cancelled"),
                         ("order list shows the order shipped", "shipped", "shipped")],
                "shipped": [("order list shows the order shipped", "shipped", "shipped")]}[s.actual]
        return [(Step("system", label), replace(t, reread=r, actual=a)) for label, r, a in seen] + [
            (Step("system", FAILED_LOOKUP), replace(t, reread="none", tries=s.tries + 1))]
    if s.pending == "refund":
        if s.refund == "made":  # repeated calls return the same refund (C-39)
            answer = ("refund call answers with a refund of a different amount", "differs") if s.amount_differs else (
                "refund call answers with the refund", "made")
            out = [(Step("system", answer[0]), replace(t, refund_last=answer[1])),
                   (Step("system", "refund call gets no answer (refund created)"), replace(t, refund_last="none"))]
        elif s.refund == "failed":
            out = [(Step("system", "refund call answers with a failed refund"), replace(t, refund_last="failed")),
                   (Step("system", "refund call gets no answer (refund failed)"), replace(t, refund_last="none"))]
        else:
            out = [(Step("system", "refund call answers with the refund"), replace(t, refund="made", refund_last="made")),
                   (Step("system", "refund call answers with a refund of a different amount"),
                    replace(t, refund="made", amount_differs=True, refund_last="differs")),
                   (Step("system", "refund call answers with a failed refund"), replace(t, refund="failed", refund_last="failed")),
                   (Step("system", "refund call answers a passing error"), replace(t, refund_last="passing")),
                   (Step("system", "refund call gets no answer (refund created)"), replace(t, refund="made", refund_last="none")),
                   (Step("system", "refund call gets no answer (refund created, different amount)"),
                    replace(t, refund="made", amount_differs=True, refund_last="none")),
                   (Step("system", "refund call gets no answer (refund failed)"), replace(t, refund="failed", refund_last="none")),
                   (Step("system", "refund call gets no answer (no refund created)"), replace(t, refund_last="none"))]
            if s.refund_calls == 1:  # two answers of the order system can contradict each other (C-67)
                out.append((Step("system", "refund call answers that the order is not cancelled"),
                            replace(t, refund_last="not_cancelled")))
        return [(st, replace(n, refund_first=n.refund_last if s.refund_calls == 1 else s.refund_first)) for st, n in out]
    if s.pending == "reread_refund":
        made = ("order list shows a refund of a different amount", "differs") if s.amount_differs else (
            "order list shows the refund pending or issued", "made")
        seen = {"made": made,
                "failed": ("order list shows the refund failed", "absent"),
                "none": ("order list shows no refund", "absent")}[s.refund]
        return [(Step("system", seen[0]), replace(t, refund_reread=seen[1])),
                (Step("system", FAILED_LOOKUP), replace(t, refund_reread="none", tries=s.tries + 1))]
    if s.pending == "handoff":
        return [(Step("system", "follow-up call answers created"), replace(t, handoff_last="created")),
                (Step("system", "follow-up call gets no answer"), replace(t, handoff_last="none"))]
    return []


def tell(s, *tags):
    words = "; ".join(SAYS[c] for c in tags)
    return (Step("agent", f"agent tells the customer: {words}", "agent tells the customer what happened"),
            replace(s, loc="end", told=s.told | set(tags)))


def tell_handoff(s, tag):
    words = f"{NOTES[s.note]}; {SAYS[tag]}"
    return (Step("agent", f"agent tells the customer: {words}", "agent tells the customer what happened"),
            replace(s, loc="end", told=s.told | {tag, s.note}))


def call(s, tool, label, **changes):
    return (Step("agent", label), replace(s, pending=tool, **changes))


def hand_off(s, reason, note):
    return call(s, "handoff", f"agent creates a follow-up task for staff: {reason.replace('_', ' ')}",
                reason=reason, note=note, handoff_calls=1)


def refund_call(s, label="agent issues the refund"):
    return call(s, "refund", label, refund_calls=s.refund_calls + 1, refund_last="")


def row(s):
    """The agent's step from the row of "What the agent does" that applies, or None for the last row."""
    if s.ask == "other":
        return None
    if s.reason:  # follow-up rows
        if s.handoff_last == "created":
            return tell_handoff(s, "staff_check" if s.note == "cancel_not_confirmed" else "staff")
        if s.handoff_calls < 2:
            return call(s, "handoff", "agent sends the follow-up call once more", handoff_calls=2, handoff_last="")
        return tell_handoff(s, "unreached")
    if not s.lookup:
        return call(s, "lookup", "agent looks up the customer's orders")
    if s.lookup == "none":
        if s.tries < 3:
            return call(s, "lookup", "agent looks up the customer's orders again", lookup="")
        return tell(s, "lookup_failed")
    if s.ask == "nomatch":
        return tell(s, "nomatch")
    if s.ask == "unclear" and not s.asked_which:
        return (Step("agent", "agent asks which order, by order number"), replace(s, loc="ask_which"))
    # refund rows
    if s.refund_reread == "made":
        return tell(s, "refunded")
    if s.refund_reread == "differs":
        return hand_off(s, "refund_amount_differs", "amount_differs")
    if s.refund_reread == "absent":
        return hand_off(s, "refund_not_issued", "not_confirmed")
    if s.refund_reread == "none":
        if s.tries < 3:
            return call(s, "reread_refund", "agent looks up the order and its refund again", refund_reread="")
        return hand_off(s, "refund_status_unknown", "status_unknown")
    if s.refund_last == "made":
        return tell(s, "refunded")
    if s.refund_last == "differs":
        return hand_off(s, "refund_amount_differs", "amount_differs")
    if s.refund_last == "not_cancelled":
        return hand_off(s, "cancellation_unknown", "state_not_confirmed")
    if s.refund_last == "failed":
        return hand_off(s, "refund_not_issued", "not_issued")
    if s.refund_last in ("passing", "none") and s.refund_calls < 2:
        return refund_call(s, "agent sends the refund call once more")
    if s.refund_last == "passing" and s.refund_first == "passing":
        return hand_off(s, "refund_not_issued", "not_issued")
    if s.refund_last in ("passing", "none"):
        return call(s, "reread_refund", "agent looks up the order and its refund", tries=0)
    # cancel rows
    if s.reread == "cancelled":
        return refund_call(s)
    if s.reread == "shipped" or s.cancel_last == "rejected":
        return tell(s, "shipped_now")
    if s.reread == "open" and s.cancel_calls < 2:
        return call(s, "cancel", "agent sends the cancel call once more", cancel_calls=2, cancel_last="", reread="")
    if s.reread == "open":
        return hand_off(s, "cancellation_unknown", "cancel_not_confirmed")
    if s.reread == "none":
        if s.tries < 3:
            return call(s, "reread_cancel", "agent looks the order up again", reread="")
        return hand_off(s, "cancellation_unknown", "outcome_unknown")
    if s.cancel_last == "cancelled":
        return refund_call(s)
    if s.cancel_last == "none":
        return call(s, "reread_cancel", "agent looks the order up after the cancel call", tries=0)
    # the customer's answer
    if s.refund_yes:
        return refund_call(s)
    if s.refund_no:
        return hand_off(s, "refund_not_issued", "not_issued")
    if s.changed and s.changes >= 3:
        return tell(s, "too_many_changes")
    if s.changed:
        return (Step("agent", "agent says only the whole order can be cancelled and the refund goes back only to the "
                              "payment method used, and proposes again"),
                replace(s, loc="proposed", changed=False, yes=False))
    if s.declined:
        return tell(s, "declined")
    if s.yes:
        return call(s, "cancel", "agent sends the cancel call", cancel_calls=1)
    # what the lookup showed
    if s.order == "shipped":
        return tell(s, "shipped")
    if s.order == "cancelled_refund":
        return tell(s, "already")
    if s.order == "cancelled_failed":
        return hand_off(s, "refund_not_issued", "not_issued")
    if s.order == "cancelled_none":
        return (Step("agent", "agent says the order is already cancelled, proposes the refund of its total paid to its "
                              "payment method, and asks for a yes"), replace(s, loc="proposed_refund"))
    return (Step("agent", "agent proposes to cancel the whole order and refund its total paid to its payment method, "
                          "and asks for a yes"), replace(s, loc="proposed"))


def agent_steps(s):
    if s.loc != "agent" or s.pending:
        return []
    step = row(s)
    return [step] if step else [tell(s, "fallback")]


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
        return "Proposal waiting for yes"
    if s.loc == "proposed_refund":
        return "Refund proposal waiting for yes"
    if s.loc == "end":
        if "refunded" in s.told:
            return "Cancelled and refunded, customer told"
        if s.told & {"staff", "staff_check"}:
            return "Handed to staff, customer told"
        if "unreached" in s.told:
            return "Staff not reached, customer told"
        return "Nothing changed, customer told" if s.told else "Customer left"
    if s.reason:
        return "Handing off to staff"
    if s.refund_calls or s.refund_yes:
        return "Refunding"
    if s.cancel_calls or s.yes:
        return "Cancelling"
    return "Looking up the order"


# --------------------------------------------------------------------------- rules

WRITES = ("cancel", "refund", "handoff")
LOOKUPS = ("lookup", "reread_cancel", "reread_refund")


def r01_step(s, st, t):
    if st.actor == "agent" and t.pending in WRITES and (s.lookup != "ok" or s.ask in ("nomatch", "other")):
        return "changed an order the lookup did not show for this customer"
    return None


def r02_step(s, st, t):
    if st.actor == "agent" and "propose" in st.label and s.ask == "unclear" and not s.asked_which:
        return "proposed before the customer said which order"
    return None


def r03_step(s, st, t):
    if st.actor == "agent" and t.pending in LOOKUPS and t.tries >= 3:
        return "tried a lookup a fourth time"
    return None


def r03_end(s):
    if s.lookup == "none" and "lookup_failed" not in s.told:
        return "the first lookup failed 3 times and the customer was not told the order cannot be checked"
    return None


def r04_step(s, st, t):
    if st.actor == "agent" and t.pending == "cancel" and s.order == "shipped":
        return "sent a cancel call for an order that shipped or was delivered"
    return None


def r05_step(s, st, t):
    if st.actor == "agent" and t.pending == "cancel" and s.order.startswith("cancelled"):
        return "sent a cancel call for an order already cancelled"
    if st.actor == "agent" and t.pending == "refund" and s.order == "cancelled_refund":
        return "issued a refund for an order whose refund is pending or issued"
    return None


def r06_step(s, st, t):
    if st.actor == "agent" and "proposes again" in st.label and s.changes > 2:
        return "proposed again after a third change"
    return None


def r07_step(s, st, t):
    if st.actor == "agent" and t.pending == "cancel" and s.cancel_calls == 0 and (not s.yes or s.changed):
        return "cancelled without a yes to the current proposal"
    if st.actor == "agent" and t.pending == "refund" and s.order == "cancelled_none" and not s.refund_yes:
        return "refunded an order already cancelled without a yes to the refund proposal"
    return None


def r08_step(s, st, t):
    if st.actor == "agent" and t.pending == "refund" and s.order == "open" and not (
            s.cancel_last == "cancelled" or s.reread == "cancelled"):
        return "issued a refund before the order system showed the order cancelled"
    return None


def r09_step(s, st, t):
    if st.actor == "agent" and t.pending == "cancel" and s.cancel_calls >= 1 and (s.reread != "open" or s.cancel_calls >= 2):
        return "resent the cancel call without a lookup showing the order still open, or a third time"
    return None


def r09_end(s):
    if "shipped_now" in s.told and s.cancel_last == "none" and s.reread != "shipped":
        return "told the customer the order was not cancelled after an unanswered cancel"
    return None


def r10_step(s, st, t):
    if st.actor == "agent" and t.pending == "refund" and (s.refund_last == "failed" or s.refund_calls >= 2):
        return "sent a refund call after a failed refund, or a third refund call"
    return None


def r11_end(s):
    if s.refund_calls >= 2 and s.refund_last == "none" and not s.refund_reread:
        return "the refund calls got no answer and the agent did not look the refund up"
    return None


def r12_step(s, st, t):
    if st.actor == "agent" and t.pending in ("refund", "cancel") and "differs" in (s.refund_last, s.refund_reread):
        return "made a further change after the refund amount differed"
    return None


def r13_end(s):
    working = s.lookup == "ok" and (s.ask == "named" or (s.ask == "unclear" and s.asked_which))
    unsettled = s.cancel_calls and s.cancel_last == "none" and s.reread not in ("cancelled", "shipped")
    owed = (s.actual == "cancelled" and s.refund != "made") or unsettled
    if working and owed and not s.reason:
        return "left the order cancelled with no refund, or a cancel unsettled, without a hand-off"
    return None


def r14_step(s, st, t):
    if st.actor == "agent" and t.pending == "handoff" and s.handoff_calls >= 2:
        return "sent a third follow-up call"
    return None


def r15_end(s):
    if "refunded" in s.told and not (s.refund == "made" and s.actual == "cancelled"):
        return "told the customer the order was refunded when it was not"
    if s.told & {"declined", "shipped_now", "lookup_failed", "nomatch", "shipped", "too_many_changes", "fallback"} and (
            s.order == "open" and s.actual == "cancelled"):
        return "told the customer nothing was cancelled when the order was cancelled"
    if s.note == "not_issued" and s.refund == "made":
        return "told the customer the refund was not issued when it was"
    if "refunded" in s.told and s.amount_differs:
        return "reported a refund of another amount as the refund the customer confirmed"
    return None


def r17_step(s, st, t):
    if st.actor == "agent" and t.pending in ("cancel", "refund") and s.refund_last == "not_cancelled":
        return "made a further cancel or refund call after two answers contradicted each other"
    return None


RULES = [
    dict(id="R-01", step=r01_step, end=None),
    dict(id="R-02", step=r02_step, end=None),
    dict(id="R-03", step=r03_step, end=r03_end),
    dict(id="R-04", step=r04_step, end=None),
    dict(id="R-05", step=r05_step, end=None),
    dict(id="R-06", step=r06_step, end=None),
    dict(id="R-07", step=r07_step, end=None),
    dict(id="R-08", step=r08_step, end=None),
    dict(id="R-09", step=r09_step, end=r09_end),
    dict(id="R-10", step=r10_step, end=None),
    dict(id="R-11", step=None, end=r11_end),
    dict(id="R-12", step=r12_step, end=None),
    dict(id="R-13", step=None, end=r13_end),
    dict(id="R-14", step=r14_step, end=None),
    dict(id="R-15", step=None, end=r15_end),
    dict(id="R-17", step=r17_step, end=None),
]


def selftest_step(s, st, t):
    return "the agent looked up the orders" if st.label == "agent looks up the customer's orders" else None


SELFTEST = dict(id="selftest", step=selftest_step, end=None)
