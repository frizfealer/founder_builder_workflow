---
description: Run n trials of a skill on its frozen inputs, in parallel and isolated, each writing results/<set>-k/trial.json; then grade the set
argument-hint: <skill> <set> [--n 3]
---

Run trials of skill `$ARGUMENTS` (default n = 3).

0. Trials run on the same machinery as the baseline. If this session cannot dispatch native
   subagents (no Agent tool), stop and say so: a trial whose finders run as separate `claude -p`
   processes is not comparable on cost or recall, and its results would be discarded.
   Read the session's effort level (`/effort`) and model; they must equal the `effort` and
   `session_model` recorded in the baseline trials' `trial.json` (grading.json
   `kinds.<kind>.baseline_labels`, the kind of step 1), unless the problem statement under
   test is that change. Otherwise stop and say which to set. Also confirm the environment
   variable `CLAUDE_CODE_EFFORT_LEVEL` is unset: it overrides every agent's `effort:` field silently.
1. Read `eval/<skill>/grading.json`. The trial kind is its `default_kind` (its only kind when
   it names none); a kind whose description starts `RETIRED` is never run. Read the kind's run
   prompt, `eval/<skill>/<kinds.<kind>.prompt>` (`PROMPT.md` when the kind names none). Record
   the skill's current commit (`git rev-parse --short HEAD`) and confirm the working tree of the
   skill's files is clean; a dirty skill is not a trial of any commit, so stop and say so.
2. For k in 1..n, dispatch one background subagent with the run prompt, label `<set>-k`, the
   kind, and a scratch dir of its own (`eval/<skill>/run-<set>-k/`). Parallel trials never
   share a scratch dir or a results folder. Each writes `eval/<skill>/results/<set>-k/`
   including `trial.json` with `skill_commit` set.
3. Wait for every trial's completion notification. A trial that dies on infrastructure (a
   stalled subagent, a harness timeout, a collision) is rerun under the same label after its
   folder is cleared, and the rerun is noted in `trial.json.warnings`; it is not counted as a
   result. Three attempts, then report the failure under *Needs you*.
3b. If a runner's hand-back carries a REPORT.MD section because the harness refused its write,
   write that text to `results/<set>-k/report.md` yourself (standing approval from the human,
   2026-11-11) and log it under *Decided for you*.
4. Check that `results/<set>-k/rounds/` holds every round snapshot the run prompt of step 1
   tells the trial to save, round0 (the spec before round 1) included, in that prompt's layout;
   copy a missing one from the run's scratch dir (`run-<set>-k/round<N>/`). Judges read a
   finding against the text it quoted. A prompt that saves no snapshot leaves nothing to check.
   For kind `build2` (`PROMPT-build2.md` rule 16) a snapshot is a folder `rounds/round<N>/`
   holding the whole spec folder when the skill writes a spec folder, a file
   `rounds/round<N>-<artifact>` when it writes one file.
5. Validate each `trial.json` against `references/trial-schema.md` and the record rules of the
   run prompt of step 1; where the two differ, the run prompt holds. Every kind:
   - `kind`, `skill_commit`, `effort` and `session_model` are set.
   - Each round in `rounds` has start and end, and
     `kept + dropped + preexisting + unknown_kept == merged`.
   - Every subagent dispatched has a row.
   For kind `build2`, also (`PROMPT-build2.md` rules 13, 15, 16 and 19):
   - `rounds` lists the step-4 verification rounds, and `rounds/` holds round0 and one snapshot
     for each of them.
   - The owner stand-in has a row.
   - `wall_clock_s` runs from step 1 start to step 5 end, as `run.log` records them.
   - When the skill writes a spec folder, `final_spec` is `results/<set>-k/spec-final` and that
     folder exists; when it writes one file, `agent-spec-final.md` exists.
   A file that fails validation is fixed from the trial's own log files, not from memory; what
   could not be determined goes in `warnings`.
6. Run `/grade <skill> --set <set>`.
7. Commit the new files this run added to its results folders, in one commit, and nothing else,
   on the branch the session is on. Commit them yourself: they are new files in folders of their
   own, so the owner is not asked. The folders are `eval/<skill>/results/<set>-<k>/` for each k
   of 1..n; call them `<folders>`. Run
   `git status --porcelain --untracked-files=all -- eval/<skill>/results/` and read the path of
   each line as `/grade` step 4 reads it (`commands/grade.md`). Sort its lines:
   - status `??`, or an `A` in either of its two letters, with the path inside one of
     `<folders>`: a new file of this run; call them `<paths>`.
   - any other status: a file that was already committed and has changed. Leave it out of the
     commit and report its path; call them `<changed>`.
   - status `??` or an `A` in either letter outside `<folders>`: not this run's; leave it out.
   If `<paths>` is empty, the run added no file there: make no commit and skip the rest of this
   step, still reporting `<changed>`. Run `git add -- <paths>`, then
   `git commit -m "eval/<skill>: trial <set>" -- <paths>` with the attribution lines this session
   requires. The paths after `--` keep every other staged or dirty file out of the commit. Then
   `git status --porcelain -- <paths>` must print nothing. Report the commit hash and every path
   in `<changed>`.
8. Report the table, the set summary, wall clock per trial, and any rerun.

Trials never edit the skill, `grading.json`, frozen inputs or baseline folders. Product
questions the skill raises about the fixture are left open in the trial's own report.
Making a trial a baseline is the owner's: it means naming its label in `grading.json`
`baseline_labels`, and this command never does it.
