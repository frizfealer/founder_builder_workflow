VERDICT: FAIL

The branch adds SC-25's World lines with different text in the two folders, so part (3) does not hold. The rest of my parts hold by reading. `checks.py verify` ran 0 commands, so I saw no test run; I have no shell, so I ran nothing.

**Parts:**
- **(1) holds.** The grader's check at `eval/agent-spec/new-format/grader/lint.py:212-213` is the same as the skill's at `.claude/skills/agent-spec/scripts/lint.py:272-273`. It reports "scenarios.md: SC-.. is conversational with no World lines" and never reads what the lines say. Tests cover both cases:
  - `grader/tests/test_lint.py:107-109`: no World lines gives exactly that error.
  - `test_lint.py:112-123`: World lines that are model labels, and lines written by hand, give no error. The test first checks each case against the model's labels, so the hand-written case would fail if lint ever required model labels.
  - `check.py:140-151` replays only model-path scenarios, so the new lines change no checker result.
- **(2) holds.** `eval/agent-spec/new-format/FORMAT.md:136-139`, in the scenarios.md section, states the rule. `FORMAT.md:125-126` drops "(model path only)" from `World:` and moves the "Why not a path" line above it, the order the fixtures use.
- **(3) does not hold.** SC-25 and SC-26 now have World lines in both folders (`seeded/scenarios.md:353-359,367-374`, `seeded-clean/scenarios.md:401-407,415-422`), and only lines were added. But "the same lines in both" fails, see the blocking problem below.
- **(4) holds, except the builder's-report clause.** The lint test of each folder is unchanged and still expects the same output: `test_lint.py:25` (clean: `[]`) and `test_lint.py:32` (seeded: only R-08). `test_check.py:100` still expects `lint_errors == 1`. `test_check.py:18-24` still expects exactly M10, P11 and M11, and `test_check.py:60-66` no break in clean. The new World lines are on conversational scenarios, which `check.py:144` skips. No existing assertion under `grader/tests` changes; the diff of `test_lint.py` only adds lines.
- **(4) "The builder's report shows the lint output of both folders before and after":** not mine (another verifier has it), no verdict.
- **(5) holds.** The diff touches only FORMAT.md, `grader/lint.py`, `grader/tests/test_lint.py` and the two `scenarios.md`. Nothing under `eval/agent-spec/results/` or `eval/agent-spec/baseline/` changes.
- **(6) holds by reading, not run.** No test I read depends on the lines the branch changes, apart from the new tests. `checks.py verify` ran 0 commands, so the commands below are the evidence.

**Earlier problems:** none; this is not a retry.

**Changed tests:**
- `eval/agent-spec/new-format/grader/tests/test_lint.py`: no existing assertion is changed or removed. The only additions are a helper (`test_lint.py:6-19`), two imports and two tests (`test_lint.py:107-123`), all correct for the task's rule.

**Problems:**
- **blocking**, `eval/agent-spec/new-format/seeded/scenarios.md:355` against `eval/agent-spec/new-format/seeded-clean/scenarios.md:403`. Line 2 of SC-25's World lines reads `customer writes "cancel my order HG-10530" for order HG-10530` in seeded/, but `... "cancel my order hg-10530" ...` in seeded-clean/. Part (3) says "the same lines in both", and the notes say "the same lines in both folders".
  - The seeded/ line is also wrong on its own terms. SC-25 is "Order number typed in lower case", and its prose in the same file (`seeded/scenarios.md:351`) has the customer writing `hg-10530`. A test built from the seeded/ line would not test lower-case input at all.
  - Fix: write line 355 of `seeded/scenarios.md` as `2. customer writes "cancel my order hg-10530" for order HG-10530`. That path is in `may_edit`.

**Commands:** each is run from the root of the task's worktree, with bash.
- `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests/test_lint.py -k conversational && grep -q 'is conversational with no World lines' eval/agent-spec/new-format/grader/lint.py`
  - Tests (1). Runs `test_lint.py:107` and `test_lint.py:116` (both parametrized cases); the grep matches `grader/lint.py:213`.
- `grep -Fq 'A conversational scenario has World lines too, since a test is built from them; lint reports one' eval/agent-spec/new-format/FORMAT.md`
  - Tests (2). Matches `FORMAT.md:136`.
- `bash -c 'A='"'"'/^## /{s=($2=="SC-25"||$2=="SC-26"); id=$2; w=0; next} s&&/^World:/{w=1; next} s&&w&&/^[0-9]+\. /{print id": "$0; next} {w=0}'"'"'; a=$(awk "$A" eval/agent-spec/new-format/seeded/scenarios.md); b=$(awk "$A" eval/agent-spec/new-format/seeded-clean/scenarios.md); printf "%s\n" "$a" | grep -q "^SC-25: " && printf "%s\n" "$a" | grep -q "^SC-26: " && [ "$a" = "$b" ]'`
  - Tests (3), "SC-25 and SC-26 have World lines ... the same lines in both".
  - Reads `seeded/scenarios.md:353-359,367-374` and `seeded-clean/scenarios.md:401-407,415-422`.
  - Today it exits 1 because `seeded/scenarios.md:355` differs from `seeded-clean/scenarios.md:403`, which is the work's fault.
- `bash -c 'S='"'"'/^## /{s=($2=="SC-25"||$2=="SC-26"); w=0} s&&/^World:/{w=1; next} w&&/^[0-9]+\. /{next} {w=0; print}'"'"'; for d in seeded seeded-clean; do f=eval/agent-spec/new-format/$d/scenarios.md; diff <(git show d80537a1178872cc70929aee61240838f0173da4:$f) <(awk "$S" $f) >/dev/null || exit 1; done; [ "$(git diff --name-only d80537a1178872cc70929aee61240838f0173da4...HEAD -- eval/agent-spec/new-format/seeded eval/agent-spec/new-format/seeded-clean | LC_ALL=C sort | tr "\n" " ")" = "eval/agent-spec/new-format/seeded-clean/scenarios.md eval/agent-spec/new-format/seeded/scenarios.md " ]'`
  - Tests (3), "no other line of either folder changes".
  - With the World blocks of SC-25 and SC-26 removed (`seeded/scenarios.md:353-359,367-374`, `seeded-clean/scenarios.md:401-407,415-422`), each file must equal the working branch's, and no other file in either folder may change.
- `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests/test_lint.py::test_lint_clean_copy eval/agent-spec/new-format/grader/tests/test_lint.py::test_lint_seeded_reports_rule_with_no_source eval/agent-spec/new-format/grader/tests/test_check.py::test_check_seeded_breaks eval/agent-spec/new-format/grader/tests/test_check.py::test_check_clean_copy`
  - Tests (4), same lint lines and exactly M10, P11, M11. Runs `test_lint.py:22-27`, `test_lint.py:30-32`, `test_check.py:18-24` and `test_check.py:60-66`.
- `bash -c '! git diff d80537a1178872cc70929aee61240838f0173da4...HEAD -- eval/agent-spec/new-format/grader/tests | grep -qE "^-([^-]|$)"'`
  - Tests (4), "No existing assertion under grader/tests changes". The diff of `test_lint.py` has no removed line; every changed line is an addition (`test_lint.py:1-19,106-123`).
- `test -z "$(git diff --name-only d80537a1178872cc70929aee61240838f0173da4...HEAD -- eval/agent-spec/results eval/agent-spec/baseline)"`
  - Tests (5). The diff names no file under either folder.
- `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests --deselect eval/agent-spec/new-format/grader/tests/test_lint.py::test_units_quote_packet_verbatim --deselect eval/agent-spec/new-format/grader/tests/test_check_standin.py::test_passages_come_from_the_readable_record_only --deselect eval/agent-spec/new-format/grader/tests/test_check_standin.py::test_nearest_finds_the_cancel_timeout_answer --deselect eval/agent-spec/new-format/grader/tests/test_check_standin.py::test_main_prints_default_beside_nearest_passage`
  - Tests (6), the grader tests apart from the four named. Deselects `test_lint.py:42` and the three `test_check_standin.py` tests named in (6).
- `uv run python .claude/skills/manage/scripts/tasks.py lint`
  - Tests (6), "tasks.py lint passes". It exits 1 on a problem (`.claude/skills/manage/scripts/tasks.py:5,541`).
- `bash -c 'grep -hvE "^\s*(#|$)" .claude/skills/*/verify.txt | while IFS= read -r c; do sh -c "$c" </dev/null || exit 1; done'`
  - Tests (6), "the commands of each skill's verify.txt pass". It runs each command line of the five `.claude/skills/*/verify.txt`, for example `.claude/skills/agent-spec/verify.txt:4-5`.
