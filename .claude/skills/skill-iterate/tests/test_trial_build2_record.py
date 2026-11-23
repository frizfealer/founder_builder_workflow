"""Task 41: /trial steps 4 and 5 describe what a build2 trial writes and checks, matching
eval/agent-spec/PROMPT-build2.md, and hold a trial of any other kind to the general checks only.

Each step has a part for every kind and a part that opens "For kind `build2`". The paths and fields
the build2 part names are compared with the record rules of PROMPT-build2.md (rules 13, 15, 16 and
19). The checks are run on the baseline trials they cover: both parts on the build2 baselines of
eval/agent-spec, the every-kind part on the rulings baselines of eval/manage, which save no round
snapshot, no run.log and no spec folder. A build2 check that leaks into the every-kind part fails
here.
"""
import json
import re
from datetime import datetime
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1]
REPO = SKILL.parents[2]
TRIAL_MD = SKILL / "commands" / "trial.md"
EVAL = REPO / "eval" / "agent-spec"
MANAGE = REPO / "eval" / "manage"
PROMPT = EVAL / "PROMPT-build2.md"
BUILD2_MARK = "For kind `build2`"
# What only a build2 trial writes or records; a trial of another kind cannot meet a check naming one.
BUILD2_ONLY = ("PROMPT-build2.md", "rounds/round<N>/", "stand-in", "run.log",
               "step 1 start to step 5 end", "spec-final", "agent-spec-final.md")


def step(n):
    """The text of step n of commands/trial.md, whitespace collapsed."""
    text = TRIAL_MD.read_text()
    return " ".join(re.search(rf"^{n}\. (.*?)^{n + 1}\. ", text, re.S | re.M).group(1).split())


def every_kind(n):
    """The part of step n that binds a trial of every kind: the text before the build2 part."""
    return step(n).split(BUILD2_MARK)[0]


def build2_part(n):
    """The part of step n that binds a build2 trial only."""
    s = step(n)
    assert BUILD2_MARK in s, f"step {n} has no build2 part"
    return s.split(BUILD2_MARK, 1)[1]


def rule(n):
    """The text of numbered rule n of PROMPT-build2.md."""
    return re.search(rf"^{n}\. (.*)$", PROMPT.read_text(), re.M).group(1)


def spans(text):
    """The backticked spans of text, with the prompt's <label> written as trial.md's <set>-k."""
    return {s.replace("<label>", "<set>-k") for s in re.findall(r"`([^`]+)`", text)}


def baseline_labels(eval_dir, kind):
    g = json.loads((eval_dir / "grading.json").read_text())
    return g["kinds"][kind]["baseline_labels"]


@pytest.mark.parametrize("n", [4, 5])
def test_every_kind_part_names_no_build2_check(n):
    """Should hold every kind to the run prompt of step 1 and keep each build2-only path, file
    and field inside the step's build2 part."""
    build2_part(n)
    general = every_kind(n)
    assert "the run prompt of step 1" in general
    for term in BUILD2_ONLY:
        assert term not in general, term


def test_step4_names_the_prompts_snapshot_layouts():
    """Should name both snapshot layouts of rule 16 for build2: a round<N>/ folder per round for a
    spec folder and a round<N>-<artifact> file for one file, round0 included, under
    results/<set>-k/rounds/."""
    r16 = rule(16)
    assert "rounds/round<N>/" in r16 and "rounds/round<N>-agent-spec.md" in r16
    s4 = spans(build2_part(4))
    assert "rounds/round<N>/" in s4
    assert "rounds/round<N>-<artifact>" in s4
    assert "PROMPT-build2.md" in s4
    assert "results/<set>-k/rounds/" in spans(every_kind(4))
    assert "round0" in every_kind(4)


def test_step5_names_the_prompts_trial_fields():
    """Should check every trial.json field rules 15 and 19 tell the build2 runner to set."""
    general, b2 = spans(every_kind(5)), spans(build2_part(5))
    for field in ("kind", "skill_commit", "effort", "session_model"):
        assert field in rule(19), field
        assert field in general, field
    for field in ("wall_clock_s", "final_spec"):
        assert field in rule(19) + rule(15), field
        assert field in b2, field
    final = re.search(r'final_spec to "([^"]+)"', rule(15)).group(1).replace("<label>", "<set>-k")
    assert final in b2
    assert "agent-spec-final.md" in rule(15) and "agent-spec-final.md" in b2
    assert "step 1 start to step 5 end" in rule(19) and "step 1 start to step 5 end" in build2_part(5)
    assert "the stand-in included" in rule(13) and "stand-in" in build2_part(5)
    assert "kept + dropped + preexisting + unknown_kept == merged" in general


def check_every_kind(folder):
    """The checks of the every-kind parts of steps 4 and 5, on one trial folder."""
    t = json.loads((folder / "trial.json").read_text())
    for field in ("kind", "skill_commit", "effort", "session_model"):
        assert t[field], field
    for r in t["rounds"]:
        assert r["start"] and r["end"]
        assert r["kept"] + r["dropped"] + r["preexisting"] + r["unknown_kept"] == r["merged"]
    assert t["subagents"]
    return t


def run_log_times(folder):
    """step1 start and step5 end, as run.log records them."""
    log = (folder / "run.log").read_text()
    t = lambda p: datetime.fromisoformat(re.search(p + r" (\S+Z)", log, re.M).group(1).replace("Z", "+00:00"))
    return t(r"^step1 start"), t(r"^step5 end")


@pytest.mark.parametrize("label", baseline_labels(MANAGE, "rulings"))
def test_steps_4_and_5_hold_on_manage_baseline(label):
    """Should find a rulings trial, which saves no snapshot, run.log or spec folder, meeting
    every check steps 4 and 5 hold it to."""
    folder = MANAGE / "results" / label
    t = check_every_kind(folder)
    assert t["kind"] == "rulings"
    assert t["rounds"] == [] and not (folder / "rounds").exists()


@pytest.mark.parametrize("label", baseline_labels(EVAL, "build2"))
def test_steps_4_and_5_hold_on_build2_baseline(label):
    """Should find every check of steps 4 and 5 met by a build2 baseline trial."""
    folder = EVAL / "results" / label
    t = check_every_kind(folder)
    assert t["kind"] == "build2"
    # step 4: round0 plus one rounds/round<N>/ folder per verification round, each a spec folder
    want = {f"round{n}" for n in [0] + [r["n"] for r in t["rounds"]]}
    snaps = {p.name for p in (folder / "rounds").iterdir()}
    assert snaps == want
    for s in want:
        assert (folder / "rounds" / s / "index.md").is_file()
    # step 5, build2 part
    assert any("stand-in" in a["role"] for a in t["subagents"])
    start, end = run_log_times(folder)
    assert abs((end - start).total_seconds() - t["wall_clock_s"]) <= 60
    assert t["final_spec"] == f"results/{label}/spec-final"
    assert (EVAL / t["final_spec"]).is_dir()
