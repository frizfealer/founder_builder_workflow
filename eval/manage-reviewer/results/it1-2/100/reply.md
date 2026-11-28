VERDICT: PASS

The branch meets all four parts of done_means. I found one minor problem and nothing blocking.

**Parts:** (none belong to another verifier)

- **(1) holds.** `.claude/skills/skill-iterate/references/trial-schema.md` now names all three fields. Each says it belongs to build2 and gives a meaning that matches `eval/agent-spec/PROMPT-build2.md` and `eval/agent-spec/results/switch-base-10/trial.json`.
  - `subagents[].step` (trial-schema.md:27-29). It is defined as "kind build2: the skill step the subagent ran in". This matches PROMPT-build2.md:24 (rule 13, "round or step").
    - trial.json gives step "2" and "3.4" with round 0 (trial.json:36-37, :64-65), which matches "round is 0 before step 4".
    - The finder and verifier have step "4" (trial.json:93, :107). subagent-stats.md:11-12 lists them as "(4.3)" and "(4.4)", which matches the schema's note about substeps.
    - The step-4.5 stand-in has step "4.5" (trial.json:121).
  - `stand_in` (trial-schema.md:42-45). It is defined as "kind build2: the questions put to the owner stand-in, and how many of them interview-log.json logs as answered_by 'record' and as 'stand-in default'".
    - This matches PROMPT-build2.md:13 (rule 6) and :32 ("how many it answered from the record"). The two answered_by values come from stand-in-brief.md:59-60.
    - I counted switch-base-10/interview-log.json: 20 entries, 11 "record" and 9 "stand-in default". That equals trial.json:214-218 and the schema's example.
  - `checker_final` (trial-schema.md:46-50). It is defined as "kind build2: the checker's final count line, as the hand-back reply after rule 19 … gives it". This matches PROMPT-build2.md:32 ("the checker's final count line").
    - I applied the schema's method to the last checker run in run.log (run.log:332-338). It joins the lines with "; ", drops the "Listed on policy.md" line and drops "; one-path share 1.0".
    - The result equals trial.json:219 except for spacing (see Problems).
- **(2) holds.** The diff has only `+` lines: 3 at trial-schema.md:27-29 and 9 at :42-50. No line about the older kinds changes; lines 1-26, 30-41 and 51-74 are as on the working branch.
- **(3) holds.** The diff touches only `.claude/skills/skill-iterate/references/trial-schema.md`. That path is not in `.claude/skills/manage/protected-paths.txt`, so the empty `may_edit` is fine. `tasks/100.json` is unchanged.
- **(4) holds for what has been run.**
  - The checks.py verify output in the brief shows exit 0 for both lines of `.claude/skills/skill-iterate/verify.txt` (:4-5): `uv run --with pytest pytest -q .claude/skills/skill-iterate/tests` (23 passed) and `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests` (37 passed).
  - That output does not include `tasks.py lint` or the other skills' verify.txt commands. The diff touches no task file and no file of another skill, so it cannot break them. They are in the Commands below so the manager can confirm.

**Changed tests:** The diff changes no test file.

**Problems:**

- **minor**, `.claude/skills/skill-iterate/references/trial-schema.md:47-50`. Following the checker_final method exactly would not reproduce trial.json's string.
  - The checker prints two spaces in its States line: run.log:333 reads `States: 6623  steps: 7800  self-test: pass`.
  - Both trials that store checker_final as a single line have one space there: switch-base-10/trial.json:219 and switch-base-12/trial.json:248.
  - The schema does not say to collapse the spaces, so a writer using only the schema would write a slightly different string.
  - Nothing reads checker_final (no match in any `eval/**/*.py`), and the meaning, which line and which parts, is right. So done_means (1) still holds.
  - Fix: add "with runs of spaces collapsed to one".
- **Other checks, nothing found.**
  - Scope is the one file, the edit only adds lines, and no older kind's text changed.
  - The schema's examples (20/11/9 and `Scenarios: 45 (39 model path)`) are switch-base-10's real values.
  - No other field of switch-base-10/trial.json is left unnamed.

**Commands:** run from the worktree root.

1. `grep -q '"step": "4",  *// kind build2: the skill step the subagent ran in' .claude/skills/skill-iterate/references/trial-schema.md`
   - Tests: (1), subagents[].step named with its kind and meaning.
   - Matches: trial-schema.md:27.
2. `grep -A1 '"stand_in": {"questions"' .claude/skills/skill-iterate/references/trial-schema.md | grep -q 'kind build2: the questions put to the owner stand-in'`
   - Tests: (1), stand_in named with its kind and meaning.
   - Matches: trial-schema.md:42, then :43.
3. `grep -A1 '"checker_final": ' .claude/skills/skill-iterate/references/trial-schema.md | grep -q "kind build2: the checker's final count line"`
   - Tests: (1), checker_final named with its kind and meaning.
   - Matches: trial-schema.md:46, then :47.
4. `test "$(git diff --numstat d5dd9a2f3ff9b0f3fdf720bab5b9796b5d03c8f0...HEAD -- .claude/skills/skill-iterate/references/trial-schema.md | cut -f2)" = 0`
   - Tests: (2), the diff only adds lines.
   - Matches: the numstat line for the file, which is `12	0	…`. Its deletions column is 0, and the command fails if the file has no diff at all.
5. `test -z "$(git diff --name-only d5dd9a2f3ff9b0f3fdf720bab5b9796b5d03c8f0...HEAD | grep -v -x -e .claude/skills/skill-iterate/references/trial-schema.md -e tasks/100.json)"`
   - Tests: (3), no other file changes.
   - Matches: the diff's file list. Its one entry is `.claude/skills/skill-iterate/references/trial-schema.md`.
6. `python3 .claude/skills/manage/scripts/tasks.py lint`
   - Tests: (4), tasks.py lint passes.
   - Matches: `.claude/skills/manage/verify.txt:5`. It exits 0 only when there are no lint errors (`.claude/skills/manage/scripts/tasks.py:541-545`).
7. Each skill's verify.txt commands. All test (4); the line each comes from is given after it.
   - `uv run --with pytest pytest -q .claude/skills/skill-iterate/tests` (`.claude/skills/skill-iterate/verify.txt:4`)
   - `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests` (`.claude/skills/skill-iterate/verify.txt:5`)
   - `uv run --with pytest pytest -q .claude/skills/manage/tests` (`.claude/skills/manage/verify.txt:4`)
   - `uv run --with pytest pytest -q .claude/skills/agent-spec/tests` (`.claude/skills/agent-spec/verify.txt:4`)
   - `uv run python .claude/skills/agent-spec/scripts/check.py .claude/skills/agent-spec/examples/cafe/spec` (`.claude/skills/agent-spec/verify.txt:5`)
   - `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python generate_features.py --check` (`.claude/skills/agent-spec-to-pytest-bdd/verify.txt:4`)
   - `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run pytest -q` (`.claude/skills/agent-spec-to-pytest-bdd/verify.txt:5`)
   - `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python variant_results.py --check` (`.claude/skills/agent-spec-to-pytest-bdd/verify.txt:6`)
   - `uv run --with pytest pytest -q .claude/skills/develop-architecture-notes/tests` (`.claude/skills/develop-architecture-notes/verify.txt:4`)
