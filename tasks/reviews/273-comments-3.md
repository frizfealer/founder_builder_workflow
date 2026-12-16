COMMENTS: 2 findings
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-273-2/.claude/skills/manage/scripts/checks.py:1753-1754: "A command that reads TASKS_DIR, as TASK_LINT does, may still give another result after the real merge; that is accepted (task 273), and the lint that opens the next run shows it.": the last clause covers only the lint, but the sentence is about every command that reads TASKS_DIR. The manager's own verify.txt runs the pytest suite, and .claude/skills/manage/tests/test_token_guess.py:91-93 asserts on the real tasks/229.json. Step 1 of commands/manage.md (line 78) runs `tasks.py lint`, not that suite, so a change there would not show. Say that the next run's lint shows a lint problem only, for example "a lint problem shows in the lint that opens the next run". Fails "Document What Code Cannot Say" (the comment does not match what happens).
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-273-2/.claude/skills/manage/scripts/tasks.py:159-160: "The list is closed: a line in any other words passes, and a wording joins it only after a run shows it did harm (owner, 2026-12-16).": this is the same rule, nearly word for word and with the same date, as .claude/skills/manage/references/task-fields.md:142-143 ("Lint passes every other line; a wording joins the two only after a run shows it did harm (owner, 2026-12-16)."). The sentence before it already sends the reader to that section for the reason. Keep the rule on the page and let the comment say that the section has the reason and the rule for adding a wording. Fails "Put Knowledge in One Place".

**Read:** all under /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-273-2/
- .claude/skills/manage/scripts/checks.py
- .claude/skills/manage/scripts/tasks.py
- .claude/skills/manage/tests/conftest.py
- .claude/skills/manage/tests/test_reviewer_commands.py
- .claude/skills/manage/tests/test_routing.py
- .claude/skills/manage/tests/test_verify.py
- .claude/skills/manage/tests/test_verify_reads.py
- .claude/skills/manage/tests/test_verify_record.py
- .claude/skills/manage/tests/test_verify_times.py
