RECHECK: COMMAND

**Command:**
`grep -n 'str(AGENT_SPEC_CHECK)' .claude/skills/manage/scripts/checks.py && grep -nE 'return res\["fallback_states"\][[:space:]]*$' .claude/skills/manage/scripts/checks.py`

It stands for the same part of done_means line (1): "read from agent-spec's check.py and not counted a second way". The first grep matches `.claude/skills/manage/scripts/checks.py:1188`, where the code runs `AGENT_SPEC_CHECK` with `--json`. The second grep matches `.claude/skills/manage/scripts/checks.py:1197` (`return res["fallback_states"]`).

**Why:** The line still holds. The old command was looking for text that the fix pass removed on purpose.

- **Where the value comes from:** In `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-183/.claude/skills/manage/scripts/checks.py`, lines 1188-1189 run agent-spec's check.py, the `AGENT_SPEC_CHECK` defined at line 1146. Line 1194 loads its JSON output, and line 1197 returns check.py's `fallback_states` unchanged.
- **What the fix changed:** It dropped `or {}` from line 1197, so check.py's `None` (the model names no FALLBACK) now passes through as `None`. The docstring at lines 1174-1177 says the same: "None, as check.py gives it, when the model names no FALLBACK, so no count is made". The second grep in the old command wanted the old `or {}` wording, so it was bound to fail on the fixed branch.
- **No second count:** `fallback_line` (lines 1200-1219) only takes `len()` and does set comparisons on check.py's own list of states. It builds no other list of states.

The corrected second grep matches the line whether or not `or {}` is there, so it keeps testing that the value comes from check.py's JSON.
