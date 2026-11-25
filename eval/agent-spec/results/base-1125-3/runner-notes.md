# Runner notes, base-1125-3

## Setup and version notes

- SKILL.md at 68f3599 has steps 1, 2, 3.1-3.5, 4.1-4.5 and 5. There is no step 3.8 or 3.9: the tool confirmation is part of the step-3.4 decision turn, and scenarios are step 3.5. run.log uses the skill's own step numbers.
- The skill runs one verification round only ("There is no second round"), so only round1-findings.md exists.
- The skill does not mention grilling or grill-with-docs, so neither was invoked.
- The interview log lives at product/interview-log.json (beside agent-spec/, as the skill says) and is copied to results/interview-log.json after every turn by helpers/add_turn.py.

## Step 2

- Turn 1 asked the systems question alone, as the skill puts it first. The stand-in answered from the record with three systems (order system, payment provider with Stripe docs, staff task queue).
- I read docs.stripe.com/refunds once with WebFetch and recorded the sentences used in docs-read.md (the packet includes them).
- Turns 2 and 3 asked rows 3-6. The stand-in's record replies carried far more than each question asked (tool names, outcomes, hand-off reasons, lookup limits); I wrote claims from those passages as owner's words.

## Step 3

- First checker run found an R-07 break that was a bug in my rule check (it flagged the refund retry); fixed the check, not the policy.
- The remaining break was a no-step: two unanswered cancels, then a lookup showing the order still open. It went to the owner in the decision turn (Q10). The stand-in rejected my recommendation from the record (hand off as cancellation unknown, "store staff will check").
- Q11 (claims C-17, C-60 under the decision filter) was rejected from the record: an unanswered cancel can take effect later, even after the conversation. I added a hidden "late cancel" step to the model and changed R-07 and R-14 to match.
- Q12 (tool set) and Q13 (orders per conversation) accepted as stand-in defaults; Q13's reply also carried the two-orders-in-one-message record rows, which became R-16.
- Two hand-off reasons the record does not name (refund differs; refund not confirmed after the retry lookup) are left as `missing` claims C-61, C-62; rules say "hands off" without naming a reason since rules carry no interface detail.
- 14 of 60 model-path scenarios replay ambiguously (2 paths) because "the order ships" can interleave before or after an agent step; the checker counts no error for this.

## Step 4

- Finder dispatched with round0 and the packet, nothing else; verifier dispatched with the findings file written verbatim from the finder's report.
- Drops: F4 and F14 (Not real; I read R-05 and C-06/C-04 and agree). F10 and F12 (Style only; I agree they are phrasing). Kept despite a Style-only verdict: F6 (wrong source label), F7 (claim says more than its quote), F8 (R-10 rested on a claim with only part of the refund statuses), F11 (paraphrase drops who receives the money). None of those four is a preference about phrasing.
- Rule-text changes went to the owner in one turn of 4 questions (Q14-Q17): R-12 example, R-16 addition, R-02 and R-05 wording, and the two unnamed hand-off reasons. All accepted as stand-in defaults; logged as D-11 to D-15.
- After applying them, the checker found an R-14 break in a path where the customer never named the order; my rule check counted an unnamed order as "the order it is working on". Fixed the check, not the policy (R-14's body limits it to the order the customer asked about).
- The report.md write was refused by the harness for a subagent, so the report goes back in the hand-back under REPORT.MD (prompt rule 17).
- Wall clock 2181 s (step 1 start 13:50:06Z to step 5 end 14:26:27Z); round 1 744 s.
