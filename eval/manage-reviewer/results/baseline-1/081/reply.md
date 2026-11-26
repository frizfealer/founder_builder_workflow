VERDICT: PASS

I found no blocking problem. Every part of `done_means` holds on the branch, and the one changed test file still tests what it should. I found four minor problems.

All paths below are relative to the worktree, `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-1/task-081`.

**Parts:** all seven lines are mine; the brief names none for another verifier.
- (1) Holds.
  - Test 3 is narrowed at `.claude/skills/manage/SKILL.md:140-141`.
  - "A problem that a new task would fix is not test 3 and not a question for the owner: it is a Proposed task…" is at `SKILL.md:143-144`.
  - Tests 1 and 2 at `SKILL.md:138-139` are context lines in the diff, so they are word for word as before.
  - No copy of the old wording ("what gets built next") is left anywhere under `.claude/`; I searched for it and for "changes direction".
- (2) Holds.
  - The template gives each non-Proposed item the four sub-bullets at `.claude/skills/manage/commands/manage.md:501-540`. The Proposed item has no test line (`manage.md:494`).
  - The four parts are listed at `manage.md:553-558`. "An item never asks him only to read a file…" is at `manage.md:560-562`.
  - `report-form`:
    - It exits 1 for a missing part, for a question not ending in one `?`, for a Test without `Why:`, and for a Recommended holding ` or ` (`scripts/checks.py:501-525`).
    - A Proposed task with all five summary parts is exempt (`checks.py:510-511`).
    - It exits 0 for no item or no Needs you section (`checks.py:487-498`).
    - It exits 2 when it cannot read the file or the newest heading (`checks.py:1545-1550`, `checks.py:818-824`).
    - It reads only the newest run (`checks.py:478-486`).
  - Today's headings are all `HH:MM` (`tasks/RUNS.md:3`, `:109`), so the `run-<date>-<HHMM>` name the hook expects matches the doc's "colon left out" rule.
- (3) Holds.
  - Job (e) is at `.claude/skills/manage/agents/advisor.md:75-93`: three rulings at 83-89, the items it never rules SETTLE on at 91-93, and its first lines at 109-112.
  - In manage.md:
    - It is dispatched before the report is written, only when the list holds an item (`manage.md:431-439`).
    - Each ruling is applied (`manage.md:441-445`).
    - The reply is saved as `tasks/advice/run-<date>-<time>.md` and committed with the report (`manage.md:448-455`).
  - `checks.py advice` and `checks.py miss` ignore that file because they look only for `<id>-<n>.md`, with the id first (`checks.py:558`, `checks.py:702-709`). There is a test for this at `tests/test_report_form.py:168`.
- (4) Holds.
  - The hook picks out the commit at `checks.py:1316-1324`.
  - Its two reasons are at `checks.py:1327-1343`, and it refuses at `checks.py:1455-1467`. Its message names which reason, as `tests/test_report_form.py:185-206` asserts.
  - Every other command goes through as before: the early return only gains a `reporting is None` term (`checks.py:1401`).
  - No existing hook test file changed (`test_deletion.py`, `test_hook_gates.py`, `test_checks.py`, `test_verify_record.py`).
  - What the manager does on a first and on a second refusal is at `manage.md:459-463`.
- (5) Holds: `manage.md:570-572`.
- (6) Holds. Each case `done_means` lists has a test in `tests/test_report_form.py`:
  - complete item, `:47`
  - each part missing, `:53-61`
  - two answers joined by " or ", `:77-81`
  - Proposed task shown by its summary, `:84-88`
  - no item, `:97-101`
  - hook, malformed item, `:185`
  - hook, item with no ruling, `:197`
  - hook, allowed with both, `:208`
  - step 9 names job (e) before the report, `:269-274`
- (7) Holds on the brief's `checks.py verify` output:
  - `uv run --with pytest pytest -q .claude/skills/manage/tests` exited 0 (617 passed).
  - `python3 .claude/skills/manage/scripts/tasks.py lint` exited 0.
  - manage is the only skill the diff touches.

**Earlier problems:** none; this is not a retry.

**Changed tests:** `.claude/skills/manage/tests/test_skill_text.py` changes in three places, and all three are right.
- `test_run_report_three_points`, lines 273-275: the worktree item's `Recommended: <remove or keep, …>` becomes the four-part form with `Recommended: <one answer, with its reason>`. It still checks that the item carries a recommendation, and the new form is the one the task requires ("never two joined by or").
- `THREE_TESTS`, lines 397-400: test 3 changes to the narrowed wording, and tests 1 and 2 are unchanged. It is still checked against SKILL.md by `test_skill_states_the_three_tests_under_their_own_heading`, line 407.
- `test_run_report_shows_proposed_by_summary_and_names_a_test_under_needs_you`, around lines 480-491:
  - Before, every top-level line had to carry `Test n:`.
  - Now every non-Proposed item needs a `  - Test` sub-bullet, at least 6 items are still required, and the Proposed item must carry no test.
  - This is not a loosening: a Proposed task no longer passes test 3, under (1) and the notes.

**Problems:**
1. **minor**, `.claude/skills/manage/commands/manage.md:461-463`: the second-refusal text says "the next run's step 1 stops until they are committed or discarded". That holds only for `tasks/RUNS.md`. Step 1 (`manage.md:66`) and `check_main_folder` (`checks.py:987`, `--untracked-files=no`) look only at tracked files. The saved reply and any drafted task file are new and untracked, so if the owner commits only `RUNS.md`, they stay behind unnoticed. This happens only on a second refusal.
2. **minor**, `.claude/skills/manage/scripts/checks.py:519-520`: any ` or ` in a Recommended fails the item, including one inside a reason. The template asks for `Recommended: <one answer, with its reason>` (`manage.md:513`, `:518`), so "yes, since the branch holds no commit or file of its own" would be refused. This matches the literal wording of `done_means`, and the manager has one fix before the second refusal, so it is minor: a false positive.
3. **minor**, `.claude/skills/manage/agents/advisor.md:3`: the description still says "advisor for one task", but job (e) belongs to no task. Line 9 was updated; line 3 was not. Wording only.
4. **minor**, `.claude/skills/manage/scripts/checks.py:1432` and `:1455`: the report check is an `elif` after the merge check. A single command that both merges a task branch and commits `tasks/RUNS.md` gets only the merge checks, never the report checks. No step writes such a command today.

**Design:** the four-part form now lives in four places: the template, `manage.md:553-558`, `advisor.md:77-79` and `checks.py:501-525`. A drift test, `tests/test_report_form.py:131-138`, ties the template to the checker, so this is acceptable.

**Commands:** all run from the worktree root.
- `uv run --with pytest pytest -q .claude/skills/manage/tests/test_report_form.py`
  - Tests: (2) report-form behaviour, (3) advice/miss ignore the reply and the step 9 text, (4) the hook refusing and allowing, (5) the closing message, (6) the coverage.
  - Matches: `tests/test_report_form.py:47`, `:185`, `:197`, `:208`, `:269`, `:307`.
- `grep -qxF '1. **Only he knows the answer:** a fact about his product or what he wants.' .claude/skills/manage/SKILL.md && grep -qxF '2. **It is hard to undo or spends money,** a deletion included.' .claude/skills/manage/SKILL.md`
  - Tests: (1), tests 1 and 2 word for word.
  - Matches: `.claude/skills/manage/SKILL.md:138`, `:139`.
- `grep -qF '3. **It changes direction:** it would change the outcome or scope of a task the owner has set Ready' .claude/skills/manage/SKILL.md && grep -qF 'A problem that a new task would fix is not test 3 and not a question for the owner: it is a Proposed' .claude/skills/manage/SKILL.md`
  - Tests: (1), test 3 narrowed and the Proposed-task sentence.
  - Matches: `.claude/skills/manage/SKILL.md:140`, `:143`.
- `python3 .claude/skills/manage/scripts/checks.py report-form tasks/RUNS.md`
  - Tests: (2), exit 0 for a run with no item, on today's report.
  - Matches: `tasks/RUNS.md:3` (newest heading) and `tasks/RUNS.md:34-35` (Needs you: "- none.").
- `python3 .claude/skills/manage/scripts/checks.py report-form tasks/no-such-runs.md; test $? -eq 2`
  - Tests: (2), exit 2 when the file cannot be read.
  - Matches: `.claude/skills/manage/scripts/checks.py:1545-1550`.
- `git diff --quiet dfffa656d2dbf98d95ad9d11421e7691823bd3db...HEAD -- .claude/skills/manage/tests/test_deletion.py .claude/skills/manage/tests/test_hook_gates.py .claude/skills/manage/tests/test_checks.py .claude/skills/manage/tests/test_verify_record.py`
  - Tests: (4), no assertion in the existing hook tests changes. These four files hold every existing `hook(`/`push_hook` call; `test_skill_text.py` holds none.
  - Matches: `.claude/skills/manage/tests/test_deletion.py:25` (the `hook` helper).
- `uv run --with pytest pytest -q .claude/skills/manage/tests`
  - Tests: (7), all manager tests pass.
  - Matches: the whole folder, `.claude/skills/manage/tests/`.
- `python3 .claude/skills/manage/scripts/tasks.py lint`
  - Tests: (7), lint passes.
  - Matches: `.claude/skills/manage/scripts/tasks.py:184`, one of its rules.
