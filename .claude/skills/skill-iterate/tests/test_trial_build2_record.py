"""Task 41: /trial steps 4 and 5 describe what a build2 trial writes and checks, matching
eval/agent-spec/PROMPT-build2.md, and hold a trial of any other kind to the general checks only.

Each step has a part for every kind and a part that opens "For kind `build2`". The paths and fields
the build2 part names are compared with the entries of the prompt's Record list, looked up by the
file each entry records, so a renumbering of the prompt does not move them. Each bullet of step 5 is
a key of EVERY_KIND or BUILD2 below, and the baseline tests run the check of each bullet trial.md
holds, on the baseline trials it covers: both parts on the build2 baselines of eval/agent-spec, the
every-kind part on the rulings baselines of eval/manage, which save no round snapshot, no run.log
and no spec folder. A bullet whose wording drifts, or a build2 check that leaks into the every-kind
part, fails here.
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
CITATION = "the Record list of `PROMPT-build2.md`"
# What only a build2 trial writes or records; a trial of another kind cannot meet a check naming one.
BUILD2_ONLY = ("PROMPT-build2.md", "rounds/round<N>/", "stand-in", "run.log",
               "step 1 start to step 5 end", "spec-final", "agent-spec-final.md")


def step_raw(n):
    """The text of step n of commands/trial.md, as written."""
    return re.search(rf"^{n}\. (.*?)^{n + 1}\. ", TRIAL_MD.read_text(), re.S | re.M).group(1)


def step(n):
    """The text of step n of commands/trial.md, whitespace collapsed."""
    return " ".join(step_raw(n).split())


def every_kind(n):
    """The part of step n that binds a trial of every kind: the text before the build2 part."""
    return step(n).split(BUILD2_MARK)[0]


def build2_part(n):
    """The part of step n that binds a build2 trial only."""
    s = step(n)
    assert BUILD2_MARK in s, f"step {n} has no build2 part"
    return s.split(BUILD2_MARK, 1)[1]


def bullets(n):
    """The '- ' items of step n, whitespace collapsed: (every-kind items, build2 items)."""
    parts = ([], [])
    part, item = 0, None
    for line in step_raw(n).splitlines():
        if BUILD2_MARK in line:
            part = 1
        if line.startswith("   - "):
            item = [line[5:]]
            parts[part].append(item)
        elif item is not None and line.startswith("     ") and line.strip():
            item.append(line)
        else:
            item = None
    return tuple([" ".join(" ".join(i).split()) for i in p] for p in parts)


def record(entry):
    """The entry of the prompt's Record list that records `entry` (its text after the number)."""
    text = PROMPT.read_text()
    record_list = re.search(r"^Record\b.*?:\n(.*?)\n\n", text, re.S | re.M).group(1)
    return re.search(rf"^\d+\. ({re.escape(entry)}.*)$", record_list, re.M).group(1)


def spans(text):
    """The backticked spans of text, with the prompt's <label> written as trial.md's <set>-k."""
    return {s.replace("<label>", "<set>-k") for s in re.findall(r"`([^`]+)`", text)}


def baseline_labels(eval_dir, kind):
    g = json.loads((eval_dir / "grading.json").read_text())
    return g["kinds"][kind]["baseline_labels"]


def run_log_times(folder):
    """step1 start and step5 end, as run.log records them."""
    log = (folder / "run.log").read_text()
    t = lambda p: datetime.fromisoformat(re.search(p + r" (\S+Z)", log, re.M).group(1).replace("Z", "+00:00"))
    return t(r"^step1 start"), t(r"^step5 end")


# The check each bullet of step 5 names, run on one trial: check(trial, folder, label, bullet).
# Where a bullet names fields, an equation or a path, the check reads them from the bullet.

def check_round_sums(t, folder, label, bullet):
    lhs, rhs = next(s for s in spans(bullet) if "==" in s).split("==")
    for r in t["rounds"]:
        assert r["start"] and r["end"]
        assert sum(r[f.strip()] for f in lhs.split("+")) == r[rhs.strip()]


def check_subagent_rows(t, folder, label, bullet):
    assert t["subagents"]


def check_fields_set(t, folder, label, bullet):
    for field in spans(bullet):
        assert t[field], field


def check_verification_rounds(t, folder, label, bullet):
    ns = [r["n"] for r in t["rounds"]]
    assert ns and ns == list(range(1, len(ns) + 1))


def check_stand_in_row(t, folder, label, bullet):
    assert any("stand-in" in a["role"] for a in t["subagents"])


def check_wall_clock(t, folder, label, bullet):
    start, end = run_log_times(folder)
    assert abs((end - start).total_seconds() - t["wall_clock_s"]) <= 60


def check_final_spec(t, folder, label, bullet):
    final = next(s for s in spans(bullet) if s.startswith("results/")).replace("<set>-k", label)
    assert t["final_spec"] == final
    assert (EVAL / final).is_dir()


EVERY_KIND = {
    "Each round in `rounds` has start and end, and "
    "`kept + dropped + preexisting + unknown_kept == merged`.": check_round_sums,
    "Every subagent dispatched has a row.": check_subagent_rows,
}
BUILD2 = {
    "`kind`, `skill_commit`, `effort` and `session_model` are set.": check_fields_set,
    "`rounds` lists the step-4 verification rounds.": check_verification_rounds,
    "The owner stand-in has a row.": check_stand_in_row,
    "`wall_clock_s` runs from step 1 start to step 5 end, as `run.log` records them.": check_wall_clock,
    "When the skill writes a spec folder, `final_spec` is `results/<set>-k/spec-final` and that "
    "folder exists; when it writes one file, `agent-spec-final.md` exists.": check_final_spec,
}


def test_step5_bullets_are_the_checks_run_on_baselines():
    """Should list in step 5 exactly the bullets the baseline tests run, every-kind and build2
    each in its own part, so a bullet that changes wording fails here."""
    general, b2 = bullets(5)
    assert general == list(EVERY_KIND)
    assert b2 == list(BUILD2)


@pytest.mark.parametrize("n", [4, 5])
def test_every_kind_part_names_no_build2_check(n):
    """Should hold every kind to the run prompt of step 1, keep each build2-only path, file and
    field inside the step's build2 part, and cite the prompt by its Record list, not by number."""
    general = every_kind(n)
    assert "the run prompt of step 1" in general
    for term in BUILD2_ONLY:
        assert term not in general, term
    b2 = build2_part(n)
    assert CITATION in b2
    assert not re.search(r"\brules? \d", step(n))


def test_step4_names_the_prompts_snapshot_layouts():
    """Should name both snapshot layouts of the prompt's rounds/ entry for build2: a round<N>/
    folder per round for a spec folder and a round<N>-<artifact> file for one file, round0
    included, under results/<set>-k/rounds/."""
    rounds = record("rounds/")
    assert "rounds/round<N>/" in rounds and "rounds/round<N>-agent-spec.md" in rounds
    s4 = spans(build2_part(4))
    assert "rounds/round<N>/" in s4
    assert "rounds/round<N>-<artifact>" in s4
    assert "results/<set>-k/rounds/" in spans(every_kind(4))
    assert "round0" in every_kind(4)


def test_step5_names_the_prompts_trial_fields():
    """Should check in the build2 part every trial.json field the prompt's trial.json and final
    spec entries tell the build2 runner to set."""
    trial, final_spec = record("trial.json:"), record("The final spec:")
    b2 = spans(build2_part(5))
    for field in ("kind", "skill_commit", "effort", "session_model", "wall_clock_s"):
        assert field in trial, field
        assert field in b2, field
    assert "final_spec" in final_spec and "final_spec" in b2
    final = re.search(r'final_spec to "([^"]+)"', final_spec).group(1).replace("<label>", "<set>-k")
    assert final in b2
    assert "agent-spec-final.md" in final_spec and "agent-spec-final.md" in b2
    assert "step 1 start to step 5 end" in trial and "step 1 start to step 5 end" in build2_part(5)
    assert "the stand-in included" in record("subagent-stats.md:") and "stand-in" in build2_part(5)
    assert "kept + dropped + preexisting + unknown_kept == merged" in spans(every_kind(5))


def run_step5(checks, bullets_, t, folder, label):
    for bullet in bullets_:
        checks[bullet](t, folder, label, bullet)


@pytest.mark.parametrize("label", baseline_labels(MANAGE, "rulings"))
def test_steps_4_and_5_hold_on_manage_baseline(label):
    """Should find a rulings trial, which saves no snapshot, run.log or spec folder, meeting
    every every-kind check of step 5 as trial.md words it, with no snapshot for step 4 to check."""
    folder = MANAGE / "results" / label
    t = json.loads((folder / "trial.json").read_text())
    assert t["kind"] == "rulings"
    run_step5(EVERY_KIND, bullets(5)[0], t, folder, label)
    assert t["rounds"] == [] and not (folder / "rounds").exists()


@pytest.mark.parametrize("label", baseline_labels(EVAL, "build2"))
def test_steps_4_and_5_hold_on_build2_baseline(label):
    """Should find every check of steps 4 and 5, as trial.md words them, met by a build2
    baseline trial."""
    folder = EVAL / "results" / label
    t = json.loads((folder / "trial.json").read_text())
    assert t["kind"] == "build2"
    general, b2 = bullets(5)
    run_step5(EVERY_KIND, general, t, folder, label)
    run_step5(BUILD2, b2, t, folder, label)
    # step 4: round0 plus one snapshot per verification round, in the spec-folder layout step 4
    # names, each holding the spec folder
    layout = next(s for s in spans(build2_part(4)) if s.startswith("rounds/round<N>") and s.endswith("/"))
    want = {layout.replace("<N>", str(n)) for n in [0] + [r["n"] for r in t["rounds"]]}
    assert {f"rounds/{p.name}/" for p in (folder / "rounds").iterdir()} == want
    for s in want:
        assert (folder / s / "index.md").is_file()
