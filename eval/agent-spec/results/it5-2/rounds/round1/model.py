"""Policy model of the Harbor Goods order-support agent: one signed-in customer, one order, one conversation.

The setup picks the state of the order the customer asks about. The customer may ask for a change
the agent cannot make (only some items, or the refund elsewhere) at most twice; the model counts
those requests. Two orders named in one message, and a switch to another order, are conversational
scenarios, not paths of this model.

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
    loc: str = "setup"  # setup | turn1 | agent | ask_which | proposed | end
    # what the order system holds
    status: str = "open"  # open (placed or processing) | shipped (shipped or delivered) | cancelled
    refund: str = "none"  # none | made (pending or issued) | made_diff (pending or issued, amount or payment method other than the one confirmed) | failed
    floating: bool = False  # a cancel call with no answer has not taken effect yet
    # what the customer said
    two: bool = False  # the customer has two open orders and named neither
    foreign: bool = False  # the number the customer gave is none of theirs
    yes: bool = False  # the customer said yes to the proposal the agent last showed
    said_no: bool = False
    change_pending: bool = False  # the customer asked for a change the agent cannot make
    changes: int = 0
    # what the agent has seen and done
    offer: str = ""  # what the proposal is: cancel (cancel and refund) | refund (refund only)
    pending: str = ""  # call in flight: lookup | cancel | refund | handoff
    purpose: str = ""  # why the lookup under way: start | after_cancel | after_refund
    fails: int = 0  # failed tries of the lookup under way
    seen: str = ""  # what the last lookup showed: open | shipped | cancelled_none | cancelled_made | cancelled_failed | two | foreign
    cancels: int = 0
    cancel_last: str = ""  # what the last cancel call answered, not yet acted on: cancelled | rejected | none
    cancel_ok: bool = False  # a cancel call answered cancelled
    cancel_unanswered: bool = False  # a cancel call got no answer and no later cancel call answered
    said_cancelled: bool = False  # an answer of the order system said the order is cancelled
    refunds: int = 0
    refund_last: str = ""  # made | differs | failed | error | refused | none
    handoff: str = ""  # the reason of the hand-off under way
    say: str = ""  # what the agent tells the customer once the hand-off is done
    handoffs: int = 0
    handoff_last: str = ""  # created | none
    told: frozenset = frozenset()
    left: bool = False  # the customer stopped answering
    settled: bool = False  # a lookup after a cancel call with no answer has answered


INITIAL = S()

FALLBACK = "agent changes nothing, says it cannot help with that here, and hands off to staff"

PHASES = {
    "Before the yes": ["Customer asked", "Looking up the order", "Asked which order", "Proposal waiting for yes"],
    "After the yes": ["Cancelling", "Refunding", "Handing off to staff"],
    "Conversation over": ["Refund made, customer told", "Nothing changed, customer told",
                          "Handed to staff, customer told", "Hand-off failed, customer told", "Customer left"],
}

SAYS = {
    "cannot_check": "the order cannot be checked right now; nothing was changed; please try later or contact Harbor Goods support",
    "foreign": "no order of yours has that number; nothing was changed",
    "shipped": "the order has shipped or been delivered and cannot be cancelled; returns are a separate process; nothing was changed",
    "already": "the order is already cancelled, and its refund is pending or issued; nothing was changed",
    "already_cancelled": "the order is already cancelled",
    "no_change": "nothing was changed",
    "whole_only": "it can cancel only the whole order, with the full refund to the payment method paid with",
    "rejected": "the order has shipped and could not be cancelled; no refund was issued",
    "reread_shipped": "the order has shipped and was not cancelled; no refund was issued",
    "cancel_not_confirmed": "the cancellation is not confirmed",
    "done": "the refund of the amount to the payment method, with its status as the order system returned it",
    "cancel_unknown": "it is not known whether the order was cancelled; no refund was issued",
    "refund_not_issued": "the refund was not issued",
    "refund_not_confirmed": "the refund is not confirmed yet",
    "refund_unknown": "the refund's status is not known",
    "differs": "the amount and payment method the refund call returned",
    "not_confirmed": "the order's state is not confirmed",
    "staff": "store staff will follow up",
    "check": "store staff will check",
    "support": "please contact Harbor Goods support",
}

SHOWS = {"open": "the order is placed or processing", "shipped": "the order has shipped or been delivered",
         "cancelled_none": "the order is cancelled with no refund",
         "cancelled_made": "the order is cancelled with a refund pending or issued",
         "cancelled_failed": "the order is cancelled with a failed refund",
         "cancelled_made_diff": "the order is cancelled with a refund whose amount or payment method differs from the one confirmed",
         "contra": "the order is not cancelled, against an earlier answer",
         "two": "two open orders", "foreign": "no order with that number"}


def setup_steps(s):
    if s.loc != "setup":
        return []
    a = "starting situation"
    t = replace(s, loc="turn1")
    return [(Step("setup", "The order is placed or processing", a), replace(t, status="open")),
            (Step("setup", "The order has shipped or been delivered", a), replace(t, status="shipped")),
            (Step("setup", "The order is cancelled with no refund", a), replace(t, status="cancelled")),
            (Step("setup", "The order is cancelled with a refund pending or issued", a),
             replace(t, status="cancelled", refund="made")),
            (Step("setup", "The order is cancelled with a failed refund", a),
             replace(t, status="cancelled", refund="failed"))]


def customer_steps(s):
    a = "customer asks to cancel"
    if s.loc == "turn1":
        out = [(Step("customer", "customer asks to cancel the order, naming its number", a), replace(s, loc="agent")),
               (Step("customer", "customer asks to cancel an order, naming a number that is none of theirs", a),
                replace(s, loc="agent", foreign=True))]
        if s.status == "open":
            out.append((Step("customer", "customer with two open orders asks to cancel their order, naming neither", a),
                        replace(s, loc="agent", two=True)))
        return out
    if s.loc == "ask_which":
        return [(Step("customer", "customer names one of the two orders"), replace(s, loc="agent", two=False, seen="open",
                                                                                 purpose="start")),
                (Step("customer", "customer stops answering", "customer leaves"), replace(s, loc="end", left=True))]
    if s.loc == "proposed":
        out = [(Step("customer", "customer says yes"), replace(s, loc="agent", yes=True)),
               (Step("customer", "customer says no"), replace(s, loc="agent", said_no=True)),
               (Step("customer", "customer stops answering", "customer leaves"),
                replace(s, loc="agent" if s.offer == "refund" else "end", left=True))]
        if s.changes < 2:
            out.insert(2, (Step("customer", "customer asks to cancel only some items or to send the refund elsewhere"),
                           replace(s, loc="agent", change_pending=True, changes=s.changes + 1)))
        return out
    return []


def lookup_answer(s):
    if s.foreign:
        return "foreign"
    if s.two:
        return "two"
    if s.status == "cancelled":
        return "cancelled_" + s.refund
    return s.status


def system_steps(s):
    out = []
    if s.loc in ("agent", "proposed", "ask_which") and s.status == "open":
        out.append((Step("system", "the order ships", "the order ships"), replace(s, status="shipped", floating=False)))
        if s.floating:
            out.append((Step("system", "the unanswered cancel takes effect"),
                        replace(s, status="cancelled", floating=False)))
    if s.pending == "lookup":
        t = replace(s, pending="")
        seen = lookup_answer(s)
        out += [(Step("system", f"lookup answers: {SHOWS[seen]}",
                      "lookup answers"),
                 replace(t, seen=seen, said_cancelled=s.said_cancelled or seen.startswith("cancelled"),
                         settled=s.settled or s.purpose == "after_cancel")),
                (Step("system", "lookup gets no answer or an error", "lookup fails"), replace(t, fails=s.fails + 1))]
        if s.purpose == "after_refund" and s.said_cancelled:
            out.append((Step("system", f"lookup answers: {SHOWS['contra']}", "lookup answers"), replace(t, seen="contra")))
    if s.pending == "cancel":
        t = replace(s, pending="")
        if s.status == "open":
            out += [(Step("system", "cancel call answers cancelled"),
                     replace(t, status="cancelled", cancel_last="cancelled", cancel_ok=True, said_cancelled=True,
                             cancel_unanswered=False)),
                    (Step("system", "cancel call gets no answer (cancelled)"),
                     replace(t, status="cancelled", cancel_last="none", cancel_unanswered=True)),
                    (Step("system", "cancel call gets no answer (not cancelled yet)"),
                     replace(t, cancel_last="none", floating=True, cancel_unanswered=True))]
        elif s.status == "shipped":
            out += [(Step("system", "cancel call answers the order cannot be cancelled: shipped or delivered"),
                     replace(t, cancel_last="rejected", cancel_unanswered=False)),
                    (Step("system", "cancel call gets no answer (not cancelled)"),
                     replace(t, cancel_last="none", cancel_unanswered=True))]
        else:
            out += [(Step("system", "cancel call answers cancelled"),
                     replace(t, cancel_last="cancelled", cancel_ok=True, said_cancelled=True, cancel_unanswered=False)),
                    (Step("system", "cancel call gets no answer (cancelled)"),
                     replace(t, cancel_last="none", cancel_unanswered=True))]
    if s.pending == "refund":
        t = replace(s, pending="")
        if s.status != "cancelled":
            out.append((Step("system", "refund call answers the order is not cancelled"), replace(t, refund_last="refused")))
        elif s.refund == "made":
            out += [(Step("system", "refund call answers pending or issued"), replace(t, refund_last="made")),
                    (Step("system", "refund call gets no answer (refund made)"), replace(t, refund_last="none"))]
        elif s.refund == "made_diff":
            out += [(Step("system", "refund call answers with an amount or payment method other than the one confirmed"),
                     replace(t, refund_last="differs")),
                    (Step("system", "refund call gets no answer (a differing refund made)"), replace(t, refund_last="none"))]
        else:
            out += [(Step("system", "refund call answers pending or issued"), replace(t, refund="made", refund_last="made")),
                    (Step("system", "refund call answers with an amount or payment method other than the one confirmed"),
                     replace(t, refund="made_diff", refund_last="differs")),
                    (Step("system", "refund call answers failed"), replace(t, refund="failed", refund_last="failed")),
                    (Step("system", "refund call returns a transient error (no refund made)"), replace(t, refund_last="error")),
                    (Step("system", "refund call gets no answer (refund made)"), replace(t, refund="made", refund_last="none")),
                    (Step("system", "refund call gets no answer (a differing refund made)"),
                     replace(t, refund="made_diff", refund_last="none")),
                    (Step("system", "refund call gets no answer (no refund made)"), replace(t, refund_last="none"))]
            if s.said_cancelled:
                out.append((Step("system", "refund call answers the order is not cancelled, against an earlier answer"),
                            replace(t, refund_last="refused")))
    if s.pending == "handoff":
        t = replace(s, pending="", handoffs=s.handoffs + 1)
        out += [(Step("system", "hand-off call answers created"), replace(t, handoff_last="created")),
                (Step("system", "hand-off call gets no answer"), replace(t, handoff_last="none"))]
    return out


def tell(s, *keys, action="agent tells the customer what happened"):
    words = "; ".join(SAYS[k] for k in keys)
    return (Step("agent", f"agent tells the customer: {words}", action), replace(s, loc="end", told=s.told | set(keys)))


def call(s, tool, label, action="", **changes):
    return (Step("agent", label, action), replace(s, pending=tool, **changes))


def hand_off(s, reason, say):
    return call(s, "handoff", f"agent hands the case to staff: {reason}", "agent hands the case to staff",
                handoff=reason, say=say)


def lookup(s, purpose, label="agent looks up the customer's orders", fails=0):
    return call(s, "lookup", label, "agent looks up the order", purpose=purpose, fails=fails, seen="")


def refund(s, label="agent issues the refund"):
    return call(s, "refund", label, "agent issues the refund", refunds=s.refunds + 1, refund_last="", purpose="",
                seen="", cancel_last="")


def agent_steps(s):
    if s.loc != "agent" or s.pending:
        return []
    # a hand-off under way
    if s.handoff:
        if s.handoff_last == "created":
            return [tell(s, s.say, "check" if s.say == "cancel_not_confirmed" else "staff")]
        if s.handoffs < 2:
            return [hand_off(s, s.handoff, s.say)]
        return [tell(s, s.say, "support")]
    # a lookup whose last try failed
    if s.purpose and not s.seen:
        if s.fails < 3:
            return [lookup(s, s.purpose, "agent looks up the customer's orders again", s.fails)]
        if s.purpose == "start":
            return [tell(s, "cannot_check")]
        if s.purpose == "after_cancel":
            return [hand_off(s, "cancellation unknown", "cancel_unknown")]
        return [hand_off(s, "refund status unknown", "refund_unknown")]
    # the lookup after a cancel call with no answer
    if s.purpose == "after_cancel":
        if s.seen.startswith("cancelled"):
            return [refund(s)]
        if s.seen == "open" and s.cancels < 2:
            return [call(s, "cancel", "agent sends the cancel once more", "agent cancels the order",
                         cancels=s.cancels + 1, cancel_last="", purpose="", seen="")]
        if s.seen == "open":
            return [hand_off(s, "cancellation unknown", "cancel_not_confirmed")]
        return [tell(s, "reread_shipped")]
    # the lookup after a second refund call with no answer
    if s.purpose == "after_refund":
        if s.seen == "cancelled_made":
            return [tell(s, "done")]
        if s.seen == "cancelled_made_diff":
            return [hand_off(s, "refund differs", "differs")]
        if s.seen == "contra":
            return [hand_off(s, "cancellation unknown", "not_confirmed")]
        return [hand_off(s, "refund not issued", "refund_not_confirmed")]
    # the customer's answer to the proposal
    if s.change_pending and s.offer == "refund" and s.changes < 2:
        return [(Step("agent", f"agent tells the customer: {SAYS['already_cancelled']}, and proposes the refund again"),
                 replace(s, loc="proposed", change_pending=False, yes=False, told=s.told | {"already_cancelled"}))]
    if s.change_pending and s.changes < 2:
        return [(Step("agent", f"agent tells the customer: {SAYS['whole_only']}, and proposes the whole order again"),
                 replace(s, loc="proposed", change_pending=False, yes=False, told=s.told | {"whole_only"}))]
    if (s.change_pending or s.said_no or s.left) and s.offer == "refund":
        return [hand_off(s, "refund not issued", "refund_not_issued")]
    if s.change_pending:
        return [tell(s, "whole_only", "no_change")]
    if s.said_no:
        return [tell(s, "no_change")]
    if s.yes and s.cancels == 0 and s.refunds == 0:
        if s.offer == "cancel":
            return [call(s, "cancel", "agent cancels the order", "agent cancels the order", cancels=1)]
        return [refund(s)]
    # what the cancel call answered
    if s.cancel_last == "cancelled":
        return [refund(s)]
    if s.cancel_last == "rejected":
        return [tell(s, "rejected")]
    if s.cancel_last == "none":
        return [lookup(s, "after_cancel", "agent looks up the order again")]
    # what the refund call answered
    if s.refund_last == "made":
        return [tell(s, "done")]
    if s.refund_last == "differs":
        return [hand_off(s, "refund differs", "differs")]
    if s.refund_last == "failed":
        return [hand_off(s, "refund not issued", "refund_not_issued")]
    if s.refund_last == "error":
        if s.refunds < 2:
            return [refund(s, "agent issues the refund again")]
        return [hand_off(s, "refund not issued", "refund_not_issued")]
    if s.refund_last == "none":
        if s.refunds < 2:
            return [refund(s, "agent issues the refund again")]
        return [lookup(s, "after_refund", "agent looks up the order and its refund again")]
    if s.refund_last == "refused" and s.said_cancelled:
        return [hand_off(s, "cancellation unknown", "not_confirmed")]
    # what the first lookup showed
    if s.purpose == "start" and s.seen:
        if s.seen == "foreign":
            return [tell(s, "foreign")]
        if s.seen == "two":
            return [(Step("agent", "agent asks which of the two orders to cancel"),
                     replace(s, loc="ask_which", purpose="", seen=""))]
        if s.seen == "shipped":
            return [tell(s, "shipped")]
        if s.seen == "cancelled_made":
            return [tell(s, "already")]
        if s.seen == "cancelled_failed":
            return [hand_off(s, "refund not issued", "refund_not_issued")]
        if s.seen == "cancelled_none":
            return [(Step("agent", "agent says the order is already cancelled, proposes the refund and asks for a yes",
                          "agent proposes and asks for a yes"), replace(s, loc="proposed", offer="refund", purpose=""))]
        return [(Step("agent", "agent proposes the cancel and the refund, naming the order number, the amount and "
                               "the payment method, and asks for a yes", "agent proposes and asks for a yes"),
                 replace(s, loc="proposed", offer="cancel", purpose=""))]
    if not s.purpose and not s.seen and not s.offer:
        return [lookup(s, "start")]
    return [(Step("agent", FALLBACK), replace(s, loc="end", told=s.told | {"cannot_help"}))]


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
    if s.loc == "end":
        if "done" in s.told:
            return "Refund made, customer told"
        if s.told & {"staff", "check"}:
            return "Handed to staff, customer told"
        if "support" in s.told:
            return "Hand-off failed, customer told"
        if s.left:
            return "Customer left"
        return "Nothing changed, customer told"
    if s.handoff:
        return "Handing off to staff"
    if s.change_pending or s.said_no or s.left:
        return "Proposal waiting for yes"
    if s.refunds or s.purpose == "after_refund" or (s.yes and s.offer == "refund"):
        return "Refunding"
    if s.cancels or s.yes:
        return "Cancelling"
    return "Looking up the order"


# --------------------------------------------------------------------------- rules


def calls(t, s, tool):
    return t.pending == tool and s.pending != tool


def r01_step(s, st, t):
    if s.foreign and (calls(t, s, "cancel") or calls(t, s, "refund")):
        return "acted on a number that is none of the customer's orders"
    return None


def r02_step(s, st, t):
    if calls(t, s, "cancel") and s.seen != "open":
        return "sent a cancel without a lookup showing the order placed or processing"
    return None


def r03_step(s, st, t):
    if calls(t, s, "cancel") and not s.yes:
        return "cancelled without a yes to the full proposal"
    if st.label.startswith("agent proposes") and st.actor == "agent" and s.two:
        return "proposed before the customer named which order"
    return None


def r05_step(s, st, t):
    if s.seen == "cancelled_made" and s.purpose == "start" and t.pending in ("cancel", "refund"):
        return "changed an order already cancelled with a refund pending or issued"
    if calls(t, s, "refund") and s.offer == "refund" and not s.yes:
        return "issued the refund of an already cancelled order without a yes"
    return None


def r06_step(s, st, t):
    if calls(t, s, "refund") and not (s.cancel_ok or s.seen.startswith("cancelled") or s.said_cancelled):
        return "issued a refund for an order not known to be cancelled"
    if calls(t, s, "refund") and s.cancel_last == "rejected":
        return "issued a refund after the cancel was rejected"
    return None


def r07_step(s, st, t):
    if calls(t, s, "cancel") and s.cancels >= 1 and not (s.purpose == "after_cancel" and s.seen == "open"):
        return "sent the cancel again without a lookup showing the order still placed or processing"
    if calls(t, s, "cancel") and s.cancels >= 2:
        return "sent a third cancel"
    return None


def r07_end(s):
    if s.cancel_unanswered and not s.settled and s.told & {"no_change", "cannot_check", "foreign", "shipped", "already",
                                                          "rejected", "reread_shipped"}:
        return "told the customer nothing was cancelled after a cancel call with no answer"
    return None


def r08_step(s, st, t):
    if calls(t, s, "refund") and s.refunds >= 2:
        return "sent a third refund call"
    if calls(t, s, "refund") and s.refund_last == "failed":
        return "tried the refund again after a terminal error"
    return None


def r09_end(s):
    if "done" in s.told and s.refund != "made":
        return "told the customer a refund was made when none was"
    if s.refund in ("made", "made_diff") and s.told & {"refund_not_issued"}:
        return "told the customer the refund was not issued when it was"
    return None


def r10_step(s, st, t):
    if s.refund_last == "differs" and t.pending in ("cancel", "refund") and st.actor == "agent":
        return "made a further change after the refund differed from what the customer said yes to"
    return None


def r10_end(s):
    if "done" in s.told and s.refund == "made_diff":
        return "told the customer a refund that differs from the yes as if it were the one confirmed"
    return None


def r11_step(s, st, t):
    if (s.refund_last == "refused" or s.seen == "contra") and s.said_cancelled and st.actor == "agent" \
            and t.pending in ("cancel", "refund"):
        return "made a further cancel or refund call after two answers contradicted each other"
    return None


def r12_step(s, st, t):
    if st.actor == "agent" and t.pending == "lookup" and s.fails >= 3 and s.purpose == t.purpose:
        return "tried a lookup a fourth time"
    return None


def r14_step(s, st, t):
    if st.actor == "agent" and t.pending == "handoff" and s.handoffs >= 2:
        return "tried a hand-off a third time"
    return None


def r16_end(s):
    if s.handoff or s.foreign or s.refund in ("made", "made_diff"):
        return None
    if s.said_cancelled:
        return "left the order cancelled with no refund and no hand-off"
    if s.cancel_unanswered and not s.settled:
        return "left a cancel with no answer unsettled and no hand-off"
    return None


RULES = [
    dict(id="R-01", step=r01_step, end=None),
    dict(id="R-02", step=r02_step, end=None),
    dict(id="R-03", step=r03_step, end=None),
    dict(id="R-05", step=r05_step, end=None),
    dict(id="R-06", step=r06_step, end=None),
    dict(id="R-07", step=r07_step, end=r07_end),
    dict(id="R-08", step=r08_step, end=None),
    dict(id="R-09", step=None, end=r09_end),
    dict(id="R-10", step=r10_step, end=r10_end),
    dict(id="R-11", step=r11_step, end=None),
    dict(id="R-12", step=r12_step, end=None),
    dict(id="R-14", step=r14_step, end=None),
    dict(id="R-16", step=None, end=r16_end),
]


def selftest_step(s, st, t):
    return "the agent cancelled an order" if st.label == "agent cancels the order" else None


SELFTEST = dict(id="selftest", step=selftest_step, end=None)
