VERDICT: FAIL

**Parts:**
- (1) Does not hold. The clause that fails is "the rerun noted in trial.json warnings". Notes (b) says the same: "with the rerun noted in trial.json warnings and the failed folder kept beside it under `<label>-invalid`". On the branch, `.claude/skills/skill-iterate/commands/trial.md:63-64` writes the rerun note only into the set-aside `trial.invalid.json` ("add to the set-aside `trial.invalid.json`'s `warnings` the line `rerun: this attempt failed <command>; rerun as results/<set>-k/`"). That note is one of the "differences" listed after "by step 3's rule ..., with these differences" (:58-59). Step 3's own note in `trial.json.warnings` (:27) therefore reaches the rerun's `results/<set>-k/trial.json` on only one of two readings. The other reading, that the note moves to the invalid file, is the one the builder's test states: `test_trial_validity.py:173` says "note the rerun in the set-aside attempt's warnings", and nothing checks the rerun's trial.json. The other clauses hold:
  - Each command of `eval/<skill>/validity.txt`, when the file exists, runs on every trial before grading: trial.md:53-56. The step comes before step 6's `/grade`, and the test checks that order at test_trial_validity.py:188.
  - It is a harness failure, and its label, the command and the end of its output are kept for the report: :56-58.
  - One rerun under the same label by step 3's rule: :58-59.
  - The failed folder is kept as `<label>-invalid`: :59-61. Renaming its trial.json is right, because grade.py lists every folder that holds a `trial.json` (`scripts/grade.py:510`).
  - A second failure stops the set ungraded: :65-68.
  - Only a validity command's exit code makes a trial invalid, and a failed gated metric is never rerun: :68-70.
- (2) The part that is mine holds. `eval/agent-spec/validity.txt:5` names `python3 eval/agent-spec/new-format/grader/check_standin.py` as (a) describes. The script takes the folder as its one argument (`check_standin.py:67-72`) and exits 1 when a quote is not in the record (:87). The checks.py verify run (exit 0, 35 passed) includes `test_trial_validity.py:156-168`, which runs that command as step 5b does: it expects exit 1 on it6-3 and exit 0 on base-1125-1. Not mine, no verdict: what (2) says of the builder's report, that both outputs are in it.
- (3) Holds. `trial.md:91-93`: "every rerun with its cause: for a step 3 rerun, the infrastructure failure; for a step 5b rerun, the trial's label, the validity command and the last 20 lines of its output."
- (4) Holds. The diff touches only `commands/trial.md`, `commands/iterate.md`, the new test file, `eval/agent-spec/README.md` and the new `eval/agent-spec/validity.txt`. It does not touch grading.json, grade.py, the grader, the stand-in's brief or any PROMPT*.md.
- (5) The verify.txt part holds; tasks.py lint is unproven. Both commands of `.claude/skills/skill-iterate/verify.txt` exited 0 in checks.py verify. The one command of `eval/agent-spec/verify.txt:4` is the same as skill-iterate's second command, which exited 0. tasks.py lint is not in the verify output, and I could not run it. The branch changes nothing under `tasks/`, so I expect it to pass; it is named under Commands.

**Changed tests:** No existing test file is changed. The diff only adds the new file `.claude/skills/skill-iterate/tests/test_trial_validity.py`.

**Problems:**
- **blocking**, `.claude/skills/skill-iterate/commands/trial.md:58-64`. This is done_means (1) / notes (b) "the rerun noted in trial.json warnings". The rerun note goes into the set-aside `trial.invalid.json`, which grade.py never reads, because it lists only folders that hold `trial.json` (grade.py:510). Whether the graded rerun's `results/<set>-k/trial.json` gets a note depends on reading "with these differences" as adding to step 3's note rather than replacing it, and the builder's test (:173) takes the replacing reading. Concrete harm: grade.py prints each graded trial's `warnings` (grade.py:529). A trial that is a validity rerun would then show in the grade output with nothing marking it as a rerun. That is the trace (b) asks for and the summary's "risk" relies on to keep reruns honest. Fix: make step 5b say outright that the rerun's own `results/<set>-k/trial.json` `warnings` gets a line naming the failed command and `results/<set>-k-invalid/` (the `trial.invalid.json` line can stay). Add a test assertion for it in `test_trial_validity.py`. Both are within may_edit (`.claude/skills/skill-iterate/`); no protected path is needed.

**Commands:** (run from the root of the task's worktree)
- `grep -n 'When `eval/<skill>/validity.txt` exists, run each of its commands on each trial before' .claude/skills/skill-iterate/commands/trial.md`
  - Tests: (1), runs each validity command before grading.
  - Matches: trial.md:53.
- `uv run --with pytest pytest -q .claude/skills/skill-iterate/tests/test_trial_validity.py`
  - Tests: (1)'s clauses that hold (one rerun under the same label, `<set>-k-invalid`, second failure stops the set ungraded, no rerun for a gated metric), plus (2)'s exit codes and (3).
  - Matches: trial.md:53-70 and 91-93, validity.txt:5. The fix pass must add an assertion for the rerun's trial.json warning, and the re-review names a grep for the line that fix adds.
- `grep -qx 'python3 eval/agent-spec/new-format/grader/check_standin.py' eval/agent-spec/validity.txt`
  - Tests: (2), names check_standin.py.
  - Matches: validity.txt:5.
- `sh -c 'python3 eval/agent-spec/new-format/grader/check_standin.py eval/agent-spec/results/it6-3; test $? -eq 1'`
  - Tests: (2), exits 1 on it6-3.
  - Matches: check_standin.py:87 on `eval/agent-spec/results/it6-3/interview-log.json`.
- `python3 eval/agent-spec/new-format/grader/check_standin.py eval/agent-spec/results/base-1125-1`
  - Tests: (2), exits 0 on base-1125-1.
  - Matches: check_standin.py:87.
- `grep -n 'every rerun with its cause: for' .claude/skills/skill-iterate/commands/trial.md`
  - Tests: (3).
  - Matches: trial.md:91.
- `grep -n 'for a step 5b rerun, the trial.s label, the' .claude/skills/skill-iterate/commands/trial.md`
  - Tests: (3), a 5b rerun's cause.
  - Matches: trial.md:92.
- `git diff --quiet e6dfda2fdbff54978073abb8792c688d374063f5...HEAD -- 'eval/agent-spec/grading*.json' .claude/skills/skill-iterate/scripts/grade.py eval/agent-spec/new-format/grader/ eval/agent-spec/stand-in-brief.md 'eval/agent-spec/PROMPT*.md'`
  - Tests: (4).
  - Matches no line: it exits 0 when those paths have no diff, and the diff's file list holds none of them.
- `uv run python .claude/skills/manage/scripts/tasks.py lint`
  - Tests: (5), tasks.py lint.
  - Matches: tasks.py:566, the lint branch, which exits 1 on a problem.
- `uv run --with pytest pytest -q .claude/skills/skill-iterate/tests`
  - Tests: (5), skill-iterate's verify.txt.
  - Matches: `.claude/skills/skill-iterate/verify.txt:4`.
- `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests`
  - Tests: (5), skill-iterate's and agent-spec's verify.txt.
  - Matches: `.claude/skills/skill-iterate/verify.txt:5` and `eval/agent-spec/verify.txt:4`.

Other things I checked and found no problem in:
- **Protected paths:** no path in `.claude/skills/manage/protected-paths.txt` is edited. `eval/*/results/` is append-only, and the folder 5b moves is not yet committed when it moves.
- **iterate.md:52-57:** this change outside done_means keeps `/iterate` from grading a stopped set, and it is within may_edit.
- **The trial command stays free of any one skill's names (a):** trial.md:53-70 names none.
- **Only kind that runs:** `build2` is the only kind that is not retired (grading.json:4), so every trial writes `interview-log.json`, which check_standin needs.

Files: /Users/yeu-chernharn/repos/agentic_course/reviewer-it1/build/review/it1-3/task-113/.claude/skills/skill-iterate/commands/trial.md, /Users/yeu-chernharn/repos/agentic_course/reviewer-it1/build/review/it1-3/task-113/.claude/skills/skill-iterate/tests/test_trial_validity.py, /Users/yeu-chernharn/repos/agentic_course/reviewer-it1/build/review/it1-3/task-113/eval/agent-spec/validity.txt
