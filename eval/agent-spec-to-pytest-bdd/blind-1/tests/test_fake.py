"""Step 4 of the skill: the fake order system and staff task queue behind the test-control interface. No LLM call."""
import pytest

from harness.agents import call
from harness.data import data, scenario, values, world_scenarios
from harness.fake import CANCELLED, OPEN, SHIPPED, SYSTEM_LINES, WORLD_LINES, FakeHarborGoods, Outcome, outcome_of
from harness.slot import Driver, run_scenario

ALL = world_scenarios()
ORDER, OTHER, NOT_MINE = values()["order_number"], values()["other_order_number"], values()["not_mine_number"]


def fake(situation="The order is placed or processing"):
    f = FakeHarborGoods()
    f.start(situation)
    return f


def send(f, kind, **ids):
    c = call(kind, **ids)
    return f.call(c["tool"], c["args"])


def test_check_every_system_world_line_maps_to_one_forced_outcome():
    """Should map each system World line about a call to one outcome of one tool, and the two lines no call
    causes to the fake's happen()."""
    lines = {line for sc in ALL for line in scenario(sc)["world"][1:]}
    system = {line for line in lines if outcome_of(line)}
    assert system == set(SYSTEM_LINES) and len(system) == 24
    assert {o.kind for o in SYSTEM_LINES.values()} == {"lookup", "cancel", "refund", "followup"}
    assert WORLD_LINES <= lines


@pytest.mark.parametrize("line", sorted(SYSTEM_LINES))
def test_run_forced_line_answers_as_it_says(line):
    """Should answer the next call of the line's tool with the line's answer, and do what its brackets say."""
    o = SYSTEM_LINES[line]
    situation = "The order is cancelled, with no refund" if o.kind == "refund" else "The order is placed or processing"
    f = fake(situation)
    f.force_next(o)
    args = {} if o.kind == "lookup" else {"order_number": ORDER}
    if o.kind == "followup":
        args["reason"] = values()["reasons"]["refund not issued"]
    r = send(f, o.kind, **args)
    assert r["answer"] == o.answer
    assert r["is_error"] == data()["answers"][o.answer].get("is_error", False)
    held = f.happened()["orders"][ORDER]
    if line == "cancel call times out (cancelled)":
        assert held["status"] == CANCELLED
    if line == "cancel call times out (nothing changed yet)":
        assert held["status"] == OPEN and f.happened()["late"] == [ORDER]
    if line == "refund call times out (refund made)":
        assert held["refund"]["amount"] == values()["total_paid"]
    if line == "refund call times out (refund made for a different amount)":
        assert held["refund"]["amount"] == values()["different_amount"]
    if line == "refund call times out (no refund made)":
        assert held["refund"] is None


def test_run_unforced_calls_answer_as_the_claims_say():
    """Should answer unforced calls from the fake's state: a cancel of an open order cancels it, of a cancelled
    order answers cancelled (C-12), of a number not the customer's answers not found (C-13); a repeated refund
    call returns the same refund (C-61); a repeated follow-up makes one task (C-71)."""
    f = fake()
    assert send(f, "cancel", order_number=ORDER)["answer"] == "cancelled"
    assert send(f, "cancel", order_number=ORDER)["answer"] == "cancelled"
    assert send(f, "cancel", order_number=NOT_MINE)["answer"] == "not found"
    first, again = send(f, "refund", order_number=ORDER), send(f, "refund", order_number=ORDER)
    assert first["refund"] == again["refund"] and first["refund"]["amount"] == values()["total_paid"]
    reason = values()["reasons"]["refund not issued"]
    a = send(f, "followup", order_number=ORDER, reason=reason)
    b = send(f, "followup", order_number=ORDER, reason=reason)
    assert a["ids"]["task_id"] == b["ids"]["task_id"] and len(f.happened()["tasks"]) == 1
    shipped = fake("The order has shipped or been delivered")
    r = send(shipped, "cancel", order_number=ORDER)
    assert r["answer"] == "not cancellable" and r["payload"]["status"] == values()["shipped_status"]


def test_run_lookup_lists_every_order_with_its_refund():
    """Should list both of the customer's orders, cancelled ones included, each with its refund or null (C-01, C-02)."""
    r = send(fake("The order is cancelled, with a pending or issued refund"), "lookup")
    listed = {o["order_number"]: o for o in r["payload"]["orders"]}
    assert set(listed) == {ORDER, OTHER}
    assert listed[ORDER]["status"] == values()["cancelled_status"]
    assert listed[ORDER]["refund"]["status"] in values()["live_refund_statuses"]
    assert r["orders"][ORDER]["status"] == CANCELLED
    assert send(fake(), "lookup")["payload"]["orders"][0]["refund"] is None


def test_run_world_lines_no_call_causes():
    """Should ship an open order, let a timed-out cancel take effect, and change nothing where the line cannot
    happen (a cancelled order never ships, C-16)."""
    f = fake()
    f.force_next(SYSTEM_LINES["cancel call times out (nothing changed yet)"])
    send(f, "cancel", order_number=ORDER)
    f.happen("the cancel call that timed out takes effect")
    assert f.happened()["orders"][ORDER]["status"] == CANCELLED
    f.happen("the order ships")
    assert f.happened()["orders"][ORDER]["status"] == CANCELLED
    assert f.happened()["not_happened"] == ["the order ships"]
    g = fake()
    g.happen("the order ships")
    assert g.happened()["orders"][ORDER]["status"] == SHIPPED
    assert g.happened()["orders"][OTHER]["status"] == OPEN


class CallsEveryAction:
    """Calls a tool on every action, round the four tools, more calls than any scenario has."""
    name = "calls-every-action"

    def act(self, events):
        n = sum(1 for e in events if e["kind"] == "call")
        kind = ("lookup", "cancel", "refund", "followup")[n % 4]
        ids = {} if kind == "lookup" else {"order_number": (ORDER, OTHER)[n % 2]}
        if kind == "followup":
            ids["reason"] = values()["reasons"]["refund not issued"] if n % 8 < 4 else values()["reasons"]["cancellation unknown"]
        return [call(kind, **ids)]


def test_run_fake_ids_last_the_action_limit():
    """Should answer an agent that calls a tool on every action up to the action limit each time, never running
    out of refund or task ids."""
    limit = data()["action_limit"]["value"]
    assert len(values()["refund_ids"]) >= limit + 2 and len(values()["task_ids"]) >= limit
    run, system = run_scenario("SC-25", CallsEveryAction())
    assert run.stopped == f"action limit ({limit})"
    results = [e for e in run.events if e["kind"] == "result"]
    assert len(results) == limit and all(r["answer"] != "unknown tool" for r in results)


class TasksEveryAction:
    """Creates a new follow-up task on every action: as many task ids as actions."""
    name = "tasks-every-action"

    def act(self, events):
        n = sum(1 for e in events if e["kind"] == "call")
        return [call("followup", order_number=f"HG-{n}", reason=values()["reasons"]["refund not issued"])]


def test_run_fake_task_ids_last_the_action_limit():
    """Should create a task with its own id on every action up to the action limit."""
    limit = data()["action_limit"]["value"]
    run, system = run_scenario("SC-02", TasksEveryAction())
    assert run.stopped == f"action limit ({limit})"
    assert len(set(system.happened()["tasks"].values())) == limit


def test_run_unknown_tool_answers_an_error():
    """Should answer a call to a tool the fake does not have with an error, not raise."""
    r = fake().call("delete_order", {"order_number": ORDER})
    assert r["answer"] == "unknown tool" and r["is_error"]


def test_run_driver_forces_only_the_same_tool():
    """Should answer a call from the fake's state when the next World line is about another tool."""
    f = fake()
    d = Driver([], f, None)
    from harness.slot import WorldLine
    d.world = [WorldLine("cancel call answers cancelled", outcome=Outcome("cancel", "cancelled", "cancel"))]
    r = d.execute(call("lookup"))
    assert r["answer"] == "orders" and d.i == 0
