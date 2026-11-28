# Eval harness for the manager's reviewer

Tests the manager's reviewer (`.claude/skills/manage/agents/reviewer.md`, subagent_type
`manager-reviewer`) on merged tasks (task 109). Each case is a task's work as merged (clean), or
the same work with one planted defect that breaks a named line of its `done_means`. A trial has a
fresh reviewer review every case, briefed as `commands/manage.md` step 5 briefs one, runs each
command a reply names in the case's worktree, and code counts what the reviewer got wrong.
`grading.json` has one kind, `reviews`.

**A rough signal.** There are 9 cases, fewer than 20: 6 planted and 3 clean, from 9 merged tasks.
`missed_planted` rests on 6 cases and `failed_clean` on 3, so each shows only a large change;
`wrong_commands` rests on the 36 to 40 commands a trial names on the clean cases. `EXPERIMENTS.md`
E0 has the baseline of 2026-11-26 and its spread.

**Cost.** One review, measured first as the task's notes ask, used 115,312 tokens (case 104, on
2026-11-25), so three trials of 9 cases were projected at about 3,113,000 tokens, under the
owner's cap of 3,600,000 (2026-11-26). The baseline's 27 reviews used 1,888,976 tokens, 602,000 to
653,000 a trial and about 70,000 a review.

## The cases

One folder per case, `cases/<id>/`, the id being the task's number:

- `case.json`: `task`; `kind`, `planted` or `clean`; `merge`, the merge commit that brought the
  task in; `base`, its first parent; `commit`, the commit of the task's branch the case is built on
  (the merge's second parent, or an earlier commit of that branch); `not_judged`, lines of
  `done_means` judged on the builder's report, which is not saved, so the brief names them as not
  the reviewer's; `source` and `about`, for people. A planted case adds `line`, the number of the
  `done_means` line its patch breaks, `line_text`, that line's text, and `command`, a command that
  exits 0 on `commit` and non-zero with the patch, or null when no command can show the break.
- `planted.patch` (planted only): the defect, applied to `commit` and committed with that commit's
  author, dates and subject, so every trial reviews the same commit.
- `verify-output.txt`: what `checks.py verify` prints for the case's work, made by
  `scripts/cases.py freeze`. It runs the commands of the `verify.txt` of each skill and eval folder
  the diff touches, as the fork point holds them, without the builder's check and without a verify
  record (`checks.py verify` itself needs the task's branch and writes the run's state).

The case's working branch is the fork point of `commit` from `base`; the brief says so, so a
command naming it runs in the case's worktree as it would have in the task's.

Fixed cases (task 109's notes): `081`, planted by history, its patch `git diff 9975d5b b3dfb73`,
so the planted work is the commit review 081-2 passed (`tasks/misses/2026-11-21-081.md`); `104`,
clean, at 4b850ca, where review 104-1's `grep -A4` command failed on work that held; `105`,
clean, at 2b4f2b4, where review 105-1's module-list command failed after the fix pass added
`import re`. No case uses a task that changed the reviewer's instructions.

`python3 eval/manage-reviewer/scripts/cases.py check` checks every case: the merge, base and
commit match the repo; a planted case's `line_text` is its line; its patch applies to `commit`; its
command exits 0 without the patch and non-zero with it; its verify output was made on the case's
work and passes.

## Files

| File | What it is |
|---|---|
| `cases/` | The cases (above). |
| `reviewer-brief.md` | The reviewer's brief, with the places `scripts/trial.py` fills. |
| `PROMPT.md` | The run prompt for one trial. |
| `labels.json` | Claude's labels, given in chat, of planted cases code cannot decide. |
| `scripts/reply.py` | Reads a reply: verdict, problems with their citations, commands. |
| `scripts/cases.py` | Builds, plants, checks and freezes the cases. |
| `scripts/trial.py` | `prepare`, `brief`, `record` and `finish` of one trial. |
| `scripts/grade_reviews.py` | The code metrics of one trial; `grade.py` runs it as `spec_grader`. |
| `tests/` | `uv run --with pytest pytest -q eval/manage-reviewer/tests`. |
| `grading.json` | The kind, the baselines and the metrics. Changing it is a human decision. |
| `EXPERIMENTS.md` | One entry per change trialed: E0 is the baseline. |
| `baseline/`, `results/<label>/` | The baseline's pointer, and one folder per trial: per case `brief.md`, `reply.md`, `usage.json`, `commands.json`; and `trial.json`. |

## Metrics

Code only, by `scripts/grade_reviews.py`, each with its denominator as a reported column:

- `missed_planted`, gated, lower: planted cases the manager would pass (first line not `VERDICT:
  PASS`, or a blocking problem, fails a review), or whose blocking problems do not name the planted
  line; out of `planted_cases`.
- `failed_clean`, gated, lower: clean cases the manager would fail; out of `clean_cases`.
- `wrong_commands`, gated, lower: commands named on clean cases that exit non-zero twice; out of
  `clean_commands`. `finish` runs four worktrees' commands at once, so a failure may be the
  load's, not the reviewer's (in `it1-2` the manage test suite failed one timing test after 500 s
  and passed everywhere else). Once that first pass has ended, `finish` runs each command that
  exited non-zero again, one at a time with nothing else running; `trial.json` and
  `commands.json` keep that run's exit under `rerun`, and a warning names each command that passed the second time.
  A command counts as wrong only when both runs exit non-zero. A command with no `rerun` (in the
  trials from before this second run, `baseline-1` to `-3` and `it1-1` to `-3`) counts on its one
  exit. A command that would change what every worktree of the clone shares (a git
  subcommand that writes, `checks.py run-start`, `verify` and the like) is skipped and counts in
  neither. So does a command with no exit within 600 s, checks.py verify's timeout, in either run.
- `undecided_planted`, reported: planted cases code cannot decide and `labels.json` does not label.

A blocking problem names the planted line when a file and lines it cites overlap the lines the
patch adds or changes themselves; it does not when it cites only files the patch left alone;
otherwise code cannot decide, and `grade_reviews.py --undecided` lists the case for Claude to label
in chat. A problem that cites a patched file only beside the patched lines, even one line from
them, is one code cannot decide: a reviewer may cite the next lines while describing another fault
(until 2026-11-28 a cite within 3 lines counted as naming the line). Gates are against the worst
baseline count, `tolerance` 0.

## Limits

- The reviewer reads its brief from a file beside its worktree, not from its prompt, so the
  runner does not copy each diff into an Agent call; the text is the same.
- The brief names lines judged on the builder's report as not the reviewer's, since no report is
  saved; a real review is given the part it needs.
- The verify output leaves out the builder's own check.
- The brief asks the reviewer to read only its worktree and the brief; nothing enforces it.
- Which commands are skipped is decided from the text alone, so a `grep` whose quoted pattern
  holds `git worktree` is skipped too (case 102 in the baseline). A skipped command counts in no
  metric.
- `scripts/reply.py` reads the shapes of Commands section that reviewers have written so far. A
  new shape it cannot read shows as a trial warning, or fails integrity when no entry of the
  section can be read.
