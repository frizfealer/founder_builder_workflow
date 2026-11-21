"""Steps 1 to 3 of the skill: the spec read, the data file and its checks, the feature files and the drift check.
No LLM call."""
import copy
import subprocess
import sys

import pytest

import conftest
import generate_features
from harness import datacheck
from harness.agents import AGENTS
from harness.data import HERE, REPO, data, render, scenario, spec, spec_dir, values, world_scenarios
from harness.judge import contexts
from harness.slot import run_scenario

ALL = world_scenarios()
SPEC = REPO / "eval" / "agent-spec" / "results" / "ans-1" / "spec-final"


# ---------------------------------------------------------------------- step 1: the spec read


def test_check_data_file_names_the_spec_folder():
    """Should name eval/agent-spec/results/ans-1/spec-final/ as the spec, the folder every test reads."""
    assert spec_dir() == SPEC.resolve()
    assert (SPEC / "scenarios.md").exists() and (SPEC / "rules.md").exists()


def test_list_scenarios_runnable_or_finding():
    """Should list each of the 65 scenarios as runnable (World lines) or not, 58 and 7."""
    ids = [s["id"] for s in spec()["scenarios"]]
    assert len(ids) == 65
    assert len(ALL) == 58
    assert [s for s in ids if s not in ALL] == [f"SC-{i}" for i in range(54, 61)]


def test_list_every_system_world_line_has_an_outcome():
    """Should find every system World line of the runnable scenarios among the fake's outcomes or World events,
    and every outcome's answer among data.json's answers."""
    from harness.fake import SITUATIONS, SYSTEM_LINES, WORLD_LINES
    lines = {line for sc in ALL for line in scenario(sc)["world"][1:]}
    visitor = {v["world_step"] for v in data()["visitor"].values()}
    assert lines == (lines & set(SYSTEM_LINES)) | (lines & WORLD_LINES) | (lines & visitor)
    assert set(SYSTEM_LINES) <= lines and WORLD_LINES <= lines
    assert {scenario(sc)["world"][0] for sc in ALL} == set(SITUATIONS)
    assert {o.answer for o in SYSTEM_LINES.values()} <= set(data()["answers"])


# ---------------------------------------------------------------------- step 2: the data file


def test_check_data_file_every_entry_labelled():
    """Should find each data.json entry labelled 'from the spec' with a ref, or 'free choice'."""
    unlabelled = [p for p, e in datacheck.entries() if not (e.get("source") == "free choice" or
                                                             (e.get("source") == "from the spec" and e.get("ref")))]
    assert unlabelled == []
    covered = {p.split(".")[0] for p, _ in datacheck.entries()}
    assert set(data()) - {"_about"} <= covered


def test_check_data_file_from_spec_entries_cite_quote_and_fit():
    """Should find every 'from the spec' entry citing ids the spec has, with its quoted words and number in the
    cited text or its wording flagged as the builder's own, and every value fitting its label."""
    from_spec = [e for _, e in datacheck.entries() if e["source"] == "from the spec"]
    assert len(from_spec) >= 60
    assert datacheck.problems() == []


def mutated(path, change):
    """A copy of data.json with change(entry) applied to the entry at 'section.key'."""
    d = copy.deepcopy(data())
    section, key = path.split(".")
    change(d[section][key])
    return d


@pytest.mark.parametrize("path, change, found", [
    ("values.order_number", lambda e: e.update(ref=["C-99"]), "cites C-99, which the spec does not have"),
    ("values.order_number", lambda e: e.update(ref="C-33"), "ref is not a list"),
    ("answers.cancelled", lambda e: e.pop("quote"), "quotes no words of the spec"),
    ("agent.done", lambda e: e.update(quote=["the refund arrives in 5 days"]), "is in none of R-11"),
    ("values.lookup_tries", lambda e: e.update(value=4), "its number 4 is in none of C-55, R-12"),
    ("values.max_refund_calls", lambda e: e.update(value=5), "its number 5 is in none of C-64, R-10"),
    ("agent.done", lambda e: e.pop("wording"), "does not say its wording is \"builder's own\""),
    ("values.total_paid", lambda e: e.update(value="$90.00"), "'$90.00' is not in the cited text"),
    ("values.different_amount", lambda e: e.update(value="$86.40"), "does not fit its label"),
    ("values.different_amount", lambda e: e.update(label="a smaller amount"), "label 'a smaller amount' is in no World line"),
    ("values.order_number", lambda e: e.update(source="the spec"), "labelled neither"),
])
def test_check_data_file_finds_bad_entry(path, change, found):
    """Should report an entry whose id, quote, number, wording flag or label no longer agrees with the spec."""
    got = datacheck.entry_problems(mutated(path, change))
    assert any(found in p for p in got), got


def test_check_data_file_finds_world_line_without_entry():
    """Should report a World line that no visitor entry plays, and a visitor entry whose line no scenario has."""
    got = datacheck.world_problems(mutated("visitor.no", lambda e: e.update(world_step="customer declines")))
    assert any("'customer says no': no visitor sentence" in p for p in got), got
    assert any("visitor.no: world step 'customer declines' is in none" in p for p in got), got


NOT_VALUES = {"_about", "source", "ref", "quote", "note", "wording", "label", "model_step", "model_steps", "judge"}


def allowed():
    """Every key and value data.json gives outside its labels, each template filled in every context a sentence
    can have, with every id the fake can issue: the only values a run may contain."""
    v = values()
    fills = [c | {"refund_id": v["refund_ids"][0], "task_id": v["task_ids"][0]} for c in contexts()]
    out = set()

    def walk(x):
        if isinstance(x, dict):
            for k, y in x.items():
                if k not in NOT_VALUES:
                    out.add(k)
                    walk(y)
        elif isinstance(x, list):
            for y in x:
                walk(y)
        elif isinstance(x, str):
            out.add(x)
            for f in fills:
                try:
                    r = render(x, **f)
                except (KeyError, ValueError, IndexError):
                    continue
                if isinstance(r, str):
                    out.add(r)
                elif r != x:
                    walk(r)
        else:
            out.add(x)

    walk(data())
    out |= set(v["refund_ids"]) | set(v["task_ids"])
    return out


def leaves(e):
    """The keys and values of an event the agent sees or sends, and the ids the systems issued."""
    out = []

    def walk(x):
        if isinstance(x, dict):
            for k, y in x.items():
                out.append(k)
                walk(y)
        elif isinstance(x, list):
            for y in x:
                walk(y)
        else:
            out.append(x)

    for field in ("text", "tool", "args", "payload", "ids"):
        if field in e:
            walk(e[field])
    return out


@pytest.fixture(scope="module")
def ok():
    return allowed()


@pytest.mark.parametrize("agent", list(AGENTS))
def test_check_run_values_all_from_data_file(ok, agent):
    """Should find every value in every run's events and in the fake's record among data.json's values, for
    every agent and every scenario."""
    stray = []
    for sc in ALL:
        run, system = run_scenario(sc, AGENTS[agent]())
        stray += [(sc, x) for e in run.events for x in leaves(e) if x not in ok]
        stray += [(sc, x) for c in system.happened()["calls"] for x in leaves({"args": c["args"]}) if x not in ok]
    assert stray == []


# ---------------------------------------------------------------------- step 3: the feature files


def test_check_features_equal_script_output():
    """Should find one feature file per runnable scenario, each equal to what generate_features.py writes."""
    assert generate_features.drift() == []
    assert sorted(p.stem for p in (HERE / "features").glob("*.feature")) == sorted(ALL)


def test_check_drift_finds_edited_feature(tmp_path, monkeypatch):
    """Should report a feature file that no longer equals the script's output, and one the spec has no scenario for."""
    for path, text in generate_features.expected().items():
        (tmp_path / path.name).write_text(text)
    (tmp_path / "SC-25.feature").write_text("Feature: edited\n")
    (tmp_path / "SC-54.feature").write_text("Feature: no World lines\n")
    monkeypatch.setattr(generate_features, "FEATURES", tmp_path)
    assert [p.name for p in generate_features.drift()] == ["SC-25.feature", "SC-54.feature"]


def test_check_feature_copies_spec_words():
    """Should copy each World line and each cited rule's title word for word, and end with the closing sentence."""
    for sc in ALL:
        lines = (HERE / "features" / f"{sc}.feature").read_text(encoding="utf-8").splitlines()
        steps = [l.strip().split(" ", 1)[1] for l in lines if l.strip().split(" ", 1)[0] in ("Given", "When", "And", "Then")]
        world = scenario(sc)["world"]
        assert steps[:len(world)] == world, sc
        assert steps[-1] == generate_features.NO_OTHER, sc


def test_check_drift_stops_run_on_stale_data_file(monkeypatch):
    """Should stop a test run at its start when the data file no longer agrees with the spec."""
    monkeypatch.setattr(datacheck, "problems", lambda: ["values.lookup_tries: its number 4 is in none of C-55"])
    with pytest.raises(pytest.exit.Exception, match="data.json no longer agrees with the spec"):
        conftest.pytest_sessionstart(None)


def test_check_drift_script_covers_data_file():
    """Should report both halves of the drift check from generate_features.py --check, and exit 0."""
    proc = subprocess.run([sys.executable, "generate_features.py", "--check"], cwd=HERE, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stdout
    assert proc.stdout.splitlines() == ["feature files equal the script's output", "data.json agrees with the spec"]


def test_run_generate_features_help_writes_nothing():
    """Should print the usage and write no feature file."""
    before = {p: p.stat().st_mtime_ns for p in (HERE / "features").glob("*.feature")}
    proc = subprocess.run([sys.executable, "generate_features.py", "--help"], cwd=HERE, capture_output=True, text=True)
    assert proc.returncode == 0 and "Usage:" in proc.stdout and "wrote " not in proc.stdout
    assert {p: p.stat().st_mtime_ns for p in (HERE / "features").glob("*.feature")} == before
