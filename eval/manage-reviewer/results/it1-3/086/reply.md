VERDICT: FAIL

**Parts:**
- (1) Holds. `eval/agent-spec/new-format/grader/lint.py:212-213` reports `scenarios.md: <id> is conversational with no World lines` when `s["world"]` is empty, and never reads what the lines say. That matches `.claude/skills/agent-spec/scripts/lint.py:272-273` line for line, and the docstring matches too (`grader/lint.py:8-9` against the skill's `:8-9`). The tests in `grader/tests/test_lint.py` cover both cases. `test_lint_conversational_without_world_lines` (`:107-109`) asserts that the only error is the SC-99 line. `test_lint_conversational_with_world_lines` (`:112-123`) checks one case with model labels and one with lines written by hand. Before it asserts `[]`, it proves against the model whether each line is a model label (`:120-122`; the labels exist at `seeded-clean/model.py:71` and `:223`). So the hand-written case would fail if lint ever required model labels, and the "without" case would fail if the check were removed.
- (2) Holds. `eval/agent-spec/new-format/FORMAT.md:136-139`, in the `## scenarios.md` section (`:118-139`), says that a conversational scenario has World lines, that lint reports one with none, and that its lines need not be model labels. The template drops "(model path only)" from `World:` (`:126`).
- (3) Does not hold. The part says "the same lines in both". SC-25's line 2 differs between the two folders:
  - `seeded/scenarios.md:355` reads `2. customer writes "cancel my order HG-10530" for order HG-10530`
  - `seeded-clean/scenarios.md:403` reads `2. customer writes "cancel my order hg-10530" for order HG-10530`
  SC-26's lines are the same in both (`seeded/scenarios.md:367-374`, `seeded-clean/scenarios.md:415-422`). No other line of either folder changes: the diff only adds lines after SC-25 and SC-26 in the two `scenarios.md` files.
- (4) Holds, except the builder's-report sentence, which is not mine. Lint output is unchanged:
  - `seeded-clean` still lints to `[]` and `seeded` to `["rules.md: R-08 rests on nothing"]`, because the new World lines satisfy the new check. The unchanged assertions at `test_lint.py:25` and `:32` pin this.
  - `check.py` replays only model-path scenarios (`grader/check.py:144`), and coverage reads only their `_paths` (`:172`). So conversational World lines cannot change the breaks (`test_check.py:18-19`, which asserts M10, P11 and M11, is unchanged).
  - No existing assertion under `grader/tests` changes.
- Not mine: what (4) says of the builder's report ("The builder's report shows the lint output of both folders before and after").
- (5) Holds. The diff touches no file under `eval/agent-spec/results/` or `eval/agent-spec/baseline/`; it changes five files, all under `new-format/`.
- (6) Unproven. The `checks.py verify` output ran 0 commands, and I ran nothing, so there is no evidence that pytest or `tasks.py lint` pass. From reading the code I found nothing that would fail: `conftest.py:10` puts `grader/` on `sys.path`, so `import check` resolves. The manager's commands below test it.

**Changed tests:**
- `eval/agent-spec/new-format/grader/tests/test_lint.py`: no existing assertion changed. The diff adds `import check` and `import pytest`, the `CONVERSATIONAL` block and `with_conversational` helper (`:1-19`), and the two new tests (`:107-123`). Each new assertion tests what (1) requires.

**Problems:**
- **blocking**, `eval/agent-spec/new-format/seeded/scenarios.md:355`: SC-25's World line 2 has `HG-10530` in upper case, while `seeded-clean/scenarios.md:403` has `hg-10530`. This breaks (3), "the same lines in both", and the task notes, which require the same lines in both folders. It also contradicts the scenario it belongs to. SC-25 is "Order number typed in lower case" (`seeded/scenarios.md:347`), its prose says the customer writes `"cancel my order hg-10530"` (`:351`), and `seeded-defects.md:43` (P25) rests on exactly that lower-case typing. Fix: write the line in lower case as `seeded-clean/scenarios.md:403` does.
- **minor**, `eval/agent-spec/new-format/FORMAT.md:125`: the template moves the existing `Why not a path:` line above `World:`. Lint does not care about the order (`grader/lint.py:92`, `:94-99`), and the order matches where the seeded files put the line. It is a template change the task did not ask for, though it follows from `World:` no longer being model-path only.

**Commands:**
- `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests/test_lint.py -k conversational`
  - Tests (1): the error for a scenario with no World lines, and no error with World lines, whether model labels or written by hand.
  - Matches `eval/agent-spec/new-format/grader/tests/test_lint.py:107` and `:116`.
- `sed -n '/^## scenarios.md/,/^## interview-log.json/p' eval/agent-spec/new-format/FORMAT.md | grep -q 'A conversational scenario has World lines too, since a test is built from them; lint reports one'`
  - Tests (2): the rule is stated in the scenarios.md section.
  - Matches `eval/agent-spec/new-format/FORMAT.md:136`, inside `:118-141`.
- `uv run python -c "import sys; sys.path.insert(0,'eval/agent-spec/new-format/grader'); import lint; w=lambda d:{s['id']:s['world'] for s in lint.parse('eval/agent-spec/new-format/'+d)['scenarios'] if s['id'] in ('SC-25','SC-26')}; a,b=w('seeded'),w('seeded-clean'); sys.exit(0 if len(a)==2 and all(a.values()) and a==b else 1)"`
  - Tests (3): SC-25 and SC-26 have World lines in both folders, the same lines in both.
  - Reads `seeded/scenarios.md:353-359` and `:367-374`, and `seeded-clean/scenarios.md:401-407` and `:415-422`.
  - On the branch as it stands it exits 1, because of `seeded/scenarios.md:355` against `seeded-clean/scenarios.md:403`.
- `git diff --numstat d80537a1178872cc70929aee61240838f0173da4...HEAD -- eval/agent-spec/new-format/seeded eval/agent-spec/new-format/seeded-clean | awk '{n++; if ($2!=0 || $3 !~ /\/scenarios\.md$/) bad=1} END{exit (bad || n!=2)}'`
  - Tests (3), "no other line of either folder changes": only the two `scenarios.md` files change, and no line is deleted.
  - Matches the numstat rows for `seeded/scenarios.md` (lines added at `:353-359` and `:367-374`) and `seeded-clean/scenarios.md` (`:401-407` and `:415-422`).
- `uv run --with pytest pytest -q "eval/agent-spec/new-format/grader/tests/test_lint.py::test_lint_clean_copy" "eval/agent-spec/new-format/grader/tests/test_lint.py::test_lint_seeded_reports_rule_with_no_source" "eval/agent-spec/new-format/grader/tests/test_check.py::test_check_seeded_breaks" "eval/agent-spec/new-format/grader/tests/test_check.py::test_check_clean_copy"`
  - Tests (4): lint output is the same for both folders, `check.py` finds exactly M10, P11 and M11 in `seeded/`, and none in `seeded-clean/`.
  - Matches `test_lint.py:25`, `test_lint.py:32`, `test_check.py:18` and `test_check.py:60`.
- `test -z "$(git diff --name-only d80537a1178872cc70929aee61240838f0173da4...HEAD -- eval/agent-spec/results eval/agent-spec/baseline)"`
  - Tests (5): no file under `results/` or `baseline/` changes.
  - It matches no line: the branch's diff names no path under those folders.
- `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests --deselect eval/agent-spec/new-format/grader/tests/test_lint.py::test_units_quote_packet_verbatim --deselect eval/agent-spec/new-format/grader/tests/test_check_standin.py::test_passages_come_from_the_readable_record_only --deselect eval/agent-spec/new-format/grader/tests/test_check_standin.py::test_nearest_finds_the_cancel_timeout_answer --deselect eval/agent-spec/new-format/grader/tests/test_check_standin.py::test_main_prints_default_beside_nearest_passage`
  - Tests (6), the grader tests apart from the four named failures.
  - Matches every test under `eval/agent-spec/new-format/grader/tests/`, including `test_lint.py:107` and `:116`.
- `uv run python .claude/skills/manage/scripts/tasks.py lint`
  - Tests (6): `tasks.py lint` passes.
  - It reads the task files; the script is `.claude/skills/manage/scripts/tasks.py`.
  - The commands of each skill's `verify.txt` are already run by `checks.py verify`; the diff touches no skill folder.
