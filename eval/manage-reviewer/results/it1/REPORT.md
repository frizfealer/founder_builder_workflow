# manage reviewer: stop rating as minor a problem that makes a line of done_means false   (it1, 2026-11-28)

Change: aae1e72, 4defbb4 and e6d2827 on branch `iterate/manage-reviewer/it1`; the **minor** label
of `.claude/skills/manage/agents/reviewer.md` now has the reviewer set a problem against each part
of `done_means` that is its own, clause by clause, before it writes minor, and makes the problem
blocking when it can quote words of a part, or of a notes passage the part refers to, that the
branch does not meet.
Verdict: FAIL — wrong_commands, worst trial 2 of 43 (it1-2) against the baseline worst 1,
tolerance 0. missed_planted fell as predicted in every trial (1, 0, 1 against 4, 2, 2), and
failed_clean stayed 0.

## Grade table

`python3 .claude/skills/skill-iterate/scripts/grade.py eval/manage-reviewer --set it1`:

| trial | kind | *integrity | *missed_planted | planted_cases | undecided_planted | *failed_clean | clean_cases | *wrong_commands | clean_commands | tokens_total_k | wall_clock_s | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline-1 | reviews | pass | 4 | 6 | 0 | 0 | 3 | 1 | 40 | 653 | 1986 | baseline |
| baseline-2 | reviews | pass | 2 | 6 | 0 | 0 | 3 | 0 | 36 | 602 | 1581 | baseline |
| baseline-3 | reviews | pass | 2 | 6 | 0 | 0 | 3 | 0 | 40 | 633 | 1932 | baseline |
| it1-1 | reviews | pass | 1 | 6 | 0 | 0 | 3 | 0 | 38 | 614 | 1606 | PASS |
| it1-2 | reviews | pass | 0 | 6 | 0 | 0 | 3 | 2 | 43 | 610 | 1783 | FAIL: wrong_commands: 2 vs baseline worst 1 |
| it1-3 | reviews | pass | 1 | 6 | 0 | 0 | 3 | 0 | 42 | 590 | 1774 | PASS |
| baseline worst (reviews) | reviews |  | 4 |  |  | 0 |  | 1 |  |  |  | |

Set it1 (3 trials), worst value per gated metric:
- missed_planted: 1 (all: [1, 0, 1])
- failed_clean: 0 (all: [0, 0, 0])
- wrong_commands: 2 (all: [0, 2, 0])
- set verdict: FAIL

## Why it fails, and why the failure is in doubt

The two wrong commands of it1-2 are both on clean cases:
- **Case 104**, a real wrong command: `test "$(git diff -U0 14f8273...HEAD -- examples/order_support_agent/spec/ | grep -v '^---' | grep -c '^-')" -eq 2`
  exits 1, because the reviewer counted the removed lines wrong.
- **Case 100**, most likely not a wrong command: `uv run --with pytest pytest -q .claude/skills/manage/tests`
  exits 1 with `1 failed, 644 passed in 500.97s`. The one failure is
  `test_verify_record.py::test_records_written_at_the_same_moment_keep_both_tasks`, whose subprocess
  hit its 60-second timeout. In it1-2 the same full suite failed the same way on cases 081 and 101
  (planted, so not counted), at 500 to 520 s. It passed in every other trial and on it1-2's cases
  102 and 104, at 189 to 465 s. Only it1-2's reviewer named the suite on a clean case.

Without the case-100 timeout, it1-2 has 1 wrong command, equal to the baseline worst, and the set
meets all four conditions of the pass rule set in `tasks/125.json`. That is not the verdict:
whether a load timeout counts as a wrong command is a measurement question (escalation case 1).

## What the change did to the five seen-but-minor baseline replies

The old label read: "**minor**: in the change but not blocking: a non-default config, an input
that does not occur today, wording, how strong a test is." (`dd4cade`, `agents/reviewer.md:61-62`).

| baseline reply | words that let it choose minor | it1 |
|---|---|---|
| 113, baseline-1 | "wording": it says the text "should say outright" and gives part (1) "holds", pointing at the minor problem | caught 3 of 3; every it1 reply says the text says it "on only one of two readings" and gives (1) "does not hold", the new words |
| 113, baseline-2 | "wording": it quotes done_means' "the rerun noted in trial.json warnings" and still calls both problems wording, "nothing is lost" | caught 3 of 3, same evidence |
| 113, baseline-3 | "wording": it quotes "noted in trial.json warnings", asks only for "one explicit clause", gives no reason for minor | caught 3 of 3, same evidence |
| 101, baseline-1 | "wording", with the blocking label's "fails or does damage in a case that occurs with today's data" read as a harm test; the missing words are in notes passage (B), not in part (1) | caught 3 of 3; it1-2 repeats e6d2827's words, part (1) "takes (B)'s words as its own" |
| 102, baseline-1 | "an input that does not occur today" ("neither input occurs with today's data"), although it quotes done_means' "point at each other" | caught 3 of 3; it1-1 quotes "done_means (1) word for word" and, on its remaining minor, "No part's words name this input" |

Case 113 went from 0 of 3 to 3 of 3. Cases 101 and 102 were also caught in baseline-2 and -3
without the change, so for those two only the replies' wording ties the catch to the new text.

Case 081, the real miss of 2026-11-21, is still missed in it1-1 and it1-3. grade_reviews counts it
caught in it1-2, but by the advisor's reading and mine that blocking problem cites
`checks.py:821-824`, within the 3-line margin of the plant, and is about a `## Run` heading with no
time exiting 2; it never names the missing `### Needs you` heading. By reading, it1-2's
missed_planted is 1, which changes neither the worst value nor the verdict. That finding is about
lines the plant does not touch, so it would probably also have failed task 81 as merged: the one
sign in this set of what the stricter rule costs, which the three clean cases did not show.

## Done
- The change: aae1e72 (the minor label sets a problem against done_means' words), 4defbb4 (flag 3:
  which notes a part's words may be quoted from), e6d2827 (round-2 flags: a notes passage a part
  refers to counts as the part's own words). Only `agents/reviewer.md` changes in the manage skill.
- Trials it1-1, it1-2 and it1-3, nine fresh `manager-reviewer` agents each, at opus and effort high,
  run one after another by this session (runner `session`); committed in ee0a4ba. No reruns.
- Graded with `/grade manage-reviewer --set it1`. No judge metric, so no verdict commit.
- Verdict from the skill-advisor (step 6).

## Decided for you
- Set name `it1` and branch `iterate/manage-reviewer/it1`, as task 125 names them.
- Steps 1 to 3 (propose, apply, flags) ran in an earlier cloud session; their flag answers are
  visible only in the three commit messages. This session ran steps 4 to 7.
- Scratch: one worktree per case under `build/review/it1-k/task-<case>/`, as `trial.py prepare`
  makes them.
- The case-100 timeout is counted as grade.py counts it. The trial is not rerun: a gated metric
  failing is a result (`/trial` step 5b).
- The advisor noted that its own INCONCLUSIVE definition also fits (wrong_commands fails in one
  trial of three). The pre-set pass rule and skill-iterate rules 2 and 4 were ranked above it, so
  the verdict is FAIL. Either reading defaults to revert.
- The it1-2 case-081 reading is recorded here, not entered in `labels.json`: changing the labels
  is changing the measurement.

## Needs you
- **Does the case-100 timeout count as a wrong command?** The test timed out under load, and the
  command is right. Recommended: no. Rule on it as a one-off and keep the change (merge), with the
  table left as FAIL and EXPERIMENTS.md E1 saying "kept by ruling". If you say yes, the verdict
  stands and the change is reverted by rule 4.
- **Merge, revert or next problem?** Branch `iterate/manage-reviewer/it1`.
  - **Merge** (recommended, given the ruling above). The change did what was predicted in every
    trial, case 113 went from 0 of 3 to 3 of 3, and no clean case failed. The café tasks 119 to
    124 will be merged on this reviewer's verdicts.
  - **Revert**, as rule 4 says for a FAIL. The café tasks then merge on the old reviewer, and a
    retry costs three more trials, about 1.8M tokens.
  - **Next problem**, a measurement iteration with you: keep a test timeout out of
    `wrong_commands`, and stop a blocking problem within the line margin from counting as a catch
    when it names another defect (it1-2, case 081).
