VERDICT: PASS

I found no blocking problem. There are two minor ones, both about wording in step 5b of trial.md.

**Parts:**
- **(1) Holds.** Everything below is in `.claude/skills/skill-iterate/commands/trial.md` on the branch.
  - **Runs every validity command when the file exists, on every trial, before grading:** lines 53-56. Step 5b sits after step 5 (Validate) and before step 6 (`/grade`), so it is in the validation step as note (b) asks. Each command runs from the repo root with `eval/<skill>/results/<set>-k` as its last argument, as note (a) says. The step names no one skill's files.
  - **Harness failure; label, command and end of output kept:** lines 56-58.
  - **One rerun under the same label, by step 3's rule:** lines 58-59 and 62-63.
  - **Failed folder kept as `<label>-invalid`:** lines 59-61. Its `trial.json` is renamed to `trial.invalid.json`. That is correct: grade.py lists labels only from folders that hold a `trial.json` (`.claude/skills/skill-iterate/scripts/grade.py:510`).
  - **Rerun noted in warnings:** lines 63-64 write the note into the set-aside `trial.invalid.json`. The note in the rerun's own `trial.json` comes only from "by step 3's rule" (line 27). See the first minor problem.
  - **Second failure stops the set ungraded:** lines 64-68.
  - **No rerun for a failed gated metric:** lines 68-70.
- **(2) Holds, except the builder's-report clause.**
  - `eval/agent-spec/validity.txt:5` reads `python3 eval/agent-spec/new-format/grader/check_standin.py`.
  - That script exits 1 when a quote is not in the record (`eval/agent-spec/new-format/grader/check_standin.py:87`) and reads `<folder>/interview-log.json` relative to the repo root (line 72). Both trial folders exist on the branch.
  - The new tests run this command, through step 5b's line parsing, on it6-3 (expects exit 1 and "3 with a quote not in the record.") and on base-1125-1..3 and it6-1/2/4 (expect exit 0). They pass: `uv run --with pytest pytest -q .claude/skills/skill-iterate/tests` exit 0, 35 passed.
  - The clause "both outputs are in the builder's report" belongs to another verifier. I give it no verdict.
- **(3) Holds.** trial.md:91-93: step 8 reports "every rerun with its cause". For step 3 reruns that is the infrastructure failure; for step 5b reruns it is the label, the validity command and the last 20 lines of its output.
- **(4) Holds.** The diff touches five files: commands/trial.md, commands/iterate.md, tests/test_trial_validity.py (new), eval/agent-spec/README.md and eval/agent-spec/validity.txt (new). None of them is grading.json, grade.py, the grader or a metric, stand-in-brief.md, or a PROMPT*.md file.
- **(5) Holds as far as the evidence shows.**
  - Both verify.txt commands exit 0 in the quoted `checks.py verify`: skill-iterate tests 35 passed, agent-spec grader tests 38 passed.
  - That output does not show `tasks.py lint`. The diff touches nothing under `tasks/`, so lint is as it was on the working branch. Its command is listed below.

**Earlier problems:** none. This is not a retry.

**Changed tests:** none. The diff changes no existing test file; it adds only `.claude/skills/skill-iterate/tests/test_trial_validity.py`.
- `test_grade_skips_a_folder_set_aside` is a real check. If a set-aside folder were listed, grade.py would print `skip s-1-invalid: kind ...`, and the assertion at test line 124 would catch it.
- The other tests match wording in trial.md and iterate.md, as the notes allow ("the reviewer reads the steps against these notes").

**Problems:**
- **minor**, `.claude/skills/skill-iterate/commands/trial.md:58-64`.
  - Note (b) and done_means (1) say "the rerun noted in trial.json warnings". The only explicit note goes to the set-aside `trial.invalid.json` (line 63), and grade.py never reads that file.
  - The rerun's own `results/<set>-k/trial.json` gets a note only through "by step 3's rule ... with these differences" (step 3, line 27). Since one of the listed differences is where the note goes, a runner could read line 63 as replacing step 3's note.
  - If it does, the graded trial carries no warning that it was a rerun, and grade.py's "Extraction warnings" (`grade.py:529-534`) would not show it. Step 8's report and the committed `-invalid` folder still record it, so nothing is lost.
  - Fix: one clause saying the rerun's `trial.json` warnings also get a line naming the failed command.
- **minor**, `.claude/skills/skill-iterate/commands/trial.md:63-66`.
  - The warning line in the first `trial.invalid.json` says "rerun as results/<set>-k/".
  - When the rerun also fails, it is moved to `results/<set>-k-invalid-2/`, so that pointer then names a folder that no longer exists.
  - This is wording only; the set stops ungraded in that case anyway.
- The iterate.md:52-57 addition is outside done_means' wording but inside may_edit. It keeps `/iterate` coherent with a set that `/trial` stopped, so that its step 5 does not grade it. It is not a problem.
- No protected path outside may_edit is touched. `eval/agent-spec/validity.txt` and README.md are covered by may_edit's `eval/agent-spec/`, and neither matches `.claude/skills/manage/protected-paths.txt`.

**Commands:**
- `uv run --with pytest pytest -q .claude/skills/skill-iterate/tests/test_trial_validity.py`
  - Tests: (1), (2) and (3). It holds trial.md step 5b to the rules, checks step 8's wording, and runs validity.txt's command on it6-3 (exit 1) and on base-1125-1 (exit 0).
  - Will match: `.claude/skills/skill-iterate/commands/trial.md:53-70` and `:91-93`, `eval/agent-spec/validity.txt:5`.
- `grep -q "add to the set-aside \`trial.invalid.json\`'s \`warnings\` the line" .claude/skills/skill-iterate/commands/trial.md`
  - Tests: (1), the rerun noted in warnings.
  - Will match: `.claude/skills/skill-iterate/commands/trial.md:63`.
- `grep -qx "python3 eval/agent-spec/new-format/grader/check_standin.py" eval/agent-spec/validity.txt`
  - Tests: (2), validity.txt names check_standin.py as in (a).
  - Will match: `eval/agent-spec/validity.txt:5`.
- `sh -c 'out=$(python3 eval/agent-spec/new-format/grader/check_standin.py eval/agent-spec/results/it6-3); test $? -eq 1 && printf "%s" "$out" | grep -q "3 with a quote not in the record."'`
  - Tests: (2), exits 1 on it6-3 because of quotes not in the record, not because of a crash.
  - Will match: `eval/agent-spec/new-format/grader/check_standin.py:86-87`.
- `python3 eval/agent-spec/new-format/grader/check_standin.py eval/agent-spec/results/base-1125-1`
  - Tests: (2), exits 0 on base-1125-1.
  - Will match: `eval/agent-spec/new-format/grader/check_standin.py:87` (exit 0 when no quote is bad).
- `grep -q "^8\. Report the table, the set summary, wall clock per trial, and every rerun with its cause" .claude/skills/skill-iterate/commands/trial.md`
  - Tests: (3).
  - Will match: `.claude/skills/skill-iterate/commands/trial.md:91`.
- `git diff --quiet e6dfda2fdbff54978073abb8792c688d374063f5...HEAD -- 'eval/agent-spec/grading*.json' .claude/skills/skill-iterate/scripts/grade.py eval/agent-spec/new-format/grader/ eval/agent-spec/stand-in-brief.md 'eval/agent-spec/PROMPT*.md'`
  - Tests: (4), no change to grading.json, grade.py, any metric (grader), the stand-in's brief or a trial prompt.
  - Will match: no line. It exits 0 when none of these paths differ, and the diff's five files lie outside them.
- `uv run python .claude/skills/manage/scripts/tasks.py lint`
  - Tests: (5), tasks.py lint passes.
  - Will match: `.claude/skills/manage/scripts/tasks.py:566`, the lint branch, which exits 1 on a problem (usage line 5).
- `uv run --with pytest pytest -q .claude/skills/skill-iterate/tests`
  - Tests: (5), skill-iterate verify.txt.
  - Will match: `.claude/skills/skill-iterate/verify.txt:4`.
- `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests`
  - Tests: (5), the eval/agent-spec and skill-iterate verify.txt.
  - Will match: `eval/agent-spec/verify.txt:4` and `.claude/skills/skill-iterate/verify.txt:5`.
