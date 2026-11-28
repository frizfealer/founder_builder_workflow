VERDICT: PASS

**Parts:**
- (1) **Holds.** `eval/agent-spec/decision-table-test/` holds `gaps.json`, `tables.md`, `check_tables.py`, `test_check_tables.py` and `report.md` (the diff, all new files).
  - `gaps.json:1-47` has ids 1 to 9. Each gap's text and sources match the notes' list "THE NINE GAPS". Gap 2, for example, has `["task 85, finder F2", "task 90"]`, and gap 5 has "run report 2026-11-22 19:12, question 2".
- (2) **Not mine**: what it says of the builder's report. No verdict.
- (3) **Holds.** I checked these five rows word for word against `eval/agent-spec/results/ans-1/spec-final/rules.md`:

  | tables.md | rules.md |
  |---|---|
  | :13 | :98 |
  | :15 | :100 |
  | :31 | :103 |
  | :51 | :111 |
  | :63 | :136 |

  - The other ten rows also match rules.md:99, 101, 102, 104-108 and 110.
  - No row lacks a spec source. `tables.md:49-50` are two table rows from the one spec row at rules.md:110, split by "what the reply changes", and `tables.md:53` says so. Both rows are "a row the spec has" (the notes, step (a)), so I read this as no added row.
  - `test_check_tables.py:131-142` checks every row's spec-row and agent cells against rules.md's "What the agent does".
- (4) **Holds.**
  - **No model call:** `check_tables.py:72-76` imports only itertools, re, sys, dataclasses and pathlib. Nothing in the file reaches a network or a model.
  - **Tests:** they cover a full table (`test_check_tables.py:62`), unclaimed combinations (:70) and a combination claimed twice (:80). I could not run them (no shell in this run), and `checks.py verify` ran 0 commands, so the pytest command below is what proves they pass.
  - **Output saved:** `check_output.txt:1-14`. I worked the expansion by hand and got the same result: T-1 has 5 of 18 unclaimed, T-2 covers all 27 cells, T-3 has 3 of 6 unclaimed and T-4 has 1 of 2. `test_check_tables.py:125-128` keeps the file equal to the script's output.
- (5) **Holds.**
  - Each gap is marked shown or not, with the combination or the reason: `report.md:31-39`.
  - The count shown against the bar: `report.md:41` ("Shown: 1 of 9. Bar: 5. FAIL.") and `report.md:3`.
  - The count matching no gap: `report.md:53` ("7 match no gap").
  - Both counts agree with `comparison.json`: 1 gap shown, 7 unclaimed with `"gaps": []`. `test_check_tables.py:145-157` enforces this.
- (6) **Holds on the diff.** All 7 changed files are under `eval/agent-spec/decision-table-test/`, and none is a protected path (`.claude/skills/manage/protected-paths.txt`).
  - The diff touches no skill folder, so no skill's verify.txt applies.
  - `tasks.py lint` was not run in this verify output; it is named below.

**Earlier problems:** none; this is not a retry.

**Changed tests:** none. The diff changes no existing test file; `test_check_tables.py` is new.

**Problems:**
- **minor** (`comparison.json:209-217`, `report.md:32-33`): gaps 2 and 3 are given the reason "no condition". The task's step (c) names three reasons: a wrong answer in a claimed cell, a wording matter, an ordering matter. Part (5) asks only for "the reason" and does not point to that passage, so this is not blocking. A reader who compares the result with the reasons set beforehand finds a fourth kind added after the run. `report.md:438-439` does describe it.
- **minor** (`tables.md:18`, `check_output.txt:2-3`): when no order number is named, "named order is theirs" is defined as `any`. As a result the script reports one case ("cancel my order" with one open order) as two unclaimed combinations. "9 unclaimed" in `report.md:3` and `report.md:53` therefore counts that case twice, and the headline does not say so. Only `report.md:39` and `comparison.json` mention it. This does not change the result (1 of 9 gaps shown against a bar of 5).

**Commands:**
- `uv run --with pytest pytest -q eval/agent-spec/decision-table-test`
  - Tests: (4) "its tests pass", plus (3)'s word-for-word check and the saved output.
  - Matches: `eval/agent-spec/decision-table-test/test_check_tables.py:62`, `:70`, `:80`, `:125`, `:131`.
- `python3 eval/agent-spec/decision-table-test/check_tables.py eval/agent-spec/decision-table-test/tables.md | diff - eval/agent-spec/decision-table-test/check_output.txt`
  - Tests: (4) "its output on tables.md is saved beside it".
  - Matches: `eval/agent-spec/decision-table-test/check_output.txt:1-14`.
- `! grep -nE '^[[:space:]]*(import|from)[[:space:]]+(anthropic|openai|requests|httpx|urllib|http|socket|subprocess)\b|urlopen|os\.system|claude' eval/agent-spec/decision-table-test/check_tables.py`
  - Tests: (4) "makes no model call". It searches for what could call a model.
  - Reads: the imports at `eval/agent-spec/decision-table-test/check_tables.py:72-76`. No line matches, so it exits 0.
- `test -s eval/agent-spec/decision-table-test/gaps.json -a -s eval/agent-spec/decision-table-test/tables.md -a -s eval/agent-spec/decision-table-test/check_tables.py -a -s eval/agent-spec/decision-table-test/test_check_tables.py -a -s eval/agent-spec/decision-table-test/report.md && python3 -c "import json; g=json.load(open('eval/agent-spec/decision-table-test/gaps.json')); assert [x['id'] for x in g]==list(range(1,10)) and all(x['sources'] for x in g)"`
  - Tests: (1).
  - Matches: `eval/agent-spec/decision-table-test/gaps.json:2-46`.
- `test "$(grep -cE '^\| [1-9]\. .+ \| (no|\*\*yes\*\*) \| .+ \|$' eval/agent-spec/decision-table-test/report.md)" = 9 && grep -qF '**Shown: 1 of 9. Bar: 5. FAIL.**' eval/agent-spec/decision-table-test/report.md && grep -qF '**7 match no gap**' eval/agent-spec/decision-table-test/report.md`
  - Tests: (5).
  - Matches: `eval/agent-spec/decision-table-test/report.md:31-39`, `:41`, `:53`.
- `test -z "$(git diff --name-only 14f8273e6a50a40f2876ebd91029e9b27d2bacde...HEAD | grep -vE '^(eval/agent-spec/decision-table-test/|tasks/105\.json$)')"`
  - Tests: (6) "No file outside eval/agent-spec/decision-table-test/ changes, apart from this task's file".
  - Matches: the 7 paths in the diff, all under `eval/agent-spec/decision-table-test/`.
- `python3 .claude/skills/manage/scripts/tasks.py lint`
  - Tests: (6) "tasks.py lint passes".
  - Matches: the lint branch at `.claude/skills/manage/scripts/tasks.py:552`.
