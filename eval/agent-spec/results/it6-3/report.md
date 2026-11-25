# Report: Harbor Goods order-cancellation agent spec

## What was written

- Folder: `eval/agent-spec/run-it6-3/product/agent-spec/` (copied to `results/it6-3/spec-final/`). Start at [index.md](spec-final/index.md), then claims, rules, policy.
- One capability: a signed-in customer cancels an order they placed and gets the refund.
- 16 rules, 60 claims, 15 decisions.
- Scenarios: 50 in total. 43 are model paths and 7 are conversational (SC-42 to SC-48).

## Checker, final run

```
0 errors
States: 5398  steps: 5924  self-test: pass
Breaks: 0
Listed on policy.md: 0; not listed: 0
Scenarios: 50 (43 model path); one-path share 0.81
Chart: 14 states, 22 arrows
Steps no scenario takes: 0
Only the last row applies: 0 states
```

The last row (change nothing, say it cannot help here, point to Harbor Goods support) is the agent's only step in 0 chart states. No reachable state rests on it alone.

## Breaks on policy.md

None are open. Step 3.3 found one break, on this path: an order already cancelled with no refund, then three failed lookups. Here the lookup rule (R-10) let the agent stop, but the no-unrefunded-order rule (R-12) required a hand-off. You settled it by accepting a change to R-12 (D-08): R-12 now holds once the agent has seen the order cancelled with no refund, or has sent a cancel call.

## Claims put to you under the decision filter

2 claims:

- C-11: a refund call that gets no answer. You answered from the record: the refund call is idempotent, so the agent may send it again.
- C-53: after a cancel call with no answer, the agent looks the order up first. You accepted the recommendation.

Claims left `missing`: none. C-55 asked which follow-up reason to use when the refund amount differs. It was missing until step 4.5, when you accepted "refund status unknown" (D-11).

## Input ledger, final

| # | Input | Status | Source |
|---|---|---|---|
| 1 | Capability | found | product-idea.md |
| 2 | Systems and tools | found (proposed, then confirmed by you) | Systems: order system (Harbor Goods, no docs); payment provider (like Stripe, docs at docs.stripe.com, called only by the order system); staff task queue (Harbor Goods, no docs). Tools: list_orders, cancel_order, issue_refund, request_staff_followup. |
| 3 | Data | found | interview Q2 |
| 4 | Authorization | found | interview Q4: one yes to the full proposal covers both calls, and any change voids it |
| 5 | Domain rules | found | interview Q2, Q3, Q7 to Q9, Q11, Q13, Q14 |
| 6 | Known failures | none | interview Q6 |

Recommendations you accepted:

- **D-02:** in a case no rule covers, change nothing and point the customer to staff.
- **D-03:** a refund amount that differs from what was confirmed goes to staff.
- **D-08:** the R-12 change described under "Breaks on policy.md".
- **D-09:** after an unanswered cancel call, look the order up first.
- **D-10:** handle several orders, one at a time.
- **D-11 to D-15:** the step-4.5 rule changes. These are R-14 (the reason for a differing amount, and checking the amount the lookup shows), R-10 (the 3 tries count for each lookup), R-02 (which orders are not proposed again), R-11 (the owner's wording for the support message) and the R-04 title ("payment method" instead of "card").

The tools are provisional, and architecture notes may change them.

## Findings

10 findings: 4 Important, 6 Nit. 9 were kept and 1 was dropped. Every kept finding is fixed (details in `round1-findings.md`).

- F1, Important, fixed: R-14 named a follow-up reason that does not exist. You accepted refund_status_unknown in step 4.5.
- F2, Important, fixed: an amount shown by the lookup after the second refund call had no mismatch check. Fixed in the same R-14 change, a model step and scenarios SC-49 and SC-50.
- F3, Important, fixed: R-10 did not say whether the 3 tries count per lookup or per conversation. Fixed by a rule change you accepted.
- F4, Important, fixed: "settled" in R-02 was not defined. Fixed by a rule change you accepted. The finding also flagged "settled" in R-12; the verifier refuted that part, since R-12 uses your own wording.
- F5, Nit, fixed: messages to the customer used wording from a recommendation you had rejected. The model now uses your words only.
- F6, Nit, fixed: "will check" had become "will follow up", and R-11 added words you did not give. The finding's third point (contradicting answers) was refuted.
- F7, Nit, fixed: C-19 said more than its quote. The same fix was made in C-11, C-32 and C-47.
- F8, Nit, fixed: the R-04 title said "card" where you said payment method.
- F9, Nit, dropped. The verifier refuted it by quoting this row: "the lookup shows the order cancelled, with no refund | says the order is already cancelled, and proposes the refund with the amount and payment method from the order record".
- F10, Nit, fixed: chart state names were misleading, and one step label covered two cases.

Drop rate: Important 0/4 (0%), Nit 1/6 (17%).

## Open questions

- **A customer names two orders and the first is finished.** Your record says the agent asks whether to go on with the other order and, on a yes, starts again from its lookup (C-60, which came up in step 4.5). R-02 does not say this yet. Changing it needs your yes.
- **The staff task queue has docs.** One reply named `staff_tasks.md`, owned by support operations; another gave Harbor Goods with no docs. The file was not supplied, so the queue's claims rest on the interview.
- **The order system gives two answers that contradict each other.** R-16 says the agent hands off as "cancellation unknown". The model cannot reach this case (a cancelled order never ships), so only the conversational scenario SC-46 tests it.
- **The refund call returns a payment method other than the order's.** No rule covers this. R-14 checks only the amount.

## What verification cannot catch

Verification cannot show that these rules are Harbor Goods' real cancellation and refund rules. It also cannot show that the claims about the order system and the staff task queue are true, since neither has docs. Only you can confirm both.
