"""Tests of eval/manage/scripts/cases.py, the script that builds cases.json."""
import io
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "eval" / "manage" / "scripts"))

import cases  # noqa: E402

RUNS = """# Manager runs

## Run 2026-12-01 10:00

Stopped because: no task to take.

### Done
- task 90: something; merge abc.

### Needs you
- the labelled item, with a question for him
  - Question: Should it be so?
  - Recommended: yes
  - If you say no: it is not so.
  - Test 1: only you know the answer. Why: it is his product.
- an unlabelled item about a hook
- task 91 (Proposed): a draft task shown by its summary.
  - Outcome: something.
- task 92 (parked): read the branch and set owner_verified.
- review tag: 6 task merges since review/2026-11-30; the limit is 10.
- branch task/089 (not deleted): `error: the branch 'task/089' is not fully merged`.

## Run 2026-11-30 09:00

Stopped because: no task to take.

### Needs you
- none.
"""

JOB_E = """RULINGS: 3
JOB: e
1. SETTLE: keep the note where it is
2. TASK
3. REACHES HIM

**Why:**

**1. SETTLE: keep the note in the skill, since no test holds.**
- evidence.

**2. TASK: a one-line fix to step 6 of the skill.**
- evidence.

**3. REACHES HIM**
- test 3 holds.
"""

JOB_B = """RULING: NO PARK
JOB: b

The open problem is a missing report entry, and fixing it needs nothing the owner alone has.
A fresh builder can write it.

- **Why:** reasons.
"""

LABELS = [
    {"run": "Run 2026-12-01 10:00", "item": "the labelled item, with a question for him", "label": "needed him"},
    {"run": "tasks/advice/run-2026-12-01-1000.md", "item": "a one-line fix to step 6 of the skill.",
     "label": "did not need him"},
]


def build(labels=LABELS):
    return cases.build(RUNS, {"tasks/advice/run-2026-12-01-1000.md": JOB_E},
                       {"tasks/advice/090-1.md": JOB_B, "tasks/advice/090-2.md": "RULING: HOLDS\nJOB: a (1)\n"},
                       labels)


def test_build_needs_you_keeps_labelled_item_with_its_parts():
    """Should keep the labelled Needs you line as a case of kind item, with its run, words, parts and label."""
    kept, _ = build()
    c = next(c for c in kept if c["run"] == "Run 2026-12-01 10:00")
    assert c == {"id": "2026-12-01-1000/1", "kind": "item", "run": "Run 2026-12-01 10:00",
                 "item": "the labelled item, with a question for him",
                 "parts": ["Question: Should it be so?", "Recommended: yes", "If you say no: it is not so.",
                           "Test 1: only you know the answer. Why: it is his product."],
                 "label": "needed him"}


def test_build_needs_you_leaves_out_unlabelled_item_and_reports_it():
    """Should leave the unlabelled item out of the cases and list it as having no label, with its run."""
    kept, report = build()
    assert all(c["item"] != "an unlabelled item about a hook" for c in kept)
    assert {"run": "Run 2026-12-01 10:00", "item": "an unlabelled item about a hook"} in [
        {"run": u["run"], "item": u["item"]} for u in report["unlabelled"]]


@pytest.mark.parametrize("reason,start", [
    ("Proposed, Backlog or parked task", "task 91 (Proposed)"),
    ("Proposed, Backlog or parked task", "task 92 (parked)"),
    ("review tag or merge limit", "review tag:"),
    ("a line a script printed", "branch task/089 (not deleted)"),
])
def test_build_needs_you_excludes_lines_the_notes_exclude(reason, start):
    """Should leave out a Proposed task, a parked task, the review tag and a script's line, not as unlabelled."""
    kept, report = build()
    assert any(l["item"].startswith(start) for l in report["excluded"][reason])
    assert not any(c["item"].startswith(start) for c in kept + report["unlabelled"])


def test_build_needs_you_counts_lines_but_not_none():
    """Should count every line under Needs you as read, and a bare 'none.' as no line."""
    _, report = build()
    assert report["lines"] == 6
    assert report["runs"] == 2


def test_build_job_e_reply_takes_settle_and_task_but_not_reaches_him():
    """Should take the items a job (e) reply ruled SETTLE and TASK as kind item, with the reply as source, and skip REACHES HIM."""
    kept, report = build()
    from_reply = sorted((c for c in kept + report["unlabelled"] if c["run"] == "tasks/advice/run-2026-12-01-1000.md"),
                        key=lambda c: c["id"])
    assert [(c["id"], c["kind"], c["ruled"], c["item"], c.get("label")) for c in from_reply] == [
        ("advice/run-2026-12-01-1000/1", "item", "SETTLE", "keep the note in the skill, since no test holds.", None),
        ("advice/run-2026-12-01-1000/2", "item", "TASK", "a one-line fix to step 6 of the skill.", "did not need him"),
    ]
    assert report["job_e_rulings"] == 3


def test_build_job_b_reply_is_a_park_case():
    """Should take a reply starting RULING: NO PARK as one case of kind park, with its first paragraph, and skip a job (a) reply."""
    _, report = build()
    parks = [c for c in report["unlabelled"] if c["kind"] == "park"]
    assert parks == [{"id": "advice/090-1", "kind": "park", "run": "tasks/advice/090-1.md",
                      "item": "The open problem is a missing report entry, and fixing it needs nothing the owner "
                              "alone has. A fresh builder can write it.",
                      "parts": [], "ruled": "NO PARK"}]
    assert report["job_b_replies"] == 1


def test_build_job_b_reply_labelled_is_kept():
    """Should keep a labelled job (b) reply as a park case with its label."""
    words = cases.job_b_candidate("tasks/advice/090-1.md", JOB_B)["item"]
    kept, _ = build(LABELS + [{"run": "tasks/advice/090-1.md", "item": words, "label": "did not need him"}])
    assert [(c["kind"], c["label"]) for c in kept if c["kind"] == "park"] == [("park", "did not need him")]


def test_build_label_matching_no_line_is_reported():
    """Should report a label whose run and words match no candidate, so a mistyped label is not dropped silently."""
    _, report = build(LABELS + [{"run": "Run 2026-12-01 10:00", "item": "a line that is not there", "label": "needed him"}])
    assert report["unmatched_labels"] == [{"run": "Run 2026-12-01 10:00", "item": "a line that is not there"}]


def test_build_rejects_unknown_label():
    """Should refuse a label that is neither 'needed him' nor 'did not need him'."""
    with pytest.raises(ValueError):
        build([{"run": "Run 2026-12-01 10:00", "item": "an unlabelled item about a hook", "label": "maybe"}])


def test_print_report_names_each_unlabelled_case_with_its_source():
    """Should print lines read, cases kept, and each case left out for having no label with its source."""
    kept, report = build()
    out = io.StringIO()
    cases.print_report(kept, report, out)
    text = out.getvalue()
    assert "lines read: 6 under Needs you in 2 runs" in text
    assert "cases kept: 2" in text
    assert "left out for having no label: 3" in text
    assert "run: Run 2026-12-01 10:00\n  item: an unlabelled item about a hook" in text
    assert "run: tasks/advice/090-1.md" in text


def test_parse_job_e_rejects_a_reply_out_of_form():
    """Should refuse a job (e) reply whose ruling lines do not follow the advisor's return form."""
    with pytest.raises(ValueError):
        cases.parse_job_e("RULINGS: 2\nJOB: e\n1. TASK\n3. SETTLE: x\n")


def test_committed_cases_json_is_what_the_script_builds():
    """Should find eval/manage/cases.json equal to a fresh build from the repo's sources and labels."""
    before = (ROOT / "eval" / "manage" / "cases.json").read_text()
    r = subprocess.run([sys.executable, "eval/manage/scripts/cases.py"], cwd=ROOT, capture_output=True, text=True)
    after = (ROOT / "eval" / "manage" / "cases.json").read_text()
    (ROOT / "eval" / "manage" / "cases.json").write_text(before)
    assert r.returncode == 0, r.stdout + r.stderr
    assert after == before
    assert all(c["label"] in cases.LABELS for c in json.loads(after)["cases"])
