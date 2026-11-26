VERDICT: PASS

All paths below are under /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-2/task-081/.

**Parts:** every line of `done_means` is mine. None was given to another verifier.
- (1) Holds. `.claude/skills/manage/SKILL.md:140-141` states test 3 as the notes word it. `SKILL.md:143-144` says a problem a new task would fix is a Proposed task and not a question for the owner. Tests 1 and 2 at `SKILL.md:138-139` are unchanged; `tests/test_skill_text.py:397-398` checks them word for word, and that check is not changed.
- (2) Holds.
  - The template at `commands/manage.md:494-540` gives the four parts as sub-bullets to every item except the Proposed task.
  - `commands/manage.md:553-562` lists the four parts and says "An item never asks him only to read a file".
  - `checks.py report-form` exits as the line requires:
    - exit 1 naming each item that lacks a part or whose Recommended holds " or ": `scripts/checks.py` `item_faults` / `report_form` (about lines 842-879);
    - exit 0, including for a run with no item;
    - exit 2 when it cannot read the file or a run in it: `scripts/checks.py:1545-1550`.
  - It reads only the newest run, through `needs_you_items` (about lines 811-838).
- (3) Holds.
  - `agents/advisor.md` has job (e), "## (e) What reaches the owner" (about lines 75-93). It carries the three rulings, the items it never rules SETTLE on, and the reply's first lines (`RULINGS: <k>`, `JOB: e`) in Return (about lines 108-112).
  - `commands/manage.md:431-455`:
    - it dispatches the advisor before the report is written, and none with an empty list;
    - it applies REACHES HIM, SETTLE and TASK, and when rule 2 does not allow a TASK, the item goes under Decided for you as not taken up;
    - it saves the reply as `tasks/advice/run-<date>-<time>.md` and commits it with the report.
  - `checks.py advice` and `checks.py miss` ignore that file because `saved_replies` globs `{id:03d}-*.md` (`scripts/checks.py:705`). The test at `tests/test_report_form.py:168-175` covers it, including task id 2026.
- (4) Holds.
  - The hook's new branch is at `scripts/checks.py:1455-1467`, with `report_commit_fails` at about lines 1327-1343. It refuses when report-form fails, or when the newest run has a four-part item and the commit does not name an existing reply of this run. Its message names which of the two.
  - Other commands behave as before. `report_commit` returns None unless a `git commit` names tasks/RUNS.md, so the early return at `checks.py:1401` is unchanged for them. No existing hook test file changed: the only existing test file the diff changes is test_skill_text.py, and not in its hook tests.
  - What to do on a first and a second refusal: `commands/manage.md:457-463`.
- (5) Holds. `commands/manage.md:569-572` says "Needs you as it stands after the advisor's rulings".
- (6) Holds. Each case the line asks for has a test in `tests/test_report_form.py`:

| Case | Lines |
|---|---|
| A complete item | 47 |
| An item lacking each part in turn | 53-60 |
| A two-answer Recommended | 77-81 |
| A Proposed task shown by its summary | 84-88 |
| A run with no item | 97-101 |
| Hook refuses a malformed item | 185-194 |
| Hook refuses an item with no saved ruling | 197-205 |
| Hook allows a report with both | 208-212 |
| Step 9 names job (e) before the report is written | 269-274 |

- (7) Holds. In the brief's `checks.py verify` output, `pytest -q .claude/skills/manage/tests` exits 0 (617 passed) and `tasks.py lint` exits 0. The only skill folder the diff touches is manage.

Protected paths: the diff touches only `.claude/skills/manage/`, which `may_edit` names. It adds nothing under `tasks/advice/`.

**Earlier problems:** none. This is not a retry.

**Changed tests:** `.claude/skills/manage/tests/test_skill_text.py`. All three changed assertions are right.
- Lines 273-275, the worktree item: right. The old line expected `Recommended: <remove or keep, ...>`, two answers joined by "or", which the task now forbids. The new assertion checks the same item in its Question/Recommended form, with one answer.
- Lines 399-400, test 3 in THREE_TESTS: right. It now holds the narrowed wording that `done_means` (1) requires. Tests 1 and 2 are unchanged.
- Lines 488-491, the Needs you items: right, and not weaker. Every item other than the Proposed task must still name a test, now as a `  - Test <n>:` sub-bullet, and there must still be 6 or more. The Proposed task must now name no test, which follows from (1): a problem a new task would fix is not test 3.

**Problems:**
- minor: `commands/manage.md:547-548` still says every Needs you item comes "each with the test named", and `SKILL.md:134-135` says an item "reaches him named with the test it passes". This change took the test off the Proposed task in the template (`manage.md:486`), so a Proposed task under Needs you now names none. The rule and the template disagree, and a reader of the rule could put "Test 3" back on a Proposed task. That is the misuse test 3's narrowing was meant to stop.
- minor: `scripts/checks.py:148`. The comment on ADVICE_DIR still says `<id>-<n>.md, one per advisor reply`. This change adds `run-<date>-<time>.md` files to that folder, so the comment is now stale.
- minor: `commands/manage.md:463`. "Then `checks.py run-end`" comes right after the second-refusal sentences. It can be read as running only on that path, when it is meant to follow the commit on every path. The order matters now that the commit has to happen while the run is still active.
- minor: `scripts/checks.py:1316-1343`. The hook judges any `git commit` that names tasks/RUNS.md against the main folder's RUNS.md, including one from a task worktree, where a builder that edits RUNS.md would be refused. No open task edits RUNS.md today: 032 is Done, 064 is Dropped, 047 is Backlog and only mentions the file.
- minor: `scripts/checks.py:1455`. The report check is an `elif` after the merge check, so a single command that both merges a task branch and commits the report skips the report check. The text-only check that the docs describe has this gap; nothing in step 9 issues such a command.

**Commands:**
- `uv run --with pytest pytest -q .claude/skills/manage/tests/test_skill_text.py::test_skill_states_the_three_tests_under_their_own_heading .claude/skills/manage/tests/test_report_form.py::test_skill_narrows_test_3_and_sends_a_new_task_to_a_proposed_task`. Tests (1). It matches `.claude/skills/manage/SKILL.md:138-144`, read through `step()`, which folds whitespace (`tests/test_skill_text.py:14-21`).
- `uv run --with pytest pytest -q .claude/skills/manage/tests/test_report_form.py`. Tests (2) to (6):
  - (2) and (3): the report-form tests and template checks (lines 47-160), checked against the template at `.claude/skills/manage/commands/manage.md:494-540` and the item form at `:553-562`;
  - (3): advisor job (e) at `.claude/skills/manage/agents/advisor.md:75-93`;
  - (3): step 9 at `commands/manage.md:431-463`;
  - (3): advice and miss ignoring the reply, against `scripts/checks.py:705`;
  - (4): the hook at `scripts/checks.py:1455-1467`;
  - (5): the closing message at `commands/manage.md:569-572`.
- `! git diff --name-only dfffa656d2dbf98d95ad9d11421e7691823bd3db...HEAD -- .claude/skills/manage/tests | grep -vxE '\.claude/skills/manage/tests/(test_report_form|test_skill_text)\.py'`. Tests (4), "no assertion about another command in the existing hook tests changes". On the branch, the diff lists only `tests/test_report_form.py` (new) and `tests/test_skill_text.py`, whose changes are at lines 273-275, 399-400 and 488-491, none of them in a hook test.
- `uv run --with pytest pytest -q .claude/skills/manage/tests`. Tests (7), all manager tests. It runs every file under `.claude/skills/manage/tests/`, and exited 0 (617 passed) in the brief's verify output.
- `python3 .claude/skills/manage/scripts/tasks.py lint`. Tests (7), lint passing. It reads `tasks/*.json` (`scripts/tasks.py:89`) and exited 0 in the brief's verify output.
