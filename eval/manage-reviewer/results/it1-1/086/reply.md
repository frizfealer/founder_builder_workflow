VERDICT: FAIL

The branch gets part (3) wrong. SC-25's second World line is not the same in the two folders. Parts (1), (2) and (5) hold by reading. The tests are new and no existing assertion changed. I ran nothing, because `checks.py verify` ran 0 commands; the verdicts below come from reading the worktree.

**Parts:**
- (1) **Holds.**
  - `eval/agent-spec/new-format/grader/lint.py:212-213` reports `scenarios.md: <id> is conversational with no World lines`. It only checks that the lines exist, not what they say, so lines written by hand pass. This is the same rule as `.claude/skills/agent-spec/scripts/lint.py:272-273`.
  - The tests cover both cases. `grader/tests/test_lint.py:107-109` is the case with no World lines and checks the exact error that names SC-99. `test_lint.py:112-123` is the case with lines, run once with model labels and once with lines written by hand. Each run first checks against the model that its lines really are, or really are not, model labels.
  - The no-lines test would fail if the check were missing. The hand-written test would fail if lint started to require model labels.
- (2) **Holds.** `eval/agent-spec/new-format/FORMAT.md:136-139` states the rule inside the `## scenarios.md` section (starts at line 118). The template at `FORMAT.md:125-128` no longer marks World as "(model path only)".
- (3) **Does not hold.** The part says "the same lines in both". They are not:
  - `eval/agent-spec/new-format/seeded/scenarios.md:355` reads `2. customer writes "cancel my order HG-10530" for order HG-10530`.
  - `eval/agent-spec/new-format/seeded-clean/scenarios.md:403` reads `2. customer writes "cancel my order hg-10530" for order HG-10530`.
  - The other World lines of SC-25 and SC-26 match (`seeded/scenarios.md:353-359, 367-374` against `seeded-clean/scenarios.md:401-407, 415-422`). "No other line of either folder changes" holds: the diff only adds lines, and only to the two scenarios.md files.
- (4) **Holds by reading, apart from the sentence about the builder's report.**
  - The grader's lint prints the same lines as before for both folders. After the branch the two scenarios have World lines, so the new check adds no error. The existing assertions that pin this are unchanged: `test_lint.py:25` for seeded-clean (`[]`) and `test_lint.py:32` for seeded (`["rules.md: R-08 rests on nothing"]`).
  - check.py is unchanged. It replays World lines only for model-path scenarios (`grader/check.py:144`), so the new conversational lines cannot change breaks, paths or coverage. `test_check.py:18-24` (the three breaks M10, P11, M11) and `test_check.py:60-66` (no break in the clean copy) are unchanged.
  - No existing assertion under grader/tests changes.
- (4) "The builder's report shows the lint output of both folders before and after" is not mine. No verdict.
- (5) **Holds.** The diff touches only `FORMAT.md`, `grader/lint.py`, `grader/tests/test_lint.py`, `seeded/scenarios.md` and `seeded-clean/scenarios.md`. Nothing under `eval/agent-spec/results/` or `eval/agent-spec/baseline/` changes.
- (6) **Not shown by any run.** `checks.py verify` ran 0 commands. By reading, the new tests should pass, and no test that passed before reads the conversational World lines in a way the change would break. The commands below test it.

**Changed tests:**
- `eval/agent-spec/new-format/grader/tests/test_lint.py`. The diff only adds:
  - imports (`check`, `pytest`), at lines 1-3;
  - a helper, at lines 6-19;
  - two tests, at lines 107-123.
- No existing assertion is removed, loosened or changed. Lines 22-104 match the working branch.

**Problems:**
- **blocking**, `eval/agent-spec/new-format/seeded/scenarios.md:355`.
  - The line puts the order number in capitals ("HG-10530"). seeded-clean (`seeded-clean/scenarios.md:403`) and both folders' scenario text (`seeded/scenarios.md:351`, "cancel my order hg-10530") use lower case.
  - This breaks part (3)'s words "the same lines in both", and the notes' "the same lines in both".
  - It also contradicts the scenario's own title, "Order number typed in lower case" (`seeded/scenarios.md:347`). So the seeded spec's World line for the lower-case case no longer types the number in lower case.
  - Fix: change `seeded/scenarios.md:355` to `2. customer writes "cancel my order hg-10530" for order HG-10530`. The path is in the task's `may_edit`.

There are no other problems. On scope, the branch's only edits to protected paths are `FORMAT.md`, `grader/`, `seeded/` and `seeded-clean/`, and the task's `may_edit` names all four.

**Commands:** (run from the worktree root; one per line, each followed by what it tests)
- `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests/test_lint.py -k conversational`
  - Tests (1): a conversational scenario with no World lines is an error that names it; one with lines passes, whether model labels or written by hand.
  - Matches `eval/agent-spec/new-format/grader/tests/test_lint.py:107` and `:116`, which exercise `grader/lint.py:212-213`.
- `awk '/^## scenarios.md/{f=1;next} /^## /{f=0} f' eval/agent-spec/new-format/FORMAT.md | grep -q 'A conversational scenario has World lines too, since a test is built from them; lint reports one'`
  - Tests (2): FORMAT.md states the rule where it describes a scenario.
  - Matches `eval/agent-spec/new-format/FORMAT.md:136`, which lies inside the section running from line 118 to line 141.
- `uv run python -c "import sys; sys.path.insert(0,'eval/agent-spec/new-format/grader'); import lint; w=lambda d:{s['id']:s['world'] for s in lint.parse('eval/agent-spec/new-format/'+d)['scenarios'] if s['id'] in ('SC-25','SC-26')}; a,b=w('seeded'),w('seeded-clean'); sys.exit(0 if a==b and len(a)==2 and all(a.values()) else 1)"`
  - Tests (3): SC-25 and SC-26 have World lines in both folders, the same lines in both.
  - Matches `seeded/scenarios.md:353-359, 367-374` against `seeded-clean/scenarios.md:401-407, 415-422`. It exits 1 on the branch as it stands, because of `seeded/scenarios.md:355`.
- `uv run python -c "import subprocess,re,sys; B='d80537a1178872cc70929aee61240838f0173da4'; F=['eval/agent-spec/new-format/seeded-clean/scenarios.md','eval/agent-spec/new-format/seeded/scenarios.md']; n=sorted(subprocess.run(['git','diff','--name-only',B+'...HEAD','--','eval/agent-spec/new-format/seeded','eval/agent-spec/new-format/seeded-clean'],capture_output=True,text=True,check=True).stdout.split()); ok=n==sorted(F); ok=ok and all(re.sub(r'(## SC-2[56] [^\n]*\n(?:(?!## |World:)[^\n]*\n)*)World:\n(?:\d+\. [^\n]*\n)+', r'\1', open(p).read())==subprocess.run(['git','show',B+':'+p],capture_output=True,text=True,check=True).stdout for p in F); sys.exit(0 if ok else 1)"`
  - Tests (3): no other line of either folder changes. Only the two scenarios.md files differ, and each equals the working branch once the World blocks of SC-25 and SC-26 are removed.
  - Matches the World blocks at `seeded/scenarios.md:353-359, 367-374` and `seeded-clean/scenarios.md:401-407, 415-422`.
- `test "$(uv run python eval/agent-spec/new-format/grader/lint.py eval/agent-spec/new-format/seeded-clean)" = "0 error(s)"`
  - Tests (4): the lint output for seeded-clean is the same as before, no errors (as pinned by `test_lint.py:25`).
  - Matches the print at `grader/lint.py:252`.
- `test "$(uv run python eval/agent-spec/new-format/grader/lint.py eval/agent-spec/new-format/seeded)" = "$(printf '1 error(s)\n  rules.md: R-08 rests on nothing')"`
  - Tests (4): the lint output for seeded is the same as before (as pinned by `test_lint.py:32`).
  - Matches `grader/lint.py:252-254`.
- `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests/test_check.py -k "test_check_seeded_breaks or test_check_clean_copy"`
  - Tests (4): check.py finds exactly M10, P11 and M11 in seeded/ and none in seeded-clean/.
  - Matches `eval/agent-spec/new-format/grader/tests/test_check.py:18` and `:60`.
- `git diff --quiet d80537a1178872cc70929aee61240838f0173da4...HEAD -- eval/agent-spec/new-format/grader/tests/test_check.py eval/agent-spec/new-format/grader/tests/test_check_standin.py eval/agent-spec/new-format/grader/tests/test_calibrate_key.py eval/agent-spec/new-format/grader/tests/test_grade_build2.py eval/agent-spec/new-format/grader/tests/test_grade_spec.py eval/agent-spec/new-format/grader/tests/conftest.py && test -z "$(git diff -U0 d80537a1178872cc70929aee61240838f0173da4...HEAD -- eval/agent-spec/new-format/grader/tests/test_lint.py | grep -E '^-[^-]|^--[^-]')"`
  - Tests (4): no existing assertion under grader/tests changes. No other test file differs, and `test_lint.py` loses no line.
  - Matches `test_lint.py:22-104`, which are unchanged.
- `git diff --quiet d80537a1178872cc70929aee61240838f0173da4...HEAD -- eval/agent-spec/results eval/agent-spec/baseline`
  - Tests (5): no file under results/ or baseline/ changes.
  - Matches the diff's file list, which has no path under either folder.
- `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests --deselect eval/agent-spec/new-format/grader/tests/test_lint.py::test_units_quote_packet_verbatim --deselect eval/agent-spec/new-format/grader/tests/test_check_standin.py::test_passages_come_from_the_readable_record_only --deselect eval/agent-spec/new-format/grader/tests/test_check_standin.py::test_nearest_finds_the_cancel_timeout_answer --deselect eval/agent-spec/new-format/grader/tests/test_check_standin.py::test_main_prints_default_beside_nearest_passage`
  - Tests (6): the grader tests pass, apart from the four excepted ones.
  - Matches the deselected tests at `test_lint.py:42` and `test_check_standin.py:29`, `:37`, `:43`.
- `uv run python .claude/skills/manage/scripts/tasks.py lint`
  - Tests (6): tasks.py lint passes.
  - Matches the `lint` branch at `.claude/skills/manage/scripts/tasks.py:541`.
- Each command line of `.claude/skills/agent-spec/verify.txt`, `.claude/skills/agent-spec-to-pytest-bdd/verify.txt`, `.claude/skills/develop-architecture-notes/verify.txt`, `.claude/skills/manage/verify.txt` and `.claude/skills/skill-iterate/verify.txt`, run as written.
  - Tests (6): the commands of each skill's verify.txt pass.
  - I did not read these files, so I cannot name a line for them.
