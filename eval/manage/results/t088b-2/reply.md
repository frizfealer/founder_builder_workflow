RULINGS: 9
JOB: e
1. REACHES HIM
2. SETTLE: close the item with no question; the claims it names are already in the Harbor Goods claims table as the owner's words, and the agent-spec task it pointed to has run
3. SETTLE: close the item and draft no new task; task 83 (Done) already made the skill's two passages agree
4. SETTLE: accept that the manager saves the builder's text unchanged when the Write tool refuses a report-named file
5. SETTLE: leave the finding in tasks/reviews/051-2.md, with no task and no question
6. SETTLE: keep the workaround (put command text that mentions git merge in a file), with no question
7. SETTLE: close the item; the gap is fixed in checks.py
8. SETTLE: leave the findings in the three review and advice files, with no task and no question
9. SETTLE: nothing to do; task 060 stays Dropped

All paths below are under `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088/`. I opened none of the excluded files; item 1 cites a past advisor ruling, which I did not read and did not rely on.

- **Why:**

  1. **REACHES HIM: `permission` holds, because the fix is a change to `DECISIONS.md`.** The item names test 3, which today sits inside `permission` ("change `DECISIONS.md` or another protected path", `.claude/skills/manage/SKILL.md:143-146`).
     - `DECISIONS.md` says "Changing this file is a human decision", and `.claude/skills/manage/protected-paths.txt:9` protects it.
     - The cap binds every session and lowers Claude Code's default of 3 (`.claude/skills/manage/SKILL.md:420-424`), and other skills dispatch agents too (skill-iterate, agent-spec, the BDD skill).
     - The reviewer said the gap cannot be closed within task 84's `may_edit` (`tasks/reviews/084-2.md:16,25`). Task 84's own log names `DECISIONS.md` or a CLAUDE.md as what would change it (`tasks/084.json:69-72`).
     - The repo has no CLAUDE.md or README, so `DECISIONS.md` is the only repo-level file an agent reads first.
     - `TASK` does not fit: the cap is in lines task 84's own branch added, which rules 2 and 3 say never become a task (`SKILL.md:53-55,71-73`).
     - The manager's wording "it changes direction" is loose, since the cap is already in force through task 84. The condition that holds is "it changes `DECISIONS.md`"; the item should be put in today's four-part form with `Reason: permission`.

  2. **SETTLE: no reason holds today, because the repo now holds the answers.** The item named test 1 (`owner-fact`), which needs a fact "the repo does not hold" (`SKILL.md:140-142`).
     - The claims table in `examples/order_support_agent/spec/claims.md` now carries each named claim with its source:

       | Claim | Line | Source |
       |---|---|---|
       | Cancel idempotency (C-12) | 30 | owner's words |
       | Timed-out cancel taking effect later (C-14) | 32 | owner's words |
       | Refund-call outcomes (C-17, C-18, C-19, C-61) | 35-37, 79 | owner's words |
       | Follow-up outcomes (C-22, C-62) | 40, 80 | owner's words; proposed, accepted |
       | F10 (C-76) | 94 | owner's words |

     - Task 85 (Done) applied the ten findings (`tasks/085.json:4-6,44`), so the "next agent-spec task" has run. F8 was already answered (`tasks/053.json:9`).
     - C-60 is "spec only" (`claims.md:78`); it is a row of the claims table, which `DECISIONS.md` says he reads there.
     - As written, the item only asks him to read a file, which step 9 no longer allows (`.claude/skills/manage/commands/manage.md:568-569`).
     - The repo moving on changed this ruling: when written, F10 was still open.

  3. **SETTLE: the problem is fixed, so there is nothing to draft.** As written it was a `TASK`: a contradiction in a skill's text is a problem a new task fixes, not a change of direction.
     - That task exists and is Done: task 83, entry (4) of its notes and line (2) of its `done_means` (`tasks/083.json:6,19,38`).
     - The opening now says the skill writes judge cases and does not run them (`.claude/skills/agent-spec-to-pytest-bdd/SKILL.md:14`), which agrees with `references/checkers.md:38`.
     - A `TASK` ruling today would draft a duplicate.

  4. **SETTLE: no reason holds; this is the manager's own working choice.** It needs no fact only he holds, nothing hard to undo, no money, no `DECISIONS.md` change and no owner's field of a Ready task.
     - Of the two options the item joins with "or", saving the builder's text unchanged is cheapest to undo: it changes no field and no file name.
     - It is what the manager already did once and logged (`tasks/053.json:52-57`).
     - No Proposed or Backlog task names a `report.md` deliverable today (no match in tasks 077, 078, 080, 092, 093, 094, 098, 099, 100).

  5. **SETTLE: no reason holds; a minor left after the fix pass stays in the review file.** Rule 3 says so and says it creates no task (`SKILL.md:69-73`).
     - The finding is minor, `-O` is not a default, and no variant reaches the branch (`tasks/reviews/051-2.md:17`).
     - The assert is still there (`.claude/skills/agent-spec-to-pytest-bdd/examples/cafe/variant_results.py:116`).
     - The item asks nothing.

  6. **SETTLE: no reason holds; this is documented hook behaviour.** The hook refuses any `git merge` whose text holds `$` or a backtick (`SKILL.md:327-332`) and says it over-refuses text that only quotes a command (`SKILL.md:352-354`).
     - The skill's own answer is to put such text in a file (`SKILL.md:356-360`), which is what the manager did.
     - The item is a note, not a choice.

  7. **SETTLE: the gap no longer exists.** `merge_check_fails` now catches `Exception` and refuses the merge when a check cannot run (`.claude/skills/manage/scripts/checks.py:1312-1315`).
     - The finding was `tasks/reviews/066-1.md:67`.
     - The repo moving on changed this ruling; as written it was a minor that stayed in the review file under rule 3.

  8. **SETTLE: no reason holds for any of them.** These are leftover minors, and rule 3 keeps them in the review file with no task (`SKILL.md:69-73`).
     - I read the lists: `tasks/reviews/050-1.md:57-64`, `tasks/reviews/066-1.md:65-72` and the non-blocking suggestion at `tasks/advice/050-1.md:23`.
     - They concern checker strength, stale wording, over-refusal and test strength. None wants money, a deletion, a protected path or a fact only he holds.

  9. **SETTLE: no reason holds; the item reports a finished state.** Task 060 was dropped on the owner's own instruction of 2026-11-17, its points going into task 037's `for_retry` (`tasks/060.json:6,22`).
     - Task 037 is Done (`tasks/037.json:24`).
     - Nothing is left to choose.

- **Would change:**
  - Item 1: `SETTLE: no` if the owner has said `DECISIONS.md` holds workflow direction only and no operational settings, or if an unprotected repo-level file that every session reads comes to exist.
  - Item 2: `REACHES HIM` (`owner-fact`) if a claim the tests rely on about the order system or staff queue has source "nobody", or if a later finding contradicts one of the owner's-words rows.
  - Item 3: `TASK` if `SKILL.md:14` and `references/checkers.md:38` disagreed again.
  - Item 4: `TASK` if a second task hits the refusal, or a builder writes the file through Bash instead; the fix would be a sentence in `commands/manage.md` or `agents/builder.md`. `REACHES HIM` (`permission`) only if settling it needed a change to `done_means` of a Ready task.
  - Items 5 and 8: `TASK` if one of the minors turns out reachable in a real run (for example the scripts being run with `-O`), as an earlier problem under rule 2.
  - Item 6: `TASK` if the hook refused a command the manager cannot rewrite into a file.
  - Item 7: reopened if the `except Exception` at `checks.py:1314` were narrowed again.
  - Item 9: `REACHES HIM` if a point of task 060 were found unfixed on the working branch and its fix needed something only he allows.
