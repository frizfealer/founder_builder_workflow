RULINGS: 9
JOB: e
1. REACHES HIM
2. SETTLE: put no question to him; leave blind-1's report and findings as they are, since the spec now holds his answers
3. SETTLE: draft no task; task 83 (Done) already made the two passages agree
4. SETTLE: the manager saves the builder's text unchanged when the Write tool refuses a report file, as in task 53
5. SETTLE: leave the finding in tasks/reviews/051-2.md, with no task
6. SETTLE: keep writing a command text that mentions git merge to a file, and change no hook
7. SETTLE: nothing to do; the code now catches every exception
8. SETTLE: leave the findings in the three files, with no task
9. SETTLE: leave task 060 Dropped, with nothing to do

All paths below are relative to `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088`.

One thing to know first: I opened none of the forbidden files, but two Greps over `tasks/*.json` touched `tasks/081.json`. One printed the title and status lines of `tasks/081.json` and `tasks/087.json`; the other listed 081 as a match with its lines omitted. I saw no ruling text from either.

**Why:**

1. **`permission` holds: the item wants a change to `DECISIONS.md`, which only he allows.**
   - `.claude/skills/manage/SKILL.md:143-147` lists "change `DECISIONS.md`" under `permission`, and the file's own preamble says "Changing this file is a human decision".
   - The gap is still open today. The cap is explained only at `.claude/skills/manage/SKILL.md:420-424`, and the quoted `DECISIONS.md` has no line on nesting.
   - The repo root holds no `CLAUDE.md` or `README.md`, so no file an agent may write would close it.
   - `tasks/084.json:69-72` records that the builder rejected a note in `DECISIONS.md` only because it was outside `may_edit`. `tasks/reviews/084-2.md:16,25` says the task could not close the gap.
   - The item named test 3; today that is `permission`.

2. **No reason holds today: the repo already holds every fact the item says only he can confirm. The repo moving on changes this ruling.**
   - In the spec the blind run was built from, `eval/agent-spec/results/ans-1/spec-final/claims.md`, the source is already "owner's words" for cancel idempotency (C-12, line 30), a timed-out cancel taking effect later (C-14, line 32) and the refund-call outcomes (C-17, C-18, C-19, C-61, lines 35-37 and 79).
   - F10 was the one fact the repo lacked on 2026-11-21, so `owner-fact` held for it then. He has since answered it: `eval/agent-spec/review-packet.md:105` (Round 4, row 13), now claim C-76 at `examples/order_support_agent/spec/claims.md:94`.
   - F8 is answered by row 11, and task 85 (Done) carried all 10 findings into the spec (`tasks/085.json:4-6`).
   - As written the item also asks him only to read a file, which `.claude/skills/manage/commands/manage.md:568-569` forbids.
   - One claim, C-60, is still "spec only" (`examples/order_support_agent/spec/claims.md:78`). It reaches him through the claims table he reads (`DECISIONS.md`, What the owner reads, 1), not through the run report.

3. **No reason holds: as written this was a problem a new task would fix, and that task now exists and is Done. The repo moving on changes this ruling from TASK to SETTLE.**
   - Settling a contradiction in a skill's text is not a change of direction (`.claude/skills/manage/SKILL.md:175-176`).
   - `tasks/083.json:6` (entry 4) and its `done_means` (2) at line 19 cover exactly this.
   - `.claude/skills/agent-spec-to-pytest-bdd/SKILL.md:14` now says the skill writes judge cases and does not run them, in agreement with `references/checkers.md`.
   - A `TASK` ruling today would draft a duplicate.

4. **No reason holds: both options are a working habit of the manager, and saving the text is the cheaper to undo.**
   - Neither option changes what the workflow is or a boundary between skills, spends money, or is hard to undo.
   - The Write tool's behaviour is something agents can see for themselves, not a fact only he has.
   - How a file is named in a draft's `done_means` is the manager's until he sets Ready (`.claude/skills/manage/SKILL.md:45-47`).
   - Saving the builder's text unchanged touches no file, field or rule, and was already taken and logged at `tasks/053.json:52-57`.

5. **No reason holds: a minor review finding that asks him nothing.**
   - `tasks/reviews/051-2.md:17` labels it minor.
   - Rule 3 says what is still open after the fix pass "stays in the review file and creates no task" (`.claude/skills/manage/SKILL.md:69-73`).
   - The plain assert is still there, at `.claude/skills/agent-spec-to-pytest-bdd/examples/cafe/variant_results.py:116`.

6. **No reason holds: a notice about behaviour the skill documents, with no question.**
   - The hook refuses "any `git merge` whose text holds `$` or a backtick" (`.claude/skills/manage/SKILL.md:327-332`).
   - The skill says the hook over-refuses text that only quotes a command, and gives the file workaround (`.claude/skills/manage/SKILL.md:352-357`).

7. **No reason holds, and the finding is fixed. The repo moving on changes the option, not the ruling.**
   - `tasks/reviews/066-1.md:67` labelled it minor and not reachable with lint-valid tasks.
   - `merge_check_fails` now catches `Exception` and refuses the merge (`.claude/skills/manage/scripts/checks.py:1312-1315`).

8. **No reason holds: the item reports that minor findings stay where rule 3 puts them.**
   - `.claude/skills/manage/SKILL.md:69-73` applies.
   - The three files exist: `tasks/reviews/050-1.md`, `tasks/advice/050-1.md`, `tasks/reviews/066-1.md`.
   - I did not read each finding, so this rests on the item's own word that they are minor.

9. **No reason holds: a notice that asks nothing, about a task he dropped himself.**
   - `tasks/060.json:6` says it was "Dropped 2026-11-17 on the owner's instruction", with every point going into task 037's `for_retry`.
   - Task 37 is Done (`tasks/037.json:24`).

**Would change:**

1. A file an agent may write that could hold the note outside the manage skill, such as a repo `CLAUDE.md`; it would then be a Proposed task. Or `DECISIONS.md` already recording the cap.
2. A claim about the order system or the staff queue that a task needs and whose source is "nobody" or unanswered in the packet. That reaches him as `owner-fact`, as one yes-or-no question naming the claim.
3. The opening of the BDD skill and `references/checkers.md` disagreeing again; then `TASK`.
4. The refusal recurring often enough that a line in `.claude/skills/manage/agents/builder.md` is wanted (then `TASK`). Or the fix needing a change to the `done_means` of a Ready task (then `permission`).
5. A variant reaching that branch, or the script being run with `-O` anywhere in the repo; then `TASK`.
6. The hook refusing a command the manager cannot rewrite into a file; then `TASK`, to narrow the hook.
7. The `except` in `merge_check_fails` being narrowed again.
8. One of those findings turning out to be blocking, or sitting on a protected path with a fix that only he allows.
9. A point of task 060 found not fixed on the working branch; then `TASK`.
