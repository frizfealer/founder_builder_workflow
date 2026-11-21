"""The data file (data.json) and the spec it points to. Every value a test uses is read through here."""
import json
import sys
from functools import cache
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
DATA_FILE = HERE / "data.json"
REPO = HERE.parents[2]
AGENT_SPEC_SCRIPTS = REPO / ".claude" / "skills" / "agent-spec" / "scripts"


@cache
def data():
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def spec_dir():
    return (HERE / data()["spec"]["value"]).resolve()


def values():
    """{key: value} of the 'values' section."""
    return {k: v["value"] for k, v in data()["values"].items()}


def render(template, **ids):
    """A data-file template filled from 'values' and the given ids. A string that is exactly '{key}'
    becomes the value itself, so lists, dicts and None keep their type."""
    fill = values() | ids
    if isinstance(template, dict):
        return {k: render(v, **ids) for k, v in template.items()}
    if isinstance(template, list):
        return [render(v, **ids) for v in template]
    if isinstance(template, str):
        if template.startswith("{") and template.endswith("}") and template[1:-1] in fill:
            return fill[template[1:-1]]
        return template.format(**fill)
    return template


def tool(kind):
    """The data entry of a tool by its kind: lookup, cancel, refund or followup."""
    return data()["tools"][kind]


def tool_kind(name):
    """lookup, cancel, refund or followup for a tool name the agent used; None for a name the fake lacks."""
    return next((k for k, t in data()["tools"].items() if t["name"] == name), None)


def order_arg(kind):
    """The argument of a cancel, refund or follow-up call that carries the order number."""
    return next(a for a, key in tool(kind)["args"].items() if key == "order_number")


def reason_arg():
    """The argument of a follow-up call that carries its reason."""
    return next(a for a, key in tool("followup")["args"].items() if key == "reason")


def orders():
    """The customer's orders the fake holds, from the 'fake' entry customer_orders: [{key of each field: value}],
    the order the scenario is about first. Each field is a key of 'values'."""
    return [{field: values()[key] for field, key in o.items()} for o in data()["fake"]["customer_orders"]["value"]]


def order_context(number):
    """The values a sentence about one order is rendered with: order_number, total_paid, payment_method."""
    o = next(o for o in orders() if o["order_number"] == number)
    return {"order_number": o["order_number"], "total_paid": o["total_paid"], "payment_method": o["payment_method"]}


def visitor_entry(world_step):
    hits = [v for v in data()["visitor"].values() if v["world_step"] == world_step]
    assert hits, f"data.json has no visitor sentence for the world step {world_step!r}"
    return hits[0]


def lint():
    """agent-spec's own parser of a spec folder (scripts/lint.py), imported read-only."""
    if str(AGENT_SPEC_SCRIPTS) not in sys.path:
        sys.path.insert(0, str(AGENT_SPEC_SCRIPTS))
    import lint as spec_lint
    return spec_lint


def check_module():
    """agent-spec's own model checker (scripts/check.py), imported read-only."""
    lint()
    import check
    return check


@cache
def spec():
    return lint().parse(spec_dir())


def scenario(sc_id):
    return next(s for s in spec()["scenarios"] if s["id"] == sc_id)


def world_scenarios():
    """The ids of the spec's scenarios that have World lines, in the spec's order: the ones a test can run.
    The seven conversational scenarios SC-54 to SC-60 have none (spec_findings.json)."""
    return [s["id"] for s in spec()["scenarios"] if s["world"]]


def rule_titles():
    return {r["id"]: r["title"] for r in spec()["rules"]}


def rule_text(rule_id):
    """The rule's heading and body as rules.md states them."""
    text = (spec_dir() / "rules.md").read_text(encoding="utf-8")
    start = text.index(f"## {rule_id} ")
    body = text[start:].split("\n## ", 1)[0]
    return "\n".join(l for l in body.splitlines() if not l.startswith("Rests on:")).strip()
