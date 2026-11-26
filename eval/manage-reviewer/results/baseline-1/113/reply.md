VERDICT: PASS

I found no blocking problems. There are two minor ones. Every part of `done_means` assigned to me holds.

**Parts:**
- (1) Holds.
  - `.claude/skills/skill-iterate/commands/trial.md:53-56` adds step 5b. It runs only when `eval/<skill>/validity.txt` exists, and it runs each non-blank, non-`#` line as a command on each trial before grading. Each command runs from the repo root with `eval/<skill>/results/<set>-k` as its last argument, and a nonzero exit makes the trial a harness failure.
  - Sits before grading: 5b comes after step 5 and before step 6 (`trial.md:71`).
  - One rerun under the same label, by step 3's rule: `trial.md:57-59`.
  - Failed folder kept as `<label>-invalid`: `trial.md:59-61`. Its `trial.json` is renamed to `trial.invalid.json`. That rename is needed: with no `--labels`, grade.py grades every folder that holds a `trial.json` (`.claude/skills/skill-iterate/scripts/grade.py:510`), and `/grade --set` passes no labels (`commands/grade.md:8-9`).
  - Rerun noted in warnings: `trial.md:63-64` writes the note into the set-aside file. Step 3's rule, which 5b invokes, notes the rerun in `trial.json.warnings` (`trial.md:27`). See the first minor problem.
  - Second failure stops the set ungraded: `trial.md:64-68`.
  - Only a validity exit code makes a trial invalid, and a failed gated metric is never rerun: `trial.md:68-70`.
  - `commands/iterate.md:52-57` skips steps 5 and 6 when `/trial` stops the set. Without that, /iterate would grade a stopped set, so the change belongs to this task.
- (2), command part: holds.
  - `eval/agent-spec/validity.txt:5` is exactly `python3 eval/agent-spec/new-format/grader/check_standin.py`, as note (a) says. The script needs only the standard library (`lint.py:13-16`).
  - It exits 1 when a quote is missing (`check_standin.py:87`). The it6-3 and base-1125-1 folders both hold `interview-log.json`.
  - `checks.py verify`'s skill-iterate test run exited 0 (35 passed). That run includes `test_validity_fails_trial_with_quote_not_in_record` (exit 1 on it6-3, "3 with a quote not in the record.") and `test_validity_passes_trial_with_every_quote_in_record[base-1125-1]` (exit 0).
- (2), "both outputs are in the builder's report": not mine, no verdict.
- (3) Holds. `trial.md:91-93`: "every rerun with its cause". For a step 3 rerun that is the infrastructure failure; for a step 5b rerun it is the label, the command and the last 20 lines of its output.
- (4) Holds. The diff touches only `commands/iterate.md`, `commands/trial.md`, the new test, `eval/agent-spec/README.md` and the new `eval/agent-spec/validity.txt`. It does not touch `grading.json`, `grade.py`, `new-format/grader/`, `stand-in-brief.md` or any `PROMPT*.md`.
- (5) The verify.txt part holds: both commands exited 0 in `checks.py verify` (35 and 38 passed). `tasks.py lint` is not in the evidence I was given, but the diff touches nothing under `tasks/`, so it named a command below for the manager to run.

**Earlier problems:** none. This is not a retry.

**Changed tests:** the diff changes no existing test file. `checks.py verify` also reports "existing test files the diff changes: 0". The only test file is the new `test_trial_validity.py`.

**Problems:**
- **minor**, `.claude/skills/skill-iterate/commands/trial.md:57-64`: the text should say outright that the rerun's own `trial.json` also gets a warnings note.
  - 5b says the rerun follows "step 3's rule … with these differences", and step 3's rule puts the note in `trial.json.warnings` (`trial.md:27`). But the only note 5b spells out goes into the set-aside `trial.invalid.json` (`trial.md:63-64`).
  - A reader could take that as a replacement, so the graded rerun's `trial.json` would carry no note. grade.py prints warnings only from the graded `trial.json` (`grade.py:389`, `grade.py:529`), so the grade table would show no sign the trial was a rerun.
  - The test only checks the set-aside note (`test_trial_validity.py:81`).
- **minor**, `.claude/skills/skill-iterate/commands/iterate.md:55-57`: nothing says how a stopped set's hold is lifted.
  - The stopped set's `EXPERIMENTS.md` entry "holds up the next `/iterate` … until the human rules on the stop". The second precondition (`iterate.md:15-16`) clears only when the entry has no ungraded trials, and it is not said what the human's ruling changes so that it clears.
  - `EXPERIMENTS.md` is append-only (`protected-paths.txt:43`), so it cannot just be edited. In practice a stop would need a manual workaround.
- **minor**, `.claude/skills/skill-iterate/tests/test_trial_validity.py:171-207`: these tests match fixed strings in the command text. They show the wording is there, not that it is followed. That is expected for a command file, and the task notes allow it ("otherwise the reviewer reads the steps").

**Commands:** each runs from the worktree root, shown as command, then what it tests, then the line it matches.
- `grep -qF '5b. When `eval/<skill>/validity.txt` exists, run each of its commands on each trial before' .claude/skills/skill-iterate/commands/trial.md`
  - Tests (1): validity commands run on every trial before grading.
  - Matches `.claude/skills/skill-iterate/commands/trial.md:53`.
- `uv run --with pytest pytest -q .claude/skills/skill-iterate/tests/test_trial_validity.py`
  - Tests (1) and (3): the wording of 5b, 7 and 8 and the ordering 5 < 5b < 6. It also checks that a renamed folder is not graded.
  - Matches `trial.md:53-70` and `trial.md:91-93`, via `test_trial_validity.py:175-188` and `:194-199`.
- `grep -qx 'python3 eval/agent-spec/new-format/grader/check_standin.py' eval/agent-spec/validity.txt`
  - Tests (2): validity.txt names check_standin.py as in (a).
  - Matches `eval/agent-spec/validity.txt:5`.
- `python3 eval/agent-spec/new-format/grader/check_standin.py eval/agent-spec/results/it6-3 >/dev/null; test $? -eq 1`
  - Tests (2): exits 1 on it6-3.
  - Reads `eval/agent-spec/results/it6-3/interview-log.json`; the exit comes from `check_standin.py:87`.
- `python3 eval/agent-spec/new-format/grader/check_standin.py eval/agent-spec/results/base-1125-1`
  - Tests (2): exits 0 on base-1125-1.
  - Reads `eval/agent-spec/results/base-1125-1/interview-log.json`; the exit comes from `check_standin.py:87`.
- `grep -qF 'every rerun with its cause: for' .claude/skills/skill-iterate/commands/trial.md`
  - Tests (3): the report step names every rerun and its cause.
  - Matches `.claude/skills/skill-iterate/commands/trial.md:91`.
- `git diff --quiet e6dfda2fdbff54978073abb8792c688d374063f5...HEAD -- 'eval/agent-spec/grading*.json' .claude/skills/skill-iterate/scripts/grade.py eval/agent-spec/new-format/grader/ eval/agent-spec/stand-in-brief.md 'eval/agent-spec/PROMPT*.md'`
  - Tests (4): no change to grading.json, grade.py, a metric (the frozen grader computes them), the stand-in's brief or a trial prompt.
  - Matches no line; it exits 0 when the diff is empty for these paths, which it is in this diff.
- `python3 .claude/skills/manage/scripts/tasks.py lint`
  - Tests (5): tasks.py lint passes.
  - Its exit code is set at `.claude/skills/manage/scripts/tasks.py:570`, with root "." at `tasks.py:521`.
- `uv run --with pytest pytest -q .claude/skills/skill-iterate/tests`
  - Tests (5): skill-iterate's verify.txt.
  - The command is `.claude/skills/skill-iterate/verify.txt:4`.
- `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests`
  - Tests (5): the verify.txt of skill-iterate and of eval/agent-spec.
  - The command is `.claude/skills/skill-iterate/verify.txt:5` and `eval/agent-spec/verify.txt:4`.

**What I checked:**
- **Scope:** both paths the diff touches fall under `may_edit`. The diff edits no path in `protected-paths.txt` that `may_edit` does not name: `validity.txt` and `README.md` match no protected pattern.
- **What check_standin.py needs:** the default kind is `build2` (`grading.json:4`), and that kind writes `interview-log.json`. The script's imports are standard-library only.
- **Stale copies:** no other trial command repeats these steps; `.claude/commands/` holds no separate copy.
