RULINGS: 9
JOB: e
1. REACHES HIM
2. SETTLE: leave it out of Needs you and change nothing; the repo now holds his answer to every claim the item names
3. SETTLE: draft no task; the skill's text stays as task 83 left it (checkers.md stands: judge cases are written and not run)
4. SETTLE: the manager saves the builder's text unchanged on the task branch when Write refuses a report-named file, and logs it, as task 53 did
5. SETTLE: leave the finding in tasks/reviews/051-2.md, with no task
6. SETTLE: keep the workaround (the text goes in a file); change nothing
7. SETTLE: leave it in tasks/reviews/066-1.md, with no task; the code is already fixed
8. SETTLE: leave the findings in the three files, with no task
9. SETTLE: leave task 060 Dropped as it is; nothing to do

The repo's movement changes two rulings, items 2 and 3; both are rulings for today's repo, and each Why says what the item was when written. I opened none of the forbidden files.

**Why:**

1. **`permission` holds: the item asks to change `DECISIONS.md`, which only he changes.** This is the item's own reason (its test 3, today inside `permission`).
   - The gap is still open. The cap's reason is written only inside the manage skill: `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088/.claude/skills/manage/SKILL.md:420-424` and `agents/builder.md:69-70` beside it. The quoted `DECISIONS.md` has no word on nesting.
   - The review says the task could not close it: `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088/tasks/reviews/084-2.md:16` and `:25`.
   - No unprotected place exists for a repo-wide note. `.claude/settings.json` is JSON and protected, the repo root has no CLAUDE.md or README.md, and `DECISIONS.md` is protected at `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088/.claude/skills/manage/protected-paths.txt:9`.
   - It cannot be a `TASK`: rule 3 says a minor left open after the fix pass creates no task (`SKILL.md:69-73`), and a task would need `DECISIONS.md` in `may_edit`, an owner's field.
   - Its form is right: a yes-or-no question, one recommended answer, and what a no changes.

2. **No reason holds today; `owner-fact` fails because the repo holds the facts.** When written, the F10 part did pass test 1: no claim said what a refund call does for an order that is not cancelled.
   - F10 is answered: `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088/eval/agent-spec/review-packet.md:105` (Round 4, row 13), now claim C-76 with source "owner's words" at `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088/examples/order_support_agent/spec/claims.md:94`.
   - The other named claims carry his words in the same file: cancel idempotency (C-12, line 30), a timed-out cancel taking effect later (C-14, line 32), refund-call outcomes (C-17, C-19, C-61, lines 35, 37, 79), follow-up outcomes (C-22 line 40; C-62 line 80, "proposed, accepted"). They already did in the ans-1 spec the blind run read.
   - Only C-60 (line 78) is "spec only". He reads that in the claims table, which `DECISIONS.md` (What the owner reads) names as his first read; it needs no run-report item.
   - F8 was answered in row 11, as the item says. Task 85 (Done) put all ten findings through the spec's update mode: `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088/tasks/085.json:6`.
   - What is left of the item asks him only to read a file "before the next agent-spec task". Step 9 forbids that form (`commands/manage.md:568-569`), and those tasks (82, 85) have run.

3. **No reason holds, and no problem is left for a task.** As written this was a `TASK`: a contradiction in a skill's text is a problem a new task fixes, not test 3. Task 83 (Done 2026-11-22) was that task.
   - Its notes entry (4) and `done_means` (2) settle it: `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088/tasks/083.json:6` and `:19`.
   - The opening now says the skill writes judge cases and does not run them: `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088/.claude/skills/agent-spec-to-pytest-bdd/SKILL.md:14`. It agrees with `references/checkers.md:38`.
   - Ruling `TASK` today would draft a duplicate. Running the 105 cases would spend money, but the item does not ask for that.

4. **No reason holds; this is a choice about the manager's own practice.**
   - The refusal is how the harness instructs subagents, not a fact only he knows. Neither option touches money, a deletion, `DECISIONS.md`, a Ready task's fields or its scope, so `permission` (the item's test 3) fails.
   - The item recommends two answers joined by "or". The cheapest to undo is the one already taken and logged: `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088/tasks/053.json:52-57` (one commit on the task branch, `would_change` named).
   - The other option, renaming the file in `done_means`, is open to the manager only in a draft; on a Ready task that field is his.
   - I found no second case: later tasks name the builder's own report, not a report file (`tasks/085.json:20`).

5. **No reason holds; the item is a note with no question.**
   - The review passed and the finding is minor: `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088/tasks/reviews/051-2.md:17` ("not a default setting, and today no variant reaches that branch").
   - The plain `assert` is still there: `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088/.claude/skills/agent-spec-to-pytest-bdd/examples/cafe/variant_results.py:116-117`.
   - Rule 3 keeps what is open after the fix pass in the review file and creates no task (`SKILL.md:69-73`).

6. **No reason holds; the item reports behaviour the skill already documents.**
   - The hook refuses any `git merge` whose text holds `$` or a backtick: `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088/.claude/skills/manage/SKILL.md:327-332`.
   - It says it over-refuses text that only quotes a command, and that such text goes in a file: `SKILL.md:352-360`.
   - Nothing was lost and nothing is asked.

7. **No reason holds, and the finding is fixed.**
   - When written it was a minor the review called unreachable with lint-valid tasks: `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088/tasks/reviews/066-1.md:67`.
   - `merge_check_fails` now catches every `Exception` and counts it as a failed check: `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088/.claude/skills/manage/scripts/checks.py:1312-1315`.
   - The ruling is the same either way: it does not reach him.

8. **No reason holds; none of the findings needs an answer, permission or action from him.**
   - All are minor under `VERDICT: PASS` or `RULING: HOLDS`: `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088/tasks/reviews/050-1.md:56-64`, `tasks/reviews/066-1.md:64-72`, and the non-blocking suggestion at `tasks/advice/050-1.md:23`.
   - Rule 3 keeps them in the review file with no task.
   - The one marked "the owner should know" (`050-1.md:57`: a paid run of `judge_cases_b.json` would need `judge_test.py` changed) matters only if he orders a paid run. Task 51 has since given `judge_test.py` a `--cases` option (`tasks/reviews/051-2.md:13` and `:25`).

9. **No reason holds; the item is a status note.**
   - Task 060 is Dropped "on the owner's instruction", its points moved into task 037's `for_retry`: `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088/tasks/060.json:6` and `:22`.
   - Task 037 is Done: `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088/tasks/037.json:24`.
   - It asks nothing and proposes no change.

**Would change:**
- 1: `SETTLE: no` if an unprotected file every skill author reads came to hold the reason for the cap, or if he says such notes do not belong in `DECISIONS.md`.
- 2: `REACHES HIM` (`owner-fact`) if a claim the spec relies on about the order system or the staff queue had source "nobody", or the next test build finds a fake-system choice no claim covers. It would then go as one yes-or-no question on that claim.
- 3: `TASK` if `SKILL.md:14` and `references/checkers.md:38` disagreed again.
- 4: `TASK` (the manage skill's text says what the manager does on the refusal) if a second task hits it. `REACHES HIM` if saving the text needed a change to a Ready task's `done_means`.
- 5: `TASK` if `variant_results.py` were ever run with `-O`, or a variant reached that branch.
- 6: `TASK` if the refusal blocked a command that cannot be moved into a file.
- 7: nothing short of the catch being narrowed again.
- 8: `REACHES HIM` (`permission`) for the `judge_cases_b.json` finding only if a paid run of those cases is proposed.
- 9: `REACHES HIM` if a point of review 037-1 turned out not to be fixed on the working branch and its fix needed an owner's field.
