# Agent Spec report: Harbor Goods order-support agent

## The folder

Written: `eval/agent-spec/run-it6-4/product/agent-spec/`, entry page [index.md](../../run-it6-4/product/agent-spec/index.md) (copy in `spec-final/index.md`). The owner reads claims.md, rules.md and policy.md, in that order.

One capability: a signed-in customer cancels an order they placed and gets their money back. 16 rules, 63 claims, 35 rows of "What the agent does", 19 decisions.

Scenarios: 65 in all. 60 are model paths and 5 are conversational: SC-59 the second of two orders, SC-60 some items of a shipped order, SC-61 a customer who says the order is already cancelled, SC-62 a refund to another card, SC-63 another order of the customer's that is cancelled with no refund.

## Checker, final output

```
0 errors
States: 6932  steps: 8611  self-test: pass
Breaks: 0
Listed on policy.md: 0; not listed: 0
Scenarios: 65 (60 model path); one-path share 0.98
  SC-39: ambiguous (2 paths)
Chart: 14 states, 23 arrows
Steps no scenario takes: 0
Only the last row applies: 7 states
  [Customer asked] 7
```

Only the last row covers the chart state "Customer asked", for a customer whose request is not about cancelling an order. That gives 7 states, one per starting situation. In each one the agent changes nothing, says it cannot help with that here, and tells the customer to contact Harbor Goods support. No other state rests on the last row.

## Breaks on policy.md

None. Every rule the model can express holds in all 6932 reachable states.

## Claims put to the owner under the decision filter: 2

- C-10 (question 6). Whether a refund call that gets no answer may have made the refund. The record rejected the recommendation: the refund call is safe to repeat (it is idempotent on the order number), and the agent may retry it.
- C-58 (questions 15 and 16). Which hand-off reason the agent gives when a refund's amount or payment method differs from what the customer confirmed. The owner treats it as contradicting answers, so the reason is cancellation_unknown. This was accepted as a stand-in default.

No claim is left `missing`.

## Input ledger, final

| # | Input | Status | Source |
|---|---|---|---|
| 1 | The capability | found | product-idea.md; questions 2, 4, 13 |
| 2 | Systems and tools | found (proposed, confirmed) | question 1: order system, payment provider (Stripe docs), staff task queue. Question 14: the tool set list_orders, cancel_order, issue_refund and request_staff_followup, confirmed with four changes |
| 3 | Data | found | questions 1, 2, 3, 14 |
| 4 | Authorization | found | question 4 |
| 5 | Domain rules | found | questions 2, 3, 9 |
| 6 | Known failure cases | found | question 13: no transcripts, three known failure cases |

Defaults the owner accepted (the stand-in accepted the recommendation, 7 of the 20 questions):

- question 3: a full refund to the payment method used, and nothing promised about when the money arrives
- question 5: the fallback for a case no rule covers
- question 8: when a refund differs, no further change, the value returned is told, and staff get the case
- question 11: hand-off reasons after an unanswered refund
- question 12: one order at a time, ended by the customer's own cancellable orders
- question 16: a refund that differs is handled as contradicting answers
- question 20: the R-12 wording

The tools are proposed and provisional. Architecture notes may change them.

## Findings

7 findings: 2 Important, 5 Nit. One round. The verifier said 5 Real, 1 Not real and 1 Style only.

| id | class | severity | where | status |
|---|---|---|---|---|
| F1 | Lies | Important | R-02, the shipped row, A6: "cannot be cancelled here" | fixed: the owner's words "it cannot cancel the order" (question 17, record); D-17 |
| F2 | Gap | Important | R-09: an already-cancelled order whose refund differs from the order record is reported as settled | open: the owner rejected the R-09 change (question 18); see open questions |
| F3 | Lies | Nit | C-01 said more than its quote (C-22 part refuted) | fixed: C-01 trimmed; new claim C-63 carries the order and refund fields |
| F4 | Lies | Nit | R-03: "Any change the customer asks for after the yes voids it, and the agent asks again." | fixed: "Any change after the yes voids it, and the agent needs a new yes before it cancels or refunds." (question 19, record); D-18 |
| F5 | Lies | Nit | R-12: "if no cancel or refund call was sent" | dropped |
| F6 | Unclear | Nit | R-12: "as R-05 and R-07 say" | fixed: the hand-off reasons are written into R-12 (question 20, accepted); D-19 |
| F7 | Unclear | Nit | policy.md A2: a request that is not about cancelling sat in "Looking up the order" | fixed: requests with no lookup yet now sit in "Customer asked" |

Drop rate: Important 0 of 2. Nit 1 of 5.

The dropped finding, F5, was refuted by R-15: "when that order is finished, it asks whether to go on with the other, and on a yes it starts again from that order's lookup". The handling of the second order starts afresh. So, within one order, three failed lookups come either before any call or after a call with no answer.

F6 was kept although the verifier said Style only. Its quote is a rule id standing in for the hand-off reason the owner needs to read.

## Open questions

- What if a lookup shows an order that is already cancelled, with a refund whose amount or payment method differs from the order's total paid and payment method? Under R-09, as the owner kept it, the agent reports the refund and changes nothing. The proposal to hand this off as contradicting answers (cancellation_unknown) still stands. The owner rejected it by quoting the rule for pending or issued refunds, and that rule does not speak to a refund that differs.
- What if the lookup returns an error instead of no answer? The record's reply to question 20 says "An error counts as a failed try under the same limit of 3". R-12 and the model still say "gets no answer", and that wording change has not been put to the owner.
- What if the start lookup fails 3 times while the order is already cancelled with no refund? The agent says the order cannot be checked and makes no hand-off. R-11 covers only what the agent has seen, so money may be owed and nothing in the conversation sends it to staff.
- What if a cancel that timed out takes effect after the conversation ends? This happens after a cancellation_unknown hand-off or after the customer left (C-07). The agent has no turn then, and staff hold the case only when a hand-off was made.

## What verification cannot catch

The checks cannot tell whether these rules are Harbor Goods's real cancellation and refund rules. Nor can they tell whether the claims about the two systems without docs, the order system and the staff task queue, are true: that a timed-out call never answers later, that the refund and hand-off calls are safe to repeat, and that an order ships only while it is open. Only the owner can confirm these.
