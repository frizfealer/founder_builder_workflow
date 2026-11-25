# Agent spec report: Harbor Goods order-support agent

## The folder

Written: `eval/agent-spec/run-it6-1/product/agent-spec/` (copied to `results/it6-1/spec-final/`). Start at [index.md](spec-final/index.md), then claims.md, rules.md, policy.md.

The capability: a signed-in customer cancels an order they placed and gets their money back, in conversation. 17 rules, 67 claims, 16 decisions.

Scenarios: 57, of which 50 are model paths and 7 conversational (two orders in one message; a partial request on a shipped order; a refund-elsewhere request on an order already cancelled; the customer stating the order is already cancelled; a question at the proposal; a question about when the money arrives; a cancel call that answers cancelled followed by a lookup that shows the order shipped).

## Checker, final output

```
0 errors
States: 19107  steps: 20210  self-test: pass
Breaks: 0
Listed on policy.md: 0; not listed: 0
Scenarios: 57 (50 model path); one-path share 1.0
Chart: 14 states, 23 arrows
Steps no scenario takes: 0
Only the last row applies: 1 states
  [Looking up the order] 1
```

Only one chart state rests on the last row ("any case no row above covers"): the customer asks about something other than cancelling an order, before any lookup. There the agent changes nothing, says it cannot help with that here, and tells the customer how to reach store staff.

## Breaks on policy.md

None. The one break the checker found during writing (step 3.3, run 1) was R-13 against the lookup rule. The path: the order is already cancelled with no refund, the customer names it, the lookup gets no answer, and the agent changes nothing. Money is owed and nothing is handed off. The owner settled it in the decision turn with their own wording of R-13 ("the order it is working on") and the lookup rule (3 tries; hand off only when a cancel or refund call is already unanswered). See D-09.

## Claims put to the owner under the decision filter

1 claim: C-39 (a repeated refund call creates no second refund). The owner's record answered it: issue_refund is idempotent, keyed on order number. No claim is left `missing`.

## Input ledger, final

| # | Input | Status | Source |
|---|---|---|---|
| 1 | Capability | found | product-idea.md |
| 2 | Systems and tools | found | Q1: three systems (order system, Harbor Goods, no docs; payment provider, Stripe-like, docs.stripe.com, called only by the order system; staff task queue, Harbor Goods, no docs). Q7: tools list_orders, cancel_order, issue_refund, request_staff_followup, with their outcomes, from the owner's record. |
| 3 | Data | found | Q2: statuses, order and refund fields |
| 4 | Authorization | found | Q2, Q4: signed-in customer, explicit yes to the full proposal, any change voids it |
| 5 | Domain rules | found | Q3, Q4 |
| 6 | Known failure cases | found | Q5: three cases, no transcripts |

These are the defaults the owner accepted, where the recommendation stood and the record said nothing more:
- Q6, the fallback: change nothing, say it cannot help, tell the customer how to reach store staff, create no task (D-01).
- Q10, a refund amount that differs from the confirmed one: no further change, tell the customer the returned amount, hand off with the reason "refund amount differs" (D-11). This adds a fourth reason to the three the recorded hand-off tool lists.
- Q12: ask which order once (D-12).
- Q13: propose again at most twice after a change (D-13).
- Q14, verification: R-12 covers the lookup's refund amount too (D-15).

The tools are proposals the owner confirmed from the record. They are provisional, and architecture notes may change them.

## Findings

Round 1: 6 findings: 3 Important, 3 Nit. 5 kept, 1 dropped.

| id | class | severity | verdict | decision | status |
|---|---|---|---|---|---|
| F1 | Gap | Important | Not real | dropped | dropped |
| F2 | Gap | Important | Real | kept | fixed: R-12 now covers the lookup's refund amount (rule change accepted by the owner, Q14); C-65, C-66, D-15, a new row, model and scenarios |
| F3 | Lies | Important | Real | kept | fixed: C-42 says only its quote's three reasons; the fourth reason is its own claim, C-66 |
| F4 | Lies | Nit | Style only | kept | fixed: C-45, C-46 no longer add conditions their quotes lack; C-41's quote is the passage stating its facts |
| F5 | Lies | Nit | Real | kept | answered: each of these replies is the owner's reply ("Yes, I accept your recommendation."), and the skill names that "the owner, accepting the recommendation"; listed above as accepted defaults |
| F6 | Unclear | Nit | Style only | kept | fixed: "passing error" and "terminal error" are defined in one line where they first appear (C-36) |

Drop rate: Important 1 of 3 (33%); Nit 0 of 3 (0%).

The dropped finding and its refutation:
- F1, refuted by R-05, "For an order already cancelled with no refund, it says so, proposes the refund ... its status comes first over a request to cancel only some items or to send the refund elsewhere", and by R-13, "The agent never leaves the order it is working on cancelled with no refund ... without a hand-off".

Also added in verification: the owner's reply to Q14 quoted a recorded rule that no claim carried. When two answers from the order system contradict each other, the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as "cancellation unknown". It is now C-67, R-17 and D-16.

## Open questions

- What if the customer, while the refund proposal for an order already cancelled waits, asks for the refund to go to another card? The rules give the answer (the refund goes back only to the payment method used, and the hand-off rule applies if the refund is not issued). The table has no row of its own for it, so the model does not test it.
- What if both hand-off calls get no answer while money is owed? The customer is told to contact Harbor Goods support, but no task exists, so staff learn of the case only if the customer calls.
- What if the cancel call answers cancelled and a later lookup shows the order shipped? R-17 says what the agent does. The model's order system never contradicts itself, so this is a conversational scenario only (SC-53).
- What if a timed-out cancel takes effect after the conversation, once the agent has told the customer the cancellation is not confirmed? The hand-off "cancellation unknown" covers it only if a hand-off call succeeded.

## What verification cannot catch

The finder and the verifier checked the spec against the owner's answers. They cannot tell whether those answers are the business's real rules. They also cannot tell whether the claims about the two systems without docs, the order system and the staff task queue, are true. That includes the idempotent cancel, refund and hand-off calls, the refund outcomes, and the 3-try lookup. Only the owner can confirm these.
