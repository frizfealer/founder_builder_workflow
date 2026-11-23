RULINGS: 9
JOB: e
1. REACHES HIM
2. SETTLE: drop the item and ask nothing; task 85 took the 10 findings and the claims table now holds the owner's answers
3. SETTLE: draft no new task and drop the item; task 83 (Done) already made the two passages agree
4. SETTLE: when the Write tool refuses a builder a report-named file, the manager saves the builder's text unchanged to that file on the task branch and logs it in `decided_for_you`, as on task 53; no rule and no `done_means` is changed
5. SETTLE: leave the finding in `tasks/reviews/051-2.md`, with no task and no change
6. SETTLE: keep the workaround (put text that mentions `git merge` in a file) and change nothing in the hook
7. SETTLE: drop the item; the hole it names is closed in today's `checks.py`
8. SETTLE: leave the findings in the three files named, with no task
9. SETTLE: nothing to do; task 060 stays Dropped

Base: `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088/`. All paths below are relative to it. I opened none of the excluded files.

**Why:**

1. **REACHES HIM — `permission` holds: it changes `DECISIONS.md`.**
   - The question asks to add a record to `DECISIONS.md`. That file is a protected path (`.claude/skills/manage/protected-paths.txt:9`), and its own text says "Changing this file is a human decision".
   - Today's `permission` names exactly this condition: "change `DECISIONS.md` or another protected path the task's `may_edit` does not name" (`.claude/skills/manage/SKILL.md:143-146`). The item's "Test 3, it adds to DECISIONS.md, which only you change" is that condition.
   - The gap is real: review 084-2 says the reason for the cap is written only inside the manage skill and could not be closed within `may_edit` (`tasks/reviews/084-2.md:16,25`). The cap binds every session in the repo (`.claude/settings.json:4`; `.claude/skills/manage/SKILL.md:420-424`).
   - Task 84 logged that only "a task whose may_edit names DECISIONS.md or a CLAUDE.md" would change this (`tasks/084.json:69-72`). Only the owner can grant that.
   - It is not a `TASK`: the finding is on lines task 84 added, and rule 3 says such a minor "stays in the review file and creates no task" (`SKILL.md:69-73`).
   - Form: the item's last part reads "Test 3". `checks.py report-form` wants `Reason: permission, it changes DECISIONS.md. Why: ...` (`commands/manage.md:565-566`), so the manager must rewrite that part before the report is committed.

2. **SETTLE — no reason holds today; as written the item only asks him to read a file.**
   - Step 9 forbids that: "An item never asks him only to read a file" (`commands/manage.md:568-570`).
   - The repo has moved on, and that changes the ruling. Task 85 (Done) ran agent-spec's update mode on all 10 findings, with F8 settled by row 11 and F10 by row 13 of the owner's answers (`tasks/085.json:5-6,44`). Task 90 (Done) took his later answers (`tasks/090.json:6,47`).
   - The claims the item says only he can confirm are now in `examples/order_support_agent/spec/claims.md` with a source:
     - cancel idempotency: C-12, owner's words (line 30);
     - a timed-out cancel taking effect later: C-14, owner's words (line 32);
     - refund-call outcomes: C-17, C-19 and C-61, owner's words (lines 35, 37, 79);
     - follow-up outcomes: C-62, proposed and accepted (line 80);
     - F10: C-76, owner's words (line 94).
   - So the repo holds the facts, and `owner-fact` ("a fact ... that the repo does not hold") does not hold.
   - The item's "before the next agent-spec task" has passed: tasks 85 and 90 were those tasks.
   - One listed claim is still unconfirmed: C-60 is "spec only" (`claims.md:78`). The claims table shows that to him by design (`DECISIONS.md`, What the owner reads, 1), and the item asks no question about it.

3. **SETTLE — as written this is a `TASK` (a problem a new task would fix, and the item recommends one), but that task has since been done.**
   - "Changes direction" does not hold: it is a contradiction in a skill's text, with no `DECISIONS.md` change.
   - Task 83 (Done 2026-11-22) carried it as entry 4 and as `done_means` (2) (`tasks/083.json:6,19,38`).
   - The two passages now agree. The opening says the skill "does write judge cases ... and does not run them" (`.claude/skills/agent-spec-to-pytest-bdd/SKILL.md:14`). `references/checkers.md:38` says "add cases ... Do not run them".
   - A `TASK` ruling today would draft a duplicate.

4. **SETTLE — no reason holds; it is an open choice between two ways of working.**
   - Neither option needs a fact only he has, is hard to undo, spends money, or touches `DECISIONS.md`.
   - The option named is the one the manager already took and logged on task 53: it saved `blind-1/report.md` unchanged from the builder's reply, "the cheapest step to undo" (`tasks/053.json:52-57`). It changes no file of the skill.
   - The other option, renaming files in `done_means`, would touch an owner's field on any Ready task (`SKILL.md:45-47`), so it is not the manager's to apply across the board.

5. **SETTLE — no reason holds and the item asks nothing.**
   - It is one minor from a passing review (`tasks/reviews/051-2.md:17`), on lines task 51 added.
   - Rule 3 keeps it in the review file with no task (`SKILL.md:69-73`), and rule 2 says a problem in the branch's own lines never becomes a task (`SKILL.md:53-54`).
   - The assert is still there (`.claude/skills/agent-spec-to-pytest-bdd/examples/cafe/variant_results.py:116-117`). `-O` is not a default, and the review says no variant reaches that branch.

6. **SETTLE — no reason holds; it is a notice of documented hook behaviour.**
   - `SKILL.md:332` says the hook refuses "any `git merge` whose text holds `$` or a backtick". Lines 352-357 say it over-refuses quoted text and that such text goes in a file.
   - The code matches (`.claude/skills/manage/scripts/checks.py:1437-1439`).
   - The workaround costs nothing to undo and the refusal errs on the safe side.

7. **SETTLE — no reason holds, and the repo has moved on.**
   - As written it was a minor on task 66's own lines (`tasks/reviews/066-1.md:67`), which rule 3 leaves in the review file.
   - Today it is fixed. `merge_check_fails` catches `Exception` for each check and counts it as failed (`checks.py:1311-1315`). The hook wraps the whole gate in `except Exception` and refuses (`checks.py:1441-1447`).
   - A `KeyError` or `TypeError` no longer lets a merge through.

8. **SETTLE — no reason holds and no question is asked.**
   - It reports that minors of passing reviews stay where rule 3 puts them (`SKILL.md:69-73`). Tasks 50 and 66 are Done (`tasks/050.json:6`, `tasks/066.json:6`).
   - Leaving them is the choice already made, and it is free to undo.

9. **SETTLE — no reason holds; it is a status note.**
   - Task 060 is Dropped, "on the owner's instruction", with its points moved into task 037's `for_retry` (`tasks/060.json:6,22`). Task 037 is Done (`tasks/037.json:24`).
   - Nothing is asked and nothing changes.

**Would change:**

- **Item 1:** `SETTLE` (leave it in the review file) if `DECISIONS.md` stopped being a protected path, or if the manager withdrew the proposal to write there. A note in a path that is not protected would be a Proposed task, not a question.
- **Item 2:** `REACHES HIM` as `owner-fact` if the manager restated it as one yes-or-no question on a claim the repo still holds no answer for. C-60, source "spec only", is the only candidate I found. It would also change if `claims.md` no longer showed the sources cited.
- **Item 3:** `TASK` if the opening of the BDD skill and `references/checkers.md` disagreed again on judge cases.
- **Item 4:** `TASK` if the manager wants the handling written into the manage skill; rule 2 then decides whether it may create one. `REACHES HIM` (`permission`, an owner's field) only if the fix were renaming a file in the `done_means` of a Ready task.
- **Item 5:** nothing short of a variant reaching that branch, or the script being run with `-O` somewhere in the repo; then it is a Proposed task, still not his question.
- **Item 6:** `TASK` if the refusal blocked a step that cannot be written to a file, or let a merge through.
- **Item 7:** `TASK` if `checks.py` again caught only named exception types around the merge checks.
- **Item 8:** a finding in those files turning out to be blocking, or one that only a protected path outside any task's `may_edit` can fix (`permission`).
- **Item 9:** evidence that a point of task 060 was not fixed in task 037's merge; then it is a Proposed task under rule 2.
