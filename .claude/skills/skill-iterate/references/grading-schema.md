# grading.json

One per managed skill at `eval/<skill>/grading.json`. Changing it is a human decision
(escalation case 1). Dependency-free JSON so `grade.py` runs under any Python.

```json
{
  "skill": "<name>",
  "fixture": "<one sentence: what frozen input the skill runs on>",
  "default_kind": "<kind>",
  "kinds": {
    "<kind>": {"description": "...", "prompt": "<run prompt, relative to eval dir>",
               "runner": "background|session",
               "trials": 3, "baseline_labels": ["<label>", "..."]}
  },
  "key": {
    "<kind>": {"file": "<path relative to eval dir>", "ids": ["..."]}
  },
  "judge_context": {
    "spec_for_kind": {"<kind>": "<frozen artifact the findings refer to>"},
    "packet": "<inputs the reviewers were given>",
    "inputs": ["..."],
    "verifier_brief": "<rubric the false-positive judge applies>",
    "key_brief": "<rubric the key_recall judge applies>"
  },
  "tolerance": 0.10,
  "metrics": [
    {"name": "...", "kind": "code|judge", "gate": true, "direction": "lower|higher|pass|report",
     "min": 0.75, "max": 1, "about": "..."}
  ]
}
```

- **kinds** — trial shapes that are comparable with each other. A trial is graded only against
  baselines of its own kind.
- **default_kind** — the kind `/trial` runs and whose baseline `/iterate` checks. Optional when
  the file has one kind, which is then the default.
- **prompt** (on a kind) — the run prompt `/trial` gives each trial of that kind, a path relative
  to the eval dir; `PROMPT.md` when absent.
- **runner** (on a kind) — who runs the run prompt of each trial of that kind, read by `/trial`
  step 1. `background`, the default when absent: `/trial` dispatches one background subagent per
  trial as its runner, the trials side by side. `session`: the session running `/trial` is the
  runner and runs the trials itself, one after another. `session` marks a kind whose trial starts
  agents of its own: the agents under test are ones the run prompt has the runner dispatch, not
  the runner's own work, as in `eval/manage`. A background runner started by an agent sits at the
  repo's nesting cap (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` in `.claude/settings.json`) with no
  Agent tool, so it could not start them; the session running `/trial` can.
- **RETIRED** — a kind whose `description` starts `RETIRED` is never run by `/trial`; its result
  folders still grade. Follow the prefix with the date and the reason, e.g.
  `RETIRED 2026-11-15: replaced by build2, because ...`.
- **trials** (on a kind) — the number of trials in a set of that kind: the baseline `/setup-eval`
  runs, `/trial`'s default `--n`, and the baseline labels `/iterate` asks for. An integer of at
  least 2, 3 when absent; `grade.py` exits 2 on any other value. One trial shows no run-to-run
  spread, so a change could not be told from luck. Choosing the number is the human's
  measurement decision; a new number needs a new baseline of that many trials.
- **baseline_labels** — results folders of the skill *before* the change under test, as many as
  the kind's `trials`; a RETIRED kind keeps the labels it had, of any number. `grade.py --set`
  refuses a set whose trials of a kind (baseline labels aside) are not as many as that kind's
  baseline labels, since the worst of n trials is comparable only with the worst of n: the set
  summary gets a `refused` line, its verdict is FAIL and `--gate` exits 1. A set that holds an
  extra trial, such as a rerun, is refused too; grade the trials meant for comparison with
  `--labels`. A RETIRED kind is exempt, so its sets grade on their metrics.
- **key** — the known Important defects a trial should find; recall is matched by a judge with
  the rule "same block, same defect".
- **gate** — a gated metric fails a trial when it misses `min`/`max` or is worse than the worst
  baseline value by more than `tolerance`. Pending judge metrics count as failing, so a set
  cannot pass ungraded.
- **kinds** (on a metric) — the kinds it applies to; absent means every kind. A metric that does
  not apply to a trial's kind is not computed, judged, gated or shown for it.
- **direction** — `lower` or `higher` is better; `pass` is boolean; `report` is shown, never
  gated.
- **the judge's model and effort** (`agents/judge.md` frontmatter) are part of the measurement
  even though they live outside this file; change them only with the human, and re-judge the
  baseline when you do.
- **model_rates** — USD per million tokens per model alias, plus `default`; `cost_usd` multiplies
  each subagent's tokens by the rate for its `model`. Keep the values current with the pricing
  page; they are part of the measurement.

Code metrics `grade.py` knows: integrity, wall_clock_s, finder_tool_calls_max,
finder_duration_max_s, tokens_total_k, rounds_run, kept_total, important_kept,
verifier_drop_rate, codex_subagents, golden_distance (needs `"golden"`: a path relative to the eval
dir, compared with the trial's `agent-spec-final.md`). Judge metrics: recall_key, recall_found,
false_positives (with derived fp_important / fp_nit), dropped_real, input_coverage (share of the
kind's key items the final spec covers), unsupported_statements (count of product facts the
inputs do not support), key_recall (share of the kind's key items the final spec avoids or puts to
the owner as a decision). Adding a metric
means adding it to `grade.py` and to this list in the same commit.

**spec_grader** (optional) — `{"script": "<path>", "kinds": ["..."], "args": {"<name>": "<path>[,<path>]"}}`.
For each trial of those kinds, `grade.py` runs the script with `--spec <final_spec> --trial
<results folder>` plus `--<name> <path>` for each arg (paths relative to the eval dir), reads one
JSON object from its stdout, and takes the values of the code metrics the grading file lists.
The script belongs to the eval dir, not to the skill, so a skill change cannot move it. Code
metrics read this way, by `eval/agent-spec/new-format/grader/grade_spec.py`: lint_errors,
checker_selftest, unlisted_breaks, listed_breaks, one_path_share, uncovered_steps, quote_valid,
unsourced_claims, answer_reach, guard_recommend, guard_none_limits, guard_money, guard_systems,
owner_lines, chart_arrows, stand_in_defaults, questions_asked, owner_flags.

`grade.py --grading <file>` grades against another grading file in the eval dir, such as a draft
for a new kind. Trials whose kind that file does not define are skipped.
