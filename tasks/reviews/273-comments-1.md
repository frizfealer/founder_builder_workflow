COMMENTS: 9 findings

Paths are relative to /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-273. `S` = `.claude/skills/manage`.

- S/scripts/checks.py:1751-1752: "0 with no merge and no command: the code its commands passed on is the code the real merge gives.": Document What Code Cannot Say. The reason is stated as a fact this function does not secure. It returns 0 whether or not any command passed: with no verify record, with a failed one, or with one on another commit (`on_head` False). `S/tests/test_routing.py:274-280` shows 0 with no record at all. The missing half is in S/SKILL.md:469-470: the merge hook still demands the record. "The code" also leaves out that files under tasks/ may differ on the merged tree, and TASK_LINT, now in every pass, reads them.
- S/scripts/checks.py:141-143 and 1751-1752: "When the working branch changed only files under tasks/ since the branch was cut, it merges and runs nothing, says so and exits 0" / "When base changed only files under TASKS_DIR since the branch was cut (changed_since_cut), 0 with no merge and no command": Put Knowledge in One Place. The same rule is written twice in one file, and again in S/SKILL.md:467-470 and S/commands/manage.md:417-419. The docstring needs only the reason; the usage text can own the rule.
- S/scripts/checks.py:2002-2004 (also 1877-1878): "each command once however many lists hold it, and TASK_LINT; then each command of extra, but for one that repeats (repeated) those before extra: it is not run, and the message and the record name the ones that stand for it.": Put Knowledge in One Place. The first clause copies verify_plan's docstring (1877-1878), whose result this function runs. The rest copies the usage text at 158-160 and 173-174, and S/SKILL.md:500-505. A change to which commands run must be made in all of them. "The commands of verify_plan, then those of extra that repeat none of them" is enough.
- S/scripts/checks.py:1814-1815, 1878 and 2066-2067: "and the label it has when no list that runs holds it" / "TASK_LINT, labelled EVERY_PASS, unless one of them is that command" / "EVERY_PASS for TASK_LINT when no list held it": Put Knowledge in One Place. One fact about the label is stated three times in one file. The constant's comment can own it.
- S/scripts/checks.py:2101-2102: "empty in a record written before task 252, which held none, as a run started before it does.": Document What Code Cannot Say (stale). Task 252 is Done (2026-12-14) and a new run starts with no record, so the present-tense "a run started before it does" describes a run that no longer exists. `.git/manage-verify-history` holds no record without runs either. The sentence gives a reason for the `if entries else []` branch that no longer applies.
- S/scripts/tasks.py:161-162: "FOLDER_LISTS is such a list as text names it: each, every, all or any with no "of", "the" or the like before verify.txt": Document What Code Cannot Say (contradicts the code). FOLDER_LISTS at line 169 also matches `all the verify.txt`, and `S/tests/test_routing.py:192` ("all the `verify.txt` files") depends on it. A reader of the comment would expect that text to pass.
- S/scripts/tasks.py:159-160 and S/tests/test_routing.py:162: "in task 261 it ran 13 commands of folders the task did not touch, about 16 minutes" / "which made task 261 run 13 commands too many": Put Knowledge in One Place. The history is owned by the `motivation` of tasks/273.json:5 and is also in S/references/task-fields.md:137-138. "(task 273)", already in the comment, points to it.
- S/tests/test_verify.py:67 and S/tests/test_reviewer_commands.py:247: "the fourth: the task lint" / "the fifth: the task lint": Document What Code Cannot Say (wrong as written). The lint does not run in that place. In test_verify.py it runs third, before the given `seq 1 50`. In test_reviewer_commands.py it is first in the record, as line 155 of the same file says ("the task lint first"). "One of them the task lint" would be true.
- S/tests/test_routing.py:73, 138, 147, 155, 250: "Should run the whole given check after the lists when any part of it is not a listed command in the same folder." / "Should run the lint once, under the skill's label, when the skill's list holds it and the builder gives it as its check." / "Should exit 1 and record failed for a branch whose task file does not lint, though it touches no folder with a list." / "Should match a command of the manager's real verify.txt, so a pass that runs that list runs the lint once." / "Should merge and run the commands when the working branch changed one file outside tasks/ besides one under it.": Document What Code Cannot Say. Each is a test docstring that repeats its test's name, and what it adds is in the asserts or the parametrize values below it. The one at 155 also copies its reason from S/scripts/checks.py:1815.

**Read:**
- S/scripts/checks.py
- S/scripts/tasks.py
- S/tests/conftest.py
- S/tests/test_adds_tasks.py
- S/tests/test_parallel.py
- S/tests/test_reviewer_commands.py
- S/tests/test_routing.py
- S/tests/test_verify.py
- S/tests/test_verify_reads.py
- S/tests/test_verify_record.py
- S/tests/test_verify_times.py
