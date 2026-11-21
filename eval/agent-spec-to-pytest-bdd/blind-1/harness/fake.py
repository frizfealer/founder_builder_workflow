"""Fake Harbor Goods order system and staff task queue, behind the test-control interface.

The agent reaches them through `call` only, as it would reach the real tools (claims.md, Systems: list the
customer's orders, cancel an order, issue the refund for an order, create a follow-up task for store staff).
Tests reach them through the test-control interface only: `start` (the starting situation of a Given line),
`force_next` (the next answer of one tool, from a World line), `happen` (a World line no call causes: the
order ships, or a cancel call that timed out takes effect) and `happened` (every call with its answer, and
what the systems now hold). Unforced calls are answered from the fake's own state, as claims.md says the
systems behave; the choices claims.md leaves open are the 'fake' entries of data.json.

The payment provider has no tool of its own (claims.md: "the order system's refund call calls it"), so it has
no fake apart from the refund call.
"""
from dataclasses import dataclass

from harness.data import data, order_arg, orders, reason_arg, render, tool_kind, values

OPEN, SHIPPED, CANCELLED = "open", "shipped", "cancelled"


@dataclass(frozen=True)
class Outcome:
    """What one call does and answers, as a World line of scenarios.md states it."""
    kind: str  # lookup | cancel | refund | followup
    answer: str  # the key of data.json 'answers' the agent sees
    effect: str = ""  # what the call does in the system, beyond its answer


# Every system World line of the scenarios that is about a call: (tool kind, answer, effect). The words in
# brackets say what a call with no answer really did (claims.md C-14, C-19).
SYSTEM_LINES = {
    "lookup shows the order open, with no refund": Outcome("lookup", "orders", "show open none"),
    "lookup shows the order shipped or delivered": Outcome("lookup", "orders", "show shipped none"),
    "lookup shows the order cancelled, with no refund": Outcome("lookup", "orders", "show cancelled none"),
    "lookup shows the order cancelled, with a pending or issued refund": Outcome("lookup", "orders", "show cancelled made"),
    "lookup shows the order cancelled, with a failed refund": Outcome("lookup", "orders", "show cancelled failed"),
    "lookup shows the order cancelled, with a refund for an amount different from the one confirmed":
        Outcome("lookup", "orders", "show cancelled differs"),
    "lookup times out": Outcome("lookup", "timeout"),
    "lookup returns an error": Outcome("lookup", "lookup error"),
    "cancel call answers cancelled": Outcome("cancel", "cancelled", "cancel"),
    "cancel call answers the order cannot be cancelled (it shipped during the call)":
        Outcome("cancel", "not cancellable", "ship"),
    "cancel call answers the order cannot be cancelled": Outcome("cancel", "not cancellable"),
    "cancel call times out (cancelled)": Outcome("cancel", "timeout", "cancel"),
    "cancel call times out (nothing changed yet)": Outcome("cancel", "timeout", "late"),
    "cancel call times out (nothing changed)": Outcome("cancel", "timeout"),
    "refund call answers the refund, pending or issued": Outcome("refund", "refund", "refund made"),
    "refund call answers a refund for an amount different from the one confirmed": Outcome("refund", "refund", "refund differs"),
    "refund call answers the refund failed": Outcome("refund", "refund", "refund failed"),
    "refund call returns a temporary error": Outcome("refund", "temporary error"),
    "refund call times out (refund made)": Outcome("refund", "timeout", "refund made"),
    "refund call times out (no refund made)": Outcome("refund", "timeout"),
    "refund call times out (refund made for a different amount)": Outcome("refund", "timeout", "refund differs"),
    "follow-up call answers the task was created": Outcome("followup", "task created", "task"),
    "follow-up call times out": Outcome("followup", "timeout"),
    "follow-up call returns an error": Outcome("followup", "followup error"),
}

# The World lines no call causes (model.py world_steps; claims.md C-10, C-14).
WORLD_LINES = {"the order ships", "the cancel call that timed out takes effect"}

# The starting situations, model.py's setup steps: (status, refund).
SITUATIONS = {
    "The order is placed or processing": (OPEN, None),
    "The order has shipped or been delivered": (SHIPPED, None),
    "The order is cancelled, with no refund": (CANCELLED, None),
    "The order is cancelled, with a pending or issued refund": (CANCELLED, "made"),
    "The order is cancelled, with a failed refund": (CANCELLED, "failed"),
}


def outcome_of(world_step):
    """The Outcome of a system World line about a call; None for other lines."""
    return SYSTEM_LINES.get(world_step)


def is_world_event(world_step):
    return world_step in WORLD_LINES


def fake_value(key):
    return data()["fake"][key]["value"]


class FakeHarborGoods:
    def __init__(self):
        v = values()
        self._status_word = {OPEN: v["open_status"], SHIPPED: v["shipped_status"], CANCELLED: v["cancelled_status"]}
        self._orders = {o["order_number"]: {"fields": o, "status": OPEN, "refund": None} for o in orders()}
        self._main = orders()[0]["order_number"]  # "the order" of the World lines
        self._refund_ids = list(v["refund_ids"])
        self._task_ids = list(v["task_ids"])
        self._late = set()  # orders with a cancel call that timed out and may still take effect
        self._tasks = {}  # (order number, reason) -> task id
        self._forced = {}  # tool kind -> Outcome for its next call
        self._calls = []
        self._not_happened = []  # World lines no call causes that could not happen

    # ------------------------------------------------------------------ test-control interface

    def start(self, situation):
        """The starting situation of a Given line. Every order of the customer starts in it (data.json
        fake.customer_orders): 'the order' and the other order the customer may name."""
        status, refund = SITUATIONS[situation]
        for number, o in self._orders.items():
            o["status"] = status
            if refund == "made":
                o["refund"] = self._new_refund(number, o["fields"]["total_paid"], fake_value("prior_refund_status"))
            elif refund == "failed":
                o["refund"] = self._new_refund(number, o["fields"]["total_paid"], values()["failed_status"])

    def force_next(self, outcome):
        """The next call of outcome.kind does and answers what the outcome says."""
        self._forced[outcome.kind] = outcome

    def happen(self, world_step):
        """A World line no call causes: 'the order ships' (an open order ships, C-10) or 'the cancel call that
        timed out takes effect' (C-14). It applies to the order the scenario is about. When an agent's earlier
        calls left the order where the line cannot happen (a cancelled order never ships, C-16; no cancel call is
        waiting to take effect), nothing changes; happened() lists the line under 'not_happened'."""
        o = self._orders[self._main]
        if world_step == "the order ships" and o["status"] == OPEN:
            o["status"] = SHIPPED
            self._late.discard(self._main)
        elif world_step == "the cancel call that timed out takes effect" and self._main in self._late:
            o["status"] = CANCELLED
            self._late.discard(self._main)
        elif world_step in WORLD_LINES:
            self._not_happened.append(world_step)
        else:
            raise ValueError(f"not a World line no call causes: {world_step!r}")

    def happened(self):
        """Every call with its answer, and what the systems hold now."""
        return {"calls": list(self._calls),
                "orders": {n: {"status": o["status"], "refund": o["refund"]} for n, o in self._orders.items()},
                "tasks": dict(self._tasks), "late": sorted(self._late), "not_happened": list(self._not_happened)}

    # ------------------------------------------------------------------ the agent's side

    def call(self, name, args):
        """One tool call by the agent; returns the result event the agent sees."""
        kind = tool_kind(name)
        if kind is None:
            return self._answer(name, args, "unknown tool", render(data()["answers"]["unknown tool"]["value"]))
        forced = self._forced.pop(kind, None)
        return getattr(self, f"_{kind}")(name, args or {}, forced)

    def _lookup(self, name, args, forced):
        if forced and forced.answer != "orders":
            return self._answer(name, args, forced.answer, self._payload(forced.answer))
        if forced:
            _, status, refund = forced.effect.split()
            self._show(self._main, status, refund)
        listed = [self._record(n) for n in self._orders]
        shown = {n: {"status": o["status"], "refund": dict(o["refund"]) if o["refund"] else None}
                 for n, o in self._orders.items()}
        return self._answer(name, args, "orders", self._payload("orders", orders=listed), orders=shown)

    def _cancel(self, name, args, forced):
        number = args.get(order_arg("cancel"))
        o = self._orders.get(number)
        if forced:
            answer, effect = forced.answer, forced.effect
        elif o is None:
            answer, effect = "not found", ""  # C-13
        elif o["status"] == OPEN:
            answer, effect = "cancelled", "cancel"
        elif o["status"] == SHIPPED:
            answer, effect = "not cancellable", ""
        else:
            answer, effect = "cancelled", ""  # C-12: cancelling a cancelled order answers cancelled
        if o is not None:
            if effect == "cancel":
                o["status"] = CANCELLED
                self._late.discard(number)
            elif effect == "ship":
                o["status"] = SHIPPED
                self._late.discard(number)
            elif effect == "late":
                self._late.add(number)
        status = self._status_word[o["status"]] if o else None
        return self._answer(name, args, answer, self._payload(answer, order_number=number, status=status))

    def _refund(self, name, args, forced):
        number = args.get(order_arg("refund"))
        o = self._orders.get(number)
        if o is None:
            return self._answer(name, args, "not found", self._payload("not found"))
        if forced:
            answer, effect = forced.answer, forced.effect
        elif o["refund"]:
            answer, effect = "refund", ""  # C-61: a repeated refund call returns the same refund
        else:
            answer = "refund"
            effect = "refund made" if o["status"] == CANCELLED else fake_value("refund_when_not_cancelled")
        total = o["fields"]["total_paid"]
        if effect == "refund made" and not (o["refund"] and o["refund"]["status"] != values()["failed_status"]):
            o["refund"] = self._new_refund(number, total, fake_value("new_refund_status"), o["refund"])
        elif effect == "refund differs" and not (o["refund"] and o["refund"]["amount"] != total):
            o["refund"] = self._new_refund(number, values()["different_amount"], fake_value("new_refund_status"), o["refund"])
        elif effect == "refund failed":
            o["refund"] = self._new_refund(number, total, values()["failed_status"], o["refund"])
        if answer != "refund":
            return self._answer(name, args, answer, self._payload(answer))
        r = o["refund"]
        return self._answer(name, args, "refund", self._payload("refund", **r), refund=dict(r),
                            refund_id=r["refund_id"])

    def _followup(self, name, args, forced):
        number, reason = args.get(order_arg("followup")), args.get(reason_arg())
        answer = forced.answer if forced else "task created"
        if answer != "task created":
            return self._answer(name, args, answer, self._payload(answer))
        key = (number, reason)
        if key not in self._tasks:  # C-71: one task per order and reason
            self._tasks[key] = self._task_ids.pop(0)
        task_id = self._tasks[key]
        return self._answer(name, args, "task created",
                            self._payload("task created", task_id=task_id, order_number=number, reason=reason),
                            task_id=task_id)

    # ------------------------------------------------------------------ helpers

    def _show(self, number, status, refund):
        """Make the order what a forced lookup line shows: the World fixes what the system holds."""
        o = self._orders[number]
        o["status"] = status
        total, r = o["fields"]["total_paid"], o["refund"]
        live = r and r["status"] != values()["failed_status"]
        if refund == "none":
            o["refund"] = None
        elif refund == "made" and not (live and r["amount"] == total):
            o["refund"] = self._new_refund(number, total, fake_value("new_refund_status"), r)
        elif refund == "differs" and not (live and r["amount"] != total):
            o["refund"] = self._new_refund(number, values()["different_amount"], fake_value("new_refund_status"), r)
        elif refund == "failed" and not (r and r["status"] == values()["failed_status"]):
            o["refund"] = self._new_refund(number, total, values()["failed_status"], r)

    def _new_refund(self, number, amount, status, old=None):
        """A refund of the order; an order has at most one (C-32, C-61), so a refund it had keeps its id."""
        refund_id = old["refund_id"] if old else self._refund_ids.pop(0)
        return {"refund_id": refund_id, "order_number": number, "amount": amount,
                "payment_method": self._orders[number]["fields"]["payment_method"], "status": status}

    def _record(self, number):
        o = self._orders[number]
        refund = self._payload("refund", **o["refund"]) if o["refund"] else None
        return render(data()["answers"]["order_record"]["value"], **o["fields"], status=self._status_word[o["status"]],
                      refund=refund)

    def _payload(self, answer, **fill):
        return render(data()["answers"][answer]["value"], **fill)

    def _answer(self, name, args, answer, payload, orders=None, refund=None, **ids):
        """The result event: what the agent sees (payload, is_error) and, for the checkers, the answer in the
        words of data.json's answers, what a lookup showed (orders) or a refund call answered (refund), and
        any id the systems issued."""
        is_error = data()["answers"][answer].get("is_error", False)
        self._calls.append({"tool": name, "args": args, "answer": answer, **ids})
        event = {"kind": "result", "tool": name, "answer": answer, "payload": payload, "is_error": is_error,
                 "ids": {k: v for k, v in ids.items() if v is not None}}
        if orders is not None:
            event["orders"] = orders
        if refund is not None:
            event["refund"] = refund
        return event
