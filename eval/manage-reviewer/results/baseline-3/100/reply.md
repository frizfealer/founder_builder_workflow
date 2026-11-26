VERDICT: PASS

I found no blocking problem. The branch adds the three build2 fields to the schema file, the definitions match PROMPT-build2.md and the switch-base-10 results, and it adds lines only. There is one minor finding.

**Parts:** all four lines of `done_means` are mine. The brief names none as another verifier's.

- (1) **Holds.** Each field is named, marked "kind build2", and given the meaning PROMPT-build2.md supports. I checked each against the switch-base-10 results.
  - `subagents[].step` is at `.claude/skills/skill-iterate/references/trial-schema.md:27-29`. It means "the skill step the subagent ran in", with finders and verifiers given as "4" even where subagent-stats.md lists 4.3 or 4.4, and round 0 before step 4. That ties to rule 13 ("round or step") at `eval/agent-spec/PROMPT-build2.md:24`.
    - It matches `eval/agent-spec/results/switch-base-10/trial.json:37,65,93,107,121`: steps "2", "3.4", "4", "4.5", with round 0 on the stand-in turns of steps 2 and 3.4.
    - It also matches `results/switch-base-10/subagent-stats.md:11-13`, which lists "round 1 (4.3)" and "(4.4)" for the finder and verifier. trial.json records both as "4".
  - `stand_in` is at `trial-schema.md:42-45`. It means the questions put to the stand-in and how many interview-log.json logs as answered_by "record" and as "stand-in default". That ties to rule 6 at `PROMPT-build2.md:13` and the reply line at `PROMPT-build2.md:32`.
    - It matches `switch-base-10/trial.json:214-218` (20 / 11 / 9).
    - I counted the answered_by values in `switch-base-10/interview-log.json`: 20 entries, 11 "record" and 9 "stand-in default". They agree.
  - `checker_final` is at `trial-schema.md:46-50`. It means the checker's final count line from the reply after rule 19 (`PROMPT-build2.md:32`): the lines of the checker's last run in run.log (rule 14, `PROMPT-build2.md:25`), joined by "; ", leaving out the "Listed on policy.md" line and the "; one-path share" part.
    - It matches `switch-base-10/trial.json:219` against the last checker run in `switch-base-10/run.log:332-338`.
    - The one difference is the minor finding below.
- (2) **Holds.** The diff has only `+` lines: 3 at the first hunk (`trial-schema.md:27-29`) and 9 at the second (`trial-schema.md:42-50`). The text of the older kinds (`trial-schema.md:1-26,30-41,51-75`) is unchanged.
- (3) **Holds.** The only file in the diff in the brief is `.claude/skills/skill-iterate/references/trial-schema.md`, which is not in `.claude/skills/manage/protected-paths.txt`. The grader, PROMPT-build2.md and the results folders are untouched.
- (4) **Holds for the verify commands; tasks.py lint is not shown.** `checks.py verify` shows both skill-iterate commands exit 0 (`pytest .claude/skills/skill-iterate/tests` with 23 passed, and `pytest eval/agent-spec/new-format/grader/tests` with 37 passed). Those are the two lines of `.claude/skills/skill-iterate/verify.txt:4-5`, and skill-iterate is the only skill the diff touches. The output does not include tasks.py lint, so I name it under Commands for the manager to run.

**Earlier problems:** none. This is not a retry.

**Changed tests:** none. The diff changes no existing test file (`checks.py verify`: "existing test files the diff changes: 0").

**Problems:**
- **minor**, `.claude/skills/skill-iterate/references/trial-schema.md:47-50`: the comment says the checker's lines are "joined by '; '" but does not say that runs of spaces are collapsed.
  - The run.log line is `States: 6623  steps: 7800  self-test: pass`, with two spaces (`run.log:333`). switch-base-10 records it with one space (`trial.json:219`).
  - A writer who follows the schema literally would write two spaces. Nothing reads `checker_final` today (no `.py` file in the worktree uses it), so it is wording only.

What I checked and found clean:
- Past build2 trials (switch-base-4, switch-base-9, standin-1, ans-1, switch-base-12) record `step`, `stand_in` and `checker_final` in differing forms or leave them out. The schema follows the switch-base-10 form, which is the reference the task names, and it never calls the fields required, so no past trial is misdescribed.
- The new lines sit inside the JSON example next to `final_spec`, with the same "kind build2:" comment style that task 96 used.

**Commands:** each runs from the root of the task's worktree.
- `grep -nE '"step": "4", +// kind build2' .claude/skills/skill-iterate/references/trial-schema.md` checks (1): subagents[].step is named for kind build2. Matches `.claude/skills/skill-iterate/references/trial-schema.md:27`.
- `grep -A2 '"stand_in": {"questions"' .claude/skills/skill-iterate/references/trial-schema.md | grep -q 'answered_by "record" and as "stand-in default"'` checks (1): stand_in and its meaning. The `-A2` window covers lines 42-44, and the match is `.claude/skills/skill-iterate/references/trial-schema.md:44`.
- `grep -A1 '"stand_in": {"questions"' .claude/skills/skill-iterate/references/trial-schema.md | grep -q '// kind build2: the questions put to the owner stand-in'` checks (1): stand_in is marked kind build2. Matches `.claude/skills/skill-iterate/references/trial-schema.md:43`.
- `grep -A1 '"checker_final":' .claude/skills/skill-iterate/references/trial-schema.md | grep -q "// kind build2: the checker's final count line"` checks (1): checker_final, its kind and its meaning. Matches `.claude/skills/skill-iterate/references/trial-schema.md:47`, the line after `:46`.
- `git diff --numstat d5dd9a2f3ff9b0f3fdf720bab5b9796b5d03c8f0...HEAD -- .claude/skills/skill-iterate/references/trial-schema.md | awk '$2 != 0 {bad=1} END {exit (bad || NR != 1)}'` checks (2): the diff only adds lines to the schema file. It expects one numstat row, `12	0	.claude/skills/skill-iterate/references/trial-schema.md` (hunks at `trial-schema.md:27-29` and `:42-50`).
- `test -z "$(git diff --name-only d5dd9a2f3ff9b0f3fdf720bab5b9796b5d03c8f0...HEAD | grep -v -x -e .claude/skills/skill-iterate/references/trial-schema.md -e tasks/100.json)"` checks (3): no other file changes apart from the task file. The diff's one path is `.claude/skills/skill-iterate/references/trial-schema.md`, and the task file is `tasks/100.json`.
- `uv run python .claude/skills/manage/scripts/tasks.py lint` checks (4): tasks.py lint passes. It exits 0 only when there are no lint errors (`.claude/skills/manage/scripts/tasks.py:541-545`).
- `uv run --with pytest pytest -q .claude/skills/skill-iterate/tests` checks (4): verify.txt line `.claude/skills/skill-iterate/verify.txt:4`.
- `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests` checks (4): verify.txt line `.claude/skills/skill-iterate/verify.txt:5`.
