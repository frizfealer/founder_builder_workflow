---
description: One graded iteration on a skill — advisor proposes, editor applies on a branch, trials run, grade, REPORT.md; asks the human once, at the end
argument-hint: <skill> "<problem statement>" [--set <set>] [--n <n>]
---

Run one iteration of `skill-iterate` on skill `$ARGUMENTS`. Read
`.claude/skills/skill-iterate/SKILL.md` and `references/escalation.md` first. The human is
not watching; everything they must read goes in `REPORT.md`, and the run stops mid-way only
for escalation cases 3 and 4.

Preconditions, checked before anything else; any failure ends the run with a one-line reason:
- `eval/<skill>/grading.json` names exactly as many baseline labels as the `trials` of the
  kind this iteration will run (its `default_kind`, the kind `/trial` runs; `trials` per
  `references/grading-schema.md`), each with a `trial.json` and complete judge verdicts.
- The skill's working tree is clean and `eval/<skill>/EXPERIMENTS.md` has no entry whose
  trials are ungraded (rule 1: one change at a time).
- The problem statement names a metric in `grading.json` that should move.

Where it runs: steps 1–3 (propose, apply, resolve flags) run anywhere; steps 4–5 need native
subagents on the baseline's machinery (rule 7). In a session without them (a cloud session),
say so in the first line of your reply, do steps 1–3, push the branch, and end with the exact
`/trial` and `/grade` commands to run locally; do not substitute other machinery.

Set defaults: `--set` = `it<N>` where N is one more than the highest `it*` set in
`results/`; `--n` = that kind's `trials`. The branch is `iterate/<skill>/<set>`.

## 1. Propose

Dispatch `skill-advisor` with: the problem statement; the latest grade table
(`grade.py eval/<skill>`); the paths of `DECISIONS.md`, `eval/<skill>/EXPERIMENTS.md`,
`eval/<skill>/grading.json`, the skill folder, and the results folders the problem refers to.
It returns one edit prompt (file, paragraph, replacement text, hypothesis naming the metric,
what must not change, commit message). If it returns a measurement change or says the idea
was already tried and failed, write that under *Needs you* and stop.

## 2. Apply

Dispatch `skill-editor` with the edit prompt and the branch name. It applies the edit
exactly, runs the skill's checks, commits, and returns the commit and its inconsistency list.

## 3. Resolve flags

If the list is non-empty, send it to the advisor; it returns follow-up edits or "intended,
because …" per flag. Dispatch the editor again with the follow-ups. Two rounds at most. Flags
still open after round two are ruled on by the advisor, not the human: a wording or consistency
flag gets a final one-line fix applied by the editor before the trial and is logged under
*Decided for you*; a flag that would change what the skill does goes under *Needs you* with a
recommendation. The two-round cap limits editor churn, not the advisor's authority.

## 4. Trial

`/trial <skill> <set> --n <n>` on the branch. Reruns on infrastructure failure or a failed
validity command follow `/trial`'s own rules. When `/trial` stops the set ungraded, skip steps 5
and 6 and put the stop under *Needs you* in step 7. Step 7's `EXPERIMENTS.md` entry then records
the stop in place of grade table rows and a verdict. It is an entry whose trials are ungraded, so
it holds up the next `/iterate` (the second precondition) until the human rules on the stop; that
is intended, since the set's measurement is in doubt.

## 5. Grade

`/grade <skill> --set <set>`. All judge cells must hold numbers before step 6.

## 6. Verdict

Send the advisor the set summary and the baseline rows. It returns the verdict line:
PASS, FAIL or INCONCLUSIVE, naming the deciding metric with its worst value against the
baseline worst, plus the hypothesis check: did the named metric move the predicted way in
every trial?

## 7. Record

- `eval/<skill>/results/<set>/REPORT.md` per `references/report-template.md`. *Needs you*
  always ends with the merge / revert / next-problem question and the branch name.
- Append an entry to `eval/<skill>/EXPERIMENTS.md`: hypothesis, change (commit), trials,
  grade table rows, verdict. Commit `results/<set>/` and `EXPERIMENTS.md` on the branch.
- Log under *Decided for you* every choice not in the instructions: set name, scratch layout,
  how a stalled subagent was handled, which flag answers were "intended".

Never: edit the skill yourself (the editor does); edit `grading.json`, the key, frozen inputs,
baseline folders or `grade.py` (case 1); push, kill processes outside the trials, or delete
results (cases 3–4); merge the branch (the human's question).

Report in one message: the verdict line, the set's worst values against the baseline, the
branch, and the path of `REPORT.md`.
