RECHECK: COMMAND

**Command:**
```
grep -A1 "Before it marks anything, .run-start. exits 1 with one line naming the folder" .claude/skills/manage/SKILL.md | grep -q "the .git worktree repair. command that mends them when a worktree's"
```

**Why:**
Line (4) holds on the branch. The command failed only because its second grep still looks for the literal `git worktree repair <folder>`, and the fix pass removed that text on purpose.

- The run-start entry in `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-102-2/.claude/skills/manage/SKILL.md:370-374` names the check in one sentence. It starts "Before it marks anything, `run-start` exits 1 with one line naming the folder, both links and" (line 370) and ends "a record whose folder is gone is pruned as before." (line 374).
- That sentence names the repair command at line 371: "the `git worktree repair` command that mends them when a worktree's `.git` file and the repo's".
- A search of SKILL.md for `git worktree repair` finds only line 371. The string `git worktree repair <folder>` is not in the file, so the old command can never exit 0.
- The fix pass changed this wording because the recommended command now names a folder only in some cases (diff-102-fix.txt).

How the corrected command reads the file:
- `grep -A1` matches the opening of the sentence at SKILL.md:370 and passes that line plus line 371 to the second grep.
- The second grep matches line 371. Each `.` in the pattern stands for one backtick, around `run-start` on line 370 and around `git worktree repair` on line 371.
- Using `-A1` instead of two separate greps over the whole file means the repair-command text must be in the same sentence of the run-start entry, not anywhere in the file.
- The command exits 0 only when that sentence is in the run-start entry and names `git worktree repair` within it.
