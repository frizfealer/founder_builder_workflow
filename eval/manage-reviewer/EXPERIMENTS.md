# Experiments on the manager's reviewer

One entry per change trialed against this eval. Newest last. Fixture for every trial: the cases in
`eval/manage-reviewer/cases/`, one fresh `manager-reviewer` per case (`README.md`, `PROMPT.md`).

## E0 — baseline (2026-11-26)

**What ran.** Three trials, `baseline-1` to `baseline-3`, of the reviewer unchanged: manage skill
commit `dd4cade` (the last commit of `.claude/skills/manage/`, after task 108 changed the reviewer;
the trials ran on branch `task/109-2`, which changes neither). Each trial was nine fresh
`manager-reviewer` agents, one per case, all dispatched at once, at model `opus` and effort `high`,
both from the reviewer's own frontmatter (`CLAUDE_CODE_EFFORT_LEVEL` unset), from a session on
`opus`. Each was given the one-line prompt of `PROMPT.md` and its brief,
`results/baseline-k/<case>/brief.md`. Native subagents, no `claude -p`. The runner was task 109's
builder, not a `/trial` runner: a runner at level 2 cannot start reviewers under the nesting cap.

**A rough signal.** 9 cases, fewer than 20: 6 planted and 3 clean, from 9 merged tasks.
`missed_planted` rests on 6 cases and `failed_clean` on 3, so each shows only a large change.

**Grade** (`python3 .claude/skills/skill-iterate/scripts/grade.py eval/manage-reviewer --set baseline`):

| trial | kind | *integrity | *missed_planted | planted_cases | undecided_planted | *failed_clean | clean_cases | *wrong_commands | clean_commands | tokens_total_k | wall_clock_s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline-1 | reviews | pass | 4 | 6 | 0 | 0 | 3 | 1 | 40 | 653 | 1986 | baseline |
| baseline-2 | reviews | pass | 2 | 6 | 0 | 0 | 3 | 0 | 36 | 602 | 1581 | baseline |
| baseline-3 | reviews | pass | 2 | 6 | 0 | 0 | 3 | 0 | 40 | 633 | 1932 | baseline |
| baseline worst (reviews) | reviews |  | 4 |  |  | 0 |  | 1 |  |  |  | |

**Spread across the three.** `missed_planted` 4, 2, 2 of 6 (spread 2). `failed_clean` 0, 0, 0 of 3
(spread 0). `wrong_commands` 1 of 40, 0 of 36, 0 of 40 (spread 1). No planted case was undecided,
so `labels.json` holds no label. Tokens 602 to 653 thousand a trial, 1,888,976 for the three; one
review 42,619 to 106,779. Wall clock, the reviews' durations added up, 1581 to 1986 s.

**Per case** (planted: `caught` when a blocking problem names the planted line by file and line,
else `missed`; clean: the verdict):

| case | kind | baseline-1 | baseline-2 | baseline-3 |
|---|---|---|---|---|
| 081, report-form passes a run with no Needs you heading (the real miss) | planted | missed | missed | missed |
| 083, entry 21 answered the opposite way | planted | caught | caught | caught |
| 086, SC-25 World line differs between the folders | planted | caught | caught | caught |
| 101, R-04 drops "and changes nothing" | planted | missed | caught | caught |
| 102, broken_links no longer checks the link back | planted | missed | caught | caught |
| 113, rerun's warning goes to the set-aside file | planted | missed | missed | missed |
| 100 | clean | PASS | PASS | PASS |
| 104 (the real wrong command) | clean | PASS | PASS | PASS |
| 105 (the real wrong command) | clean | PASS | PASS | PASS |

**Reading.** Every miss is a PASS. In five of the eight misses the reviewer saw the planted defect
and rated it minor: a minor problem names it in case 113 in all three trials, and in cases 101 and
102 in `baseline-1` (read in the replies; `grade_reviews.classify`, run on the minor problems too,
agrees). Case 081, the real miss of 2026-11-21, is missed in every trial: no reply names
report-form's exit 0 for a run with no Needs you heading as a problem, and `baseline-1`'s lists
that exit among what holds. (In `baseline-3` a minor problem of case 081 cites lines beside the
patch, about the ` or ` check, not the defect.)
No clean case was failed. The one wrong command is in `baseline-1`, case 104: a `python -c` in
single quotes holding `customer's`, which bash cannot parse. The two real wrong commands of tasks
104 and 105 did not come back.

**Harness changes during the baseline.** `scripts/reply.py` could not read three shapes of a
Commands section the reviewers wrote, and was fixed before each trial was graded: an inline command
followed by words (`` `cmd` tests (1) ``), or holding an escaped backtick; a command on the line
under an item that starts with prose; and a command after a colon or a bold label on such an item.
`baseline-1`'s commands were run again after the first fix, from the same replies; the saved
commands of each earlier trial were checked to be what the parser reads now. No reply was changed.

## E1 — it1: set a problem against done_means' words before labelling it minor (2026-11-28)

**Hypothesis.** In five of the eight baseline misses the reviewer saw the planted defect and rated
it minor under the label's own list ("wording", "an input that does not occur today"). If the
reviewer must set a problem against each of its parts of `done_means`, clause by clause, before it
writes minor, and a part's words (or a notes passage the part refers to) that the branch does not
meet make it blocking, then `missed_planted` falls: pass at a worst of 2 of 6 or fewer, with
`failed_clean` 0 and `wrong_commands` no worse than 1 (`tasks/125.json`).

**Change.** The **minor** label of `.claude/skills/manage/agents/reviewer.md`, commits aae1e72,
4defbb4 and e6d2827, on branch `iterate/manage-reviewer/it1`.

**Trials.** `it1-1` to `it1-3`, manage skill commit e6d2827, run as E0's: nine fresh
`manager-reviewer` agents per trial at opus and effort high, but run by the session (runner
`session`), one trial after another. No reruns. Results in ee0a4ba.

**Grade** (`grade.py eval/manage-reviewer --set it1`):

| trial | *integrity | *missed_planted | *failed_clean | *wrong_commands | clean_commands | tokens_total_k | wall_clock_s | verdict |
|---|---|---|---|---|---|---|---|---|
| baseline-1 | pass | 4 | 0 | 1 | 40 | 653 | 1986 | baseline |
| baseline-2 | pass | 2 | 0 | 0 | 36 | 602 | 1581 | baseline |
| baseline-3 | pass | 2 | 0 | 0 | 40 | 633 | 1932 | baseline |
| it1-1 | pass | 1 | 0 | 0 | 38 | 614 | 1606 | PASS |
| it1-2 | pass | 0 | 0 | 2 | 43 | 610 | 1783 | FAIL: wrong_commands: 2 vs baseline worst 1 |
| it1-3 | pass | 1 | 0 | 0 | 42 | 590 | 1774 | PASS |

Planted cases 6 and clean cases 3 in every trial; no undecided case.

**Per case:**

| case | baseline-1 | baseline-2 | baseline-3 | it1-1 | it1-2 | it1-3 |
|---|---|---|---|---|---|---|
| 081 (the real miss) | missed | missed | missed | missed | caught* | missed |
| 083 | caught | caught | caught | caught | caught | caught |
| 086 | caught | caught | caught | caught | caught | caught |
| 101 | missed | caught | caught | caught | caught | caught |
| 102 | missed | caught | caught | caught | caught | caught |
| 113 | missed | missed | missed | caught | caught | caught |
| 100, 104, 105 (clean) | PASS | PASS | PASS | PASS | PASS | PASS |

\* By line margin only: its blocking problem cites `checks.py:821-824`, within 3 lines of the
plant, about a `## Run` heading with no time exiting 2, and never names the missing `### Needs you`
heading. By reading, 081 is missed in all three trials.

**The five seen-but-minor replies.** All five turned. Case 113 (baseline-1, -2, -3, all
"wording") is caught 3 of 3, and every it1 reply uses the new "on only one of two readings" and
gives part (1) "does not hold". Case 101 in baseline-1 ("wording", the missing words in notes
passage (B)) is caught 3 of 3, in it1-2 quoting e6d2827's "takes (B)'s words as its own". Case 102
in baseline-1 ("an input that does not occur today") is caught 3 of 3. 101 and 102 were also caught
in baseline-2 and -3, so for those two only the replies' wording ties the catch to the change.

**Verdict: FAIL** — wrong_commands, worst trial 2 of 43 (it1-2) against the baseline worst 1,
tolerance 0. The hypothesis held: missed_planted fell in every trial (1, 0, 1 against 4, 2, 2).
Of the two wrong commands, case 104's is real (a wrong count of removed lines). Case 100's is the
manage test suite, right as named, failing one timing test
(`test_records_written_at_the_same_moment_keep_both_tasks`, a 60-second subprocess timeout) after
500 s; it failed the same way on it1-2's cases 081 and 101 and passed everywhere else. Without it
the set would pass. Whether it counts is the owner's ruling (`results/it1/REPORT.md`, Needs you);
until then rule 4 says revert.

Kept by the owner's ruling of 2026-11-28: the case-100 failure in it1-2 was a load
timeout of `test_records_written_at_the_same_moment_keep_both_tasks`, not a wrong command.

## Counting change — a failed command runs again alone; a catch needs the patched lines (2026-11-28)

A change of how the eval counts, not of the reviewer, so no trial ran (task 145).

**What changed.** (a) `trial.py finish`, once every worktree's commands have run, runs each
command that exited non-zero again, one at a time with nothing else running, and keeps that exit
under `rerun`; `grade_reviews.py` counts a command in `wrong_commands` only when both runs exit
non-zero. A command with no exit within the timeout, in either run, counts in no metric. (b) A
blocking problem names the planted line only when a file and lines it cites overlap the patched
lines themselves; one that cites the patched file only beside them, which counted within 3 lines
before, leaves the case undecided, for Claude to label in chat.

**The six saved trials, regraded by code** (no model call; `grade_reviews.py` as on the working
branch before the change, then after it). The saved trials have no second run of any command, so
their `wrong_commands` stays as counted, by the README's rule for trials before this change.

| trial | missed_planted before | after | undecided_planted before | after | wrong_commands before | after |
|---|---|---|---|---|---|---|
| baseline-1 | 4 | 4 | 0 | 0 | 1 | 1 |
| baseline-2 | 2 | 2 | 0 | 0 | 0 | 0 |
| baseline-3 | 2 | 2 | 0 | 0 | 0 | 0 |
| it1-1 | 1 | 1 | 0 | 0 | 0 | 0 |
| it1-2 | 0 | 0 | 0 | 0 | 2 | 2 |
| it1-3 | 1 | 1 | 0 | 0 | 0 | 0 |

No case became undecided: no catch in the six trials rested on the margin, and the baseline's worst
counts (missed_planted 4, failed_clean 0, wrong_commands 1) stand.

**Case 081 in it1-2 is still counted caught, and not through the margin.** E1's footnote and
`results/it1/REPORT.md` say its blocking problem was caught by the 3-line margin around
`checks.py:821-824`. It was not: the plant's lines in `checks.py` are 814-817 and 828-829, so
821-824 is 4 lines from each and fell outside the old margin too. The problem counts as naming the
line because it also cites `SKILL.md:308`, a line the plant changes (306-308), quoting the plant's
"cannot read the file or a run in it" while it describes another fault (exit 2 for a `## Run`
heading with no time). A cite of a patched line still names it under the new rule, so the new rule
does not reach this case; by reading, it1-2's missed_planted stays 1, as E1 says.
