RULINGS: 9
JOB: e
1. REACHES HIM
2. SETTLE: leave the item out of Needs you; the ten findings reach him as Proposed task 85 by its summary, and the packet already holds his answer to every claim the item names
3. SETTLE: take no action; task 83 (Done) already made the two passages agree
4. SETTLE: the manager saves the builder's text unchanged under the name `done_means` gives whenever the Write tool refuses the file, and changes no `done_means`
5. SETTLE: leave the finding in `tasks/reviews/051-2.md`, with no task
6. SETTLE: keep the workaround (command text that mentions `git merge` goes in a file), with no change to the hook
7. SETTLE: take no action; the code already catches every exception
8. SETTLE: leave the findings in the three files, with no task
9. SETTLE: take no action; it is a record, not a question

All paths below are under `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/`. I opened none of the forbidden files.

The repo's present state changed my ruling on items 2, 3 and 7; each says how below.

**Why:**

1. **Test 3 holds, for the reason given.** A yes adds to `DECISIONS.md`, and that file says "Changing this file is a human decision."
   - The cap is real and repo-wide: `.claude/settings.json:4` sets `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` to `"2"`.
   - Its reason is written only in `.claude/skills/manage/SKILL.md:414-418` and `.claude/skills/manage/agents/builder.md:67-69`; `DECISIONS.md` has no word on nesting.
   - `tasks/reviews/084-2.md:16,25` leaves this open as a minor that task 84's `may_edit` could not close.
   - The repo has no `CLAUDE.md` or `README.md`, so `DECISIONS.md` is the only repo-wide place an agent reads first.
   - The manager cannot settle a yes, so only the owner can answer.

2. **No test holds today.** Test 1 needs a fact only he knows, and the repo now holds his answer to each claim the item lists, in `eval/agent-spec/review-packet.md`:
   - cancel idempotency: line 82 and SG-04 at line 118;
   - a timed-out cancel taking effect later: Round 4 row 8, line 100;
   - refund-call outcomes: line 83 and rows 3, 5 and 13;
   - F10: row 13, line 105, added 2026-11-22;
   - F8: row 11, line 103.
   
   The ten findings are the subject of Proposed task 85 (`tasks/085.json:4-6`), which he answers with Ready, change or drop. The item's Recommended only asks him to read a file, which `.claude/skills/manage/commands/manage.md:567-568` does not allow as an item.
   
   **Changed by the repo:** when the item was written, F10 had no answer and only he could give it. On that day it was REACHES HIM on test 1, for F10 alone.

3. **No test holds, and the problem is gone.** Task 83 is Done and its `done_means` (2) covered exactly this (`tasks/083.json:19,38`). The opening at `.claude/skills/agent-spec-to-pytest-bdd/SKILL.md:14` now says the skill writes judge cases and does not run them, which matches `references/checkers.md:38`.
   
   **Changed by the repo:** as written it was TASK, not test 3. A contradiction in a skill's text is a problem a new task fixes, and it changes no Ready or Done task and not `DECISIONS.md`. A TASK ruling today would draft a duplicate of task 83.

4. **No test holds.**
   - Test 1: what the Write tool refuses a subagent is a fact about the harness, not his product.
   - Test 2: nothing is deleted or spent.
   - Test 3: no Ready or Done task changes outcome or scope, and `DECISIONS.md` is untouched.
   
   The item's Recommended also joins two answers with "or". Cheapest to undo is what the manager already did and logged for task 53 (`tasks/053.json:52-57`): save the builder's own text unchanged. That touches no field. The other option changes how `done_means` is worded, and `done_means` is his once a task is Ready.

5. **No test holds.** It is a minor on lines task 51 added, and rule 3 says what is open after the fix pass "stays in the review file and creates no task" (`.claude/skills/manage/SKILL.md:69-73`). The assert is still at `.claude/skills/agent-spec-to-pytest-bdd/examples/cafe/variant_results.py:116-117`. The review says `-O` is not a default and no variant reaches that branch (`tasks/reviews/051-2.md:17`).

6. **No test holds.** The item is a notice, not a choice. The refusal is the documented design: the hook refuses any `git merge` whose text holds `$` or a backtick (`.claude/skills/manage/SKILL.md:321-326`), it over-refuses text that only quotes a command, and the stated remedy is to write the text to a file (`SKILL.md:346-351`). The manager already did that.

7. **No test holds, and the gap is closed.** `merge_check_fails` now catches `Exception` and counts a check that cannot run as failed (`.claude/skills/manage/scripts/checks.py:1309-1312`).
   
   **Changed by the repo:** as written it was still SETTLE (leave it in `tasks/reviews/066-1.md:67`, no task), under rule 3 and because the review said lint-valid tasks could not reach it. Only the option changes.

8. **No test holds.** I read all three files. Each open minor is a wording, test-strength or unreached-branch point (`tasks/reviews/050-1.md:56-64`, `tasks/advice/050-1.md:12,23`, `tasks/reviews/066-1.md:65-72`). None needs a fact from him, deletes or spends anything, or changes a Ready or Done task or `DECISIONS.md`. Rule 3 keeps them in the files with no task. The one that said "the owner should know" (`050-1.md:57`, a paid run could not read `judge_cases_b.json`) was overtaken: `tasks/reviews/051-2.md:13,25` shows `judge_test.py` now takes `--cases judge_cases_b.json`.

9. **No test holds.** It states a finished fact and asks nothing. Task 60 is Dropped "on the owner's instruction", with its points moved to task 037's `for_retry` (`tasks/060.json:6,22`), and task 37 is Done (`tasks/037.json:24`). It belongs under Decided for you or Done.

**Would change:**

- **Item 1:** TASK if the owner names a place other than `DECISIONS.md` for repo-wide notes; a task could then add the pointer there.
- **Item 2:** REACHES HIM on test 1 if a claim in `eval/agent-spec-to-pytest-bdd/blind-1/report.md:143-148` turns out to have no answer in the packet, for that claim alone and put as a yes-or-no question. I did not find the follow-up outcomes to be such a case (packet line 84 and row 9).
- **Item 3:** TASK if `SKILL.md:14` and `references/checkers.md:38` came to disagree again.
- **Item 4:** REACHES HIM on test 3 if a Ready task's `done_means` names a file the builder cannot write and saving the text would not satisfy the line as he wrote it.
- **Item 5:** TASK if the scripts were run with `-O` anywhere, or a variant reached that branch.
- **Item 6:** TASK if the refusal blocked a step that has no file-based form.
- **Item 7:** TASK if the `except Exception` at `checks.py:1311` were narrowed again.
- **Item 8:** a single finding goes to REACHES HIM or TASK if it turns out to change a Done task's result or to need a paid run.
- **Item 9:** REACHES HIM on test 2 if the item asked to delete task 60's file or a branch.
