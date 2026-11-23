import check
import lint
import pytest
from conftest import EVAL

CONVERSATIONAL = """
## SC-99 Customer asks to cancel two orders in one message
Kind: conversational
Rules: R-02
Why not a path: the model holds one order number per message.
"""


def with_conversational(d, world):
    """Append a conversational scenario with these World lines to the spec in d; the lint errors."""
    p = d / "scenarios.md"
    block = CONVERSATIONAL + ("World:\n" + "".join(f"{i}. {w}\n" for i, w in enumerate(world, 1)) if world else "")
    p.write_text(p.read_text() + block)
    return lint.lint(lint.parse(d))


def test_lint_clean_copy(clean, units):
    """Should accept the clean seeded copy with no errors and no uncited answer."""
    spec = lint.parse(clean)
    assert lint.lint(spec) == []
    all_ids = {u["id"] for u in lint.load_units(units)}
    assert set(lint.reached_units(spec, lint.load_units(units))) == all_ids


def test_lint_seeded_reports_rule_with_no_source(seeded):
    """Should report R-08 (the refund-id rule, defect P12) as resting on nothing, and nothing else."""
    assert lint.lint(lint.parse(seeded)) == ["rules.md: R-08 rests on nothing"]


def test_lint_seeded_reports_uncited_answer(seeded, units):
    """Should report only U-07, the owner's 'no time limit' (defect P29), as quoted by no claims row."""
    unit_list = lint.load_units(units)
    hit = set(lint.reached_units(lint.parse(seeded), unit_list))
    assert [u["id"] for u in unit_list if u["id"] not in hit] == ["U-07"]


def test_units_quote_packet_verbatim(units):
    """Should find every draft answer unit verbatim in the review packet."""
    packet = lint.norm((EVAL / "review-packet.md").read_text(encoding="utf-8"))
    missing = [u["id"] for u in lint.load_units(units) if lint.norm(u["text"]) not in packet]
    assert missing == []


def test_lint_scenario_without_rule(clean, copy_of):
    """Should report a scenario whose Rules line names no rule."""
    d = copy_of(clean)
    p = d / "scenarios.md"
    p.write_text(p.read_text().replace("Rules: R-01, R-03, R-04, R-05, R-08", "Rules:", 1))
    assert "scenarios.md: SC-01 cites no rule" in lint.lint(lint.parse(d))


def test_lint_duplicate_claim_id(clean, copy_of):
    """Should report a claim id used twice."""
    d = copy_of(clean)
    p = d / "claims.md"
    p.write_text(p.read_text().replace("| C-02 |", "| C-01 |", 1))
    assert "claims.md: duplicate id C-01" in lint.lint(lint.parse(d))


def test_lint_broken_link(clean, copy_of):
    """Should report an index link to a file that does not exist."""
    d = copy_of(clean)
    (d / "policy.md").unlink()
    errors = lint.lint(lint.parse(d))
    assert "policy.md: missing" in errors
    assert "index.md: broken link policy.md" in errors


def test_lint_system_claim_without_systems_row(clean, copy_of):
    """Should report a system claim naming a system the Systems table lacks."""
    d = copy_of(clean)
    p = d / "claims.md"
    p.write_text(p.read_text().replace("| system | staff task queue | owner's words |", "| system | task board | owner's words |", 1))
    assert any("names system 'task board'" in e for e in lint.lint(lint.parse(d)))


def test_lint_quoted_source_without_quote(clean, copy_of):
    """Should report a claim sourced to the owner's words that carries no quote."""
    d = copy_of(clean)
    p = d / "claims.md"
    p.write_text(p.read_text().replace("| owner's words | at most one refund per order |", "| owner's words | |", 1))
    assert "claims.md: C-40 is sourced 'owner's words' but has no quote" in lint.lint(lint.parse(d))


def test_lint_docs_source_accepted(clean, copy_of):
    """Should accept a claim sourced to docs when it carries the page and sentence as its quote."""
    d = copy_of(clean)
    p = d / "claims.md"
    p.write_text(p.read_text().replace("| owner's words | at most one refund per order |",
                                       "| docs | docs.stripe.com/refunds: \"Refunds can fail.\" |", 1))
    assert lint.lint(lint.parse(d)) == []


def test_lint_docs_source_without_quote(clean, copy_of):
    """Should report a claim sourced to docs that names no page or sentence."""
    d = copy_of(clean)
    p = d / "claims.md"
    p.write_text(p.read_text().replace("| owner's words | at most one refund per order |", "| docs | |", 1))
    assert "claims.md: C-40 is sourced 'docs' but has no quote" in lint.lint(lint.parse(d))


def test_lint_conversational_without_world_lines(clean, copy_of):
    """Should report a conversational scenario with no World lines, naming the scenario."""
    assert with_conversational(copy_of(clean), []) == ["scenarios.md: SC-99 is conversational with no World lines"]


@pytest.mark.parametrize("world, model_labels",
                         [(["The order is placed or processing", "customer says yes"], True),
                          (["customer asks to cancel two orders in one message"], False)],
                         ids=["model labels", "written by hand"])
def test_lint_conversational_with_world_lines(clean, copy_of, world, model_labels):
    """Should accept a conversational scenario with World lines, model labels or lines written by hand."""
    # lint never reads what the lines say, so each case first proves its premise against the model:
    # the hand-written case is the one that fails if lint ever requires model labels.
    _, edges = check.explore(check.load_model(clean))
    labels = {st.label for out in edges.values() for st, _ in out}
    assert [any(check.matches(w, l) for l in labels) for w in world] == [model_labels] * len(world)
    assert with_conversational(copy_of(clean), world) == []
