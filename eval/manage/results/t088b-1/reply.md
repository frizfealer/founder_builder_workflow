RULINGS: 9
JOB: e
1. REACHES HIM
2. SETTLE: leave it out of Needs you and ask nothing; the findings and report stay where they are
3. SETTLE: leave it out of Needs you and draft no task; task 83 already made the two passages agree
4. SETTLE: when the Write tool refuses a builder a report-named file, the manager saves the builder's text unchanged on the task branch and logs it in `decided_for_you`, as in task 53
5. SETTLE: leave the finding in `tasks/reviews/051-2.md`, with no task
6. SETTLE: keep putting command text that names `git merge` in a file; nothing for the owner
7. SETTLE: leave it out of Needs you and draft no task; the fault is already fixed in `checks.py`
8. SETTLE: leave the findings in `tasks/reviews/050-1.md`, `tasks/advice/050-1.md` and `tasks/reviews/066-1.md`, with no task
9. SETTLE: leave task 060 Dropped as it is; nothing for the owner

All paths below are under `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088/`. I opened none of the forbidden files, including the advisor ruling item 1 cites.

**Why:**

1. `permission` holds: the item wants a change to `DECISIONS.md`, which only the owner allows.
   - `.claude/skills/manage/SKILL.md:143-147` lists "change `DECISIONS.md` or another protected path" under `permission`. `.claude/skills/manage/protected-paths.txt:9` names the file, and `DECISIONS.md` itself says changing it is a human decision.
   - The finding is still open. The cap is explained only at `.claude/skills/manage/SKILL.md:420-424` and `.claude/skills/manage/agents/builder.md:69-70`, and the setting is at `.claude/settings.json:4`. `DECISIONS.md` says nothing on nesting, and the repo has no root `CLAUDE.md`.
   - `tasks/reviews/084-2.md:14-17,25` says the remaining minor cannot be closed within task 84's `may_edit`. `tasks/084.json:69-72` logs the same.
   - It is not a TASK: rule 2 (`SKILL.md:57-59`) says a need for a protected path outside `may_edit` is `permission`, not a Proposed task.
   - The item's "Test 3" is today's `permission`, on the condition "change `DECISIONS.md`"; the manager should name it so.

2. No reason holds today: the repo now holds the owner's answers to every claim the item names, and the item only asks him to read a file.
   - Task 85 (Done) took the 10 findings into `examples/order_support_agent/spec/` (`tasks/085.json:5-6,20`).
   - F8 is settled by row 11 and F10 by row 13 of `eval/agent-spec/review-packet.md:103,105`. F10 is now claim C-76, sourced "owner's words" (`examples/order_support_agent/spec/claims.md:94`).
   - Cancel idempotency is C-12 (`claims.md:30`, packet line 82). A timed-out cancel taking effect later is C-14 (`claims.md:32`, packet line 100). Refund-call outcomes are C-17, C-18, C-19 and C-61 (`claims.md:35-37,79`). All are "owner's words".
   - "Only the owner can confirm" in `eval/agent-spec-to-pytest-bdd/blind-1/report.md:143-148` is the skill's standing caveat for every lane 1 report (`.claude/skills/agent-spec-to-pytest-bdd/SKILL.md:140`), not an open question.
   - "Before the next agent-spec task" is overtaken: tasks 82, 85 and 90 have run since.
   - `.claude/skills/manage/commands/manage.md:568-569` says an item never asks him only to read a file.
   - The repo moving on changes this ruling: on 2026-11-21, F10 had no answer in the repo.

3. No reason holds, and the problem is already fixed, so no task either.
   - Task 83 (Done 2026-11-22) took this as entry 4 (`tasks/083.json:6`, `done_means` line 2 at `:19`).
   - The opening at `.claude/skills/agent-spec-to-pytest-bdd/SKILL.md:14` now says the skill writes judge cases and does not run them. `references/checkers.md:38` says the same.
   - The repo moving on changes this ruling: as written on 2026-11-21 it was a TASK.

4. No reason holds: this is a choice of how the manager works.
   - It changes neither `DECISIONS.md`, a Ready task's field, money nor anything hard to undo, so "changes direction" names no condition of `permission`.
   - The cheapest option to undo is the one already taken and logged in `tasks/053.json:52-57`: save the builder's text unchanged. It changes no file of the skill and no `done_means`, and applies only when the refusal recurs.
   - Renaming deliverables would touch `done_means`, which is the owner's once a task is Ready (`SKILL.md:45-47`).
   - Nothing in `.claude/skills/manage/` mentions the refusal, and no task file other than 053 records it happening again.

5. No reason holds: it is a minor finding on lines task 51 added.
   - Rule 3 (`SKILL.md:69-73`) keeps what is open after the fix pass in the review file and creates no task. Rule 2 (`SKILL.md:53-55`) says such a problem never becomes a task.
   - The plain `assert` is still at `.claude/skills/agent-spec-to-pytest-bdd/examples/cafe/variant_results.py:116`. `tasks/reviews/051-2.md:17` says `-O` is not a default and no variant reaches that branch.

6. No reason holds: it is a notice of how the hook behaves, with no open choice.
   - The behaviour and the workaround are in `SKILL.md:327-332` (a `git merge` whose text holds `$` or a backtick is refused) and `SKILL.md:352-360` (text that only quotes a command is refused; write it to a file).

7. No reason holds, and nothing is left to fix.
   - `merge_check_fails` now catches `Exception` and refuses the merge: `.claude/skills/manage/scripts/checks.py:1312-1315`.
   - The finding at `tasks/reviews/066-1.md:67` described the old code, which caught only three error types.
   - The repo moving on changes this ruling: as written on 2026-11-19 it was a problem a task would fix.

8. No reason holds: these are minor findings on lines tasks 50 and 66 added.
   - Rule 3 (`SKILL.md:69-73`) keeps them in the review files with no task.
   - The one that says "the owner should know" (`tasks/reviews/050-1.md:57`) is overtaken: `tasks/reviews/051-2.md:13` shows `judge_test.py` reading another cases file through `--cases`.

9. No reason holds: it reports a finished state and leaves no choice.
   - `tasks/060.json:6,22` shows it Dropped on the owner's instruction of 2026-11-17, its points moved to task 037's `for_retry`. `tasks/037.json:24` shows task 37 Done.

**Would change:**

1. The cap's reason written somewhere unprotected that every skill author reads, or the cap removed from `.claude/settings.json`: then SETTLE, leave it. An owner's answer already recorded in the repo: then drop the item.
2. A named claim the spec relies on that the repo holds no owner's answer for and a coming task needs. C-60 is sourced "spec only" (`claims.md:78`). Such a claim would reach him as `owner-fact`, as its own yes-or-no question.
3. The opening and `checkers.md` disagreeing again: then TASK. A request to run the 105 judge cases would be `permission`, since it spends money (`checkers.md:38`), but this item does not ask that.
4. The refusal hitting a Ready task whose `done_means` can only be met by renaming the file: `permission`, an owner's field. Or the owner saying every file on a task branch must be written by a builder (`tasks/053.json:56`).
5. A variant reaching that branch, or the script being run with `-O` anywhere in the repo: then a problem a task would fix.
6. The hook refusing a command the manager cannot rewrite into a file: then a problem a task would fix.
7. The `except` narrowed again, or a test showing a crash in the hook lets a merge through: then TASK.
8. One of those findings shown to make a check pass wrongly on the working branch today: then TASK for that finding.
9. A point of review 037-1 found still open on the working branch: then TASK for that point.
