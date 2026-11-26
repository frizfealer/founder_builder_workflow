VERDICT: PASS

I found no blocking problem. Every part of `done_means` holds on the branch. There are five minor findings, and the changed assertions in the existing test file are all correct.

**Parts:** all seven lines are mine. No line of `done_means` belongs to another verifier. All paths below are relative to /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-3/task-081.
- (1) Holds.
  - Test 3 is narrowed as the notes say: `.claude/skills/manage/SKILL.md:140-141`.
  - "A problem that a new task would fix is not test 3 and not a question for the owner: it is a Proposed task…" is at `SKILL.md:143-144`.
  - Tests 1 and 2 are untouched lines (`SKILL.md:138-139`; the diff does not change them).
- (2) Holds.
  - Every template item other than the Proposed task has the four sub-bullets: `.claude/skills/manage/commands/manage.md:501-540`. The Proposed item, shown by its summary, is at `manage.md:494-500`.
  - The four parts are stated at `manage.md:553-558`, and "An item never asks him only to read a file" at `manage.md:560-562`.
  - `report-form`:
    - It reads only the newest run (`.claude/skills/manage/scripts/checks.py:808-838`).
    - It names each part an item lacks, and a Recommended holding " or " (`checks.py:841-865`).
    - It exits 0 when the newest run has no item (`checks.py:838`, `checks.py:882-889`).
    - It exits 2 when it cannot read the file (`checks.py:1545-1550`).
- (3) Holds.
  - Job (e), with its three rulings and the items it never rules SETTLE on: `.claude/skills/manage/agents/advisor.md:75-93`. Its first lines `RULINGS: <k>` / `JOB: e`: `advisor.md:109-112`.
  - Step 9 dispatches the advisor before the report is written and only for a non-empty list (`manage.md:431-439`), then applies each ruling (`manage.md:440-445`).
  - It saves the reply as `tasks/advice/run-<date>-<time>.md` and commits it with the report (`manage.md:447-455`).
  - `advice` and `miss` ignore that file because they only glob `<id:03d>-*.md` (`checks.py:558`, `checks.py:705`). `test_report_form.py:168-175` tests this, including the case of task id 2026.
- (4) Holds.
  - The hook finds the report commit with `report_commit` (`checks.py:1316-1324`) and checks it with `report_commit_fails` (`checks.py:1327-1343`, called at `checks.py:1455-1467`). The message says whether report-form failed or the advisor reply is missing.
  - The early return now also requires `reporting is None` (`checks.py:1401`), so other commands behave as before. The diff changes no hook test.
  - What the manager does on a first and on a second refusal: `manage.md:457-465`.
- (5) Holds: `manage.md:570`.
- (6) Holds. In `.claude/skills/manage/tests/test_report_form.py`:
  - a complete item: :47
  - an item lacking each part in turn: :53-61
  - a two-answer Recommended: :77
  - a Proposed task shown by its summary: :84
  - a run with no item: :97
  - the hook refusing a malformed item: :185
  - the hook refusing an item with no saved ruling: :197
  - the hook allowing a commit that has both: :208
  - a text test that job (e) comes before the report is written: :269
- (7) Holds per `checks.py verify`:
  - `uv run --with pytest pytest -q .claude/skills/manage/tests` exit 0 (617 passed).
  - `tasks.py lint` exit 0.
  - The other skills' `verify.txt` files are untouched by the diff; their commands are listed under Commands.

**Earlier problems:** none. This is not a retry.

**Changed tests:** one file, `.claude/skills/manage/tests/test_skill_text.py`. Each changed assertion is right.
- `:273-275` (`test_run_report_three_points`): it used to expect `Recommended: <remove or keep, with its reason>`. It now expects the worktree item in four parts with one answer. The task bans a Recommended that joins two answers with "or", and the test still checks that the item has a recommendation.
- `:397-400` (`THREE_TESTS`): only test 3 changes, to the narrowed text that (1) asks for. Tests 1 and 2 are unchanged, so word-for-word is still enforced through `:407-411`.
- `:488-491` (`test_run_report_shows_proposed_by_summary…`): it still requires at least six non-Proposed items, each with a `Test (\d|<n>):` sub-bullet. It now forbids a test on the Proposed item, which (2) and the notes require because a Proposed task is no longer test 3. The check is no weaker.

**Problems:**
1. **minor** `checks.py:881-882`: the " or " check is case-sensitive, and it also refuses a single answer that contains " or " (for example "yes, once you have read or skimmed it"). This follows the letter of `done_means` (2).
2. **minor** `checks.py:850-853` and `checks.py:870-871`: a part is read only from its own line. If a Question or Test line wraps onto an indented next line, the `?` or `Why:` on that line is not seen and the item is refused. Today the manager writes each item on one line (`tasks/RUNS.md:71-74`), so this does not happen now.
3. **minor** `manage.md:461-463`: "the next run's step 1 stops until they are committed or discarded" is only true for the modified `tasks/RUNS.md`. Step 1 (`manage.md:66`) checks only tracked files, so an untracked reply or drafted task file left behind does not stop it.
4. **minor** `checks.py:1316-1324`: the hook does not recognise the report commit when `tasks/RUNS.md` is written as an absolute path. `SKILL.md:341-342` lists the `git add` case as a known miss, but not this one.
5. **minor** `advisor.md:77-80`: job (e)'s input says parked tasks are not on the list, but not that a Proposed task shown by its summary is also left off. Only `manage.md:437-438` says so.

What I checked beyond the parts:
- No file outside `may_edit` is touched; the diff stays under `.claude/skills/manage/`.
- No other text still describes test 3 as "what gets built next". I searched the skill for that phrase and for "changes direction".
- `MANAGER_COMMIT` does not need "manage: run report", because no `main-folder` check runs after step 9's commit.
- Times in the run headings are zero-padded (`tasks/RUNS.md:3`), so the name the reply is saved under matches the run's key.
- Each run-start line passes report-form when put in its template item (`test_report_form.py:141-163`).

**Commands:** each runs from the root of the task's worktree, with what it tests and the line it matches.
- `uv run --with pytest pytest -q .claude/skills/manage/tests/test_report_form.py`: tests (1) to (6).
  - (1) `test_report_form.py:246-253`, matching `SKILL.md:140-144`
  - (2) `test_report_form.py:47-127` and `:256-266`
  - (3) `test_report_form.py:168-175`, `:269-306` and `:314-329`
  - (4) `test_report_form.py:185-241`
  - (5) `test_report_form.py:307-311`, matching `manage.md:570`
- `uv run --with pytest pytest -q ".claude/skills/manage/tests/test_skill_text.py::test_skill_states_the_three_tests_under_their_own_heading"`: tests (1), that tests 1 and 2 are kept word for word and test 3 is narrowed. It matches `test_skill_text.py:397-411` against `SKILL.md:138-141`.
- `python3 .claude/skills/manage/scripts/checks.py report-form tasks/RUNS.md`: tests (2), exit 0 for a run with no item. The newest run `tasks/RUNS.md:3` has `### Needs you` / `- none.` at `tasks/RUNS.md:34-35`, and the message comes from `checks.py:888`.
- `python3 .claude/skills/manage/scripts/checks.py report-form tasks/no-such-runs.md; test $? -eq 2`: tests (2), exit 2 when the file cannot be read (`checks.py:1548-1550`).
- `grep -nx '## (e) What reaches the owner' .claude/skills/manage/agents/advisor.md`: tests (3), that the job exists (`advisor.md:75`).
- `grep -nF "Needs you as it stands after the advisor's rulings" .claude/skills/manage/commands/manage.md`: tests (5) (`manage.md:570`).
- `uv run --with pytest pytest -q .claude/skills/manage/tests`: tests (7), all manager tests. It runs `test_report_form.py` and `test_skill_text.py` among the rest.
- `python3 .claude/skills/manage/scripts/tasks.py lint`: tests (7), lint (`.claude/skills/manage/verify.txt:5`).
- `uv run --with pytest pytest -q .claude/skills/skill-iterate/tests`: tests (7), `.claude/skills/skill-iterate/verify.txt:4`.
- `uv run --with pytest pytest -q .claude/skills/agent-spec/tests`: tests (7), `.claude/skills/agent-spec/verify.txt:4`.
- `uv run python .claude/skills/agent-spec/scripts/check.py .claude/skills/agent-spec/examples/cafe/spec`: tests (7), `.claude/skills/agent-spec/verify.txt:5`.
- `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python generate_features.py --check`: tests (7), `.claude/skills/agent-spec-to-pytest-bdd/verify.txt:4`.
- `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run pytest -q`: tests (7), `.claude/skills/agent-spec-to-pytest-bdd/verify.txt:5`.
- `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python variant_results.py --check`: tests (7), `.claude/skills/agent-spec-to-pytest-bdd/verify.txt:6`.
