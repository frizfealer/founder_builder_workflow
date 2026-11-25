# Agent Spec report: Harbor Goods order-support agent

## Folder written

`eval/agent-spec/run-it6-2/product/agent-spec/`, read from [index.md](../../run-it6-2/product/agent-spec/index.md) (copy in [spec-final/index.md](spec-final/index.md)). The interview log is `eval/agent-spec/run-it6-2/product/interview-log.json`.

Scenarios: 52, of which 46 are model paths and 6 are conversational (two orders in one message, a yes for one order not covering the other, the customer stating the order has not shipped, some items of a shipped order, another cancelled order left alone, a request no rule covers).

## Checker, final output

```
0 errors
States: 2843  steps: 3628  self-test: pass
Breaks: 0
Listed on policy.md: 0; not listed: 0
Scenarios: 52 (46 model path); one-path share 1.0
Chart: 12 states, 19 arrows
Steps no scenario takes: 0
Only the last row applies: 0 states
```

No chart state rests on the last row alone: every reachable state where the agent acts has a row above "any case no row above covers". That last row (R-15: change nothing, say it cannot help with that here, tell the customer to contact Harbor Goods support) is reached only in conversational cases, such as SC-50.

## Breaks listed on policy.md

None. No rule break is left for the owner to decide.

## Claims put to the owner under the decision filter

1 claim: C-25, the staff task queue's behavior when a follow-up request times out (question 12). The owner's record answered it: a repeated follow-up request for the same order and reason makes no second task, and after a second timeout the agent tells the customer to contact Harbor Goods support. C-25 now carries that answer.

No claim is left `missing`. One claim is `spec only`: C-67, that a follow-up request that goes through answers that the task was created. No input states the queue's answers other than a timeout.

## Input ledger, final

| # | Input | Required | Status | Source or gap |
|---|---|---|---|---|
| 1 | The capability | yes | found | product-idea.md; questions 2, 4, 5, 13 |
| 2 | Systems and tools | yes | found | question 1: order system (Harbor Goods, no docs), payment provider (an outside service like Stripe, docs.stripe.com), staff task queue (Harbor Goods, no docs); outcomes in questions 2, 5, 10, 12 |
| 3 | Data | yes | found | question 3 |
| 4 | Authorization | no | found | question 4 |
| 5 | Domain rules | no | found | questions 2, 3, 5, 8 |
| 6 | Known failure cases | no | found | question 7: no transcripts, three known failure cases |

Defaults the owner accepted (the recommendation, with no recorded answer): the case no rule covers (questions 6 and 17: change nothing, say it cannot help here, tell the customer to contact Harbor Goods support); some items only or a refund elsewhere on an order that can be cancelled (question 8); a refund amount that differs from the confirmed one (questions 9 and 14: no further change, tell the amount, hand off as "refund not issued"); one order at a time (question 13); "refund not issued" when the lookup after the refund calls finds no refund (question 15); the reasons for hand-offs after a lookup fails 3 times (question 16).

The four tools (list the customer's orders, cancel an order, issue the refund for an order, ask store staff to follow up) come from the owner's record, where they appear as a proposed set the owner accepted. They are provisional: architecture notes may change them.

## Findings

8 findings: 4 Important, 4 Nit. One verification round, with one finder and one verifier.

| id | class | severity | verdict | decision | status |
|---|---|---|---|---|---|
| F1 | Gap | Important | Real | kept | fixed: the lookup after the refund calls can show the order not cancelled, which now goes to R-11 ("cancellation unknown", the order's state is not confirmed); new row, model step and SC-52 |
| F2 | Gap | Important | Real | kept | fixed: a refund for another amount shown by the lookup after the refund calls now goes to R-13, like one the refund call returns; the success row now says "for the total paid"; model step and SC-51 |
| F3 | Lies | Important | Real | kept | fixed: when both follow-up requests time out, the message no longer says store staff will check; it says the cancellation is not confirmed and to contact Harbor Goods support |
| F4 | Lies | Important | Not real | dropped | dropped |
| F5 | Lies | Nit | Style only | kept | fixed: C-57 now claims only the no-refund case its quote covers; R-10 also rests on C-33 for a failed refund |
| F6 | Unclear | Nit | Style only | kept | fixed: claims.md defines "temporary error" and "lasting error" above the table, where the terms are first used |
| F7 | Unclear | Nit | Style only | dropped | dropped |
| F8 | Lies | Nit | Style only | kept | fixed: new claims C-66 (a follow-up request creates a task, the owner's words) and C-67 (it answers "created", spec only) |

Drop rate: Important 1 of 4 verified (25%), Nit 1 of 4 verified (25%).

Refutations of the dropped findings:
- F4: R-03, "The order's status comes first: for an order that has shipped, been delivered or is cancelled, a request to cancel some items or to send the refund elsewhere gets only the shipped or already-cancelled message". The agent proposes a cancel only when "the lookup shows the order placed or processing", so a shipped order never gets a whole-order proposal.
- F7: R-16, "When a cancel or refund call is already unanswered, it hands off instead, as R-07 and R-10 say." Either reading of "first lookup" gives the same action.

No fix changed a rule's text, so no rule change went to the owner in step 4.5.

## Open questions

- What if a follow-up request answers with an error instead of timing out? No input says what the staff task queue answers besides a timeout (C-67 is spec only), so the spec treats only a timeout.
- What if the cancel call answers "not found" for an order the lookup listed? The owner said it never does (C-11), so the spec has no row for it; if it ever happens, the last row would change nothing and send the customer to Harbor Goods support while the order may still be open.
- What if the customer asks for a second change to the proposal, after the first? The model lets the customer change the proposal once; a second change is assumed to be handled like the first.
- What if the order ships after the cancel call answered "cancelled"? The owner said a cancelled order never ships (C-15), so the spec treats any such answer as a contradiction (R-11).

## What verification cannot catch

Whether these rules are Harbor Goods' real cancellation and refund rules, and whether the claims about the order system and the staff task queue, which have no docs, are true. Only the owner can confirm those.
