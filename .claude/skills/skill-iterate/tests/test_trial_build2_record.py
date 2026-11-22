"""Task 41: /trial steps 4 and 5 describe what a build2 trial writes and checks, matching
eval/agent-spec/PROMPT-build2.md.

The paths and fields steps 4 and 5 of commands/trial.md name are compared with the record rules of
PROMPT-build2.md (rules 15, 16 and 19), and the checks step 5 lists are run on the build2 baseline
trials, which were written under that prompt, so a check that no build2 trial can meet fails here.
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
PROMPT = EVAL / "PROMPT-build2.md"


def step(n):
    """The text of step n of commands/trial.md, whitespace collapsed."""
    text = TRIAL_MD.read_text()
    return " ".join(re.search(rf"^{n}\. (.*?)^{n + 1}\. ", text, re.S | re.M).group(1).split())


def rule(n):
    """The text of numbered rule n of PROMPT-build2.md."""
    return re.search(rf"^{n}\. (.*)$", PROMPT.read_text(), re.M).group(1)


def spans(text):
    """The backticked spans of text, with the prompt's <label> written as trial.md's <set>-k."""
    return {s.replace("<label>", "<set>-k") for s in re.findall(r"`([^`]+)`", text)}


def baseline_labels():
    g = json.loads((EVAL / "grading.json").read_text())
    return g["kinds"]["build2"]["baseline_labels"]


def test_step4_names_the_prompts_snapshot_layouts():
    """Should name both snapshot layouts of rule 16: a round<N>/ folder per round for a spec folder
    and a round<N>-<artifact> file for one file, round0 included, under results/<set>-k/rounds/."""
    r16 = rule(16)
    assert "rounds/round<N>/" in r16 and "rounds/round<N>-agent-spec.md" in r16
    s4 = spans(step(4))
    assert "rounds/round<N>/" in s4
    assert "rounds/round<N>-<artifact>" in s4
    assert "results/<set>-k/rounds/" in s4
    assert "round0" in step(4)
    assert "PROMPT-build2.md" in s4


def test_step5_names_the_prompts_trial_fields():
    """Should check every trial.json field rules 15 and 19 tell the runner to set."""
    s5 = spans(step(5))
    for field in ("kind", "skill_commit", "effort", "session_model", "wall_clock_s",
                  "final_spec"):
        assert field in rule(19) + rule(15), field
        assert field in s5, field
    final = re.search(r'final_spec to "([^"]+)"', rule(15)).group(1).replace("<label>", "<set>-k")
    assert final in s5
    assert "agent-spec-final.md" in rule(15) and "agent-spec-final.md" in s5
    assert "step 1 start to step 5 end" in rule(19) and "step 1 start to step 5 end" in step(5)
    assert "the stand-in included" in rule(13) and "the stand-in included" in step(5)
    assert "kept + dropped + preexisting + unknown_kept == merged" in s5


def run_log_times(folder):
    """step1 start and step5 end, as run.log records them."""
    log = (folder / "run.log").read_text()
    t = lambda p: datetime.fromisoformat(re.search(p + r" (\S+Z)", log, re.M).group(1).replace("Z", "+00:00"))
    return t(r"^step1 start"), t(r"^step5 end")


@pytest.mark.parametrize("label", baseline_labels())
def test_steps_4_and_5_hold_on_build2_baseline(label):
    """Should find every check of steps 4 and 5 met by a build2 baseline trial."""
    folder = EVAL / "results" / label
    t = json.loads((folder / "trial.json").read_text())
    assert t["kind"] == "build2"
    for field in ("skill_commit", "effort", "session_model"):
        assert t[field], field
    # step 4: round0 plus one rounds/round<N>/ folder per verification round, each a spec folder
    want = {f"round{n}" for n in [0] + [r["n"] for r in t["rounds"]]}
    snaps = {p.name for p in (folder / "rounds").iterdir()}
    assert snaps == want
    for s in want:
        assert (folder / "rounds" / s / "index.md").is_file()
    # step 5
    for r in t["rounds"]:
        assert r["start"] and r["end"]
        assert r["kept"] + r["dropped"] + r["preexisting"] + r["unknown_kept"] == r["merged"]
    assert any("stand-in" in a["role"] for a in t["subagents"])
    start, end = run_log_times(folder)
    assert abs((end - start).total_seconds() - t["wall_clock_s"]) <= 60
    assert t["final_spec"] == f"results/{label}/spec-final"
    assert (EVAL / t["final_spec"]).is_dir()
