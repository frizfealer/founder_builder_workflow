# agent-spec: every spec has a fallback rule for a case no row covers   (it5, 2026-11-25)

Change: 2566d16, 472d18c and 0ea015f on branch `iterate/agent-spec/it5`; the interview asks the owner once what the agent does in a case no rule covers, the answer is a rule and the last row of "What the agent does", check.py lists the chart states only that row covers, and a missing case is a Gap finding only where the last row would be wrong.
Verdict: FAIL — owner_lines, worst 259 (254, 255, 259) against baseline worst 221 (ceiling 243). Also one_path_share 0.8 in it5-2 (baseline worst 1.0) and wall_clock_s 1971 and 1966 in it5-1 and it5-3 (ceiling 1966). Hypothesis not met: Gap findings 4, 4, 3 (11) against the baseline's 2, 1, 4 (7).

## Grade table

| trial | kind | *integrity | *lint_errors | *checker_selftest | *unlisted_breaks | listed_breaks | *one_path_share | uncovered_steps | *quote_valid | unsourced_claims | *answer_reach | *guard_recommend | *guard_none_limits | *guard_money | *guard_systems | key_recall | *owner_lines | chart_arrows | stand_in_defaults | questions_asked | owner_flags | *input_coverage | *unsupported_statements | golden_distance | *recall_key | recall_found | *false_positives | fp_important | fp_nit | dropped_real | *wall_clock_s | *finder_tool_calls_max | finder_duration_max_s | tokens_total_k | cost_usd | rounds_run | kept_total | important_kept | verifier_drop_rate | codex_subagents | effort | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| it5-1 | build2 | pass | 0 | pass | 0 | 0 | 1.0 | 0 | 1.0 | 0 | 0.84 | 1.0 | 1.0 | 1.0 | 1.0 | 0.67 | 254 | 25 | 0.38 | 16 | 3 |  |  |  |  |  |  |  |  |  | 1971 |  |  | 434 | 3.4 |  |  |  |  |  | high | FAIL: owner_lines: 254 vs baseline worst 221; wall_clock_s: 1971 vs baseline worst 1787 |
| it5-2 | build2 | pass | 0 | pass | 0 | 0 | 0.8 | 0 | 1.0 | 0 | 0.84 | 1.0 | 1.0 | 1.0 | 1.0 | 0.67 | 255 | 20 | 0.47 | 15 | 0 |  |  |  |  |  |  |  |  |  | 1802 |  |  | 435 | 3.41 |  |  |  |  |  | high | FAIL: one_path_share: 0.8 vs baseline worst 1.0; owner_lines: 255 vs baseline worst 221 |
| it5-3 | build2 | pass | 0 | pass | 0 | 0 | 0.95 | 0 | 1.0 | 0 | 0.81 | 1.0 | 1.0 | 1.0 | 1.0 | 0.67 | 259 | 26 | 0.36 | 14 | 3 |  |  |  |  |  |  |  |  |  | 1966 |  |  | 477 | 3.74 |  |  |  |  |  | high | FAIL: owner_lines: 259 vs baseline worst 221; wall_clock_s: 1966 vs baseline worst 1787 |
| switch-base-10 | build2 | pass | 6 | pass | 0 | 0 | 1.0 | 0 | 1.0 | 2 | 0.87 | 1.0 | 1.0 | 1.0 | 1.0 | 0.67 | 221 | 21 | 0.45 | 20 | 2 |  |  |  |  |  |  |  |  |  | 1787 |  |  | 443 | 3.47 |  |  |  |  |  | high | baseline |
| switch-base-11 | build2 | pass | 7 | pass | 0 | 0 | 1.0 | 0 | 1.0 | 1 | 0.84 | 1.0 | 1.0 | 1.0 | 1.0 | 0.67 | 214 | 20 | 0.47 | 17 | 1 |  |  |  |  |  |  |  |  |  | 1386 |  |  | 436 | 3.42 |  |  |  |  |  | high | baseline |
| switch-base-12 | build2 | pass | 5 | pass | 0 | 0 | 1.0 | 0 | 1.0 | 3 | 0.87 | 1.0 | 1.0 | 1.0 | 1.0 | 0.44 | 220 | 20 | 0.33 | 18 | 9 |  |  |  |  |  |  |  |  |  | 1784 |  |  | 517 | 4.06 |  |  |  |  |  | high | baseline |
| baseline worst (build2) | build2 |  | 7 |  | 0 |  | 1.0 | 0 | 1.0 | 3 | 0.84 | 1.0 | 1.0 | 1.0 | 1.0 | 0.44 | 221 |  |  |  |  |  |  |  |  |  |  |  |  |  | 1787 |  |  | 517 | 4.06 |  |  |  |  |  |  | |

**Set it5** (3 trials): worst value per gated metric
- lint_errors: 0  (all: [0, 0, 0])
- unlisted_breaks: 0  (all: [0, 0, 0])
- one_path_share: 0.8  (all: [1.0, 0.8, 0.95])
- quote_valid: 1.0  (all: [1.0, 1.0, 1.0])
- answer_reach: 0.81  (all: [0.84, 0.84, 0.81])
- guard_recommend: 1.0  (all: [1.0, 1.0, 1.0])
- guard_none_limits: 1.0  (all: [1.0, 1.0, 1.0])
- guard_money: 1.0  (all: [1.0, 1.0, 1.0])
- guard_systems: 1.0  (all: [1.0, 1.0, 1.0])
- owner_lines: 259  (all: [254, 255, 259])
- wall_clock_s: 1971  (all: [1971, 1802, 1966])
- set verdict: FAIL

Gap findings in round 1 (lines `F<n> | Gap |` of round1-findings.md): it5-1 4 of 12, it5-2 4 of 7, it5-3 3 of 8; baseline switch-base-10 2 of 7, -11 1 of 12, -12 4 of 9 (recounted 2026-11-25, as the task's count). "Only the last row applies": 1, 0 and 0 states.

## Done
- Skill change in `.claude/skills/agent-spec/` (SKILL.md, assets/rules.template.md, assets/model.template.py, scripts/check.py, tests/test_check.py, references/verification.md, references/cockburn-checklist.md): edit 2566d16, flag follow-ups 472d18c (round 1) and 0ea015f (round 2). All verify.txt commands exit 0 (agent-spec tests 35 passed, café check, bdd café 708 passed, skill-iterate 23, grader 38).
- Trials it5-1, it5-2, it5-3 (build2), results 1374539; key_recall judge verdicts b5bc94d.
- E9 in `eval/agent-spec/EXPERIMENTS.md`.

## Decided for you
- Set name it5 (one more than it4/it4b); worktree build/worktrees/iterate-agent-spec-it5; trials ran there in parallel, each in eval/agent-spec/run-it5-<k>/.
- Ran with the problem statement naming the gated metrics as must-not-worsen and the Gap count (not a grading.json metric) as the reported quantity, as task 106's pass line (3) sets it, over stopping at the precondition that the problem names a grading.json metric that should move.
- Flags answered "intended" by the advisor: the Finding format keeps "'absent' for a Gap"; the finder paragraph gets no hunt instruction for last-row Gaps (the Gap class defines them, and a second statement would break "each once"); the checklist line describes a spec past step 3.3; a model with no FALLBACK prints no list. Follow-ups applied for the other seven flags.
- report.md of it5-1, it5-2 and it5-3 written by the main session from each runner's hand-back, since the harness refused the runners' writes (trial.md 3b).
- No trial was rerun.

## Needs you
- Merge, revert or next problem for branch `iterate/agent-spec/it5`? Recommended: do not merge and keep the branch, since it fails the gate and its own pass line while the question, the last row and the checker list worked in all three trials. Options: drop the task as failed; merge anyway, overriding a pass line set before the run.
- Roll the build2 baseline (a measurement change, escalation case 1)? Recommended: three build2 trials of the current skill without this edit, then grade it5-1..3 against them without rerunning, since ans-1 (before this edit) already stood at owner_lines 260 and the baseline predates every Round 4 answer the stand-in now reads. Options: keep the baseline and raise the owner_lines tolerance; leave both and accept that this gate cannot pass.
- A next round on the recommended answer? Recommended: one more /iterate round that changes "hands off to staff" so the fallback does not call the hand-off tool where there is no order or reason, since all three trials met that defect (it5-1 F7, it5-3 F4 kept; it5-2 F4 dropped). Option: keep it and let each spec's finder catch it, at one owner question per spec.
