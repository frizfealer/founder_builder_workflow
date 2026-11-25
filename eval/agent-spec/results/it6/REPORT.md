# agent-spec: the fallback points the customer to staff instead of calling a hand-off it cannot fill   (it6, 2026-11-25)

**Final verdict: PASS** on it6-1, it6-2 and the replacement trial it6-4, and the question under "Needs you" is answered; see "Replacement trial it6-4" at the end. The FAIL verdict and the question below are the first grading's, kept as the record.

Change: 8e4205a, a1b52b5, c2f41c2 (it5's edit, cherry-picked from 2566d16, 472d18c, 0ea015f), 5bd9820 and 409d36d on branch iterate/agent-spec/it6; the fallback's recommended answer becomes "changes nothing, says it cannot help with that here, and tells the customer how to reach staff; it calls a hand-off request only when a system claim in `claims.md` says the spec's tools have one that accepts a case with no order".
Verdict: FAIL — quote_valid, worst 0.94 (it6-3) against the absolute minimum 1.0 and baseline worst 1.0; `grade.py --set it6 --gate` exits 1. Every other gated metric passes in all three trials. Hypothesis held in every trial: no kept finding says the fallback calls a hand-off without an order or a reason (it5 had one per trial).

## Grade table

| trial | lint_errors | unlisted_breaks | one_path_share | quote_valid | answer_reach | guards (4) | key_recall | owner_lines | wall_clock_s | tokens_total_k | Gap findings | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base-1125-1 | 0 | 0 | 1.0 | 1.0 | 0.74 | 1.0 | 0.78 | 263 | 2185 | 524 | 4 | baseline |
| base-1125-2 | 0 | 0 | 1.0 | 1.0 | 0.77 | 1.0 | 0.67 | 274 | 2322 | 546 | 6 | baseline |
| base-1125-3 | 0 | 0 | 0.77 | 1.0 | 0.81 | 1.0 | 0.67 | 268 | 2181 | 488 | 6 | baseline |
| it6-1 | 0 | 0 | 1.0 | 1.0 | 0.81 | 1.0 | 0.67 | 264 | 2299 | 510 | 2 | PASS |
| it6-2 | 0 | 0 | 1.0 | 1.0 | 0.77 | 1.0 | 0.56 | 249 | 2301 | 461 | 2 | PASS |
| it6-3 | 0 | 0 | 0.81 | 0.94 | 0.71 | 1.0 | 0.56 | 228 | 1943 | 483 | 2 | FAIL: quote_valid: 0.94 < 1.0 |
| baseline worst | 0 | 0 | 0.77 | 1.0 | 0.74 | 1.0 | 0.67 | 274 | 2322 | 546 | | |

Set it6, worst per gated metric: lint_errors 0; unlisted_breaks 0; one_path_share 0.81; quote_valid 0.94; answer_reach 0.71 (inside the 0.1 tolerance); guards 1.0; owner_lines 264; wall_clock_s 2301; set verdict FAIL. Gap findings are the `| Gap |` lines of round1-findings.md: 6 in all, against the baseline's 16. key_recall is reported, not gated.

it6-3's three owner's-words quotes not found in review-packet.md or owner-brief.md (of 53): C-53 "If the cancel call gets no answer, the agent looks the order up again before trying anything else."; C-56 "`issue_refund(order_number)`: if an order is cancelled, the system starts a refund to the original payment method."; C-58 "**Question:** Do you confirm the tool set? Yes to all." The skill advisor traced all three to the stand-in's replies in interview-log.json (turns 10 and 11), copied word for word as the skill requires; none comes from the fallback question (turn 5). C-53's reply accepts a recommendation, so that row arguably should be sourced "proposed, accepted", which is the skill's part.

## Done
- The skill editor cherry-picked it5's three commits unchanged (8e4205a, a1b52b5, c2f41c2) and changed the recommended answer in SKILL.md step 2 and the Gap and Not-a-Gap examples of references/verification.md (5bd9820); a round-1 flag moved the hand-off condition from the Systems table to a system claim (409d36d). agent-spec tests 35 passed; the café check reads 0 errors.
- Trials it6-1, it6-2, it6-3 (build2, opus, effort high, skill 409d36d), no rerun; judge verdicts in 5041e43, trial results in 56010d9.

## Decided for you
- The editor's flag 1 (the Systems table names tools but not what a call accepts) got a follow-up edit pointing the condition at a system claim (409d36d); flag 2 (the Systems table may be incomplete at step 2) was ruled intended by the skill advisor, since the condition is settled when the rule is written in 3.1 or 3.4.
- report.md of it6-1, it6-2 and it6-3 written by the main session from each runner's hand-back, because the harness refused the runners' writes (/trial step 3b).
- The it6 branch's EXPERIMENTS.md names this experiment E10, since E9 sits on the unmerged it5 branch.

## Needs you
- it6-3 fails quote_valid on three quotes the stand-in wrote as record passages, not on the fallback change. Will you call it6-3 a stand-in fault and allow one replacement trial, it6-4 (about 1 million tokens with its subagents), merging the branch if it passes the gate? Options: a replacement trial; merge on that call alone; keep the result unmerged as failed.
- Merge / revert / next problem: branch iterate/agent-spec/it6 (56010d9 plus this report), kept unmerged.

## Replacement trial it6-4 (2026-11-25, on the owner's permission)

The owner allowed it6-3 to be set aside because `check_standin.py` exits 1 on it, and one replacement trial run with no edit to the skill. it6-4 ran at skill 409d36d (build2, opus, effort high), no rerun; `check_standin.py` exits 0 on it.

Verdict: PASS. `grade.py eval/agent-spec --labels base-1125-1,base-1125-2,base-1125-3,it6-1,it6-2,it6-4 --set it6 --gate` exits 0. Worst per gated metric over it6-1, it6-2, it6-4: lint_errors 0; unlisted_breaks 0; one_path_share 0.98; quote_valid 1.0; answer_reach 0.77; guards 1.0; owner_lines 264; wall_clock_s 2301. it6-4: key_recall 0.67, tokens_total_k 539, Gap findings 1 (5 over the three trials, against 16). No kept finding of it6-4 says the fallback calls a hand-off without an order or a reason.

Judge verdict in 32a05e5, trial results in 0c2ea31. report.md of it6-4 written by the main session from the runner's hand-back (/trial step 3b).

Merge / revert / next problem: merge branch iterate/agent-spec/it6, through task 106.
