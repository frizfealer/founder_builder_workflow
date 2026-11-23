# trial.json

One file per trial at `eval/<skill>/results/<label>/trial.json`, written by the trial runner at
the end of the run. `grade.py` reads only this file; the markdown beside it is for humans and
judges. Numbers come from the harness (task notifications, timestamps, the checker), never from
the agent's memory of them.

```json
{
  "schema": 1,
  "label": "full-new-3",
  "kind": "full",                       // a key of grading.json "kinds"
  "legacy": false,                      // true when built by legacy_extract.py
  "skill_commit": "e622e24",            // git rev of the skill under test
  "effort": "high",                     // the session's effort level; subagents inherit it
  "session_model": "opus",              // the session's model alias; subagents inherit it unless dispatched otherwise
  "wall_clock_s": 1588,                 // first round start to last round end
                                        // kind build2: step 1 start to step 5 end, as run.log records them
  "rounds": [
    {"n": 1, "start": "2026-11-08T15:23:37Z", "end": "2026-11-08T15:35:15Z", "seconds": 698,
     "merged": 18, "kept": 14, "dropped": 4, "preexisting": 0, "unknown_kept": 0,
     "important_kept": 11, "header_count": {"merged": 18, "important": 15, "nit": 3}}
  ],
  "integrity": {"script_errors": 0, "checker_zero_errors_seen": true, "asked_user": false},
  "subagents": [
    {"round": 1, "role": "finder: faithfulness", "kind": "finder",   // finder | verifier | other
     "step": "4",                       // kind build2: the skill step the subagent ran in ("2", "3.4", "4", "4.5"); a finder
                                        // or verifier is "4" even where subagent-stats.md (PROMPT-build2.md rule 13) lists
                                        // its substep (4.3, 4.4); round is 0 before step 4
     "codex": false, "model": "opus",   // alias as dispatched: opus | sonnet | haiku | codex; costs via grading.json model_rates
     "tool_uses": 8, "duration_ms": 128993, "tokens": 134288,
     "tokens_in": 120000, "tokens_out": 9000, "tokens_cache_read": 5288}   // when the harness reports the split; tokens stays the total
  ],
  "findings": [
    {"id": "R1-01", "round": 1, "class": "Lies", "severity": "Important",
     "location": "CO-A3 failure row ...", "quote": "...",
     "kept": true,                      // true kept, false dropped, null pre-existing/unknown
     "verified": true,                  // true when a verifier ruled on it; false when it went straight to fix
     "status": "fixed"}                 // fixed | answered | open | dropped | pre-existing
  ],
  "final_spec": "results/<label>/spec-final",  // kind build2, skill writes a spec folder: path from eval/<skill>/ to the copy of the final spec folder
  "stand_in": {"questions": 20, "answered_by_record": 11, "answered_by_stand_in_default": 9},
                                        // kind build2: the questions put to the owner stand-in, and how many of them
                                        // interview-log.json logs as answered_by "record" and as "stand-in default"
                                        // (PROMPT-build2.md rule 6)
  "checker_final": "0 errors; States: ...; Scenarios: 45 (39 model path); ...",
                                        // kind build2: the checker's final count line, as the hand-back reply after rule 19
                                        // of PROMPT-build2.md gives it: the lines of the checker's last run in run.log
                                        // (rule 14) joined by "; ", leaving out the "Listed on policy.md" line and the
                                        // Scenarios line's "; one-path share" part
  "warnings": []                        // anything the writer could not determine
}
```

Rules for the writer:

- `script_errors` counts failures of scripts that ship with the skill under test (its checker,
  its lints). A helper the runner wrote during the run does not count.
- `kept` is the verifier/decision outcome, not the finder's opinion. Pre-existing findings are
  `kept: null`, `status: "pre-existing"`.
- `wall_clock_s` excludes waiting for a subagent after the last round ended.
- Kind `build2`: `wall_clock_s` is step 1 start to step 5 end, as rule 19 of
  `eval/agent-spec/PROMPT-build2.md` says; the exclusion above does not apply.
- A subagent that never returned still gets a row, with `tool_uses` and `duration_ms` null.
- Round-2-only kinds start at round 2; `rounds` then has no `n: 1`.

Per-round snapshots of the artifact live beside it in `rounds/round<N>-<artifact>` (round0 = before round 1). Judge verdicts live in `judge/<metric>.verdict.json`; `grade.py` writes the task
file `judge/<metric>.task.md` when the verdict is missing.

A trial of kind `build2` records as the Record list of `eval/agent-spec/PROMPT-build2.md` says:
when the skill writes a spec folder, it saves each round's snapshot as the folder
`rounds/round<N>/`, holding the whole spec folder (round0 included), and copies the final spec
folder to `spec-final/`, which `final_spec` points at; when the skill writes one file, it saves
`rounds/round<N>-<artifact>` and `agent-spec-final.md`.
