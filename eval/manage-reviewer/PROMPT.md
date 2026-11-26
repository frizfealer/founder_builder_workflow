Run one trial of the manager's reviewer on the frozen cases. Label: <label>

The trial is one fresh `manager-reviewer` per case. A reviewer is read-only, so you, the agent
running this prompt (the runner `/trial` step 2 dispatches, `/setup-eval` step 5 included),
dispatch each one and record its result; a runner that cannot start an agent stops and says so.
The scratch dir `/trial` gives you is not used: each case's worktree is under
`build/review/<label>/`. Run every command from the repo root. Do not ask me anything, and do not
let the trial ask: a reviewer has no question to put to anyone. No command of this prompt calls a
paid API, and you run none that does.

Setup:
1. Run `python3 eval/manage-reviewer/scripts/cases.py check`. If it exits non-zero, stop and say
   so with its output: a case that does not hold is a fault of the measurement, fixed with the
   owner, and the baseline is run again on it.
2. Run `python3 eval/manage-reviewer/scripts/trial.py prepare <label>`. For each case it builds a
   detached worktree holding the case's work, writes the reviewer's brief to
   `eval/manage-reviewer/results/<label>/<case>/brief.md`, and prints the path of the copy the
   reviewer reads, beside its worktree.

Run:
3. For each case, dispatch one Agent: `subagent_type` `manager-reviewer`, description
   `eval manage-reviewer: <label> case <case>`, `model` the value of the `model:` line of
   `.claude/skills/manage/agents/reviewer.md`, read from the file now, so it runs as in a real
   run, and as its prompt exactly this line, with the path `prepare` printed for the case:
   `You review one task's branch for the manager. Your brief is the file <path>: read it in full first, then review as it says, and reply in your return form.`
   Dispatch them all at once; each has its own worktree and folder.
4. Wait for every task notification.

Record, in `eval/manage-reviewer/results/<label>/<case>/` for each case:
5. `reply.md`: the reviewer's reply, word for word, written with the Write tool.
6. `usage.json`: run `python3 eval/manage-reviewer/scripts/trial.py record <label> <case>
   --tokens <n> --tool-uses <n> --duration-ms <n>` with `subagent_tokens`, `tool_uses` and
   `duration_ms` from the case's task notification, never from memory.
7. Run `python3 eval/manage-reviewer/scripts/trial.py finish <label> --effort <level>
   --session-model <alias>`. `--effort` is the reviewer's effort, the `effort:` of
   `.claude/skills/manage/agents/reviewer.md`, unless `CLAUDE_CODE_EFFORT_LEVEL` is set;
   `--session-model` is the alias of the session's model. It runs each command each reply names
   in its case's worktree and saves the exit codes in `commands.json`, writes `trial.json`, and
   removes the worktrees; it skips a command that would change what every worktree of the clone
   shares. It can take some minutes: the commands include test suites.

Then reply with each case's verdict line and the script's output.
