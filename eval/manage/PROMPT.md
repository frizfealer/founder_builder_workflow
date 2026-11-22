Run one trial of the manager's advisor, job (e), on the frozen cases. Label: <label>

The trial is one native subagent, a fresh `manager-advisor`. It is read-only, so you, the agent
running this prompt (the runner `/trial` step 2 dispatches, `/setup-eval` step 5 included),
dispatch it and record its result. The scratch dir `/trial` gives you is not used. Run every
command from the repo root. Do not ask me anything, and do not let the trial ask: the advisor has
no question to put to anyone.

Setup:
1. Run `python3 eval/manage/scripts/cases.py`, then `git diff --exit-code -- eval/manage/cases.json`.
   If cases.json changed, stop and say so: a new case or label is a change of the measurement,
   made with the owner, and the baseline is run again on it.
2. Create `eval/manage/results/<label>/` and write the brief into it:
   `python3 eval/manage/scripts/trial.py brief > eval/manage/results/<label>/brief.md`. The brief
   is `advisor-brief.md` filled with the cases of kind `item` of cases.json, in order, the
   sections "What needs the owner: four reasons" and "What reaches the owner" of
   `.claude/skills/manage/SKILL.md`, and `DECISIONS.md`, all as they stand. Cases of kind `park` are not replayed: the brief the advisor was given
   before a park is not saved.

Run:
3. Dispatch one Agent: `subagent_type` `manager-advisor`, description
   `eval manage: advisor (job e) <label>`, as its prompt the text of `brief.md`, exactly, and no
   `model`. The advisor then runs on the `model:` of `.claude/skills/manage/agents/advisor.md`, as
   job (e) does in a real run, and `trial.py save` records that line. If your own rules require a
   `model` on every Agent call, pass the value of that `model:` line, read from the file now.
   Trials of one set may run in parallel; each has its own label and folder.
4. Wait for its task notification.

Record, in `eval/manage/results/<label>/`:
5. `reply.md`: the advisor's reply, word for word, written with the Write tool.
6. `trial.json`: run `python3 eval/manage/scripts/trial.py save <label> --tokens <n>
   --tool-uses <n> --duration-ms <n> --effort <level> --session-model <alias>`, with `subagent_tokens`,
   `tool_uses` and `duration_ms` from the task notification, never from memory. `--effort` is the
   advisor's effort, the `effort:` of `.claude/skills/manage/agents/advisor.md`, unless
   `CLAUDE_CODE_EFFORT_LEVEL` is set; `--session-model` is the alias of the session's model. The
   script maps item i of the reply to the i-th case of the brief, sets `skill_commit` to the last
   commit of the manage skill or `DECISIONS.md`, and records a reply out of form or a changed brief
   as an integrity failure in `warnings`.

Then reply with the ruling line of each item and the script's output.
