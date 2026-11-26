VERDICT: PASS

The branch does what `done_means` asks for every part that is mine, and the verify commands exit 0. I found four minor problems and nothing blocking. Paths below are relative to the worktree, /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-3/task-113.

**Parts:**
- **(1) Holds.** `.claude/skills/skill-iterate/commands/trial.md` covers each item:
  - **Validity commands before grading:** step 5b (lines 53-56) runs each command of `eval/<skill>/validity.txt`, when the file exists, on each trial. It sits after step 5 and before step 6's `/grade`.
  - **Harness failure:** a nonzero exit makes the trial a harness failure (lines 56-57).
  - **One rerun under the same label:** "by step 3's rule" (lines 58-59).
  - **Failed folder kept:** it is moved to `results/<set>-k-invalid/` and its `trial.json` is renamed (lines 59-61). The rename is needed: `grade.py:510` grades every results folder that holds a `trial.json`.
  - **Rerun noted in warnings:** lines 63-64, and through step 3's rule at line 27 (see minor problem 1).
  - **Second failure stops the set:** step 6 is skipped and nothing is graded (lines 64-68).
  - **Only the exit code invalidates; no rerun for a gated metric:** lines 68-70.
- **(2) Mine in part, holds.** `eval/agent-spec/validity.txt:5` is `python3 eval/agent-spec/new-format/grader/check_standin.py`, as note (a) specifies.
  - The exit codes are shown by the new tests `test_validity_fails_trial_with_quote_not_in_record` and `test_validity_passes_trial_with_every_quote_in_record` (base-1125-1 is among their labels), both inside the verify run that exited 0.
  - `check_standin.py:87` exits 1 when a quote is missing.
  - The part of (2) about the builder's report is not mine; I give it no verdict.
- **(3) Holds.** `trial.md:91-93`: step 8 names every rerun with its cause, both for a step 3 rerun and for a step 5b rerun.
- **(4) Holds.** The diff touches only `commands/iterate.md`, `commands/trial.md`, the new `tests/test_trial_validity.py`, `eval/agent-spec/README.md` and the new `eval/agent-spec/validity.txt`. It does not touch `grading.json`, `grade.py`, any metric, `stand-in-brief.md` or `PROMPT*.md`. None of the touched paths is in `protected-paths.txt` outside `may_edit`.
- **(5) Partly shown.** Both commands of `.claude/skills/skill-iterate/verify.txt` exit 0 in the given verify output. `eval/agent-spec/verify.txt:4` is the same command as the second of those, so it passes too. `tasks.py lint` is not in the verify output, and the rules of this run say I run nothing, so it is named under Commands below. The diff does not change any task file.

**Earlier problems:** none. This is not a retry.

**Changed tests:** none. No existing test file is changed (verify: "existing test files the diff changes: 0"). The only test file is the new `test_trial_validity.py`.
- Its `test_grade_skips_a_folder_set_aside` would fail without the rename: `grade.py:510` would list `s-1-invalid`, and `grade.py:384` would print "skip s-1-invalid" to stderr, which line 124 rules out.
- Its wording tests are exact-substring checks of the command text. They are brittle against rewording but correct.

**Problems:**
1. **minor:** `.claude/skills/skill-iterate/commands/trial.md:58-64`. The rerun's own `trial.json` gets its rerun note only through "by step 3's rule ... with these differences" (step 3 at line 27).
   - The only note the text spells out goes into the set-aside `trial.invalid.json`. A reader may take that as the only note and leave the graded `trial.json` without one.
   - `grade.py:389` and `grade.py:529-534` show only `trial.json` warnings. The grade table would then not show that the trial was a rerun.
   - `done_means` says "noted in trial.json warnings". One explicit clause, such as "and note the rerun in the new `results/<set>-k/trial.json` warnings as step 3 does", would settle it.
2. **minor:** `eval/agent-spec/validity.txt:5` applies to the whole eval folder, not to one kind. `check_standin.py:72` reads `interview-log.json` without checking that it exists. A trial of a kind with no stand-in would crash, exit 1, and be treated as a harness failure twice, which stops the set.
   - This does not happen today: the only kind that runs is `build2` (`grading.json:4`), and it writes `interview-log.json`. The other kinds are RETIRED and never run.
3. **minor:** `.claude/skills/skill-iterate/commands/iterate.md:54-57`. A stopped set's `EXPERIMENTS.md` entry "holds up the next `/iterate` ... until the human rules on the stop". But `EXPERIMENTS.md` is append-only (`protected-paths.txt:43`), and the text does not say what the human's ruling must add to clear the precondition at `iterate.md:15-16`.
4. **minor:** `trial.md:64-68` does not say what happens to the set's other trials and their own step 5b reruns once one trial's rerun fails and "the set stops", for example whether those reruns still finish before the step 7 commit.

**Commands:** each runs from the worktree root.
- `grep -qF 'When `eval/<skill>/validity.txt` exists, run each of its commands on each trial before' .claude/skills/skill-iterate/commands/trial.md`
  - Tests (1), validity commands run on every trial before grading.
  - Matches `trial.md:53`.
- `grep -qF "rerun the trial once, under the same label, by step 3's rule for a trial that" .claude/skills/skill-iterate/commands/trial.md`
  - Tests (1), one rerun under the same label.
  - Matches `trial.md:58`.
- `grep -qF '`results/<set>-k/` to `results/<set>-k-invalid/` and rename the `trial.json` in it to' .claude/skills/skill-iterate/commands/trial.md`
  - Tests (1), failed folder kept as `<label>-invalid`.
  - Matches `trial.md:60`.
- `grep -qF 'rerun: this attempt failed <command>; rerun as results/<set>-k/' .claude/skills/skill-iterate/commands/trial.md`
  - Tests (1), rerun noted in warnings.
  - Matches `trial.md:64`.
- `grep -qF 'Then the set stops: skip step 6, grade nothing' .claude/skills/skill-iterate/commands/trial.md`
  - Tests (1), second failure stops the set ungraded.
  - Matches `trial.md:67`.
- `grep -qF 'fails a gated metric in step 6 is a result of the skill and is never' .claude/skills/skill-iterate/commands/trial.md`
  - Tests (1), no rerun for a failed gated metric.
  - Matches `trial.md:69`.
- `grep -qF "Only a validity command's exit code makes a trial" .claude/skills/skill-iterate/commands/trial.md`
  - Tests (1), only the exit code invalidates (note (c)).
  - Matches `trial.md:68`.
- `grep -qF 'and every rerun with its cause' .claude/skills/skill-iterate/commands/trial.md && grep -qF 'a step 3 rerun, the infrastructure failure; for a step 5b rerun' .claude/skills/skill-iterate/commands/trial.md`
  - Tests (3), the report names every rerun and its cause.
  - Matches `trial.md:91` and `trial.md:92`.
- `grep -qx 'python3 eval/agent-spec/new-format/grader/check_standin.py' eval/agent-spec/validity.txt`
  - Tests (2), validity.txt names check_standin.py as in (a).
  - Matches `eval/agent-spec/validity.txt:5`.
- `python3 eval/agent-spec/new-format/grader/check_standin.py eval/agent-spec/results/it6-3; test $? -eq 1`
  - Tests (2), exits 1 on it6-3.
  - Reads `eval/agent-spec/results/it6-3/interview-log.json`; the exit is set at `check_standin.py:87`.
- `python3 eval/agent-spec/new-format/grader/check_standin.py eval/agent-spec/results/base-1125-1`
  - Tests (2), exits 0 on base-1125-1.
  - Reads `eval/agent-spec/results/base-1125-1/interview-log.json`; the exit is set at `check_standin.py:87`.
- `git diff --quiet e6dfda2fdbff54978073abb8792c688d374063f5...HEAD -- eval/agent-spec/grading.json .claude/skills/skill-iterate/scripts/grade.py eval/agent-spec/stand-in-brief.md 'eval/agent-spec/PROMPT*.md' eval/agent-spec/new-format/grader/`
  - Tests (4), no change to grading.json, grade.py, a metric, the stand-in's brief or a trial prompt. Metrics live in `grading.json` and in `new-format/grader/grade_spec.py`.
  - Matches the diff's file list: none of these paths is in it.
- `uv run python .claude/skills/manage/scripts/tasks.py lint`
  - Tests (5), tasks.py lint passes.
  - The exit is set at `tasks.py:566-570`; root is "." (`tasks.py:521`).
- `uv run --with pytest pytest -q .claude/skills/skill-iterate/tests`
  - Tests (5), the skill's verify.txt.
  - Matches `.claude/skills/skill-iterate/verify.txt:4`.
- `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests`
  - Tests (5), the verify.txt of both the skill and the eval folder.
  - Matches `.claude/skills/skill-iterate/verify.txt:5` and `eval/agent-spec/verify.txt:4`.
