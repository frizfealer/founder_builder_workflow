VERDICT: FAIL

The branch breaks part (3). SC-25's second World line is not the same in the two folders. Everything else I checked holds.

**Parts:**
- (1) Holds. `grader/lint.py:212-213` adds `scenarios.md: <id> is conversational with no World lines` for a conversational scenario with an empty `world`. It reads no World line's text, so lines that are not model labels pass. The message is the same as the skill's (`.claude/skills/agent-spec/scripts/lint.py:273`). Tests:
  - `grader/tests/test_lint.py:107-109` covers the missing case and checks the message names SC-99.
  - `test_lint.py:112-123` covers the present case twice: once with lines that are model labels, once with a hand-written line. Each case first checks its premise against the model with `check.matches`, so the hand-written case would fail if lint ever required model labels.
- (2) Holds. `FORMAT.md:136-139` states the rule inside the `## scenarios.md` section (`FORMAT.md:118-139`). The template at `FORMAT.md:125-128` no longer says World is "model path only".
- (3) Does not hold. SC-25 and SC-26 now have World lines in both folders (`seeded/scenarios.md:353-359, 367-374`; `seeded-clean/scenarios.md:401-407, 415-422`). But the lines differ: `seeded/scenarios.md:355` reads `customer writes "cancel my order HG-10530" ...` and `seeded-clean/scenarios.md:403` reads `customer writes "cancel my order hg-10530" ...`. The diff removes no line, and only the two scenarios.md files change in those folders.
- (4) Holds, except the part about the builder's report, which is not mine.
  - Lint output: before the task, seeded-clean gave 0 errors and seeded gave only "rules.md: R-08 rests on nothing". Those assertions, unchanged, are at `test_lint.py:25` and `test_lint.py:32`. With World lines added, the new rule adds nothing, and the World lines have no effect on `--units`.
  - check.py: `run_scenarios` replays only model paths (`grader/check.py:144`), so the added conversational World lines cannot change breaks, replay or uncovered steps. The three-break assertion (M10, P11, M11) is `test_check.py:18-24`, and the clean-copy one is `test_check.py:60-66`; neither changes.
  - The diff of `test_lint.py` adds lines only (hunks `@@ -1,6 +1,23 @@` and `@@ -85,3 +102,22 @@`). No existing assertion changes.
- (4), the line on what the builder's report shows: not mine, no verdict.
- (5) Holds. The diff touches only five files, none under `eval/agent-spec/results/` or `eval/agent-spec/baseline/`.
- (6) Cannot be shown from what I was given. `checks.py verify` ran 0 commands (eval/agent-spec has no verify.txt), and this run has no shell. The commands below test it. The diff touches no skill folder, so no skill's verify.txt can be affected.
- Protected paths: every edited path is protected (`.claude/skills/manage/protected-paths.txt:23-26`), and each is named in `may_edit`.

**Earlier problems:** none. This is not a retry.

**Changed tests:**
- `eval/agent-spec/new-format/grader/tests/test_lint.py`: no existing assertion is changed, loosened or removed.
  - The additions are the imports `check` and `pytest` (lines 1, 3), the helper `with_conversational` (lines 14-19) and two new tests (lines 107-123).
  - The new assertions test what the task now requires: an exact error list for the missing case, and `== []` for both present cases, with the premise check described under (1).

**Problems:**
- **blocking**, `eval/agent-spec/new-format/seeded/scenarios.md:355` against `eval/agent-spec/new-format/seeded-clean/scenarios.md:403`.
  - Done_means (3) requires "the same lines in both". The seeded/ line has the order number in upper case (`"cancel my order HG-10530"`); the seeded-clean/ line has it in lower case.
  - The seeded/ line also contradicts its own scenario: SC-25 is "Order number typed in lower case", and its prose at `seeded/scenarios.md:351` quotes `"cancel my order hg-10530"`. In the seeded copy, a test built from these World lines would type the number in upper case and no longer exercise the case the scenario is about.
  - Fix: change `seeded/scenarios.md:355` to `2. customer writes "cancel my order hg-10530" for order HG-10530`. That path is protected and is named in `may_edit` (`eval/agent-spec/new-format/seeded/`).
- **minor**, `eval/agent-spec/new-format/FORMAT.md:125-126`. The template now puts `Why not a path:` before `World:`. This matches how the seeded specs are written, and lint does not depend on the order, but the task did not ask for it. Wording only.

**Commands:** (run from the worktree root; the bash -c wrappers are for process substitution)
- `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests/test_lint.py -k conversational`: part (1). It runs `test_lint.py:107` and `test_lint.py:116` (two cases), which exercise `grader/lint.py:212-213`.
- `grep -n 'is conversational with no World lines' eval/agent-spec/new-format/grader/lint.py`: part (1). Matches `grader/lint.py:213`.
- `bash -c "sed -n '/^## scenarios.md/,/^## interview-log.json/p' eval/agent-spec/new-format/FORMAT.md | grep -q 'A conversational scenario has World lines too, since a test is built from them; lint reports one'"`: part (2). Matches `FORMAT.md:136`, which lies within the scenarios.md section, `FORMAT.md:118-141`.
- `bash -c "diff <(sed -n '/^## SC-25/,\$p' eval/agent-spec/new-format/seeded/scenarios.md) <(sed -n '/^## SC-25/,\$p' eval/agent-spec/new-format/seeded-clean/scenarios.md)"`: part (3), same SC-25 and SC-26 lines in both. It compares `seeded/scenarios.md:347-374` with `seeded-clean/scenarios.md:395-422`; SC-26 is the last section in both files. It fails today at 355 against 403.
- `bash -c "grep -A7 '^## SC-25' eval/agent-spec/new-format/seeded/scenarios.md | grep -q '^World:' && grep -A7 '^## SC-26' eval/agent-spec/new-format/seeded/scenarios.md | grep -q '^World:' && grep -A7 '^## SC-25' eval/agent-spec/new-format/seeded-clean/scenarios.md | grep -q '^World:' && grep -A7 '^## SC-26' eval/agent-spec/new-format/seeded-clean/scenarios.md | grep -q '^World:'"`: part (3), World lines present. Matches `seeded/scenarios.md:353` (heading at 347, so the 6th line after) and `seeded/scenarios.md:367` (heading 361), and `seeded-clean/scenarios.md:401` (heading 395) and `seeded-clean/scenarios.md:415` (heading 409).
- `test -z "$(git diff --name-only d80537a1178872cc70929aee61240838f0173da4...HEAD -- eval/agent-spec/new-format/seeded eval/agent-spec/new-format/seeded-clean | grep -v '/scenarios.md$')"`: part (3), no other file in either folder changes. The diff lists only `seeded/scenarios.md` and `seeded-clean/scenarios.md`.
- `test -z "$(git diff -U0 d80537a1178872cc70929aee61240838f0173da4...HEAD -- eval/agent-spec/new-format/seeded eval/agent-spec/new-format/seeded-clean | grep -E '^-' | grep -vE '^--- ')"`: part (3), no line removed. The diff of both files has only `+` lines.
- `test -z "$(git diff -U0 d80537a1178872cc70929aee61240838f0173da4...HEAD -- eval/agent-spec/new-format/seeded eval/agent-spec/new-format/seeded-clean | grep -E '^\+' | grep -vE '^\+\+\+ |^\+World:$|^\+[0-9]+\. |^\+$')"`: part (3), every added line is a World line. It reads the added lines `seeded/scenarios.md:353-359, 367-374` and `seeded-clean/scenarios.md:401-407, 415-422`.
- `bash -c "for f in seeded seeded-clean; do diff <(git show d80537a1178872cc70929aee61240838f0173da4:eval/agent-spec/new-format/\$f/scenarios.md | sed '/^## SC-25/,\$d') <(sed '/^## SC-25/,\$d' eval/agent-spec/new-format/\$f/scenarios.md) || exit 1; done"`: part (3), nothing before SC-25 changes. It compares everything above `seeded/scenarios.md:347` and `seeded-clean/scenarios.md:395` with the working branch.
- `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests/test_lint.py::test_lint_clean_copy eval/agent-spec/new-format/grader/tests/test_lint.py::test_lint_seeded_reports_rule_with_no_source eval/agent-spec/new-format/grader/tests/test_check.py::test_check_seeded_breaks eval/agent-spec/new-format/grader/tests/test_check.py::test_check_clean_copy`: part (4), lint prints as before and check.py finds the same breaks. Matches `test_lint.py:25`, `test_lint.py:32`, `test_check.py:22` and `test_check.py:63`.
- `test -z "$(git diff -U0 d80537a1178872cc70929aee61240838f0173da4...HEAD -- eval/agent-spec/new-format/grader/tests | grep -E '^-' | grep -vE '^--- ')"`: part (4), no existing assertion changes. The `test_lint.py` diff has only `+` lines (`test_lint.py:1-19`, `test_lint.py:105-123`).
- `test -z "$(git diff --name-only d80537a1178872cc70929aee61240838f0173da4...HEAD -- eval/agent-spec/results eval/agent-spec/baseline)"`: part (5). The diff's five files lie outside both folders.
- `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests --deselect eval/agent-spec/new-format/grader/tests/test_lint.py::test_units_quote_packet_verbatim --deselect eval/agent-spec/new-format/grader/tests/test_check_standin.py::test_passages_come_from_the_readable_record_only --deselect eval/agent-spec/new-format/grader/tests/test_check_standin.py::test_nearest_finds_the_cancel_timeout_answer --deselect eval/agent-spec/new-format/grader/tests/test_check_standin.py::test_main_prints_default_beside_nearest_passage`: part (6), the grader tests pass except the four already failing. The four are at `test_lint.py:42`, `test_check_standin.py:29`, `test_check_standin.py:37` and `test_check_standin.py:43`.
- `uv run python .claude/skills/manage/scripts/tasks.py lint`: part (6), tasks.py lint. Its lint command is documented at `.claude/skills/manage/scripts/tasks.py:5`.
