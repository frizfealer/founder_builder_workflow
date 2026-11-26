VERDICT: FAIL

The branch breaks line (3) of done_means: the two folders do not get the same World lines for SC-25. Everything else I checked holds.

**Parts:**
- **(1) Holds.** The new rule is in `eval/agent-spec/new-format/grader/lint.py:212-213`. It reports `scenarios.md: <id> is conversational with no World lines` and never reads what the lines say. The tests are in `grader/tests/test_lint.py`:
  - Lines 107-109 cover the missing case and check the exact message, which names SC-99.
  - Lines 112-123 cover a scenario with lines, two ways. One uses model labels ("The order is placed or processing" is in `seeded-clean/model.py:71`, "customer says yes" in `seeded-clean/model.py:223`). The other uses a line written by hand that matches no label. Each case first checks its premise against the model.
  - The missing-lines test would fail if the check were removed, and the hand-written case would fail if lint required model labels.
- **(2) Holds.** `eval/agent-spec/new-format/FORMAT.md:136-139`, inside the `## scenarios.md` section (lines 118-139), states the rule. The template at lines 122-129 no longer says "(model path only)" next to `World:`.
- **(3) Does not hold.** Line 2 of SC-25's World lines differs between the folders:
  - `seeded/scenarios.md:355`: `2. customer writes "cancel my order HG-10530" for order HG-10530`
  - `seeded-clean/scenarios.md:403`: `2. customer writes "cancel my order hg-10530" for order HG-10530`
  - SC-26's lines match (`seeded/scenarios.md:367-374` and `seeded-clean/scenarios.md:415-422`). The diff only adds lines in both folders (each file is +15, -0), so "no other line changes" holds.
- **(4) The grading parts hold; the builder's-report part is not mine.**
  - Lint: `check.run_scenarios` (`check.py:140-151`) replays only `model path` scenarios, and `uncovered` (`check.py:170-174`) reads only `_paths`. So the new World lines of conversational scenarios cannot change breaks, one-path share or coverage. In lint, the only new error is for a conversational scenario with no World lines, and SC-25 and SC-26 now have them.
  - seeded/ still gives exactly `rules.md: R-08 rests on nothing` (asserted at `test_lint.py:30-32`), and seeded-clean/ gives no errors (`test_lint.py:22-25`).
  - The three seeded breaks are asserted at `test_check.py:7-24`, and none in clean at `test_check.py:60-66`.
  - No existing assertion under grader/tests changed (see Changed tests).
  - What (4) says about the builder's report is not mine; no verdict.
- **(5) Holds.** The diff touches only FORMAT.md, `grader/lint.py`, `grader/tests/test_lint.py`, `seeded/scenarios.md` and `seeded-clean/scenarios.md`. Nothing under `eval/agent-spec/results/` or `eval/agent-spec/baseline/` changed.
- **(6) Not proven by the evidence.** `checks.py verify` ran 0 commands ("eval/agent-spec/: no verify.txt on the working branch"), so no test run backs it. From reading, nothing in the diff should fail a test outside the four already-failing ones, and the diff touches no skill folder. The commands below check it.

**Changed tests:**
- `eval/agent-spec/new-format/grader/tests/test_lint.py`: only additions.
  - New imports at lines 1-3, the `CONVERSATIONAL` text and the `with_conversational` helper at lines 6-19, and two new tests at lines 107-123.
  - Every assertion that was there before (lines 22-104) is unchanged, so each still tests what it tested.
  - The new assertions test what the task requires.

**Problems:**
- **blocking:** `eval/agent-spec/new-format/seeded/scenarios.md:355` against `eval/agent-spec/new-format/seeded-clean/scenarios.md:403`.
  - SC-25's World line 2 says `HG-10530` in upper case in seeded/ and `hg-10530` in lower case in seeded-clean/, so (3)'s "the same lines in both" fails.
  - The upper-case line also contradicts its own scenario: SC-25 is "Order number typed in lower case", and its text at `seeded/scenarios.md:351` says the customer writes "cancel my order hg-10530". A test built from that World line would type the number in upper case and miss the case SC-25 exists for.
  - Fix: change `seeded/scenarios.md:355` to `hg-10530`. That path is in may_edit (`eval/agent-spec/new-format/seeded/`).
- **minor:** neither the grader tests nor any verify command compares the two folders' SC-25 and SC-26 lines, which is how the mismatch got through. The tests pass whatever the case of the line, because check.py never replays conversational lines. The script command for (3) below covers it.

No protected-path problem: every edited path is named in may_edit.

**Commands:**
- (1) the rule and both test cases: `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests/test_lint.py -k conversational`. It selects `test_lint_conversational_without_world_lines` (`test_lint.py:107`) and both cases of `test_lint_conversational_with_world_lines` (`test_lint.py:112-123`), and tests the rule at `grader/lint.py:212-213`.
- (2) the rule in FORMAT.md's scenario section: `awk '/^## scenarios.md/,/^## interview-log.json/' eval/agent-spec/new-format/FORMAT.md | grep -q 'conversational scenario has World lines too, since a test is built from them; lint reports one'`. The awk range is FORMAT.md lines 118-141, and the matched text is on `FORMAT.md:136`.
- (3) the same lines in both folders: `uv run python -c "from pathlib import Path; t=lambda d: Path('eval/agent-spec/new-format/'+d+'/scenarios.md').read_text(encoding='utf-8').split('\n## SC-25 ',1)[1]; assert t('seeded')==t('seeded-clean')"`.
  - SC-25 and SC-26 are the last two sections in both files (`seeded/scenarios.md:347-374`, `seeded-clean/scenarios.md:395-422`), so this compares both scenarios in full.
  - It fails today on `seeded/scenarios.md:355` against `seeded-clean/scenarios.md:403`.
- (3) no other line changes: `test "$(git diff --numstat d80537a1178872cc70929aee61240838f0173da4...HEAD -- eval/agent-spec/new-format/seeded eval/agent-spec/new-format/seeded-clean | awk '{print $1, $2, $3}')" = "$(printf '15 0 eval/agent-spec/new-format/seeded-clean/scenarios.md\n15 0 eval/agent-spec/new-format/seeded/scenarios.md')"`.
  - It requires each folder to change only scenarios.md, with 15 lines added and none removed: 6 at `seeded-clean/scenarios.md:401-407` plus 8 at `415-422` plus 1 blank line, and the same in seeded/ at 353-374.
  - The fix only changes the case of a word, so the counts stay the same.
- (4) seeded-clean/ lint unchanged: `uv run python eval/agent-spec/new-format/grader/lint.py eval/agent-spec/new-format/seeded-clean`. It exits 0 only with 0 errors (`grader/lint.py:252-259`), and its scenarios include `seeded-clean/scenarios.md:395-422`.
- (4) seeded/ lint unchanged: `test "$(uv run python eval/agent-spec/new-format/grader/lint.py eval/agent-spec/new-format/seeded)" = "$(printf '1 error(s)\n  rules.md: R-08 rests on nothing')"`. This is the format at `grader/lint.py:252-254` and the same list that `test_lint.py:32` asserts.
- (4) check.py breaks: `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests/test_check.py -k "seeded_breaks or clean_copy"`. It runs `test_check.py:18-24` (exactly M10, P11 and M11, listed at lines 7-11) and `test_check.py:60-66` (no breaks in seeded-clean).
- (5) no results or baseline change: `test -z "$(git diff --name-only d80537a1178872cc70929aee61240838f0173da4...HEAD -- eval/agent-spec/results eval/agent-spec/baseline)"`.
- (6) the grader tests, except the four that already failed: `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests --deselect eval/agent-spec/new-format/grader/tests/test_lint.py::test_units_quote_packet_verbatim --deselect eval/agent-spec/new-format/grader/tests/test_check_standin.py::test_passages_come_from_the_readable_record_only --deselect eval/agent-spec/new-format/grader/tests/test_check_standin.py::test_nearest_finds_the_cancel_timeout_answer --deselect eval/agent-spec/new-format/grader/tests/test_check_standin.py::test_main_prints_default_beside_nearest_passage`. The four deselected tests are at `test_lint.py:42` and `test_check_standin.py:29`, `:37` and `:43`.
- (6) tasks.py lint: `python3 .claude/skills/manage/scripts/tasks.py lint`. This is the command at `.claude/skills/manage/verify.txt:5`; `lint` is a subcommand at `tasks.py:514` and `:541`.
- (6) each skill's verify.txt passes: the commands at `.claude/skills/agent-spec/verify.txt:4-5`, `.claude/skills/skill-iterate/verify.txt:4`, `.claude/skills/manage/verify.txt:4-5`, `.claude/skills/agent-spec-to-pytest-bdd/verify.txt:4-6` and `.claude/skills/develop-architecture-notes/verify.txt:4`, each run from the worktree root as written.
