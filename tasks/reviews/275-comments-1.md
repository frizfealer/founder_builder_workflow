COMMENTS: 15 findings

Paths are relative to the worktree /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-275. `M` is `.claude/skills/manage`. Everything was judged by reading; I ran nothing.

**Wrong or incomplete**
- M/scripts/checks.py:2612-2613: "Raises ValueError when it cannot tell: not a deploy task in progress, no active run, or base does not hold live.": the list reads as complete but leaves out three cases. It also raises when a task it depends on is not Done or the definition was not there at run-start (2614-2616, from `check_builder`), and when the product has no guide or no Blueprint (2585-2587, from `deploy_refusals`). Fails "Document What Code Cannot Say": an interface comment says what a caller must know.
- M/scripts/deploy.py:77-78: "One line for each thing an added migration file does beside creating a table, adding a column or adding an index.": it also returns a line for a file that is not `.sql` (79-80) and for one whose string or comment has no clear end (83-84). Neither is a thing the file does. Fails "Document What Code Cannot Say": the contract is incomplete.
- M/tests/test_deploy.py:36: "Should keep Render's prefix out of the tools line of the builder, the reviewer and the advisor.": the assertion on line 37 refuses every tool starting `mcp__`, not only Render's. The rest repeats the test's name and its parametrize list. Fails "Document What Code Cannot Say".
- M/tests/test_deploy.py:159: "the habit tracker's own: sign-in, archived habits, chosen habits, and two columns in one statement": the first three match the migrations, but the fourth (line 163, `colour numeric(10, 2)`, `ADD icon text`) is not the habit tracker's. Its `1797120000000_habit-looks.sql:7-10` adds three columns, with `colour text`. Fails "Document What Code Cannot Say": it misstates where the case comes from.

**The same fact kept by hand in two or more places**
- M/scripts/checks.py:41-48: "Exit 1, naming the park reason, when a migration added since does anything but create a table, add a column or add an index, when the product's render.yaml names an environment variable its DEPLOY.md does not record as entered, or when the push would carry a change to another product's render.yaml; 2 when it cannot tell.": M/SKILL.md:355-371 holds the same refusal conditions and exit codes in more detail, and examples/habit_tracker/DEPLOY.md:189-190 holds two of them again. A new refusal has to be added in each. Fails "Put Knowledge in One Place".
- M/scripts/checks.py:34-39 and 2562-2564: "manager-deployer for a deploy task (one with deploys), manager-builder for any other; exit 1 for a deploy task that depends on a task not Done, or when the deploy builder's definition was not on the working branch as the run started" and "DEPLOYER for a deploy task, one with deploys, and then ok only when every task it depends on is Done and the session can know the agent; BUILDER for any other.": the rule is written twice in this file and again at M/SKILL.md:351-354. Fails "Put Knowledge in One Place".
- M/scripts/checks.py:2651-2654: "While a run is active it refuses git push unless it is the deploy builder's (push_refused), git clean, a forced branch deletion unless it is the manager's cleanup step ...": this is the hook's refusal list again, already in the same file's usage text (217-230) and at M/SKILL.md:434-461. This change had to edit all three. Fails "Put Knowledge in One Place".
- M/scripts/deploy.py:7-8: "The paragraph of the guide that records which environment variables have their value in Render: from a line that starts so to the next blank line, every word in backticks.": M/SKILL.md:363-365 states the same format (the paragraph that starts `Entered in Render`, each name in backticks). Neither place points to the other. Fails "Put Knowledge in One Place".
- M/scripts/deploy.py:30-31: "cut as node-pg-migrate 9.0.1 cuts it (src/sqlMigration.ts)": the cut does match the installed 9.0.1. But the version belongs to examples/habit_tracker/web/package.json:19, and no test compares the two, so an upgrade leaves this sentence, and perhaps the cut, stale unnoticed. Fails "Put Knowledge in One Place": a hand-kept copy needs a check that fails on drift.
- M/scripts/tasks.py:84-85: "deploys: the product folder whose existing service the task redeploys. Having it makes a task a deploy task, the only kind the deploy builder takes (checks.py builder, task 275).": M/references/task-fields.md:19 owns the field's meaning and M/SKILL.md:40-41 defines a deploy task. Both already say this. Fails "Put Knowledge in One Place".

**Says only what the name or body says** (all fail "Document What Code Cannot Say")
- M/scripts/deploy.py:94: "The names the deploy guide records as entered in Render (ENTERED).": repeats `entered_names(guide)`, and the comment on `ENTERED` (7-8) holds the rest.
- M/tests/test_deploy.py:30: "Should give the deploy builder its file and command tools and, of Render's, the six, so that any other tool, with Render's prefix or not, fails this.": repeats `test_deployer_holds_exactly_six_tools_of_renders` and the `==` against the full list on line 31.
- M/tests/test_deploy.py:41: "Should link the definition into .claude/agents/ under its name, as the others are, and list that link as protected.": repeats `test_deployer_is_linked_named_and_protected` and its three assertions.
- M/tests/test_deploy.py:103: "Should take a task without deploys while a task it softly depends on is open, as before.": repeats `test_soft_dependency_still_holds_no_other_task_back`.
- M/tests/test_deploy.py:371: "Should state each rule of the deploy where its reader meets it.": adds nothing to `test_pages_state_the_deploy` and its table of pages and sentences.

**Read:**
- M/scripts/checks.py
- M/scripts/deploy.py
- M/scripts/tasks.py
- M/tests/test_comment_review.py
- M/tests/test_deploy.py

All 128 listed lines were judged. The section marks `(2)` to `(6)` in test_deploy.py got no finding: other test files in the folder mark the lines of their task's `done_means` the same way. The comment at checks.py:2599-2600 got none either: it gives a reason the code cannot, and café `DEPLOY.md` step 7 (lines 129-132) supports it.
