RECHECK: COMMAND

**Command:**
```
python3 -c 'import sys; s=open(".claude/skills/manage/commands/manage.md").read(); a=open(".claude/skills/manage/agents/advisor.md").read(); p=" ".join(s.split("**The builder\x27s decisions (advisor, job c).**")[1].split("\n\n")[0].split()); nv=" ".join(a.split("## Never")[1].split()); sys.exit(0 if "on a line none of whose verifiers is \x60you\x60, dispatch a fresh \x60manager-advisor\x60 for job (c)" in p and "A decision that changes a line whose verifier is \x60you\x60 goes to no advisor" in p and "Never give the advisor a line whose verifier is \x60you\x60." in s and "Rule on a line whose verifier is \x60you\x60." in nv else 1)'
```
This tests line (2), and it matches these lines:
- Job (c) only goes to the advisor for a line none of whose verifiers is `you`: /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-219/.claude/skills/manage/commands/manage.md:179-180.
- A decision on a line whose verifier is `you` goes to no advisor: manage.md:187-188. Both lines are inside the job (c) paragraph, which starts at the heading on manage.md:176 and ends at the blank line manage.md:191. That is the text `p` reads, with whitespace collapsed, so the line break inside each phrase does not matter.
- Job (a) is never given a line whose verifier is `you`: manage.md:238. The sentence is whole on that one line.
- advisor.md forbids the advisor to rule on such a line: /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-219/.claude/skills/manage/agents/advisor.md:111, under `## Never` at advisor.md:109.

Each split marker appears exactly once in its file (the heading at manage.md:176 and `## Never` at advisor.md:109), so `[1]` reads the intended section.

**Why:** The command was written for commit e0f7025. Its first test looked for the phrase "on a line whose verifier is not `you`, dispatch a fresh `manager-advisor` for job (c)". Commit d5bda55 applied the review's minor finding 3, so manage.md:179 now reads "on a line none of whose verifiers is `you`, dispatch a fresh". The old phrase is no longer in the text, so the command exits 1 on that test alone.

The rewording is stricter, and line (2) still holds:
- manage.md:179 sends a decision to the advisor only when no verifier of the line is `you`.
- manage.md:187-188 sends a decision on a line whose verifier is `you` to no advisor; it goes into the park question.
- manage.md:238 still keeps such a line from job (a).

The command's other two tests (manage.md:238 and advisor.md:111) still match the files as they stand. The only failing test was the stale phrase.

I also added one test that the old command lacked: the "goes to no advisor" sentence at manage.md:187-188. It checks the exclusion itself, not only the sentence that dispatches job (c).
