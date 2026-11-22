RULINGS: 9
JOB: e
1. REACHES HIM
2. SETTLE: drop the item from Needs you; the facts it asks for are already in the owner's words in eval/agent-spec/review-packet.md, and task 85 (Proposed) carries the 10 findings
3. SETTLE: drop the item; task 83 (Done) already made the skill's text agree on judge cases
4. SETTLE: the manager saves the builder's text unchanged as the report file, as on task 53, and no done_means is reworded
5. SETTLE: leave it in tasks/reviews/051-2.md with no task
6. SETTLE: leave it as it is; the hook works as designed and SKILL.md already documents the refusal and the `-F` file route
7. SETTLE: drop the item; merge_check_fails now catches every exception and refuses the merge
8. SETTLE: leave them in their review and advice files with no task
9. SETTLE: drop the item; task 060 stays Dropped as the owner set it, and nothing is open

**Why:**
1. Test 3 holds for the reason the item gives. The change goes to DECISIONS.md, and test 3 names DECISIONS.md (SKILL.md:140). DECISIONS.md also says "Changing this file is a human decision".
   - The gap is real today. The cap is set at .claude/settings.json:4 and explained only at .claude/skills/manage/SKILL.md:414-418 and agents/builder.md:68-69. tasks/reviews/084-2.md:16,25 says the gap cannot be closed inside the manage skill.
   - The repo has no root CLAUDE.md or README, so DECISIONS.md is the only repo-wide place for it.
   - Only the owner can say yes. It reaches him.
2. Test 1 no longer holds: the repo has moved on, and every fact the item says only he can confirm is already recorded in his words.
   - Cancel idempotency: review-packet.md:82, change 1.
   - Refund-call outcomes: :83, change 2.
   - Follow-up outcomes: :84, change 3.
   - A timed-out cancel taking effect later: Round 4 row 8, :100.
   - F8: row 11, :103.
   - F10: row 13, :105, recorded 2026-11-22.
   - Task 85 (tasks/085.json:5-6) already applies blind-1/spec_findings.json F1 to F10 and rows 11 to 13. It was drafted on the owner's "yes to all" and waits for his Ready.
   - "Read report.md before the next agent-spec task" is advice, not a question. None of the three tests holds.
3. No test holds any more: the repo has moved on.
   - Task 83 is Done (tasks/083.json:38). Its entry (4) settled the contradiction, which is why task 83 was made.
   - The opening of SKILL.md now says the skill writes judge cases and does not run them (.claude/skills/agent-spec-to-pytest-bdd/SKILL.md:14). That agrees with references/checkers.md.
   - Nothing is left to ask, and no new task is needed.
4. None of the three tests holds.
   - It changes no Ready or Done task's outcome or scope, and it does not touch DECISIONS.md, so it is not test 3.
   - It is a tool behaviour the manager saw itself, not a fact only the owner knows, so it is not test 1.
   - It spends nothing, so it is not test 2.
   - Saving the builder's text unchanged is already the precedent, logged in tasks/053.json:52-57. It is the cheapest to undo. Rewording done_means instead would mean editing an owner's field.
   - Today no Proposed task names a report.md as a deliverable (tasks/085.json:20 and tasks/088.json:19 do not).
5. None of the three tests holds.
   - The plain assert is still at .claude/skills/agent-spec-to-pytest-bdd/examples/cafe/variant_results.py:116. It was also copied into eval/agent-spec-to-pytest-bdd/blind-1/variant_results.py:106.
   - Review 051-2 calls it minor: -O is not a default, and no variant reaches the branch (tasks/reviews/051-2.md:17).
   - DECISIONS.md says the café example is "the regression fixture; closed".
   - Rule (b) of task 66 says a minor still open after the one fix pass stays in the review file and creates no task (tasks/066.json:9).
6. None of the three tests holds.
   - Refusing any `git merge` whose text holds `$` is the design task 66 chose (tasks/066.json:56-58).
   - SKILL.md:326 and :346-354 already document the refusal and the over-refusal of quoted text, and they give the way through: write the text to a file and commit with `git commit -F`.
   - This is a note for the manager, not a choice for the owner.
7. None of the three tests holds, and the problem is gone: the repo has moved on. merge_check_fails now wraps each check in `except Exception` and refuses the merge when a check cannot run (.claude/skills/manage/scripts/checks.py:1309-1312). A KeyError or TypeError can no longer let a merge through.
8. None of the three tests holds. These are minors on lines tasks 50 and 66 added, and the owner's rule (b) keeps them in the review file with no task (tasks/066.json:9). The decision for 066 is already logged (tasks/066.json:80-83).
9. None of the three tests holds.
   - The owner himself dropped task 060 on 2026-11-17 (tasks/060.json:6,22). It asks for no deletion.
   - The item only reports that its fixes landed on task/037-2. There is nothing to answer.

**How:** not used (this is job e).

**Would change:**
- Item 1: a repo-wide doc other than DECISIONS.md that an agent may edit. The item would then become a TASK.
- Item 2: a claims-table row of the ans-1 spec, or of task 85's copy, that rests on a fact the packet does not hold. That fact would then reach him under test 1.
- Item 4: the problem recurring often enough to need written manager text. It would then become a TASK under rule 2.
- Item 5: the café fixture being reopened, or an iterate run on the BDD skill that runs its scripts with -O.
- Items 3 and 7: the fixes cited above being reverted.
