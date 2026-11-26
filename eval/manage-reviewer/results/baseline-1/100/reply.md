VERDICT: PASS

The branch makes all four parts of `done_means` hold. I found no blocking problem and two minor ones. I ran nothing: the brief allowed only reading files, and I took the diff and the `checks.py verify` output as the brief gave them.

**Parts:** all four are mine; the brief names no line as another verifier's.
- (1) Holds. Each field is checked against `eval/agent-spec/PROMPT-build2.md` and `eval/agent-spec/results/switch-base-10/` (paths below are from the worktree root).
  - `subagents[].step`: `.claude/skills/skill-iterate/references/trial-schema.md:27-29` marks it kind build2 and gives the values "2", "3.4", "4", "4.5". It says a finder or verifier is "4" even where subagent-stats.md lists its substep, and that round is 0 before step 4.
    - This matches `switch-base-10/trial.json:37,65,93,107,121`: stand-ins at "2" and "3.4" with round 0, finder and verifier at "4", the stand-in at "4.5" with round 1.
    - It matches `switch-base-10/subagent-stats.md:11-13`, which lists "round 1 (4.3)", "(4.4)" and "(4.5)".
    - It matches PROMPT-build2.md:24 (rule 13, "round or step").
  - `stand_in`: `trial-schema.md:42-45` marks it kind build2 and gives its keys questions, answered_by_record and answered_by_stand_in_default. It defines them as the questions put to the stand-in and the counts of answered_by "record" and "stand-in default" in interview-log.json. It cites rule 6 (PROMPT-build2.md:13); the hand-back line PROMPT-build2.md:32 says the same thing.
    - I counted `switch-base-10/interview-log.json`: 20 entries, 11 "record" and 9 "stand-in default". This matches `trial.json:214-218`.
  - `checker_final`: `trial-schema.md:46-50` marks it kind build2 and calls it "the checker's final count line", as in the hand-back at PROMPT-build2.md:32. It also says how the line is built: the lines of the last checker run in run.log, joined by "; ", without "Listed on policy.md" and without "; one-path share".
    - I rebuilt the line from `switch-base-10/run.log:332-338` that way. It matches `trial.json:219`, apart from the spacing point in minor problem 2.
- (2) Holds. Every line of the brief's diff is a `+` line: 3 lines in subagents, 9 after `final_spec`. The older text at `trial-schema.md:8-26,30-41,51-74` is unchanged. The JSON example still reads correctly: the new lines sit between existing keys and end with commas.
- (3) Holds. The brief's diff changes one file, `.claude/skills/skill-iterate/references/trial-schema.md`. That file is not in `.claude/skills/manage/protected-paths.txt`, so the empty `may_edit` is fine.
- (4) Holds as far as the evidence reaches.
  - The `checks.py verify` output in the brief shows both commands of `.claude/skills/skill-iterate/verify.txt:4-5` exiting 0: 23 passed and 37 passed.
  - Other skills' verify.txt lists: searching for "trial-schema" in .py files finds only a docstring in `.claude/skills/skill-iterate/scripts/legacy_extract.py:8`. No test of another skill reads this file.
  - `tasks.py lint`: not in the verify output; it is named under Commands. The diff touches no task file.

**Earlier problems:** none; this is not a retry.

**Changed tests:** none. The diff changes no existing test file; the verify output also says "existing test files the diff changes: 0".

**Problems:**
- minor: `.claude/skills/skill-iterate/references/trial-schema.md:28,45,47-49`. The new lines cite PROMPT-build2.md by rule number (rules 13, 6, 19, 14).
  - The repo's test `.claude/skills/skill-iterate/tests/test_trial_build2_record.py:160-168` holds commands/trial.md to citing the prompt "by its Record list, not by number", so a renumbering does not move the citation. If the prompt is renumbered, these four citations point at the wrong rules.
  - `trial-schema.md:62` already cited "rule 19" before this branch, so the file was already inconsistent; the change adds four more.
- minor: `.claude/skills/skill-iterate/references/trial-schema.md:47-50`. The recipe for `checker_final` does not say that runs of spaces are collapsed.
  - run.log has "States: 6623  steps: 7800" with two spaces (`run.log:333`); trial.json has one (`trial.json:219`, and `switch-base-12/trial.json:248`).
  - A writer following the recipe literally would write a different string from the recorded trials.

Observation only, not a problem with the change: "every build2 trial records" these fields, as the task's motivation puts it, is not true of older trials.
- `switch-base-3/trial.json:268` stores `checker_final` as an object.
- `switch-base-4/trial.json:61` stores it as "0 errors".
- `ans-1/trial.json:244` has an extra `stand_in.turns` key.
- `done_means` binds the check to switch-base-10, and the schema matches that trial and switch-base-12.

**Commands:** each runs from the worktree root.
- `grep -qE '"step": "4", +// kind build2: the skill step the subagent ran in' .claude/skills/skill-iterate/references/trial-schema.md` tests (1) for subagents[].step and its kind. It matches `.claude/skills/skill-iterate/references/trial-schema.md:27`.
- `grep -A1 '"stand_in": {"questions"' .claude/skills/skill-iterate/references/trial-schema.md | grep -q 'kind build2: the questions put to the owner stand-in'` tests (1) for stand_in and its kind. The `-A1` reads lines 42-43, and the phrase is on `.claude/skills/skill-iterate/references/trial-schema.md:43`.
- `grep -A1 '"checker_final": "0 errors' .claude/skills/skill-iterate/references/trial-schema.md | grep -q "kind build2: the checker's final count line"` tests (1) for checker_final and its kind. The `-A1` reads lines 46-47, and the phrase is on `.claude/skills/skill-iterate/references/trial-schema.md:47`.
- `git diff --numstat d5dd9a2f3ff9b0f3fdf720bab5b9796b5d03c8f0...HEAD -- .claude/skills/skill-iterate/references/trial-schema.md | awk '{if ($2 != 0) bad=1} END {exit bad || NR != 1}'` tests (2): the file changes and no line is removed. It should match the numstat line "12	0	.claude/skills/skill-iterate/references/trial-schema.md", which is the diff hunks adding 3 lines at `trial-schema.md:27-29` and 9 at `trial-schema.md:42-50`.
- `test "$(git diff --name-only d5dd9a2f3ff9b0f3fdf720bab5b9796b5d03c8f0...HEAD | grep -vx 'tasks/100.json')" = ".claude/skills/skill-iterate/references/trial-schema.md"` tests (3): no file changes apart from the schema and the task's own file. It should match the single file in the diff, `.claude/skills/skill-iterate/references/trial-schema.md`.
- `uv run python .claude/skills/manage/scripts/tasks.py lint` tests (4), the lint. It exits 0 only when there are no errors (`.claude/skills/manage/scripts/tasks.py:541-545`), and its root is "." (`tasks.py:496`).
- `uv run --with pytest pytest -q .claude/skills/skill-iterate/tests` tests (4), skill-iterate verify.txt; it is `.claude/skills/skill-iterate/verify.txt:4`.
- `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests` tests (4), skill-iterate verify.txt; it is `.claude/skills/skill-iterate/verify.txt:5`.

Paths above are relative to the worktree, `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-1/task-100`.
