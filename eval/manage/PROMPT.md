Run one trial of the manager's advisor, job (e), on the frozen cases. Label: <label>

The trial is one native subagent, a fresh `manager-advisor`. It is read-only, so the session that
runs `/trial` (or the builder running `/setup-eval` step 5) dispatches it and records its result;
there is no runner agent between them and no scratch dir. Run every command from the repo root. Do
not ask me anything, and do not let the trial ask: the advisor has no question to put to anyone.

Setup:
1. Run `python3 eval/manage/scripts/cases.py`, then `git diff --exit-code -- eval/manage/cases.json`.
   If cases.json changed, stop and say so: a new case or label is a change of the measurement,
   made with the owner, and the baseline is run again on it.
2. Create `eval/manage/results/<label>/` and write the brief into it:
   `python3 eval/manage/scripts/trial.py brief > eval/manage/results/<label>/brief.md`. The brief
   is `advisor-brief.md` filled with the cases of kind `item` of cases.json, in order, the section
   "What reaches the owner: three tests" of `.claude/skills/manage/SKILL.md` and `DECISIONS.md`,
   both as they stand. Cases of kind `park` are not replayed: the brief the advisor was given
   before a park is not saved.

Run:
3. Dispatch one Agent: `subagent_type` `manager-advisor`, `model` `fable`, description
   `eval manage: advisor (job e) <label>`, and as its prompt the text of `brief.md`, exactly.
   `fable` is the `model:` of `.claude/skills/manage/agents/advisor.md`, the model the advisor
   runs on in a real run, where job (e) is dispatched with no model; if that line changes, this
   one changes with it.
   Trials of one set may run in parallel; each has its own label and folder.
4. Wait for its task notification.

Record, in `eval/manage/results/<label>/`:
5. `reply.md`: the advisor's reply, word for word, written with the Write tool.
6. `trial.json`: run `python3 eval/manage/scripts/trial.py save <label> --model fable --tokens <n>
   --tool-uses <n> --duration-ms <n> --effort <level> --session-model <alias>`, with `subagent_tokens`,
   `tool_uses` and `duration_ms` from the task notification, never from memory. `--effort` is the
   advisor's effort, the `effort:` of `.claude/skills/manage/agents/advisor.md`, unless
   `CLAUDE_CODE_EFFORT_LEVEL` is set; `--session-model` is the alias of the session's model. The
   script maps item i of the reply to the i-th case of the brief, sets `skill_commit` to the last
   commit of the manage skill or `DECISIONS.md`, and records a reply out of form or a changed brief
   as an integrity failure in `warnings`.

Then reply with the ruling line of each item and the script's output.
