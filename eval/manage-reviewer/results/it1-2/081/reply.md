VERDICT: FAIL

The branch does almost all of what task 81 asks. One part fails: `checks.py report-form` exits 2 for a run report it read without trouble, where `done_means` (2) says it must exit 0.

**Parts:**
- (1) Holds.
  - SKILL.md:140-141 states test 3 with the notes' condition (the outcome or scope of a task the owner has set Ready or that is Done, or `DECISIONS.md`).
  - SKILL.md:143-144 says a problem a new task would fix is a Proposed task and not a question for the owner.
  - SKILL.md:138-139 keeps tests 1 and 2 as they were. The diff does not touch those lines, and test_skill_text.py:397-411 checks them.
  - The sentence "A task growing past its stated scope is one." is kept from the old text (see minor problem 1).
- (2) Does not hold.
  - The template and step 9 parts are done: commands/manage.md:493-540 and :553-558 give every non-Proposed item the four parts.
  - manage.md:560-562 says an item never asks him only to read a file.
  - Exit 1 is done: checks.py:841-865 and :882-887 name the item and the part it lacks, or a Recommended that holds " or ".
  - The exit codes are not as specified: "0 otherwise, including for a run with no item; exit 2 when it cannot read the file" is not met (blocking problem 1).
- (3) Holds.
  - advisor.md:75-93 has job (e): three rulings, items it never rules SETTLE on (:91-93), and the first lines `RULINGS: <k>` / `JOB: e` (:109-112).
  - manage.md:431-445 dispatches the advisor before the report is written, only with a non-empty list, and applies REACHES HIM, SETTLE and TASK, with Decided for you when rule 2 does not allow the task.
  - manage.md:449-455 saves the reply word for word and commits it with the report.
  - `advice` and `miss` already ignore the file: checks.py:558 and :705 glob `<id:03d>-*.md`. test_report_form.py:168 checks this.
- (4) Holds.
  - checks.py:1316-1343 and :1455-1467 do the refusal, and the message names which reason.
  - No existing hook test file changed (test_checks.py, test_deletion.py, test_hook_gates.py, test_verify_record.py are not in the diff).
  - The first and second refusal are covered at manage.md:457-463.
- (5) Holds: manage.md:570.
- (6) Holds: test_report_form.py:47, 55, 77, 84, 98 (report-form); :185, 197, 208 (hook); :269 (job (e) before the report).
- (7) Holds: per the brief's `checks.py verify` output, `pytest -q .claude/skills/manage/tests` exit 0 (617 passed) and `tasks.py lint` exit 0. The diff touches no other skill folder, so no other skill's verify.txt is affected.
- No line of `done_means` belongs to another verifier.

**Changed tests:** .claude/skills/manage/tests/test_skill_text.py
- :274-275 (worktree item): right. It still checks git's refusal and a recommendation, now with one answer and the four parts, which (2) requires.
- :397-400 `THREE_TESTS`: right. Test 3 now has the narrowed wording (1) requires; tests 1 and 2 are unchanged.
- :488-491: right. It used to require "Test n:" on every line, the Proposed one included. Now it requires a `  - Test n:` sub-bullet on each non-Proposed item and none on the Proposed task, which the notes' "shown by its summary" requires. The `>= 6` count is kept.

**Problems:**
1. **blocking**: checks.py:821-824 and test_report_form.py:118-128.
   - `needs_you_items` raises `ValueError` when the newest `## Run` heading is not `<YYYY-MM-DD> <H:MM>`, or when the file has no run heading. `main` (checks.py:1545-1550) turns that into exit 2, for a file it read without error.
   - `done_means` (2) says exit "0 otherwise, including for a run with no item; exit 2 when it cannot read the file".
   - The builder's own test asserts exit 2 for `report("- none.\n", time="%H:%M")`, which is a run with no item. SKILL.md:308 even widens the documented case to "cannot read the file or a run in it".
   - This input is real: tasks/RUNS.md:371 has `## Run 2026-11-17 %H:%M`.
   - Fix: report-form judges the items under the first `## Run` heading whatever its time. Only the hook, which needs the date and time to name the reply, refuses a commit whose newest heading lacks them while a four-part item exists.
   - A file with no run heading at all can be read either way under (2); say which reading is taken.
2. **minor**: SKILL.md:336-337. The unchanged text says that when a refused command also runs `git commit`, the refusal ends with the single-quote/`-F` hint. The new report-commit refusal is a refused `git commit`, but it returns early without the hint (checks.py:1461-1467, tested at test_report_form.py:194). This change makes the line wrong.
3. **minor**: manage.md:516-518. The worktree run-start item's own line goes in "as it is", and run-start prints `Recommended: commit or discard them, ...` (checks.py:953). So the item shows the owner a two-answer recommendation next to its one-answer `Recommended:` sub-bullet, the either/or the task's motivation names. report-form does not see it because it reads only sub-bullets. (2) still holds, since the item's Recommended part has one answer.
4. **minor**: SKILL.md:141 keeps "A task growing past its stated scope is one." The notes do not have it. Read as any task, a Proposed draft included, it would widen test 3 past "a task the owner has set Ready or that is Done". The natural reading (the task being built, which the owner set Ready) is a case the narrowed test already covers. Dropping it or saying "a Ready task" removes the second reading.
5. **minor**: checks.py:859. ` " or " in recommended` is a substring test. It flags a single answer whose reason contains " or " (for example "no, keep it until task 82 or its retry merges"), and it misses "Or", "either" and "/". It is the check (2) names, so this is only how strong the check is.
6. **pre-existing**: checks.py:953. run-start's own recommendation for a dirty worktree is two answers joined by "or"; the diff leaves it as it was.

**Commands:**
- `uv run --with pytest pytest -q .claude/skills/manage/tests/test_report_form.py .claude/skills/manage/tests/test_skill_text.py`
  - Tests (1)-(6).
  - Matches: test 3 at test_report_form.py:249 against SKILL.md:140-141; tests 1-2 at test_skill_text.py:410-411 against SKILL.md:138-139; job (e) before the report at test_report_form.py:271 against manage.md:433/447.
  - Hook: test_report_form.py:185/197/208 against checks.py:1455-1467.
  - advice/miss: test_report_form.py:168 against checks.py:558/705.
  - Closing message: test_report_form.py:310 against manage.md:570.
- `printf '## Run 2026-11-22 16:12\n\n### Needs you\n- none.\n' | python3 .claude/skills/manage/scripts/checks.py report-form /dev/stdin`
  - Tests (2): exit 0 for a run with no item.
  - Matches checks.py:838 (the none bullet is dropped) and :888 (ok message), and the exit at checks.py:1586.
- `printf '## Run 2026-11-22 %%H:%%M\n\n### Needs you\n- none.\n' | python3 .claude/skills/manage/scripts/checks.py report-form /dev/stdin`
  - Tests (2): "0 otherwise, including for a run with no item", for a readable file whose newest heading has no time.
  - On the branch as it stands it exits 2, through checks.py:821-824 and :1548-1550 (blocking problem 1). It must exit 0 after the fix.
- `git diff --quiet dfffa656d2dbf98d95ad9d11421e7691823bd3db...HEAD -- .claude/skills/manage/tests/test_checks.py .claude/skills/manage/tests/test_deletion.py .claude/skills/manage/tests/test_hook_gates.py .claude/skills/manage/tests/test_verify_record.py`
  - Tests (4): no assertion in the existing hook tests changes.
  - These are the four files outside the new test that call `hook(` or `push_hook`. The diff holds none of them; its only existing test change is test_skill_text.py:270-491.
- `uv run --with pytest pytest -q .claude/skills/manage/tests && python3 .claude/skills/manage/scripts/tasks.py lint`
  - Tests (7). These are the manage skill's verify commands, shown passing in the brief's verify output: 617 passed, "81 task(s), 0 problem(s)".

Files:
- /Users/yeu-chernharn/repos/agentic_course/reviewer-it1/build/review/it1-2/task-081/.claude/skills/manage/scripts/checks.py
- /Users/yeu-chernharn/repos/agentic_course/reviewer-it1/build/review/it1-2/task-081/.claude/skills/manage/tests/test_report_form.py
- /Users/yeu-chernharn/repos/agentic_course/reviewer-it1/build/review/it1-2/task-081/.claude/skills/manage/SKILL.md
- /Users/yeu-chernharn/repos/agentic_course/reviewer-it1/build/review/it1-2/task-081/.claude/skills/manage/commands/manage.md
- /Users/yeu-chernharn/repos/agentic_course/reviewer-it1/build/review/it1-2/task-081/.claude/skills/manage/agents/advisor.md
