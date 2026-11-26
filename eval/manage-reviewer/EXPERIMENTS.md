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
