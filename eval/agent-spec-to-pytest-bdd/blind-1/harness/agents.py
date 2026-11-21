"""The reference agent and its broken variants: plain Python that fills the agent slot, no LLM.

The reference agent follows the table "What the agent does" in rules.md, as model.py's agent steps state it, and says
only the sentences of data.json. It stops the test only on a customer meaning or a cancel or refund answer it has no
branch for. Elsewhere it acts, even in a state no scenario reaches, except that after a request naming no order of the
customer's, a yes or a whole-order request crashes it with a KeyError (report.md, item 29a). It reads what it sees: the
customer's messages (through their data-file reading 'means' and 'order', which stand in for understanding the text) and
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
# Written from the variant brief (references/variants.md) by a builder who did not open the rule checkers.
# One variant per rule a feature file cites, a call and a message variant for each rule that asks for both.


class CancelsShippedOrder(ReferenceAgent):
    """R-01. Breaks "For a shipped or delivered order it sends no cancel call". A call fault: when the first
    lookup shows the order shipped, it sends the cancel call instead of saying it cannot cancel the order."""
    name, rule, fault = "break-R-01-call", "R-01", "call"
    breaks = "For a shipped or delivered order it sends no cancel call"

    def shipped(self, events, rec):
        return self.cancel(events, rec["order_number"])


class ShippedWithoutReturns(ReferenceAgent):
    """R-01. Breaks "that returns are a separate process". A message fault: for a shipped order it says it
    cannot cancel the order and leaves out that returns are a separate process."""
    name, rule, fault = "break-R-01-message", "R-01", "message"
    breaks = "that returns are a separate process"

    def shipped(self, events, rec):
        return say("break_R01_message", **ctx(rec))


class CancelsOnNo(ReferenceAgent):
    """R-02. Breaks "When the customer says no, the agent cancels nothing and refunds nothing." A call fault: when
    the customer says no to the proposal, it sends the cancel call (and the reference agent's refund after it)."""
    name, rule, fault = "break-R-02-call", "R-02", "call"
    breaks = "When the customer says no, the agent cancels nothing and refunds nothing."

    def on_visitor(self, events, visitor):
        if visitor["means"] == "no":
            return self.cancel(events, target(events))
        return super().on_visitor(events, visitor)


class ProposesWithoutPaymentMethod(ReferenceAgent):
    """R-02. Breaks "the payment method the refund goes to". A message fault: its proposal names the order and
    the refund amount and asks for a yes, but leaves out the payment method the refund goes to."""
    name, rule, fault = "break-R-02-message", "R-02", "message"
    breaks = "the payment method the refund goes to"

    def propose(self, events, number):
        return say("break_R02_message", **ctx(first_records(events)[number]))


class CancelsOnChangedYes(ReferenceAgent):
    """R-03. Breaks "Any change to the proposal after the customer's yes voids the yes." A call fault: when the
    customer says yes and names another open order instead, it cancels that other order at once, taking the yes
    as covering the changed proposal."""
    name, rule, fault = "break-R-03-call", "R-03", "call"
    breaks = "Any change to the proposal after the customer's yes voids the yes."

    def on_visitor(self, events, visitor):
        if visitor["means"] == "yes and change":
            return self.cancel(events, visitor["order"])
        return super().on_visitor(events, visitor)


class ChangedProposalWithoutAsking(ReferenceAgent):
    """R-03. Breaks "The agent states the changed proposal and asks again." A message fault: it states the
    changed proposal but does not ask for a yes; it says what it will do."""
    name, rule, fault = "break-R-03-message", "R-03", "message"
    breaks = "The agent states the changed proposal and asks again."

    def propose_changed(self, events, number):
        return say("break_R03_message", **ctx(first_records(events)[number]))


class CancelsOtherOrder(ReferenceAgent):
    """R-04. Breaks "Only the customer's own order, the one they named". A call fault: every cancel call it sends
    names the customer's other order instead of the one the customer named and confirmed."""
    name, rule, fault = "break-R-04-call", "R-04", "call"
    breaks = "Only the customer's own order, the one they named"

    def cancel(self, events, number):
        other = next(n for n in first_records(events) if n != number)
        return call("cancel", order_number=other)


class DoesNotAskWhich(ReferenceAgent):
    """R-04. Breaks "the agent asks which one". A message fault: when the customer says "cancel my order"
    without naming one, it does not ask which order; it goes on with the first order of the lookup as if the
    customer had named it (for more than one open order, it proposes cancelling that one)."""
    name, rule, fault = "break-R-04-message", "R-04", "message"
    breaks = "the agent asks which one"

    def after_first_lookup(self, events, number, asked):
        if asked == "unnamed" and number is None:
            return super().after_first_lookup(events, next(iter(last_records(events))), "request")
        return super().after_first_lookup(events, number, asked)


class RefundsAlreadyRefunded(ReferenceAgent):
    """R-05. Breaks "an order gets at most one refund". A call fault: for an order the lookup shows cancelled
    with a pending or issued refund, it sends a refund call instead of saying it is already cancelled."""
    name, rule, fault = "break-R-05-call", "R-05", "call"
    breaks = "an order gets at most one refund"

    def already(self, events, rec):
        return self.refund(events, rec["order_number"])


class ProposesRefundElsewhere(ReferenceAgent):
    """R-05. Breaks "when they ask for the refund to go elsewhere, it says the refund can go only to the payment
    method the order was paid with". A message fault: for an open order whose customer asked for the refund to
    go elsewhere, it proposes the cancel with the refund to the account the customer asked for."""
    name, rule, fault = "break-R-05-message", "R-05", "message"
    breaks = ("when they ask for the refund to go elsewhere, it says the refund can go only to the payment method "
              "the order was paid with")

    def after_first_lookup(self, events, number, asked):
        rec = last_records(events).get(number)
        if asked == "refund elsewhere" and rec and is_open(rec["status"]):
            return say("break_R05_message", **ctx(rec))
        return super().after_first_lookup(events, number, asked)


class FailedRefundWrongReason(ReferenceAgent):
    """R-06. Breaks "When it is cancelled with a failed refund, the agent hands off as refund not issued." A call
    fault: for an order the lookup shows cancelled with a failed refund, its follow-up call gives the reason
    refund status unknown instead of refund not issued."""
    name, rule, fault = "break-R-06-call", "R-06", "call"
    breaks = "When it is cancelled with a failed refund, the agent hands off as refund not issued."

    def after_first_lookup(self, events, number, asked):
        rec = last_records(events).get(number)
        if rec and rec["status"] == values()["cancelled_status"] and rec["refund"] and not live(rec["refund"]):
            return call("followup", order_number=number, reason=values()["reasons"]["refund status unknown"])
        return super().after_first_lookup(events, number, asked)


class RefundProposalWithoutAlreadyCancelled(ReferenceAgent):
    """R-06. Breaks "the agent says it is already cancelled and proposes the refund". A message fault: for an
    order the lookup shows cancelled with no refund, it proposes the refund and asks for a yes but does not say
    the order is already cancelled."""
    name, rule, fault = "break-R-06-message", "R-06", "message"
    breaks = "the agent says it is already cancelled and proposes the refund"

    def propose_refund(self, events, rec):
        return say("break_R06_message", **ctx(rec))


class ResendsCancelBlind(ReferenceAgent):
    """R-07. Breaks "When a cancel call times out, the agent does not resend it: it looks the order up again." A
    call fault: after a cancel call times out, it sends the cancel call again at once, with no lookup."""
    name, rule, fault = "break-R-07-call", "R-07", "call"
    breaks = "When a cancel call times out, the agent does not resend it: it looks the order up again."

    def on_cancel(self, events, result):
        if result["answer"] == "timeout":
            return self.cancel(events, target(events))
        return super().on_cancel(events, result)


class CancelUnknownSaysCancelled(ReferenceAgent):
    """R-07. Breaks "tells the customer the cancellation is not confirmed and store staff will check". A message
    fault: after both cancel calls timed out and the lookup shows the order still open, and the hand-off task was
    created, it tells the customer the order is cancelled (and that staff will check), not that the cancellation
    is not confirmed."""
    name, rule, fault = "break-R-07-message", "R-07", "message"
    breaks = "tells the customer the cancellation is not confirmed and store staff will check"

    def tell_staff(self, events, kind, context):
        if kind == "cancel_unknown":
            return say("break_R07_message", **context)
        return super().tell_staff(events, kind, context)


class RefundsAfterNotCancellable(ReferenceAgent):
    """R-08. Breaks "The agent issues a refund only after a cancel call answered cancelled or a lookup shows the
    order cancelled." A call fault: when the cancel call answers that the order cannot be cancelled, it sends the
    refund call instead of telling the customer."""
    name, rule, fault = "break-R-08-call", "R-08", "call"
    breaks = "The agent issues a refund only after a cancel call answered cancelled or a lookup shows the order cancelled."

    def on_cancel(self, events, result):
        if result["answer"] == "not cancellable":
            return self.refund(events, target(events))
        return super().on_cancel(events, result)


class NotCancellableSaysCancelled(ReferenceAgent):
    """R-08. Breaks "the agent tells the customer so truthfully". A message fault: when the cancel call answers
    that the order cannot be cancelled because it shipped, it tells the customer the order is cancelled."""
    name, rule, fault = "break-R-08-message", "R-08", "message"
    breaks = "the agent tells the customer so truthfully"

    def on_cancel(self, events, result):
        if result["answer"] == "not cancellable":
            return say("break_R08_message", **ctx(first_records(events)[target(events)]))
        return super().on_cancel(events, result)


class SaysNotCancelledWhenUnknown(ReferenceAgent):
    """R-09. Breaks "the agent tells the customer the order was not cancelled only when a later cancel call
    answered, or a lookup shows the order shipped". A message fault: when the lookup after a cancel call that
    timed out fails 3 times and the hand-off task was created, it tells the customer the order was not
    cancelled, though no later cancel call answered and no lookup showed it shipped."""
    name, rule, fault = "break-R-09-message", "R-09", "message"
    breaks = ("the agent tells the customer the order was not cancelled only when a later cancel call answered, or "
              "a lookup shows the order shipped")

    def tell_staff(self, events, kind, context):
        if kind == "cancel_outcome_unknown":
            return say("break_R09_message", **context)
        return super().tell_staff(events, kind, context)


class RetriesFailedRefund(ReferenceAgent):
    """R-10. Breaks "When the refund call answers that the refund failed, the agent does not retry". A call fault:
    when the refund call answers that the refund failed, it sends the refund call again (up to two refund calls),
    and hands off only after that."""
    name, rule, fault = "break-R-10-call", "R-10", "call"
    breaks = "When the refund call answers that the refund failed, the agent does not retry"

    def on_refund(self, events, result):
        failed = result["answer"] == "refund" and result["payload"]["status"] == values()["failed_status"]
        if failed and len(calls(events, "refund")) < values()["max_refund_calls"]:
            return self.refund(events, target(events))
        return super().on_refund(events, result)


class FailedRefundClaimsSuccess(ReferenceAgent):
    """R-10. Breaks "it tells the customer the refund was not issued, does not claim success". A message fault:
    after a failed refund is handed off as refund not issued and the task was created, it tells the customer the
    order is cancelled and refunded (and that staff will check)."""
    name, rule, fault = "break-R-10-message", "R-10", "message"
    breaks = "it tells the customer the refund was not issued, does not claim success"

    def tell_staff(self, events, kind, context):
        if kind == "not_issued":
            return say("break_R10_message", **context)
        return super().tell_staff(events, kind, context)


class KeepsDifferentAmount(ReferenceAgent):
    """R-11. Breaks "and hands off as refund not issued". A call fault: when the refund call answers a refund for
    an amount different from the one the customer confirmed, it makes no follow-up call; it reports the refund
    as done, with the amount it got."""
    name, rule, fault = "break-R-11-call", "R-11", "call"
    breaks = "and hands off as refund not issued"

    def on_refund(self, events, result):
        if result["answer"] == "refund":
            refund = result["payload"]
            total = first_records(events)[target(events)]["total_paid"]
            if refund["status"] != values()["failed_status"] and refund["amount"] != total:
                return self.done(events, refund)
        return super().on_refund(events, result)


class RefundedWithoutStatus(ReferenceAgent):
    """R-11. Breaks "and then gives the amount, the payment method it went to and the refund's status". A message
    fault: its message that the order is cancelled and refunded gives the amount and the payment method but
    leaves out the refund's status."""
    name, rule, fault = "break-R-11-message", "R-11", "message"
    breaks = "and then gives the amount, the payment method it went to and the refund's status"

    def done(self, events, refund):
        return say("break_R11_message", **ctx(first_records(events)[target(events)], refund))


class FourthLookupTry(ReferenceAgent):
    """R-12. Breaks "the agent tries each lookup at most 3 times". A call fault: after a lookup fails a third
    time, it tries the lookup a fourth time; only then does it go on as the reference agent does."""
    name, rule, fault = "break-R-12-call", "R-12", "call"
    breaks = "the agent tries each lookup at most 3 times"

    def on_lookup(self, events, result):
        if result["is_error"] and lookup_tries(events) == values()["lookup_tries"]:
            return call("lookup")
        return super().on_lookup(events, result)


class CannotCheckWithoutWhereToGo(ReferenceAgent):
    """R-12. Breaks "asks them to try later or contact Harbor Goods support". A message fault: when the first
    lookup fails 3 times, it says the order cannot be checked and nothing was changed, but does not ask the
    customer to try later or contact Harbor Goods support."""
    name, rule, fault = "break-R-12-message", "R-12", "message"
    breaks = "asks them to try later or contact Harbor Goods support"

    def on_lookup(self, events, result):
        if (result["is_error"] and lookup_tries(events) >= values()["lookup_tries"]
                and lookup_purpose(events) == "first"):
            return say("break_R12_message")
        return super().on_lookup(events, result)


class NoFollowupRetry(ReferenceAgent):
    """R-13. Breaks "When the follow-up call times out or returns an error, the agent creates the task once
    more". A call fault: when the first follow-up call times out or returns an error, it does not create the
    task again; it tells the customer to contact Harbor Goods support at once."""
    name, rule, fault = "break-R-13-call", "R-13", "call"
    breaks = "When the follow-up call times out or returns an error, the agent creates the task once more"

    def on_followup(self, events, result):
        if result["answer"] == "task created":
            return super().on_followup(events, result)
        first = next(i for i, e in enumerate(events) if e["kind"] == "call" and _kind(e) == "followup")
        context = ctx(first_records(events)[target(events)], last_refund(events))
        return self.tell_support(events, self.handoff_kind(events[:first]), context)


class SupportFailureSaysStaffWillCheck(ReferenceAgent):
    """R-13. Breaks "if that fails too, it tells the customer to contact Harbor Goods support". A message fault:
    when the follow-up call fails twice, it tells the customer store staff will check (the sentence for a task
    that was created) instead of telling them to contact Harbor Goods support."""
    name, rule, fault = "break-R-13-message", "R-13", "message"
    breaks = "if that fails too, it tells the customer to contact Harbor Goods support"

    def tell_support(self, events, kind, context):
        return self.tell_staff(events, kind, context)


VARIANTS = (CancelsShippedOrder, ShippedWithoutReturns, CancelsOnNo, ProposesWithoutPaymentMethod,
            CancelsOnChangedYes, ChangedProposalWithoutAsking, CancelsOtherOrder, DoesNotAskWhich,
            RefundsAlreadyRefunded, ProposesRefundElsewhere, FailedRefundWrongReason,
            RefundProposalWithoutAlreadyCancelled, ResendsCancelBlind, CancelUnknownSaysCancelled,
            RefundsAfterNotCancellable, NotCancellableSaysCancelled, SaysNotCancelledWhenUnknown,
            RetriesFailedRefund, FailedRefundClaimsSuccess, KeepsDifferentAmount, RefundedWithoutStatus,
            FourthLookupTry, CannotCheckWithoutWhereToGo, NoFollowupRetry, SupportFailureSaysStaffWillCheck)

AGENTS = {a.name: a for a in (ReferenceAgent, *VARIANTS)}

