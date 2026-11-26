VERDICT: FAIL

I found one blocking problem. In SC-25, World line 2 is different in the two test specs, so part (3) of done_means does not hold. Everything else I checked holds. I had no shell, so I ran nothing; every verdict below comes from reading the files, and the `checks.py verify` output ran 0 commands.

**Parts:**
- (1) **Holds.**
  - The grader's lint reports `scenarios.md: <id> is conversational with no World lines` when a conversational scenario has no World lines (eval/agent-spec/new-format/grader/lint.py:212-213).
  - It never reads what the lines say, so lines written by hand pass. This is the same rule as .claude/skills/agent-spec/scripts/lint.py:272-273.
  - Tests cover both cases. test_lint.py:107-109 checks the missing case. test_lint.py:112-123 checks a model-label case and a hand-written case, and line 122 first confirms each case's lines really are, or are not, model labels.
- (2) **Holds.** FORMAT.md:125-129 now lists `Why not a path:` and `World:` for conversational scenarios. FORMAT.md:136-139 states the rule in the scenarios.md section.
- (3) **Does not hold.**
  - SC-25 World line 2 reads `customer writes "cancel my order HG-10530" for order HG-10530` in eval/agent-spec/new-format/seeded/scenarios.md:355.
  - It reads `customer writes "cancel my order hg-10530" for order HG-10530` in eval/agent-spec/new-format/seeded-clean/scenarios.md:403.
  - SC-26's lines match: seeded:367-374 and seeded-clean:415-422.
  - No existing line of either folder changes; the diff only adds lines.
- (4) **Holds, by reading.**
  - check.py replays only model-path scenarios (check.py:144). Uncovered steps come only from replayed paths (check.py:172). So the new World lines in conversational scenarios cannot change breaks, one-path share or uncovered steps.
  - Lint output stays the same: seeded-clean still gives no errors, and seeded still gives only `rules.md: R-08 rests on nothing`. Both folders' conversational scenarios now have World lines, which the unchanged assertions at test_lint.py:25 and :32 depend on.
  - The diff of grader/tests contains no removed or changed line.
- (4), the part about what the builder's report shows: not mine, no verdict.
- (5) **Holds.** The diff touches only FORMAT.md, grader/lint.py, grader/tests/test_lint.py and the two scenarios.md files. Nothing under eval/agent-spec/results/ or eval/agent-spec/baseline/ changes.
- (6) **Not shown.** No test run is in evidence: verify ran 0 commands. Nothing I read suggests a new failure. The Commands below test it.

**Changed tests:**
- eval/agent-spec/new-format/grader/tests/test_lint.py: no existing assertion changes. The diff adds `import check`, `import pytest`, the `CONVERSATIONAL` constant and the `with_conversational` helper (lines 1-19), and two new tests (lines 107-123).
- The new test at :109 would fail without lint.py:212-213, because lint would return [].
- The hand-written case at :123 would fail if lint ever required model labels.

**Problems:**
- **blocking**, eval/agent-spec/new-format/seeded/scenarios.md:355 (compared with eval/agent-spec/new-format/seeded-clean/scenarios.md:403).
  - done_means (3) asks for "the same lines in both", and the task notes ask for "the same lines in both". This line has `HG-10530` in upper case, while seeded-clean has `hg-10530`.
  - The seeded line also contradicts its own scenario. The title is "Order number typed in lower case" (seeded:347), and the prose says the customer writes "cancel my order hg-10530" (seeded:351).
  - A test built from seeded/'s World lines would have the customer type the number in upper case, which is not the case SC-25 describes.
  - Fix: make seeded/scenarios.md:355 read `2. customer writes "cancel my order hg-10530" for order HG-10530`. The path eval/agent-spec/new-format/seeded/ is protected but named in may_edit.
- No other problem found. Protected paths: every changed path is named in may_edit (protected-paths.txt:23-26).

**Commands:**
- `bash -c 'diff <(sed -n "/^## SC-25 /,\$p" eval/agent-spec/new-format/seeded/scenarios.md) <(sed -n "/^## SC-25 /,\$p" eval/agent-spec/new-format/seeded-clean/scenarios.md)'`
  - Tests: (3), the same lines in both. SC-25 and SC-26 run from the heading to the end of the file in both specs.
  - Matches: eval/agent-spec/new-format/seeded/scenarios.md:347-374 against eval/agent-spec/new-format/seeded-clean/scenarios.md:395-422. It exits 1 today on seeded:355 against seeded-clean:403.
- `test -z "$(git diff -U0 d80537a1178872cc70929aee61240838f0173da4...HEAD -- eval/agent-spec/new-format/seeded eval/agent-spec/new-format/seeded-clean | grep -E '^-' | grep -vE '^--- ')"`
  - Tests: (3), no other line of either folder changes. No removed or changed line.
  - Matches: added lines only, at seeded/scenarios.md:353-359 and :367-374, and seeded-clean/scenarios.md:401-407 and :415-422.
- `test "$(git diff --name-only d80537a1178872cc70929aee61240838f0173da4...HEAD -- eval/agent-spec/new-format/seeded eval/agent-spec/new-format/seeded-clean)" = "$(printf 'eval/agent-spec/new-format/seeded-clean/scenarios.md\neval/agent-spec/new-format/seeded/scenarios.md')"`
  - Tests: (3), only scenarios.md changes in either folder.
  - Matches: eval/agent-spec/new-format/seeded-clean/scenarios.md and eval/agent-spec/new-format/seeded/scenarios.md.
- `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests/test_lint.py -k conversational`
  - Tests: (1), both cases.
  - Matches: eval/agent-spec/new-format/grader/tests/test_lint.py:107 and :116, checking eval/agent-spec/new-format/grader/lint.py:212-213.
- `grep -n "A conversational scenario has World lines too" eval/agent-spec/new-format/FORMAT.md`
  - Tests: (2).
  - Matches: eval/agent-spec/new-format/FORMAT.md:136, inside `## scenarios.md` (FORMAT.md:118).
- `bash -c 'diff <(uv run python eval/agent-spec/new-format/grader/lint.py eval/agent-spec/new-format/seeded) <(printf "1 error(s)\n  rules.md: R-08 rests on nothing\n")'`
  - Tests: (4), seeded/ lint prints the same lines as before. This is the output the unchanged test_lint.py:32 fixed before the task.
  - Matches: the print format at eval/agent-spec/new-format/grader/lint.py:252-254.
- `bash -c 'diff <(uv run python eval/agent-spec/new-format/grader/lint.py eval/agent-spec/new-format/seeded-clean) <(printf "0 error(s)\n")'`
  - Tests: (4), seeded-clean/ lint prints the same as before, as test_lint.py:25 shows.
  - Matches: eval/agent-spec/new-format/grader/lint.py:252.
- `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests/test_check.py::test_check_seeded_breaks eval/agent-spec/new-format/grader/tests/test_check.py::test_check_clean_copy`
  - Tests: (4), check.py finds exactly M10, P11 and M11 in seeded/ and none in seeded-clean/.
  - Matches: eval/agent-spec/new-format/grader/tests/test_check.py:18-24 (SEEDED_BREAKS at :7-11) and :60-66.
- `test -z "$(git diff d80537a1178872cc70929aee61240838f0173da4...HEAD -- eval/agent-spec/new-format/grader/tests | grep -E '^-' | grep -vE '^--- ')"`
  - Tests: (4), no existing assertion under grader/tests changes.
  - Matches: only additions, at eval/agent-spec/new-format/grader/tests/test_lint.py:1-19 and :106-123.
- `test -z "$(git diff --name-only d80537a1178872cc70929aee61240838f0173da4...HEAD -- eval/agent-spec/results eval/agent-spec/baseline)"`
  - Tests: (5).
  - Matches: no path; the diff's five files are all outside those folders.
- `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests --deselect eval/agent-spec/new-format/grader/tests/test_lint.py::test_units_quote_packet_verbatim --deselect eval/agent-spec/new-format/grader/tests/test_check_standin.py::test_passages_come_from_the_readable_record_only --deselect eval/agent-spec/new-format/grader/tests/test_check_standin.py::test_nearest_finds_the_cancel_timeout_answer --deselect eval/agent-spec/new-format/grader/tests/test_check_standin.py::test_main_prints_default_beside_nearest_passage`
  - Tests: (6), the grader tests pass apart from the four that already failed.
  - Matches: the deselected tests are at eval/agent-spec/new-format/grader/tests/test_lint.py:42 and eval/agent-spec/new-format/grader/tests/test_check_standin.py:29, :37 and :43.
- `uv run python .claude/skills/manage/scripts/tasks.py lint`
  - Tests: (6), tasks.py lint passes.
  - Matches: the `lint` subcommand at .claude/skills/manage/scripts/tasks.py:514 and :541.
- The diff touches no skill folder ("skill folders the diff touches: none"), so there are no verify.txt commands for (6) beyond what `checks.py verify` already runs.
