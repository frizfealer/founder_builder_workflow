RULINGS: 9
JOB: e
1. REACHES HIM
2. TASK
3. SETTLE: draft no task and ask nothing; task 83 (Done) already made the skill's two passages agree
4. SETTLE: the manager saves the builder's text unchanged on the task branch when the Write tool refuses, as it did in task 53
5. SETTLE: leave the finding in tasks/reviews/051-2.md, with no task
6. SETTLE: keep the workaround, command text that mentions git merge goes in a file
7. SETTLE: no action; merge_check_fails now catches every exception
8. SETTLE: leave the findings in the three files, with no task
9. SETTLE: no action; record it as a status line, not a question

The repo's state today changed three rulings from what the item as written would get: 2 (as written REACHES HIM), 3 (as written TASK) and 7 (as written TASK at most). Each is flagged below.

All paths are under `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/`. I opened none of the excluded files.

**Why:**

1. **Test 3 holds, for the reason given: the question is whether `DECISIONS.md` gains an entry, and only the owner changes that file.**
   - `DECISIONS.md` says of itself "Changing this file is a human decision", and test 3 names it outright (`.claude/skills/manage/SKILL.md:140-141`).
   - The gap is still open. The cap's reason is written only at `.claude/skills/manage/SKILL.md:414-418`; `.claude/settings.json:4` holds the bare value; `DECISIONS.md` as quoted says nothing about nesting.
   - `tasks/reviews/084-2.md:16,25` says the gap cannot be closed within task 84's `may_edit`, and `tasks/084.json:69-73` logs the same.
   - The manager cannot settle it either way: yes writes to his file, and no decides what his direction file leaves out.

2. **Today no test holds for a question; what remains is work for a task, and that task exists: 85, Proposed, which reaches him by its summary.**
   - The 10 findings are the input of `tasks/085.json:4-6`. The manager drafts nothing new and shows task 85.
   - Each fact the item says only he can confirm is already in the repo as his answer:
     - cancel idempotency: `eval/agent-spec/review-packet.md:82`, and claim C-12, "owner's words" (`eval/agent-spec/results/ans-1/spec-final/claims.md:30`);
     - a timed-out cancel taking effect later: packet Round 4 row 8 (`review-packet.md:100`), and C-14 (`claims.md:32`);
     - refund-call outcomes: C-17, C-18, C-19 and C-61, all "owner's words" (`claims.md:35-37,79`);
     - F8: row 11 (`review-packet.md:103`);
     - F10: row 13, added 2026-11-22 (`review-packet.md:105`).
   - `tasks/085.json:6` says of rows 11 to 13: "They are his answers; do not ask him again."
   - One named category has a residue: C-60 is "spec only" (`claims.md:78`). It reaches him through the claims table he reads, which task 85 carries.
   - The item also only asks him to read a file, which step 9 no longer allows (`.claude/skills/manage/commands/manage.md:567-568`).
   - **Changed by the repo moving on:** as written on 2026-11-21, test 1 held for F10. No claim said what a refund call does for an order that is not cancelled (`eval/agent-spec-to-pytest-bdd/blind-1/spec_findings.json:145-157`), and he answered it afterwards.

3. **No test holds, and the problem no longer exists.**
   - The skill's opening now says "It does write judge cases ... and does not run them" and points to `checkers.md` (`.claude/skills/agent-spec-to-pytest-bdd/SKILL.md:14`).
   - That is line (2) of `tasks/083.json:19`, and task 83 is Done (`tasks/083.json:38`).
   - **Changed by the repo moving on:** as written the item is TASK. "Recommended: a task" for a text problem is what `.claude/skills/manage/SKILL.md:143-144` says is a Proposed task and not test 3. Task 83 was that task; a TASK ruling today would draft a duplicate.

4. **No test holds; it is a choice between two workarounds, and the manager settles it.**
   - Test 3 as narrowed covers the outcome or scope of a Ready or Done task, or `DECISIONS.md` (`.claude/skills/manage/SKILL.md:140-141`). A tool refusing a file name changes neither.
   - The manager saving the builder's text unchanged is the cheapest to undo. It was already taken and logged once, with what would change it (`tasks/053.json:53-57`).
   - The other option, renaming the file in `done_means`, touches an owner's field once a task is Ready. The manager can still pick other names in its own drafts before Ready.

5. **No test holds; it is information, not a choice.**
   - The plain `assert` is still there (`.claude/skills/agent-spec-to-pytest-bdd/examples/cafe/variant_results.py:116`).
   - The review calls it minor: `-O` is not a default and no variant reaches the branch (`tasks/reviews/051-2.md:17`).
   - Rule 3 says what stays open after the fix pass stays in the review file and creates no task (`.claude/skills/manage/SKILL.md:69-73`).

6. **No test holds; it is a known over-refusal with a working workaround.**
   - The skill documents that the hook refuses any `git merge` whose text holds `$` or a backtick (`.claude/skills/manage/SKILL.md:321-326`).
   - It also says the hook over-refuses text that only quotes a command, and to put such text in a file (`.claude/skills/manage/SKILL.md:346-351`).
   - Nothing here is a product fact, hard to undo, or a change to a task or `DECISIONS.md`.

7. **No test holds, and the hole is closed.**
   - `merge_check_fails` now wraps each check in `except Exception`, with the comment "a check that cannot run has not passed: refuse, never let the merge through" (`.claude/skills/manage/scripts/checks.py:1308-1314`).
   - **Changed by the repo moving on:** as written (`tasks/reviews/066-1.md:67`) it was a gap in the merge gate that a task would fix. It was never a question for the owner.

8. **No test holds for any of the findings.**
   - Every one is a minor on lines the tasks themselves added (`tasks/reviews/050-1.md:56-64`, `tasks/reviews/066-1.md:64-72`) or a non-blocking suggestion (`tasks/advice/050-1.md:23`).
   - Rule 3 keeps them in the review file with no task (`.claude/skills/manage/SKILL.md:69-73`).
   - The one marked "the owner should know" (`tasks/reviews/050-1.md:57`: `judge_test.py` could not read `judge_cases_b.json`) has since been met. `judge_test.py` now takes `--cases` (`tasks/reviews/051-2.md:13,25`).
   - The `merge_check_fails` minor is fixed, as in item 7.

9. **No test holds; it is a status note with nothing to decide.**
   - Task 60 was dropped on 2026-11-17 on the owner's own instruction, its points going into task 37's `for_retry` (`tasks/060.json:6,22`).
   - Task 37 is Done (`tasks/037.json:24`).

**Would change:**

1. SETTLE (leave it) if `DECISIONS.md` already held the cap, or if the owner had said such notes belong in a repo `CLAUDE.md`; then it would be a TASK whose `may_edit` he sets.
2. REACHES HIM if a named fact turned out to have no answer of his in the packet or the claims table; that question would then go to him alone, in the four parts. SETTLE (no action) if task 85 were Done or Dropped.
3. TASK if the opening and `references/checkers.md` disagreed again.
4. TASK if the refusal recurs and the owner wants every file of a task branch written by a builder (`tasks/053.json:56`); the task would write the step into `commands/manage.md`, if rule 2 allows it.
5. TASK if a variant reached that branch, or the script were ever run with `-O`.
6. TASK if the hook refused a command that no file or `-F` form can carry.
7. TASK if the bare `except Exception` were narrowed again.
8. REACHES HIM for a single finding that named a product fact, a deletion, or a change to a Done task's outcome; I found none.
9. REACHES HIM if a point of task 60 were found not fixed on the merged task 37; that would be a change to a Done task's outcome (test 3).
