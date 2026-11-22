RULINGS: 9
JOB: e
1. REACHES HIM
2. SETTLE: put no question to him; the findings and the claims are already in the Harbor Goods spec with his answers as their source
3. SETTLE: draft no task; task 83 (Done) already made the two passages agree
4. SETTLE: the manager saves the builder's text unchanged when the Write tool refuses a report-named file
5. SETTLE: leave the finding in tasks/reviews/051-2.md, with no task
6. SETTLE: keep putting such command text in a file; change nothing
7. SETTLE: draft no task; the catch is already widened in checks.py
8. SETTLE: leave the findings in the review and advice files, with no task
9. SETTLE: leave task 060 Dropped; no action

All paths below are under `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088/`. I opened none of the forbidden files. One grep over `tasks/0*.json` returned two matched phrases from `tasks/081.json` line 5 ("Write tool", "named like a report"); I did not open the file and no ruling rests on it.

- **Why:**
  1. **`permission` holds: it changes `DECISIONS.md`.**
     - Today's `permission` names "change `DECISIONS.md`" (`.claude/skills/manage/SKILL.md:143-146`), the file says "Changing this file is a human decision", and it is a protected path (`.claude/skills/manage/protected-paths.txt:9`). The item's old "test 3" is inside that reason, for the why it gives.
     - The finding still stands. The cap's reason is written only at `.claude/skills/manage/SKILL.md:420-424` and `.claude/skills/manage/agents/builder.md:69`; `DECISIONS.md` says nothing on nesting, and the repo has no other top-level note.
     - `tasks/084.json:69-72` records that the builder rejected `DECISIONS.md` as outside `may_edit`, and `tasks/reviews/084-2.md:16,25` says the gap cannot be closed within it.
     - The cap itself is the owner's own instruction (`tasks/084.json:6`, notes part (c)), so the question is only whether his direction file records it. The manager cannot take the yes.
  2. **No reason holds: the repo already holds every answer the item says only he has.** The repo has moved on, and that changes the ruling from what the item claimed.
     - Task 85 (Done) put all 10 findings through agent-spec's update mode, with F8 settled by row 11 and F10 by row 13 (`tasks/085.json:6,20`; `eval/agent-spec/review-packet.md:103-105`).
     - The listed claims carry the owner's words as their source in `examples/order_support_agent/spec/claims.md`:
       - cancel idempotency: C-12, line 30;
       - a timed-out cancel taking effect later: C-14, line 32;
       - refund-call outcomes: C-17 to C-19 and C-61, lines 35-37 and 79;
       - follow-up outcomes: C-62 and C-71, lines 80 and 89;
       - F10: C-76, line 94.
     - His replies are in `eval/agent-spec/review-packet.md:46,49,82,84,100,101`.
     - C-60 (`claims.md:78`) is still marked "spec only", but its statuses are his reply at `review-packet.md:46`, and the claims table is where he reads sources (`DECISIONS.md`, What the owner reads).
     - As written, the item also only asks him to read a file, which step 9 no longer allows (`.claude/skills/manage/commands/manage.md:568-570`).
  3. **No reason holds; as written this was a TASK, not a change of direction, and the task has since been done.**
     - Task 83 is Done, and its `done_means` (2) is this exact fix (`tasks/083.json:6,19,38`).
     - `.claude/skills/agent-spec-to-pytest-bdd/SKILL.md:14` now says the skill "does write judge cases ... and does not run them", pointing at `references/checkers.md`.
     - A `TASK` ruling today would draft a duplicate.
  4. **No reason holds: it is a choice between two working habits of the manager, and nothing is hard to undo.**
     - The manager already took the cheaper option for task 53 and logged it: it saved `blind-1/report.md` unchanged from the builder's reply (`tasks/053.json:53-56`).
     - Saving the text changes no field and no skill file. Renaming files in `done_means` would touch an owner's field on any Ready task (`SKILL.md:45-47`).
     - Nothing in `.claude/skills/manage/agents/builder.md` (lines 29, 66) covers the case today.
  5. **No reason holds: an open minor stays in the review file by rule.**
     - Rule 3 says what is still open after the one fix pass "stays in the review file and creates no task" (`SKILL.md:69-73`).
     - The assert is still at `.claude/skills/agent-spec-to-pytest-bdd/examples/cafe/variant_results.py:116-117`.
     - The review says `-O` is not a default and no variant reaches that branch (`tasks/reviews/051-2.md:17`).
  6. **No reason holds: it is a notice with a workaround in use, and it asks him nothing.**
     - The skill text now states the behaviour: the hook refuses "any `git merge` whose text holds `$` or a backtick" (`SKILL.md:327-332`), and it over-refuses text that only quotes a command (`SKILL.md:352-357`).
     - It also says to write such text to a file (`SKILL.md:356-360`).
  7. **No reason holds, and the problem is gone.** The repo has moved on.
     - `merge_check_fails` now catches `Exception` and refuses: "a check that cannot run has not passed: refuse, never let the merge through" (`.claude/skills/manage/scripts/checks.py:1311-1317`).
     - As written it was an open minor (`tasks/reviews/066-1.md:67`), which rule 3 left in the review file.
  8. **No reason holds: rule 3 keeps open minors in the review files.**
     - I read the minors of `tasks/reviews/050-1.md:56-64` and `tasks/reviews/066-1.md:64-72`, and `tasks/advice/050-1.md:23-29`.
     - None needs a fact only he has, money, a deletion or a protected path changed now; they concern wording, test strength and cases no scenario reaches.
     - The one "the owner should know" (`050-1.md:57`, the cases file `judge_test.py` did not read) was closed by task 51 (`tasks/reviews/051-2.md:13`, finding 6).
  9. **No reason holds: it is a record of something already done on his instruction.**
     - Task 060 is Dropped "on the owner's instruction", because its points went into task 037's `for_retry` (`tasks/060.json:6,22`).
     - Task 037 is Done, with "every item in it is fixed on task/037-2" (`tasks/037.json:24,119`).

- **Would change:**
  - 1: `SETTLE` (leave the note in the manage skill) if the owner has said `DECISIONS.md` holds only workflow and skill boundaries and no tool settings. `TASK` if an unprotected repo-wide note that skill authors read existed to hold the reason.
  - 2: `REACHES HIM` as `owner-fact` if a system claim in `claims.md` had source "nobody", or "spec only" with no reply of his in the packet. It would then go as one yes-or-no question per claim, not as a pointer to `report.md`.
  - 3: `TASK` if `SKILL.md:14` and `references/checkers.md` disagreed again.
  - 4: `TASK` (a rule in the manage skill) if the refusal costs a retry or a park again. `REACHES HIM` only if avoiding it needs a Ready task's `done_means` changed.
  - 5 and 8: nothing short of a minor turning out to block a later task, which is then that task's finding.
  - 6: `TASK` if the refusal blocks a command that cannot be moved into a file.
  - 7: `TASK` if `checks.py:1314` were narrowed again.
  - 9: nothing, unless a point of task 060 is found unfixed on the working branch, which is then a new finding.
