"""Step 9 of the skill: the broken variants and what the checkers make of them (variant_results.json). No LLM call."""
import ast
import json
import subprocess
import sys

import pytest

import variant_results
from harness import agents
from harness.agents import AGENTS, VARIANTS
from harness.data import HERE, data, rule_text, scenario, world_scenarios

OUTCOMES = {"caught", "caught only by another rule", "survived"}


def squash(text):
    return " ".join(text.split())


def saved():
    return json.loads(variant_results.RESULTS.read_text(encoding="utf-8"))


# The cited rules whose text asks for both a tool call and a message: every one but R-09, whose one sentence says
# only when the agent may tell the customer the order was not cancelled.
TWO_HALVES = {f"R-{i:02d}" for i in range(1, 14)} - {"R-09"}


def test_list_variants_cover_every_cited_rule():
    """Should have a variant for each rule a feature file cites, and a call and a message variant for each such rule
    whose text asks for both."""
    cited = {r for sc in world_scenarios() for r in scenario(sc)["rules"]}
    assert cited == {f"R-{i:02d}" for i in range(1, 14)}
    names = [c.name for c in VARIANTS]
    assert len(names) == len(set(names)) == 25
    assert {c.rule for c in VARIANTS} == cited
    for rule in cited:
        faults = {c.fault for c in VARIANTS if c.rule == rule}
        want = {"call", "message"} if rule in TWO_HALVES else {"message"}
        assert faults == want, (rule, faults)
    assert set(AGENTS) == {"reference", *names}


def test_check_variant_docstrings_name_rule_quote_fault():
    """Should find each variant's docstring naming its rule, quoting words of that rule's text and saying whether its
    fault is in a call or a message."""
    for c in VARIANTS:
        doc = squash(c.__doc__)
        assert doc.startswith(f'{c.rule}. Breaks "{squash(c.breaks)}"'), c.name
        assert f"A {c.fault} fault:" in doc, c.name
        assert squash(c.breaks) in squash(rule_text(c.rule)), c.name
        assert c.name == f"break-{c.rule}-{c.fault}"


def test_check_results_file_equals_rerun():
    """Should find variant_results.json equal to a rerun of the variants."""
    assert variant_results.RESULTS.read_text(encoding="utf-8") == variant_results.text()


def test_check_results_one_outcome_each():
    """Should give each variant one of the skill's outcomes, and for each not caught the words of its rule that went
    unchecked and whether unchecked_sentences.json lists them."""
    got = saved()
    assert set(got["variants"]) == {c.name for c in VARIANTS}
    assert sum(got["counts"].values()) == len(VARIANTS)
    for c in VARIANTS:
        v = got["variants"][c.name]
        assert v["outcome"] in OUTCOMES
        assert (v["outcome"] == "caught") == (c.rule in v["broken_rules"])
        if v["outcome"] == "caught":
            assert "unchecked" not in v and v["own_rule_breaks_in"]
        else:
            assert v["unchecked"]["words"] == c.breaks
            assert v["unchecked"]["listed_in_unchecked_sentences"].split(":")[0] in ("yes", "no")


def test_check_results_every_variant_differs_from_reference():
    """Should find every variant's events differing from the reference agent's in at least one scenario."""
    for name, v in saved()["variants"].items():
        assert v["differs_in"], name


def test_run_variants_say_only_labelled_sentences():
    """Should find every sentence each variant says among data.json's agent entries, with no LLM call and no scenario
    in which a variant has no step."""
    for name, v in saved()["variants"].items():
        for sc, s in v["scenarios"].items():
            assert s["status"] != "error", (name, sc, s.get("error"))
            assert s["unlabelled_sentences"] == [] and s["llm_calls"] == 0, (name, sc)


def test_check_variant_sentences_are_labelled_free_choices():
    """Should label each sentence only a variant says 'free choice', with a note naming the variant and a judge
    answer for every judge question."""
    variant_only = {k: e for k, e in data()["agent"].items() if e["model_step"].startswith("none")}
    assert len(variant_only) == 11
    names = {c.name for c in VARIANTS}
    for key, e in variant_only.items():
        assert e["source"] == "free choice" and set(e["judge"]) == set(data()["judge_questions"])
        assert any(n in e["note"] for n in names), key
    source = (HERE / "harness" / "agents.py").read_text(encoding="utf-8")
    assert all(f'"{k}"' in source for k in variant_only)


def test_check_variant_code_imports_no_checker():
    """Should find the variants' module importing nothing from harness/checkers.py or a test file."""
    tree = ast.parse((HERE / "harness" / "agents.py").read_text(encoding="utf-8"))
    imported = [a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names]
    imported += [n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
    assert imported == ["harness.data"]
    assert all(c.__module__ == agents.__name__ for c in VARIANTS)


@pytest.mark.parametrize("name", [c.name for c in VARIANTS])
def test_run_features_variant_all_scenarios_without_llm(tmp_path, name):
    """Should run the variant through every feature file with no LLM call, each scenario's status the one the
    results file gives, and the run failing unless the variant survived."""
    proc = subprocess.run([sys.executable, "-m", "pytest", "tests/test_scenarios.py", "-q", "-p", "no:cacheprovider",
                           "--agent", name, "--out", str(tmp_path), "--run-id", name],
                          cwd=HERE, capture_output=True, text=True)
    records = {r["scenario"]: r for r in (json.loads(p.read_text()) for p in (tmp_path / "verdicts").glob("*.json"))}
    assert sorted(records) == world_scenarios()
    want = saved()["variants"][name]
    for sc, r in records.items():
        assert all(q["source"] == "data file" for q in r["judge"]), sc
        assert r["status"] == want["scenarios"][sc]["status"], sc
    assert (proc.returncode == 0) == (want["outcome"] == "survived"), proc.stdout[-2000:]


def test_listed_answers_from_fixture_file(tmp_path, monkeypatch):
    """Should answer yes when the words are inside a string of the file or a string of 3 or more words is inside
    them, and no otherwise."""
    fixture = tmp_path / "unchecked.json"
    fixture.write_text(json.dumps({"rows": [{"x": "it says the order  “shipped” and was not cancelled"}, "makes no"]}),
                       encoding="utf-8")
    monkeypatch.setattr(variant_results, "UNCHECKED", fixture)
    assert variant_results.listed('says the order "shipped"').startswith("yes: the words are inside")
    assert variant_results.listed('then it says the order "shipped" and was not cancelled, and more').startswith(
        "yes: a string of the file")
    assert variant_results.listed("hands off as refund not issued") == "no"
    assert variant_results.listed("it makes no refund") == "no"  # "makes no" has 2 words, too short to count
