VERDICT: PASS

I could not run anything in this review. `checks.py verify` ran 0 commands for this branch, so it does not show that the tests pass. Where I say they pass, I worked each test through by hand against the files. The commands at the end are what actually proves it.

**Parts:**
- (1) Holds. `eval/agent-spec/decision-table-test/` contains:
  - `gaps.json:1-47`: nine gaps, ids 1-9. Each gap's text and sources match the notes word for word, e.g. gap 2 at :10 has `["task 85, finder F2", "task 90"]` and gap 6 at :30 has "run report 2026-11-22 19:12, question 4".
  - `tables.md`, `check_tables.py`, `test_check_tables.py` and `report.md`.
- (2) Not mine: what the builder's report says about the helper, its model, what it could read, and whether the builder wrote or changed the tables. No verdict, and I read nothing to check it.
- (3) Holds. I checked all 15 rows, not just five. For each, I compared the "spec row" cell and "the agent" cell with `eval/agent-spec/results/ans-1/spec-final/rules.md`:
  - T-1, `tables.md:13-16`, matches rules.md:98-101.
  - T-2, `tables.md:30-36`, matches rules.md:102-108.
  - T-3, `tables.md:49-51`: the first two rows both match rules.md:110, the third matches :111.
  - T-4, `tables.md:63`, matches rules.md:136.
  - No row lacks a spec source. The only two table rows from one spec row are the split of row 110, one row per kind of change. `tables.md:60` says so, and `report.md:13-14` gives the count, 14 spec rows to 15 table rows. Both rows carry the spec's own words, so I do not count the split as an added row.
  - I read "every row of tables.md" as the rows rewritten from "What the agent does", not the condition-definition rows the format requires.
  - `test_check_tables.py:131-142` enforces both the words and the count of 15.
- (4) Holds.
  - No model call: `check_tables.py:24-28` imports only itertools, re, sys, dataclasses and pathlib, and nothing in the file calls a network, a process or a model.
  - Tests pass by my reading:
    - Full, unclaimed and doubly claimed tables at `test_check_tables.py:62-86`.
    - Seven malformed cases at :107-122, each hitting the intended ValueError at `check_tables.py:60-87`. For example, the blank-row case reaches "row 5: '' is not a value", because `''` is not dropped as a separator at :52.
    - More than three conditions at :170-187.
  - Saved output: `check_output.txt:1-14` equals what the script gives on tables.md, as I worked it by hand:
    - T-1: 18 combinations, 13 claimed once, 5 unclaimed, in product order.
    - T-2: all 27 claimed.
    - T-3: 3 unclaimed.
    - T-4: 1 unclaimed.
    - `test_check_tables.py:125-128` checks that the file stays equal to the script's output.
- (5) Holds.
  - `report.md:29-39` gives all nine gaps. Gap 9 is marked shown with its two combinations (:39); each of the other eight is marked not shown with a reason.
  - `report.md:41` has "**Shown: 1 of 9. Bar: 5. FAIL.**".
  - `report.md:53` has "**7 match no gap**".
  - All three agree with `comparison.json`: only gap 9 is `shown: true`, and 7 of the 9 unclaimed entries have `gaps: []`. `test_check_tables.py:145-157` ties the report to comparison.json.
  - Gaps 2 and 3 use a fourth reason, "no condition", besides the three the notes list in brackets. Part (5) only asks for "the reason" and does not point to that passage, and the reason is accurate: T-3 has no column for the proposal kind or for an order that is not open.
- (6) Holds.
  - The diff touches only the 7 files under `eval/agent-spec/decision-table-test/`. None of them matches a pattern in `.claude/skills/manage/protected-paths.txt`, and `may_edit` is empty, which is fine.
  - No `tasks/` file changes, so the result of `tasks.py lint` cannot change.
  - No skill folder is touched (verify output: "skill folders the diff touches: none"). No skill test reads the new folder: the only mentions of `eval/agent-spec` under `.claude/skills/*/tests` are fixture paths in manage's tests and a docstring in skill-iterate's.

**Earlier problems:** None; this is not a retry.

**Changed tests:** None. The diff changes no existing test file (verify output: "existing test files the diff changes: 0"). `test_check_tables.py` is new.

**Problems:**
- minor: `eval/agent-spec/decision-table-test/check_tables.py:36,97`. `Result.conditions` is set and never read; neither `format_results` nor any test uses it. It is a dead field that a reader has to account for (simplicity).
- minor: `eval/agent-spec/decision-table-test/check_tables.py:75-76`. A section whose condition table has a header but no condition rows fails with "a table has at most 3 conditions, this one has 0", which names the wrong limit. No table today has this.
- Not a branch problem, but you should know: `checks.py verify` ran 0 commands, because `eval/agent-spec/` has no verify.txt. Nothing has yet run the builder's tests; the commands below do.

**Commands:**
- `test -f eval/agent-spec/decision-table-test/gaps.json && test -f eval/agent-spec/decision-table-test/tables.md && test -f eval/agent-spec/decision-table-test/check_tables.py && test -f eval/agent-spec/decision-table-test/test_check_tables.py && test -f eval/agent-spec/decision-table-test/report.md`
  - Tests part (1), that the files are there.
  - Matches `eval/agent-spec/decision-table-test/check_tables.py:1`, `tables.md:1`, `report.md:1`, `gaps.json:1` and `test_check_tables.py:1`.
- `python3 -c "import json; g = json.load(open('eval/agent-spec/decision-table-test/gaps.json')); assert [x['id'] for x in g] == list(range(1, 10)) and all(x['gap'] and x['sources'] for x in g)"`
  - Tests part (1), nine gaps with their sources.
  - Matches `eval/agent-spec/decision-table-test/gaps.json:3-45`.
- `uv run --with pytest pytest -q eval/agent-spec/decision-table-test/test_check_tables.py -k test_tables_rows_keep_spec_words`
  - Tests part (3), each row's words come from a rules.md row and there are 15 rows.
  - Matches `eval/agent-spec/decision-table-test/test_check_tables.py:141-142` against `tables.md:13-16,30-36,49-51,63` and `eval/agent-spec/results/ans-1/spec-final/rules.md:98-111,136`.
- `! grep -nE "anthropic|openai|requests|httpx|urllib|http\.client|socket|subprocess|os\.system|Popen|claude" eval/agent-spec/decision-table-test/check_tables.py`
  - Tests part (4), no model call.
  - Reads the whole file; the import lines are `eval/agent-spec/decision-table-test/check_tables.py:24-28`, and nothing in the file matches.
- `uv run --with pytest pytest -q eval/agent-spec/decision-table-test`
  - Tests part (4), its tests pass, and part (5), the report agrees with comparison.json.
  - Matches `eval/agent-spec/decision-table-test/test_check_tables.py:62-187`.
- `python3 eval/agent-spec/decision-table-test/check_tables.py eval/agent-spec/decision-table-test/tables.md | diff - eval/agent-spec/decision-table-test/check_output.txt`
  - Tests part (4), the output on tables.md is saved beside the script.
  - Matches `eval/agent-spec/decision-table-test/check_output.txt:1-14`.
- `grep -qF '**Shown: 1 of 9. Bar: 5. FAIL.**' eval/agent-spec/decision-table-test/report.md && grep -qF '**7 match no gap**' eval/agent-spec/decision-table-test/report.md && test "$(grep -cE '^\| [1-9]\. .* \| (no|\*\*yes\*\*) \| .+ \|$' eval/agent-spec/decision-table-test/report.md)" = 9`
  - Tests part (5): each of the nine gaps is marked shown or not shown with a reason, the count shown against the bar of 5, and the count matching no gap.
  - Matches `eval/agent-spec/decision-table-test/report.md:41`, `report.md:53` and `report.md:31-39`.
- `! git diff --name-only 14f8273e6a50a40f2876ebd91029e9b27d2bacde...HEAD | grep -vE '^(eval/agent-spec/decision-table-test/|tasks/105\.json$)'`
  - Tests part (6), no file outside the folder changes apart from the task file.
  - All 7 changed paths are under `eval/agent-spec/decision-table-test/`, so grep -v selects none.
- `python3 .claude/skills/manage/scripts/tasks.py lint`
  - Tests part (6), tasks.py lint passes.
  - This is the command at `.claude/skills/manage/verify.txt:5`; it lints `tasks/*.json`, including `tasks/105.json:1-36`.
