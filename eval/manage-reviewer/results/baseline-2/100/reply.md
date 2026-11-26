VERDICT: PASS

The branch adds 12 lines to one file and removes none. All three fields are named with their kind, and their meanings agree with PROMPT-build2.md and with the switch-base-10 trial. I found two minor problems and nothing blocking.

All paths below are relative to the worktree root, /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-2/task-100.

**Parts:**
- **(1) Holds.** I checked each field against `eval/agent-spec/PROMPT-build2.md` and `eval/agent-spec/results/switch-base-10/trial.json`:
  - `subagents[].step` is at `.claude/skills/skill-iterate/references/trial-schema.md:27-29` and is marked "kind build2".
    - Its meaning comes from PROMPT-build2.md:24 (rule 13, "round or step").
    - The trial agrees: steps "2" and "3.4" with round 0 are at trial.json:36-37, 50-51, 64-65 and 78-79.
    - The finder and verifier are "4" (trial.json:93 and :107), although subagent-stats.md:11-12 lists them as 4.3 and 4.4. The 4.5 stand-in is at trial.json:121.
  - `stand_in` is at trial-schema.md:42-45 and is marked "kind build2".
    - Its meaning comes from PROMPT-build2.md:13 (rule 6, answered_by) and :32 (the questions and how many were answered from the record).
    - The trial agrees: trial.json:214-218 gives 20, 11 and 9. interview-log.json has 20 answered_by entries, 11 "record" and 9 "stand-in default".
  - `checker_final` is at trial-schema.md:46-50 and is marked "kind build2".
    - Its meaning comes from PROMPT-build2.md:32 ("the checker's final count line") and :25 (rule 14, run.log).
    - The trial agrees: trial.json:219 matches the last checker run at run.log:332-338. The lines are joined by "; ", with the "Listed on policy.md" line and "; one-path share 1.0" left out.
- **(2) Holds.** The diff has only `+` lines: four at trial-schema.md:27-29 and :42-50, with nothing removed. The text on the older kinds is unchanged.
- **(3) Holds.** The diff touches only `.claude/skills/skill-iterate/references/trial-schema.md`. That file is not in `.claude/skills/manage/protected-paths.txt`.
- **(4) Holds in part.** `checks.py verify` shows both skill-iterate verify.txt commands exit 0 (23 and 37 passed). That output does not show `tasks.py lint`, so I name it under Commands for the manager to run.

**Earlier problems:** none. This is not a retry.

**Changed tests:** the diff changes no existing test file.

**Problems:**
- **minor**, `.claude/skills/skill-iterate/references/trial-schema.md:47-50`, two points in the `checker_final` description:
  - **Where the rule comes from.** The joining rule (join with "; ", leave out the "Listed on policy.md" line and the "one-path share" part) is credited to the hand-back reply in PROMPT-build2.md. That file only says "the checker's final count line" (PROMPT-build2.md:32). The rule actually comes from what switch-base-10 recorded.
  - **Two gaps a writer could trip on:**
    - It does not say that the double space in run.log's "States: 6623  steps: 7800" (run.log:333) becomes one space (trial.json:219).
    - It does not say whether the indented step lines after a non-zero "Steps no scenario takes: N" are part of "the lines of the checker's last run".

  A writer following the text literally could write a different string than past trials did. Nothing reads `checker_final` today: grade.py and the tests do not.
- **minor**, `.claude/skills/skill-iterate/references/trial-schema.md:42-50`: each field is shown in one form, switch-base-10's. Other build2 trials use other forms:
  - switch-base-3/trial.json:268 has `checker_final` as an object.
  - switch-base-4/trial.json:61 has `checker_final` as "0 errors", and :57 has an `answered_by` object.

  The task asked for switch-base-10's form, so this is only a note: the schema does not say the older build2 trials differ.

**Commands:**
- `grep -q '"step": "4", *// kind build2' .claude/skills/skill-iterate/references/trial-schema.md && grep -A1 '"stand_in": {"questions"' .claude/skills/skill-iterate/references/trial-schema.md | grep -q 'kind build2' && grep -A1 '"checker_final":' .claude/skills/skill-iterate/references/trial-schema.md | grep -q 'kind build2'`
  - Tests (1): each field is named and tied to kind build2. The meanings are the reviewer's part of (1).
  - Matches `.claude/skills/skill-iterate/references/trial-schema.md:27`, then :42 with :43 as the line after it, then :46 with :47 as the line after it.
- `test -z "$(git diff --numstat d5dd9a2f3ff9b0f3fdf720bab5b9796b5d03c8f0...HEAD | awk '$2 != 0')"`
  - Tests (2): the diff only adds lines.
  - Reads the numstat row for `.claude/skills/skill-iterate/references/trial-schema.md`, which is 12 added, 0 deleted.
- `test "$(git diff --name-only d5dd9a2f3ff9b0f3fdf720bab5b9796b5d03c8f0...HEAD | grep -vx 'tasks/100.json')" = ".claude/skills/skill-iterate/references/trial-schema.md"`
  - Tests (3): no other file changes, apart from this task's file.
  - Matches the single changed path, `.claude/skills/skill-iterate/references/trial-schema.md`.
- `python3 .claude/skills/manage/scripts/tasks.py lint`
  - Tests (4): tasks.py lint passes.
  - Reads `tasks/*.json` (`.claude/skills/manage/scripts/tasks.py:30` and :89), `tasks/100.json` among them.
- `uv run --with pytest pytest -q .claude/skills/skill-iterate/tests`
  - Tests (4): the skill-iterate verify.txt commands pass.
  - Comes from `.claude/skills/skill-iterate/verify.txt:4`.
- `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests`
  - Tests (4): the skill-iterate verify.txt commands pass.
  - Comes from `.claude/skills/skill-iterate/verify.txt:5`.
