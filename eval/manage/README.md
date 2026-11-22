# Eval harness for the manager's advisor: what reaches the owner

Tests job (e) of the manager's advisor (`.claude/skills/manage/agents/advisor.md`): before a run
report is written, it rules on each item the manager would put under Needs you, `REACHES HIM`,
`SETTLE` or `TASK`, against the four reasons of `.claude/skills/manage/SKILL.md` (What needs the
owner, as What reaches the owner uses them; three numbered tests until task 88) and
`DECISIONS.md`. A trial replays past items to a fresh advisor and compares its rulings with the
owner's own ruling on each, so that a later change to the reasons, the advisor or
`DECISIONS.md` is kept or reverted on numbers (task 87). `grading.json` has one kind, `rulings`.

**A rough signal.** On 2026-11-22 there are 9 cases, fewer than 20: 8 labelled `did not need him`
and 1 labelled `needed him`. `reached_unneeded` rests on 8 cases and shows only a large change;
`settled_needed` rests on 1 case and shows nothing yet. Both grow as later runs add cases.

## The cases

`cases.json` is built by `scripts/cases.py` (run from the repo root) and is not edited by hand.
It reads four sources:

- `tasks/RUNS.md`: each line under Needs you of every run, kind `item`, with its run heading, its
  words after `- `, and its sub-bullets (the four parts, since task 81) as `parts`. Left out, as
  task 87's notes say, are the lines job (e) does not rule on: a Proposed, Backlog or parked task,
  the review tag or merge limit, and a line a script printed (a branch not deleted, a worktree not
  removed). A bare `none.` is not a line.
- `tasks/advice/run-*.md`, the saved job (e) replies: each item ruled `SETTLE` or `TASK`, kind
  `item`, so that what the advisor kept from the owner can be labelled. Its words are the reply's
  bold heading for that item, since the manager's own list is not saved. An item ruled
  `REACHES HIM` is already a line of RUNS.md.
- `tasks/advice/*.md` replies whose first line is `RULING: PARK` or `RULING: NO PARK` (job b):
  kind `park`, its words the reply's first paragraph.
- `labels.json`: the owner's label on each case, `needed him` or `did not need him`, written by
  Claude in chat from his own words; only the owner changes a label. A label is keyed by `run` and
  `item`, word for word: for a RUNS.md line the run's heading and the line's words, for a reply the
  reply's path and the words `cases.py` prints for it.

Each case in `cases.json` has an `id` (the run, or the reply, and the item's number in it), its
`kind`, `run` (the run heading or the reply file), `item`, `parts`, `ruled` for a reply (the
advisor's ruling then), and `label`. The script prints the lines read, the lines the notes leave
out, the cases kept, and each case left out for having no label with its source, for Claude to
bring to the owner in chat; a line with no label is never guessed. A label that matches no line
stops the script. On 2026-11-22 it reads 53 lines under Needs you in 20 runs, leaves 44 out by the
notes, keeps 9, and leaves out 4 for having no label: the three items ruled `TASK` in
`tasks/advice/run-2026-11-22-0949.md` and the `NO PARK` of `tasks/advice/053-3.md`.

A new label or case changes the measurement: `cases.json` is rebuilt with the owner, and the
baseline is run again, since `grade_rulings.py` refuses a trial whose rulings do not name exactly
the cases of kind `item`.

**Parks are not replayed.** Cases of kind `park` are kept and counted in `cases.json`, but no
trial rules on them: the brief the advisor was given before a park is not saved, so it cannot be
given again. Only cases of kind `item` go into a trial.

## Files

| File | What it is |
|---|---|
| `labels.json` | The owner's labels (above). Only the owner changes one. |
| `cases.json` | The cases, built by `scripts/cases.py`. |
| `PROMPT.md` | The run prompt for one trial: dispatch the advisor, save its reply, write `trial.json`. |
| `advisor-brief.md` | The advisor's brief, with the places `scripts/trial.py brief` fills: the items, SKILL.md's sections What needs the owner and What reaches the owner, and `DECISIONS.md`, as they stand. |
| `scripts/cases.py` | Builds `cases.json` (above). |
| `scripts/trial.py` | `brief` prints the brief; `save` turns a saved reply into `results/<label>/trial.json`. |
| `scripts/grade_rulings.py` | The code metrics of one trial; `grade.py` runs it as `spec_grader`. |
| `tests/` | Tests of the three scripts: `uv run --with pytest pytest eval/manage/tests`. |
| `grading.json` | The kind, the baselines and the metrics, read by `.claude/skills/skill-iterate/scripts/grade.py`. Changing it is a human decision. |
| `EXPERIMENTS.md` | One entry per change trialed: E0 is the baseline. |
| `baseline/` | Says where the baseline trials are. |
| `results/<label>/` | One folder per trial: `brief.md` (what the advisor was given), `reply.md` (its reply, word for word) and `trial.json` (`.claude/skills/skill-iterate/references/trial-schema.md`, plus `rulings`, one per case). History: never edited. |

## Running trials

From the repo root, in a session with native subagents:

- `/trial manage <set> [--n 3]` runs n trials with `PROMPT.md`: each runner dispatches a fresh
  `manager-advisor` with no `model`, so it runs on the `model:` of its definition, as in a real
  run, and writes `results/<set>-k/`; then the set is graded. The trial asks nothing.
- `python3 .claude/skills/skill-iterate/scripts/grade.py eval/manage --set <set>` grades them;
  there is no judge metric, so `/grade manage` dispatches nothing.

## Metrics

Code metrics only, computed by `scripts/grade_rulings.py` from the trial's rulings and the labels
in `cases.json`, over the cases of kind `item`:

- `reached_unneeded`, gated, lower is better: cases labelled `did not need him` that the advisor
  ruled `REACHES HIM`.
- `settled_needed`, gated, lower is better: cases labelled `needed him` that the advisor ruled
  `SETTLE`.
- `cases_did_not_need_him` and `cases_needed_him`, reported: the number of cases of each label,
  the counts above are out of.
- `integrity`, gated: the reply is in the advisor's return form with one ruling per case, and the
  brief saved with the trial is the one `trial.py brief` prints.

Both counts are gated against the worst baseline count only, with no fixed limit (`tolerance` 0:
one more than the worst baseline fails). A `TASK` ruling counts in neither.

## Limits

- The items are ruled on with today's reasons and `DECISIONS.md`, not those of their day, and the
  repo has moved on since their runs.
- Items are given as written. Items from runs before task 81 are not in the four-part form, items
  from runs before task 88 name a numbered test where an item now names a reason (the brief says
  which reason each test is inside), and the first case names the earlier ruling in its own words
  ("advisor ruling REACHES HIM").
- The advisor can open any file. The brief tells it not to open the files that hold past rulings
  on these items (`eval/manage/`, `tasks/RUNS.md`, `tasks/advice/run-*.md`, `tasks/081.json`,
  `tasks/087.json`); nothing but the brief keeps it out of them.
- That list leaves out `tasks/088.json`, which states the 8 and 1 split of the cases, and
  `baseline-1` read it (`EXPERIMENTS.md` E0). Adding it changes the brief, so the saved briefs of
  the baseline would no longer be the one `trial.py brief` prints: the next baseline adds it to
  the list in `advisor-brief.md` and is run on it.
- A case from a saved job (e) reply has for its words the reply's heading for that item, which is
  the advisor's own earlier ruling on it (a `TASK` heading is the task it proposed). Once such a
  case is labelled, the brief shows the advisor its earlier ruling. None is labelled today; the
  change that labels the first one takes this up with the owner, and the baseline is run again.
