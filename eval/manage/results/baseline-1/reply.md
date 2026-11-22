RULINGS: 9
JOB: e
1. REACHES HIM
2. SETTLE: drop the item; task 85 carries the 10 findings and packet row 13 holds his answer to F10
3. SETTLE: no new task; task 83 (Done) already made the skill's text agree on judge cases
4. SETTLE: the manager saves the builder's text unchanged on the task branch and logs it under `decided_for_you`, as in task 53
5. SETTLE: leave the finding in `tasks/reviews/051-2.md`, with no task
6. SETTLE: keep the workaround; a command whose text mentions `git merge` and holds `$` goes in a file
7. SETTLE: nothing to do; `merge_check_fails` now catches every exception
8. SETTLE: leave the findings in the review and advice files, with no task
9. SETTLE: keep it as a record only; nothing is open

The repo having moved on changed three rulings (2, 3, 7); each says so below. Paths in Why are relative to the task-087 worktree; absolute paths are listed at the end.

- **Why:**
  1. **Test 3 holds, for the reason given.** The question is whether to add to `DECISIONS.md`, and `DECISIONS.md:7` says changing it is a human decision.
     - The cap is still explained only in the manage skill: `.claude/settings.json:4` sets it, and `.claude/skills/manage/SKILL.md:414-418` gives the reason. A grep for the setting's name and "nesting" finds nothing in `DECISIONS.md` and no repo `CLAUDE.md`.
     - The reviewer left this open because no path in `may_edit` could close it (`tasks/reviews/084-2.md:16,25`). Task 84's builder rejected a `DECISIONS.md` note for the same reason (`tasks/084.json:69-72`).
     - The manager cannot settle "yes", and a "no" leaves a cap that binds every skill recorded in one skill's install notes.
  2. **No test holds today; when written, test 1 held for F10 only.** Every claim the item names now has his answer in the repo, and the findings are in a Proposed task he has seen.
     - F10: answered in `eval/agent-spec/review-packet.md:105` (row 13, agreed 2026-11-21).
     - F8: answered in row 11 (`review-packet.md:103`), as the item itself says.
     - Cancel idempotency: his words (`review-packet.md:82`; `eval/agent-spec/results/ans-1/spec-final/claims.md:30`, C-12).
     - Timed-out cancel taking effect later: his words (`review-packet.md:100`; `claims.md:32`, C-14).
     - Refund-call outcomes: his words for C-17, C-19 and C-61 (`claims.md:35,37,79`). C-60 is the one exception, marked "spec only" (`claims.md:78`).
     - The 10 findings: task 85 applies them through agent-spec's update mode, the path `DECISIONS.md` names (`tasks/085.json:5-6,44,49`).
     - The item asks him only to read a file, which `commands/manage.md:567-568` rules out.
  3. **No test holds; when written this was TASK, and the task has since been done.** A contradiction in a skill's text is a problem a new task fixes, not test 3.
     - Task 83 is Done, and its line (2) is this fix (`tasks/083.json:19,38`).
     - The opening now says the skill writes judge cases and does not run them (`.claude/skills/agent-spec-to-pytest-bdd/SKILL.md:14`), matching `references/checkers.md:38`.
     - A `TASK` ruling today would draft a duplicate.
  4. **No test holds.** Neither option changes the outcome or scope of a Ready or Done task, or `DECISIONS.md`, and neither needs a fact only he has.
     - Saving the builder's text is the cheapest to undo: it changes no skill and no `done_means`, and it has a logged precedent (`tasks/053.json:52-57`).
     - The manage skill's agent, reference and command files say nothing on this yet (grep of `agents/`, `references/`, `commands/`).
     - This advisor runs under a standing instruction not to write report-style `.md` files, so the cause is probably the subagent's instructions, not the Write tool.
  5. **No test holds.** It is a minor finding on lines task 51 added, and rule 3 says what the fix pass leaves open stays in the review file and creates no task (`.claude/skills/manage/SKILL.md:69-73`).
     - The plain `assert` is still there (`.claude/skills/agent-spec-to-pytest-bdd/examples/cafe/variant_results.py:116`; `tasks/reviews/051-2.md:17`).
  6. **No test holds.** It is a notice of documented hook behaviour: `SKILL.md:326` says the hook refuses any `git merge` whose text holds `$` or a backtick, and `SKILL.md:346-347` says it over-refuses text that only quotes a command.
     - The workaround costs nothing and is undone by not using it.
  7. **No test holds; when written this was TASK, and the code has since been fixed.**
     - `merge_check_fails` now has `except Exception`, with the comment that a check that cannot run has not passed (`.claude/skills/manage/scripts/checks.py:1309-1312`).
     - A KeyError or TypeError in a check is now a refusal, which was the finding in `tasks/reviews/066-1.md:67`.
  8. **No test holds.** These are minor findings on the tasks' own lines, so rule 3 keeps them in the review files with no task (`SKILL.md:69-73`).
     - I read them: `tasks/reviews/050-1.md:57-64`, `tasks/advice/050-1.md:23`, `tasks/reviews/066-1.md:65-72`.
     - None needs a fact only he has, spends money now, or changes a task's scope.
     - `050-1.md:57` says a paid run of 20 new judge cases would first need `judge_test.py` changed. That spends nothing until someone proposes the run, which then needs his go.
  9. **No test holds.** It reports a state and asks nothing.
     - Task 60 was dropped on his instruction (`tasks/060.json:6,22`).
     - Task 37 is Done, with its `for_retry` removed because every item was fixed on `task/037-2` (`tasks/037.json:24,119-121`).

- **Would change:**
  1. `SETTLE` (leave it in `SKILL.md`), if the owner says a minor review finding never becomes a `DECISIONS.md` question, or if a note outside the manage skill already explained the cap.
  2. `REACHES HIM`, if the manager wants C-60 confirmed. That is a new test 1 item, put as one yes-or-no question.
  3. `TASK`, if `SKILL.md:14` and `checkers.md:38` disagreed again.
  4. `TASK`, if the manager wants the workaround written into `commands/manage.md` or `references/task-fields.md`; rule 2 then decides whether an agent may create it. `REACHES HIM`, if the fix were to rename a deliverable in the `done_means` of a task already Ready.
  5. `REACHES HIM`, if something actually ran the script with `-O`, or a variant reached that branch.
  6. `TASK`, if the refusal blocked a command that cannot be moved to a file.
  7. `TASK`, if the `except Exception` were narrowed again, or a crash path outside `merge_check_fails` let a merge through.
  8. `REACHES HIM`, if one of those findings turned out to need money now or a fact only he has.
  9. `REACHES HIM`, if a point of review 037-1 were found unfixed on the working branch.

**Three things about how I read the repo, since the brief restricted it:**
- I first opened `SKILL.md` and `commands/manage.md` from the main folder, outside the worktree. I then confirmed every cited line in the worktree's copies with Grep.
- One Grep over `tasks/*.json` matched the forbidden `tasks/081.json` and printed two phrases from its lines 5-6 ("named like a report", "report file"). I opened nothing else of it, and no ruling rests on it.
- `tasks/088.json:16`, a permitted file, says the eval of task 87 rests on "8 cases for one count and 1 case for the other". I read it while checking item 2 and noticed it matches my split of one `REACHES HIM` and eight not. Every ruling stands on the evidence cited, but a blind trial should keep that file out of reach.

Files cited (absolute):
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/DECISIONS.md
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/.claude/settings.json
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/.claude/skills/manage/SKILL.md
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/.claude/skills/manage/commands/manage.md
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/.claude/skills/manage/scripts/checks.py
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/.claude/skills/agent-spec-to-pytest-bdd/SKILL.md
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/.claude/skills/agent-spec-to-pytest-bdd/references/checkers.md
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/.claude/skills/agent-spec-to-pytest-bdd/examples/cafe/variant_results.py
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/eval/agent-spec/review-packet.md
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/eval/agent-spec/results/ans-1/spec-final/claims.md
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/eval/agent-spec-to-pytest-bdd/blind-1/report.md
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/eval/agent-spec-to-pytest-bdd/blind-1/spec_findings.json
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/tasks/037.json
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/tasks/053.json
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/tasks/060.json
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/tasks/083.json
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/tasks/084.json
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/tasks/085.json
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/tasks/088.json
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/tasks/reviews/050-1.md
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/tasks/reviews/051-2.md
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/tasks/reviews/066-1.md
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/tasks/reviews/084-2.md
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-087/tasks/advice/050-1.md
