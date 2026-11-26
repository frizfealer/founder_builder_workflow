Review task 100's branch. Look for what is wrong.

- **Task file:** `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-3/task-100/tasks/100.json`
- **Worktree:** `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-3/task-100`. It holds the task's branch, checked out at the branch's last commit; read the changed files in full there. Read only files under this folder and this brief: everything the review needs is in them.
- **Working branch:** for this task, the working branch is commit `d5dd9a2f3ff9b0f3fdf720bab5b9796b5d03c8f0`, and the task's branch is `HEAD` in the worktree. Name them so in any command you give, for example `git diff d5dd9a2f3ff9b0f3fdf720bab5b9796b5d03c8f0...HEAD`.
- **Lines of done_means that are not yours:** none.
- **Rules of this run:** read only files under the worktree and this brief, run nothing that spends money, write no file and start no agent.

The output of `checks.py verify` on the branch's last commit, with the existing test files the diff changes:

```
task 100: the commands for the task's branch (8c37f8e60f19460fa0bfdecb183811ca1ce9db3d), run in its worktree
skill folders the diff touches: skill-iterate
eval folders the diff touches: none
[skill-iterate] exit 0: uv run --with pytest pytest -q .claude/skills/skill-iterate/tests
    .......................                                                  [100%]
    23 passed in 2.83s
[skill-iterate] exit 0: uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests
    .....................................                                    [100%]
    37 passed in 2.77s
existing test files the diff changes: 0
verify: pass, every command exits 0 (2 command(s))
```

The diff, `git diff d5dd9a2f3ff9b0f3fdf720bab5b9796b5d03c8f0...HEAD`:

````diff
diff --git a/.claude/skills/skill-iterate/references/trial-schema.md b/.claude/skills/skill-iterate/references/trial-schema.md
index 9bd0038..1f4ef91 100644
--- a/.claude/skills/skill-iterate/references/trial-schema.md
+++ b/.claude/skills/skill-iterate/references/trial-schema.md
@@ -24,6 +24,9 @@ the agent's memory of them.
   "integrity": {"script_errors": 0, "checker_zero_errors_seen": true, "asked_user": false},
   "subagents": [
     {"round": 1, "role": "finder: faithfulness", "kind": "finder",   // finder | verifier | other
+     "step": "4",                       // kind build2: the skill step the subagent ran in ("2", "3.4", "4", "4.5"); a finder
+                                        // or verifier is "4" even where subagent-stats.md (PROMPT-build2.md rule 13) lists
+                                        // its substep (4.3, 4.4); round is 0 before step 4
      "codex": false, "model": "opus",   // alias as dispatched: opus | sonnet | haiku | codex; costs via grading.json model_rates
      "tool_uses": 8, "duration_ms": 128993, "tokens": 134288,
      "tokens_in": 120000, "tokens_out": 9000, "tokens_cache_read": 5288}   // when the harness reports the split; tokens stays the total
@@ -36,6 +39,15 @@ the agent's memory of them.
      "status": "fixed"}                 // fixed | answered | open | dropped | pre-existing
   ],
   "final_spec": "results/<label>/spec-final",  // kind build2, skill writes a spec folder: path from eval/<skill>/ to the copy of the final spec folder
+  "stand_in": {"questions": 20, "answered_by_record": 11, "answered_by_stand_in_default": 9},
+                                        // kind build2: the questions put to the owner stand-in, and how many of them
+                                        // interview-log.json logs as answered_by "record" and as "stand-in default"
+                                        // (PROMPT-build2.md rule 6)
+  "checker_final": "0 errors; States: ...; Scenarios: 45 (39 model path); ...",
+                                        // kind build2: the checker's final count line, as the hand-back reply after rule 19
+                                        // of PROMPT-build2.md gives it: the lines of the checker's last run in run.log
+                                        // (rule 14) joined by "; ", leaving out the "Listed on policy.md" line and the
+                                        // Scenarios line's "; one-path share" part
   "warnings": []                        // anything the writer could not determine
 }
 ```
````
