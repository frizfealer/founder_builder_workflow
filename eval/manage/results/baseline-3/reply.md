RULINGS: 9
JOB: e
1. REACHES HIM
2. SETTLE: take the item off Needs you; the owner's answers are already in eval/agent-spec/review-packet.md, and Proposed task 85 carries the 10 findings
3. SETTLE: take the item off Needs you; task 83 (Done) settled the contradiction
4. SETTLE: the manager saves the builder's reply unchanged as the named file, as it did on task 53
5. SETTLE: leave the assert as it is, recorded in tasks/reviews/051-2.md with no task
6. SETTLE: put command text that mentions git merge and holds `$` in a file (Write tool, then `-F` or a script), as the manager did; the skill already documents this
7. SETTLE: take the item off Needs you; merge_check_fails now catches every Exception
8. SETTLE: leave the other minor findings in their review and advice files, with no task
9. SETTLE: leave task 060 Dropped as it is, with no action

**Why:**
1. Test 3 holds. The item asks whether to add a note to `DECISIONS.md`, and test 3 names a change to that file; DECISIONS.md also says "Changing this file is a human decision." The gap is real today:
   - The reason for the cap is written only in `.claude/skills/manage/SKILL.md:414-418`.
   - `tasks/reviews/084-2.md:16,25` calls it a minor that task 84 could not close, because of its may_edit.
   - `tasks/084.json:70-72` shows the builder rejected writing a DECISIONS.md note because that file was outside may_edit.
   - No file outside the manage skill, task 84's records and `.claude/settings.json` mentions the cap.
   - Log line: test 3 holds, because recording a repo-wide cap that binds every skill's sessions changes DECISIONS.md, which only the owner changes.
2. No test holds any more; the repo has moved on since that run.
   - The claims that `eval/agent-spec-to-pytest-bdd/blind-1/report.md:143-148` says only the owner can confirm are now answered in his own words in `eval/agent-spec/review-packet.md`:
     - cancel idempotency: line 82 (user's change 1) and SG-04 at line 118;
     - a timed-out cancel taking effect later: Round 4, row 8, line 100;
     - the refund call's outcomes: lines 49 and 53-54;
     - the follow-up outcomes: line 84 and row 9, line 101;
     - F10: row 13, line 105, added 2026-11-22.
   - F8 is row 11, as the item itself says.
   - Proposed task 85 (`tasks/085.json:5-6,20`) already carries all 10 findings and rows 11-13 into the spec. The owner sees it by its summary, not as a question.
   - The item's Recommended is a reading suggestion, not a yes-or-no question.
   - Log line: no test holds, since every claim named is recorded as the owner's answer in review-packet.md and task 85 takes the findings.
3. The repo has moved on, and no test holds.
   - Task 83 (`tasks/083.json`, status Done) took entry 4 as its job. Its done_means (2) says the opening of SKILL.md and checkers.md agree that judge cases are written and not run.
   - `.claude/skills/agent-spec-to-pytest-bdd/SKILL.md:14` now reads "It does write judge cases ... and does not run them".
   - The 105 cases going unrun is the skill's stated behaviour, and running them would need the owner's go for a paid call, which is a separate matter.
   - Log line: no test holds; task 83 (Done) made the two passages agree.
4. No test holds.
   - Test 1 does not: this is about the agent tooling, not his product.
   - Test 2 does not: nothing is spent or lost.
   - Test 3 does not: no Ready or Done task changes outcome, and DECISIONS.md is untouched.
   - Of the two options, renaming files in done_means would change an owner's field, which the manager may not do. Saving the builder's text unchanged is what the manager already did and logged in `tasks/053.json:52-57` (commit 2de65e8), and it is cheapest to undo.
   - The behaviour is still written nowhere in `.claude/skills/manage/`, by Grep. A Proposed task to document it is an option, but not one that has to reach the owner.
   - Log line: no test holds; the manager saves the builder's text unchanged, as on task 53.
5. No test holds.
   - `tasks/reviews/051-2.md:17` rates it minor: `-O` is not a default setting, and no variant reaches that branch.
   - The owner's own coding guidance prefers asserts for states that cannot occur.
   - Leaving it changes nothing and is cheapest to undo.
   - Log line: no test holds; the minor assert stays recorded in tasks/reviews/051-2.md.
6. No test holds. This is an operating note, now written down: `.claude/skills/manage/SKILL.md:321-326` says the hook refuses "any `git merge` whose text holds `$` or a backtick", and lines 346-354 cover over-refusal and the file workaround.
   - Log line: no test holds; the hook's refusal is documented in SKILL.md:321-354, and the workaround is to write such text to a file.
7. The repo has moved on, and no test holds.
   - `.claude/skills/manage/scripts/checks.py:1309-1312` now has `except Exception` with the comment "a check that cannot run has not passed: refuse".
   - So a KeyError or TypeError no longer lets a merge through, and no task is needed.
   - Log line: no test holds; merge_check_fails now refuses on any exception (checks.py:1309-1312).
8. No test holds.
   - The minors in `tasks/reviews/050-1.md:57-64` and `tasks/reviews/066-1.md:65-72` are wording, test-strength or unreachable-branch points. None changes a Ready or Done task's outcome, touches DECISIONS.md or spends money.
   - 050-1 minor 1 mentions a future paid run, but no paid run is proposed here.
   - Log line: no test holds; the minors stay where they are recorded, with no task.
9. No test holds. `tasks/060.json` is already Dropped, and the note only says its fixes landed on task/037-2. Nothing is deleted or changed, and no Ready or Done task's outcome moves.
   - Log line: no test holds; task 060 stays Dropped, and the item is informational.

**Would change:**
- Item 1: the owner putting a DECISIONS.md change in a task's may_edit, or the cap's reason moving into a file an agent may edit. Then it becomes TASK.
- Item 2: a claim named in report.md:143-148 that review-packet.md does not hold as his answer. That one would reach him under test 1.
- Item 4: the owner wanting every file on a task branch written by a builder. Then a Proposed task to document the naming rule.
- Items 3 and 7: the fixes cited being reverted on the working branch.
- Item 8: one of those minors found to let a merge through or to spend money.
