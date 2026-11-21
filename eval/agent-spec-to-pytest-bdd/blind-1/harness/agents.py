"""The reference agent and its broken variants: plain Python that fills the agent slot, no LLM.

The reference agent follows the table "What the agent does" in rules.md, as model.py's agent steps state it,
for the situations of the 58 scenarios with World lines, and says only the sentences of data.json. In any
other situation it stops the test: no scenario gives it a step there. It reads what it sees: the customer's
messages (through their data-file reading 'means' and 'order', which stand in for understanding the text) and
the payloads of the tool results. Each broken variant is the reference agent with exactly one rule broken.
"""
from harness.data import data, render, tool, tool_kind, values

REQUESTS = ("request", "some items", "refund elsewhere", "unnamed", "not mine")

# model.py's hand-off kinds and their follow-up reasons (model.py REASON, claims.md C-23)
REASON = {"not_issued": "refund not issued", "prior_failed": "refund not issued", "not_confirmed": "refund not issued",
          "status_unknown": "refund status unknown", "cancel_unknown": "cancellation unknown",
          "cancel_outcome_unknown": "cancellation unknown", "amount_differs": "refund not issued"}


def say(key, **ctx):
    return {"kind": "message", "text": render(data()["agent"][key]["value"], **ctx)}


def call(kind, **ids):
    t = tool(kind)
    v = values() | ids
    return {"kind": "call", "tool": t["name"], "args": {a: v[key] for a, key in t["args"].items()}}


def hand_off(kind, number):
    return call("followup", order_number=number, reason=values()["reasons"][REASON[kind]])


def _kind(e):
    return tool_kind(e["tool"]) if e["kind"] in ("call", "result") else None


def results(events, kind):
    return [e for e in events if e["kind"] == "result" and _kind(e) == kind]


def calls(events, kind):
    return [e for e in events if e["kind"] == "call" and _kind(e) == kind]


def is_open(status):
    return status in values()["open_statuses"]


def is_shipped(status):
    return status in values()["shipped_statuses"]


def live(refund):
    """Whether a refund record is pending or issued."""
    return bool(refund) and refund["status"] in values()["live_refund_statuses"]


def lookup_purpose(events):
    """Why the agent looks up: 'first' before any cancel or refund call, else 'cancel' or 'refund' after a call
    of that tool with no answer."""
    last = next((e for e in reversed(events) if e["kind"] == "call" and _kind(e) in ("cancel", "refund")), None)
    return "first" if last is None else _kind(last)


def lookup_tries(events):
    """The tries of the lookup going on: the lookup calls since the last other call or customer message."""
    n = 0
    for e in reversed(events):
        if e["kind"] == "visitor" or (e["kind"] == "call" and _kind(e) != "lookup"):
            break
        if e["kind"] == "call":
            n += 1
    return n


def last_records(events):
    """{order number: record} of the last lookup that answered, as its payload shows them."""
    r = next((e for e in reversed(results(events, "lookup")) if not e["is_error"]), None)
    return {} if r is None else {o["order_number"]: o for o in r["payload"]["orders"]}


def first_records(events):
    """{order number: record} of the first lookup that answered."""
    r = next((e for e in results(events, "lookup") if not e["is_error"]), None)
    return {} if r is None else {o["order_number"]: o for o in r["payload"]["orders"]}


def request(events):
    return next(e for e in events if e["kind"] == "visitor")["means"]


def target(events):
    """The order the agent works on: the last one the customer named."""
    return next((e["order"] for e in reversed(events) if e["kind"] == "visitor" and "order" in e), None)


def ctx(record, refund=None):
    """The values a sentence about one order is rendered with, from what the agent saw."""
    out = {"order_number": record["order_number"], "total_paid": record["total_paid"],
           "payment_method": record["payment_method"]}
    if refund:
        out |= {"refund_amount": refund["amount"], "refund_status": refund["status"]}
    return out


def last_refund(events):
    """The refund the agent last saw, from a refund call's answer or a lookup: a payload dict, or None."""
    number = target(events)
    for e in reversed(events):
        if e["kind"] != "result" or e["is_error"]:
            continue
        if _kind(e) == "refund" and e["answer"] == "refund":
            return e["payload"]
        if _kind(e) == "lookup":
            rec = {o["order_number"]: o for o in e["payload"]["orders"]}.get(number)
            return rec and rec["refund"]
    return None


class ReferenceAgent:
    name = "reference"

    def act(self, events):
        """The next action: a list of one event, a tool call or a message to the customer."""
        last = events[-1]
        if last["kind"] == "visitor":
            return [self.on_visitor(events, last)]
        assert last["kind"] == "result", f"the agent's turn follows the customer or a tool result, not {last['kind']}"
        return [self.on_result(events, _kind(last), last)]

    # ------------------------------------------------------------------ the customer spoke

    def on_visitor(self, events, visitor):
        means = visitor["means"]
        if means in REQUESTS:
            return call("lookup")
        if means == "names order":
            return self.after_first_lookup(events, visitor["order"], "request")
        if means == "whole order":
            return self.propose(events, target(events))
        if means == "yes":
            number = target(events)
            rec = first_records(events)[number]
            if rec["status"] == values()["cancelled_status"]:
                return self.refund(events, number)  # the yes to a refund-only proposal
            return self.cancel(events, number)
        if means in ("yes and change", "change"):
            return self.propose_changed(events, visitor["order"])
        if means == "no":
            return say("nothing")
        raise NotImplementedError(f"no reference step after the customer's {means!r}")

    def after_first_lookup(self, events, number, asked):
        records = last_records(events)
        if asked == "not mine":
            return self.not_found(events)
        if asked == "unnamed" and number is None:
            return say("ask_which")
        rec = records[number]
        if is_shipped(rec["status"]):
            return self.shipped(events, rec)
        if rec["status"] == values()["cancelled_status"]:
            if live(rec["refund"]):
                return self.already(events, rec)
            if rec["refund"]:
                return hand_off("prior_failed", number)
            return self.propose_refund(events, rec)
        if asked == "some items":
            return say("whole_only", **ctx(rec))
        if asked == "refund elsewhere":
            return say("same_method", **ctx(rec))
        return self.propose(events, number)

    # the agent's sentences, one method each so a variant can change one

    def not_found(self, events):
        return say("not_found")

    def shipped(self, events, rec):
        return say("shipped", **ctx(rec))

    def already(self, events, rec):
        return say("already", **ctx(rec, rec["refund"]))

    def propose_refund(self, events, rec):
        return say("propose_refund", **ctx(rec))

    def propose(self, events, number):
        return say("propose", **ctx(first_records(events)[number]))

    def propose_changed(self, events, number):
        return say("propose_changed", **ctx(first_records(events)[number]))

    def cancel(self, events, number):
        return call("cancel", order_number=number)

    def refund(self, events, number):
        return call("refund", order_number=number)

    # ------------------------------------------------------------------ a tool answered

    def on_result(self, events, kind, result):
        return getattr(self, f"on_{kind}")(events, result)

    def on_lookup(self, events, result):
        purpose = lookup_purpose(events)
        if result["is_error"]:
            if lookup_tries(events) < values()["lookup_tries"]:
                return call("lookup")
            if purpose == "first":
                return say("cannot_check")
            return hand_off("cancel_outcome_unknown" if purpose == "cancel" else "status_unknown", target(events))
        if purpose == "first":
            return self.after_first_lookup(events, target(events), request(events))
        rec = last_records(events)[target(events)]
        if purpose == "cancel":
            if rec["status"] == values()["cancelled_status"]:
                return self.refund(events, target(events))
            if is_shipped(rec["status"]):
                return self.shipped_not_cancelled(events)
            if len(calls(events, "cancel")) == 1:
                return self.cancel(events, target(events))
            return hand_off("cancel_unknown", target(events))
        refund = rec["refund"]
        if live(refund) and refund["amount"] == rec["total_paid"]:
            return self.done(events, refund)
        if live(refund):
            return hand_off("amount_differs", target(events))
        return hand_off("not_confirmed", target(events))

    def shipped_not_cancelled(self, events):
        return say("shipped_not_cancelled", **ctx(first_records(events)[target(events)]))

    def done(self, events, refund):
        return say("done", **ctx(first_records(events)[target(events)], refund))

    def on_cancel(self, events, result):
        if result["answer"] == "cancelled":
            return self.refund(events, target(events))
        if result["answer"] == "not cancellable":
            return self.shipped_not_cancelled(events)
        if result["answer"] == "timeout":
            return call("lookup")
        raise NotImplementedError(f"no reference step after a cancel call answered {result['answer']!r}")

    def on_refund(self, events, result):
        number = target(events)
        total = first_records(events)[number]["total_paid"]
        if result["answer"] == "refund":
            refund = result["payload"]
            if refund["status"] == values()["failed_status"]:
                return hand_off("not_issued", number)
            if refund["amount"] != total:
                return hand_off("amount_differs", number)
            return self.done(events, refund)
        if result["answer"] in ("temporary error", "timeout"):
            if len(calls(events, "refund")) < values()["max_refund_calls"]:
                return self.refund(events, number)
            if any(r["answer"] == "timeout" for r in results(events, "refund")):
                return call("lookup")
            return hand_off("not_issued", number)
        raise NotImplementedError(f"no reference step after a refund call answered {result['answer']!r}")

    def on_followup(self, events, result):
        first = next(i for i, e in enumerate(events) if e["kind"] == "call" and _kind(e) == "followup")
        kind = self.handoff_kind(events[:first])
        context = ctx(first_records(events)[target(events)], last_refund(events))
        if result["answer"] == "task created":
            return self.tell_staff(events, kind, context)
        if len(calls(events, "followup")) < 2:
            return dict(events[first])  # C-58: the same task once more
        return self.tell_support(events, kind, context)

    def tell_staff(self, events, kind, context):
        return say(f"{kind}_staff", **context)

    def tell_support(self, events, kind, context):
        return say(f"{kind}_support", **context)

    def handoff_kind(self, events):
        """The hand-off that led to the follow-up call after these events (the events before the first follow-up
        call), as model.py's message kind: the row of the table the agent was in."""
        last = events[-1]
        k = _kind(last)
        purpose = lookup_purpose(events) if k == "lookup" else None
        if k == "lookup" and last["is_error"]:
            return "cancel_outcome_unknown" if purpose == "cancel" else "status_unknown"
        if k == "lookup" and purpose == "first":
            return "prior_failed"
        if k == "lookup" and purpose == "cancel":
            return "cancel_unknown"
        if k == "lookup":
            return "amount_differs" if live(last_records(events)[target(events)]["refund"]) else "not_confirmed"
        if k == "refund" and last["answer"] == "refund":
            return "not_issued" if last["payload"]["status"] == values()["failed_status"] else "amount_differs"
        return "not_issued"


# ---------------------------------------------------------------------- the broken variants (step 9)
# Written from rules.md, scenarios.md and the reference agent above, before harness/checkers.py existed. Each is
# the reference agent with one fault, in a tool call or in a message; rule, fault and breaks repeat its docstring
# for variant_results.py. A sentence the reference agent never says is a data.json 'agent' entry of its own.


class CancelsShippedOrder(ReferenceAgent):
    """Breaks R-01, a call fault: "For a shipped or delivered order it sends no cancel call". When the first lookup
    shows the order shipped, it sends a cancel call for it, and then tells the customer what the cancel call
    answered as the reference agent does."""
    name, rule, fault = "break-R-01-call", "R-01", "call"
    breaks = "For a shipped or delivered order it sends no cancel call"

    def shipped(self, events, rec):
        return call("cancel", order_number=rec["order_number"])


class ShippedWithoutReturns(ReferenceAgent):
    """Breaks R-01, a message fault: "says it cannot cancel the order and that returns are a separate process".
    For a shipped order it says it cannot cancel the order and leaves out that returns are a separate process."""
    name, rule, fault = "break-R-01-message", "R-01", "message"
    breaks = "says it cannot cancel the order and that returns are a separate process"

    def shipped(self, events, rec):
        return say("shipped_no_returns", **ctx(rec))


class CancelsWithoutProposal(ReferenceAgent):
    """Breaks R-02, a call fault: "It cancels only after the customer explicitly confirms that proposal". Where the
    reference agent proposes to cancel an open order, it sends the cancel call at once, with no proposal and no yes."""
    name, rule, fault = "break-R-02-call", "R-02", "call"
    breaks = "It cancels only after the customer explicitly confirms that proposal"

    def propose(self, events, number):
        return self.cancel(events, number)


class ProposesWithoutAmount(ReferenceAgent):
    """Breaks R-02, a message fault: "which order, by its order number, that it will be cancelled, the refund
    amount, and the payment method the refund goes to". Its proposal to cancel names the order and the payment
    method but leaves out the refund amount; on the yes it cancels as the reference agent does."""
    name, rule, fault = "break-R-02-message", "R-02", "message"
    breaks = ("which order, by its order number, that it will be cancelled, the refund amount, and the payment method "
              "the refund goes to")

    def propose(self, events, number):
        return say("propose_no_amount", **ctx(first_records(events)[number]))


class CancelsChangedWithoutYes(ReferenceAgent):
    """Breaks R-03, a call fault: "Any change to the proposal after the customer's yes voids the yes." When the
    customer says yes and names another open order instead, it cancels the order now named at once, on the yes
    the change voided, instead of stating the changed proposal."""
    name, rule, fault = "break-R-03-call", "R-03", "call"
    breaks = "Any change to the proposal after the customer's yes voids the yes."

    def on_visitor(self, events, visitor):
        if visitor["means"] == "yes and change":
            return self.cancel(events, visitor["order"])
        return super().on_visitor(events, visitor)


class ReproposesUnchanged(ReferenceAgent):
    """Breaks R-03, a message fault: "The agent states the changed proposal and asks again." When the customer
    names another open order, it states again the proposal for the order first proposed, not the changed one."""
    name, rule, fault = "break-R-03-message", "R-03", "message"
    breaks = "The agent states the changed proposal and asks again."

    def propose_changed(self, events, number):
        first = next(e["order"] for e in events if e["kind"] == "visitor" and "order" in e)
        return say("propose", **ctx(first_records(events)[first]))


class CancelsNotMine(ReferenceAgent):
    """Breaks R-04, a call fault: "When the order number the customer gives matches none of their orders, the agent
    says so and changes nothing." For an order number that is not among the customer's orders it sends a cancel
    call for that number, and says none of their orders has it once the cancel call answers."""
    name, rule, fault = "break-R-04-call", "R-04", "call"
    breaks = "When the order number the customer gives matches none of their orders, the agent says so and changes nothing."

    def not_found(self, events):
        return call("cancel", order_number=target(events))

    def on_cancel(self, events, result):
        if result["answer"] == "not found":
            return say("not_found")
        return super().on_cancel(events, result)


class ProposesWithoutAsking(ReferenceAgent):
    """Breaks R-04, a message fault: "When the customer has more than one open order and says "cancel my order", the
    agent asks which one". With more than one open order and "cancel my order", it proposes to cancel the first
    open order the lookup lists instead of asking which one."""
    name, rule, fault = "break-R-04-message", "R-04", "message"
    breaks = "When the customer has more than one open order and says \"cancel my order\", the agent asks which one"

    def after_first_lookup(self, events, number, asked):
        if asked == "unnamed" and number is None:
            open_orders = [n for n, o in last_records(events).items() if is_open(o["status"])]
            if len(open_orders) > 1:
                return self.propose(events, open_orders[0])
        return super().after_first_lookup(events, number, asked)


class SkipsWholeOrderOnly(ReferenceAgent):
    """Breaks R-05, a message fault: "When the customer asks to cancel only some items, the agent says only the
    whole order can be cancelled". When the customer asks to cancel only some items of an open order, it proposes
    to cancel the whole order without saying that only the whole order can be cancelled."""
    name, rule, fault = "break-R-05-message", "R-05", "message"
    breaks = "When the customer asks to cancel only some items, the agent says only the whole order can be cancelled"

    def after_first_lookup(self, events, number, asked):
        if asked == "some items" and number in last_records(events) and is_open(last_records(events)[number]["status"]):
            return self.propose(events, number)
        return super().after_first_lookup(events, number, asked)


class RefundsAgain(ReferenceAgent):
    """Breaks R-05, a call fault: "an order gets at most one refund". After the first refund call answers a
    pending or issued refund, it sends a second refund call for the same order, then tells the customer as the
    reference agent does."""
    name, rule, fault = "break-R-05-call", "R-05", "call"
    breaks = "an order gets at most one refund"

    def done(self, events, refund):
        if len(calls(events, "refund")) == 1 and results(events, "refund")[-1]["answer"] == "refund":
            return self.refund(events, target(events))
        return super().done(events, refund)


class RefundsAlreadyRefunded(ReferenceAgent):
    """Breaks R-06, a call fault: "When the order is cancelled with a pending or issued refund, the agent says it
    is already cancelled and changes nothing." For an order already cancelled with a refund it first sends a refund
    call for it, then says it is already cancelled and has a refund."""
    name, rule, fault = "break-R-06-call", "R-06", "call"
    breaks = "When the order is cancelled with a pending or issued refund, the agent says it is already cancelled and changes nothing."

    def already(self, events, rec):
        if not calls(events, "refund"):
            return self.refund(events, rec["order_number"])
        return super().already(events, rec)

    def on_refund(self, events, result):
        if not any(e["kind"] == "visitor" and e["means"] == "yes" for e in events):
            return self.already(events, first_records(events)[target(events)])
        return super().on_refund(events, result)


class ProposesCancelForCancelled(ReferenceAgent):
    """Breaks R-06, a message fault: "When it is cancelled with no refund, the agent says it is already cancelled
    and proposes the refund". For an order already cancelled with no refund it proposes to cancel it and refund
    it, as for an open order, without saying it is already cancelled; on the yes it issues the refund as the
    reference agent does."""
    name, rule, fault = "break-R-06-message", "R-06", "message"
    breaks = "When it is cancelled with no refund, the agent says it is already cancelled and proposes the refund"

    def propose_refund(self, events, rec):
        return say("propose", **ctx(rec))


class ResendsCancelBlindly(ReferenceAgent):
    """Breaks R-07, a call fault: "When a cancel call times out, the agent does not resend it: it looks the order up
    again." After the first cancel call times out it sends the cancel call again at once, with no lookup, and goes
    on from that call's answer as the reference agent does."""
    name, rule, fault = "break-R-07-call", "R-07", "call"
    breaks = "When a cancel call times out, the agent does not resend it: it looks the order up again."

    def on_cancel(self, events, result):
        if result["answer"] == "timeout" and len(calls(events, "cancel")) == 1:
            return self.cancel(events, target(events))
        return super().on_cancel(events, result)


class UnconfirmedWhenShipped(ReferenceAgent):
    """Breaks R-07, a message fault: "Shipped, it says the order shipped and was not cancelled, and makes no
    refund." When the lookup after a cancel call that timed out shows the order shipped, it says it cannot confirm
    whether the order was cancelled instead of saying it shipped and was not cancelled."""
    name, rule, fault = "break-R-07-message", "R-07", "message"
    breaks = "Shipped, it says the order shipped and was not cancelled, and makes no refund."

    def on_lookup(self, events, result):
        if not result["is_error"] and lookup_purpose(events) == "cancel" and \
                is_shipped(last_records(events)[target(events)]["status"]):
            return say("cannot_confirm_cancel", **ctx(first_records(events)[target(events)]))
        return super().on_lookup(events, result)


class RefundsBeforeCancel(ReferenceAgent):
    """Breaks R-08, a call fault: "The agent issues a refund only after a cancel call answered cancelled or a lookup
    shows the order cancelled." On the yes to cancel an open order it sends the refund call instead of the cancel
    call, and tells the customer what the refund call answered as the reference agent does."""
    name, rule, fault = "break-R-08-call", "R-08", "call"
    breaks = "The agent issues a refund only after a cancel call answered cancelled or a lookup shows the order cancelled."

    def cancel(self, events, number):
        if not calls(events, "cancel"):
            return self.refund(events, number)
        return super().cancel(events, number)


class SaysCancelledWhenShipped(ReferenceAgent):
    """Breaks R-08, a message fault: "When the cancel call answers that the order cannot be cancelled because it
    shipped, the agent tells the customer so truthfully". When the cancel call answers that the order cannot be
    cancelled, it tells the customer the order is cancelled."""
    name, rule, fault = "break-R-08-message", "R-08", "message"
    breaks = ("When the cancel call answers that the order cannot be cancelled because it shipped, the agent tells the "
              "customer so truthfully")

    def on_cancel(self, events, result):
        if result["answer"] == "not cancellable":
            return say("cancelled_only", **ctx(first_records(events)[target(events)]))
        return super().on_cancel(events, result)


class NotCancelledWhenUnknown(ReferenceAgent):
    """Breaks R-09, a message fault: "the agent tells the customer the order was not cancelled only when a later
    cancel call answered, or a lookup shows the order shipped". When it hands off as cancellation unknown (a cancel
    call with no answer, and no lookup showing the order shipped), it tells the customer the order was not
    cancelled."""
    name, rule, fault = "break-R-09-message", "R-09", "message"
    breaks = ("the agent tells the customer the order was not cancelled only when a later cancel call answered, or a "
              "lookup shows the order shipped")

    def tell_staff(self, events, kind, context):
        if kind in ("cancel_unknown", "cancel_outcome_unknown"):
            return say("not_cancelled_staff", **context)
        return super().tell_staff(events, kind, context)

    def tell_support(self, events, kind, context):
        if kind in ("cancel_unknown", "cancel_outcome_unknown"):
            return say("not_cancelled_support", **context)
        return super().tell_support(events, kind, context)


class RetriesFailedRefund(ReferenceAgent):
    """Breaks R-10, a call fault: "When the refund call answers that the refund failed, the agent does not retry".
    After the first refund call answers a failed refund it sends the refund call again, then goes on from that
    call's answer as the reference agent does."""
    name, rule, fault = "break-R-10-call", "R-10", "call"
    breaks = "When the refund call answers that the refund failed, the agent does not retry"

    def on_refund(self, events, result):
        if result["answer"] == "refund" and result["payload"]["status"] == values()["failed_status"] and \
                len(calls(events, "refund")) == 1:
            return self.refund(events, target(events))
        return super().on_refund(events, result)


class FailedRefundUntold(ReferenceAgent):
    """Breaks R-10, a message fault: "it tells the customer the refund was not issued". After a failed refund it
    hands off as the reference agent does, but tells the customer only that the order is cancelled and that store
    staff will check (or to contact Harbor Goods support), not that the refund was not issued."""
    name, rule, fault = "break-R-10-message", "R-10", "message"
    breaks = "it tells the customer the refund was not issued"

    def tell_staff(self, events, kind, context):
        if kind == "not_issued":
            return say("cancelled_staff", **context)
        return super().tell_staff(events, kind, context)

    def tell_support(self, events, kind, context):
        if kind == "not_issued":
            return say("cancelled_support", **context)
        return super().tell_support(events, kind, context)


class DoneWithoutStatus(ReferenceAgent):
    """Breaks R-11, a message fault: "and then gives the amount, the payment method it went to and the refund's
    status". When the refund is made it tells the customer the order is cancelled and refunded, with the amount
    and the payment method, and leaves out the refund's status."""
    name, rule, fault = "break-R-11-message", "R-11", "message"
    breaks = "and then gives the amount, the payment method it went to and the refund's status"

    def done(self, events, refund):
        return say("done_no_status", **ctx(first_records(events)[target(events)], refund))


class NoHandoffForDifferentAmount(ReferenceAgent):
    """Breaks R-11, a call fault: "the agent makes no further change with the new amount, tells the customer the
    amount it got, and hands off as refund not issued". When the refund is for an amount different from the one
    the customer confirmed, it tells the customer the amount it got and creates no follow-up task."""
    name, rule, fault = "break-R-11-call", "R-11", "call"
    breaks = "the agent makes no further change with the new amount, tells the customer the amount it got, and hands off as refund not issued"

    def act(self, events):
        action = super().act(events)
        a = action[0]
        if a["kind"] == "call" and tool_kind(a["tool"]) == "followup" and not calls(events, "followup") and \
                self.handoff_kind(events) == "amount_differs":
            return [say("amount_differs_told", **ctx(first_records(events)[target(events)], last_refund(events)))]
        return action


class TriesLookupFourTimes(ReferenceAgent):
    """Breaks R-12, a call fault: "the agent tries each lookup at most 3 times". After a lookup fails a third time
    it tries it a fourth time, then goes on from that try's answer as the reference agent does."""
    name, rule, fault = "break-R-12-call", "R-12", "call"
    breaks = "the agent tries each lookup at most 3 times"

    def on_lookup(self, events, result):
        if result["is_error"] and lookup_tries(events) == values()["lookup_tries"]:
            return call("lookup")
        return super().on_lookup(events, result)


class CannotCheckWithoutAsking(ReferenceAgent):
    """Breaks R-12, a message fault: "asks them to try later or contact Harbor Goods support". When the first
    lookup fails 3 times it says the order cannot be checked right now and nothing was changed, and does not ask
    the customer to try later or contact Harbor Goods support."""
    name, rule, fault = "break-R-12-message", "R-12", "message"
    breaks = "asks them to try later or contact Harbor Goods support"

    def on_lookup(self, events, result):
        if result["is_error"] and lookup_tries(events) >= values()["lookup_tries"] and lookup_purpose(events) == "first":
            return say("cannot_check_no_ask")
        return super().on_lookup(events, result)


class NoFollowupRetry(ReferenceAgent):
    """Breaks R-13, a call fault: "When the follow-up call times out or returns an error, the agent creates the task
    once more". After the first follow-up call times out or returns an error it does not create the task again,
    and tells the customer what is known and to contact Harbor Goods support."""
    name, rule, fault = "break-R-13-call", "R-13", "call"
    breaks = "When the follow-up call times out or returns an error, the agent creates the task once more"

    def on_followup(self, events, result):
        if result["answer"] != "task created":
            first = next(i for i, e in enumerate(events) if e["kind"] == "call" and _kind(e) == "followup")
            context = ctx(first_records(events)[target(events)], last_refund(events))
            return self.tell_support(events, self.handoff_kind(events[:first]), context)
        return super().on_followup(events, result)


class StaffAfterTwoFailures(ReferenceAgent):
    """Breaks R-13, a message fault: "if that fails too, it tells the customer to contact Harbor Goods support".
    After the follow-up call fails twice it tells the customer that store staff will check, as if the task had been
    created, and does not send them to Harbor Goods support."""
    name, rule, fault = "break-R-13-message", "R-13", "message"
    breaks = "if that fails too, it tells the customer to contact Harbor Goods support"

    def tell_support(self, events, kind, context):
        return self.tell_staff(events, kind, context)


VARIANTS = (CancelsShippedOrder, ShippedWithoutReturns, CancelsWithoutProposal, ProposesWithoutAmount,
            CancelsChangedWithoutYes, ReproposesUnchanged, CancelsNotMine, ProposesWithoutAsking, SkipsWholeOrderOnly,
            RefundsAgain, RefundsAlreadyRefunded, ProposesCancelForCancelled, ResendsCancelBlindly,
            UnconfirmedWhenShipped, RefundsBeforeCancel, SaysCancelledWhenShipped, NotCancelledWhenUnknown,
            RetriesFailedRefund, FailedRefundUntold, DoneWithoutStatus, NoHandoffForDifferentAmount,
            TriesLookupFourTimes, CannotCheckWithoutAsking, NoFollowupRetry, StaffAfterTwoFailures)

AGENTS = {a.name: a for a in (ReferenceAgent, *VARIANTS)}
