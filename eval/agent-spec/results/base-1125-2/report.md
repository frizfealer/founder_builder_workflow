# Agent Spec report: Harbor Goods order-support agent (trial base-1125-2)

## Folder written

- Folder: `eval/agent-spec/run-base-1125-2/product/agent-spec/` (copy: `results/base-1125-2/spec-final/`)
- Start here: [index.md](../../run-base-1125-2/product/agent-spec/index.md), then claims.md, rules.md, policy.md
- Contents: 69 claims, 13 rules (R-01 to R-13), 18 decisions, 57 scenarios: 52 model path, 5 conversational (SC-51 two orders in one message, SC-52 partial cancel of a shipped order, SC-53 contradicting answers, SC-54 customer says it was already refunded, SC-55 another order cancelled with no refund)

## Checker's final output

```
0 errors
States: 8498  steps: 10094  self-test: pass
Breaks: 1
  R-13: told the customer the order was not cancelled after a cancel call with no answer that no later cancel call answered  (16 steps)
Listed on policy.md: 1; not listed: 0
Scenarios: 57 (52 model path); one-path share 1.0
Chart: 14 states, 22 arrows
Steps no scenario takes: 0
```

## Break listed on policy.md: an open decision for the owner

**R-13: the agent says "was not cancelled" after a cancel call that got no answer.** Shortest path: the order is open and the customer says yes. The first cancel call gets no answer, and the lookup shows the order still open. The second cancel call also gets no answer, and the order ships. The lookup shows it shipped, and the agent says "the order shipped and was not cancelled; no refund was issued".
Two of your answers disagree here. Row 6 says: "Shipped: it tells the customer the order shipped and was not cancelled, and that is final". Row 8 says: "The agent never tells the customer the order was not cancelled after an unanswered cancel unless a later cancel call answered." I asked about it in question 14 and recommended that row 6 should hold. You answered "No" and quoted both lines, so the conflict is still open. The spec follows row 6 for now. For the same case after the *first* unanswered cancel, you accepted "the order has shipped" (question 15).

## Claims put to you under the decision filter: 8

C-12 (a cancel call with no answer may still have cancelled the order), C-16 (what the refund call answers with), C-28 (the staff follow-up call answers "created" or gets no answer), C-58 (which reason a refund that differs from the proposal is handed off with), C-59 (with only one open order, the agent proposes it without asking which), C-60 (a yes that asks for part of the order or another card gets the same proposal again), C-61 (a "no" cancels nothing), C-62 ("store staff will follow up" after a hand-off). You accepted all 8 as recommended. No claim is left `missing`, and none is `spec only`.

## Input ledger, final state

| # | Input | Status | Source |
|---|---|---|---|
| 1 | The capability | found | product-idea.md |
| 2 | Systems and tools | found (proposed in step 1; you confirmed the tool set in question 10) | order system (Harbor Goods, no docs); payment provider (like Stripe, docs.stripe.com, reached only through the order system); staff task queue (Harbor Goods, no docs). Calls: the lookup, cancel, refund, staff follow-up |
| 3 | Data | found | order and refund fields and statuses (questions 2, 7, 10) |
| 4 | Authorization | found | signed-in customer, own orders only; an explicit yes to the full proposal, voided by any change (questions 3, 5) |
| 5 | Domain rules | found | questions 2, 4 to 8, 11 to 17 |
| 6 | Known failure cases | found | three cases, no transcripts (question 9) |

Recommendations you accepted as given (answered from the stand-in's default):
- question 7: what the agent does when a refund differs from the proposal;
- question 10: the tool set and how each call behaves;
- question 11: such a refund is handed off as refund_status_unknown;
- questions 12 and 13: the four proposal choices;
- question 16: a refund the lookup shows with other values is treated the same way.

The tools are provisional: you confirmed four calls with their answers, but architecture notes may still change them.

## Findings

14 findings: 8 Important, 6 Nit (one finder, one verifier, one round).

| id | class | severity | decision | status |
|---|---|---|---|---|
| F1 | Lies | Important | kept | fixed: after the first unanswered cancel, a shipped order is reported as "the order has shipped" (question 15, D-16). Your row 6 wording after the second unanswered cancel is the open R-13 break above |
| F2 | Lies | Important | kept | fixed: the rows now say "promises nothing about when the money arrives" |
| F3 | Lies | Important | kept | fixed: a temporary error on the retry, after a first call with no answer, now leads to the lookup |
| F4 | Lies | Important | dropped | refuted (below) |
| F5 | Gap | Important | kept | fixed: R-09 now covers a refund the lookup shows with a different amount or payment method (question 16 accepted, C-68, D-17) |
| F6 | Gap | Important | kept | open in part: going on with the second of two orders named in one message is fixed with your rule from question 17 (C-69, D-18). A different order named while a proposal waits is open |
| F7 | Gap | Important | kept | open: you rejected the proposal in question 18 |
| F8 | Gap | Important | kept | open: you rejected the proposal in question 18. R-02 stands as you worded it |
| F9 | Gap | Nit | kept | fixed: row added for answers that contradict each other |
| F10 | Gap | Nit | dropped | refuted (below) |
| F11 | Unclear | Nit | dropped | refuted (below) |
| F12 | Lies | Nit | kept | fixed: C-06 now quotes the replacement line |
| F13 | Lies | Nit | dropped | refuted (below) |
| F14 | Unclear | Nit | kept | fixed: C-35 and C-56 now say their sentences in full |

Drop rate: Important 1 of 8 verified (12.5%); Nit 3 of 6 verified (50%).

Dropped, with the line that refutes each:
- F4: "Still placed or processing: it hands off as cancellation_unknown and tells the customer the cancellation is not confirmed and store staff will check." The message the finding objects to is your wording for this hand-off. Row 9 adds "contact Harbor Goods support" when the staff call fails twice, and the message has both.
- F10: R-03 "When the customer says no, the agent cancels nothing and says nothing was changed." The customer's yes or no ends the re-proposal. Each repeat needs a new customer turn and makes no call.
- F11: C-07's "what ends it" says "the third lookup in a row that gets no answer", and the rows say "fewer than 3 times in a row". The limit counts each lookup separately.
- F13: "Money is owed, so a cancelled order with no refund is never left without a hand-off." This is your answer, never replaced, and D-07 says the same.

## Open questions

- **Second unanswered cancel, then shipped:** what if both cancel calls got no answer and the lookup then shows the order shipped? Does the agent say "the order shipped and was not cancelled" (row 6), or not say "not cancelled" because no later cancel call answered (row 8)? This is the R-13 break above.
- **A different order mid-proposal:** what if the customer names a different order while a proposal waits ("actually, cancel HG-10490 instead")? Is the waiting proposal dropped, and does the agent look up and propose the new order?
- **No open order:** what if a customer with no open order (only shipped, delivered or cancelled orders) says "cancel my order" without naming one?
- **Another card for an owed refund:** what if, at the refund proposal for an order already cancelled with no refund, the customer says "yes, but refund it to my Mastercard"? R-02 gives only the already-cancelled message, so what happens to the refund that is still owed?

## What verification cannot catch

The lint, the checker, the finder and the verifier all compare the spec with your answers. They cannot show that these are Harbor Goods' real rules.

They also cannot check the claims about systems that have no docs: the order system and the staff task queue. Those claims come from your answers or from comparing with common systems. Examples: a cancel call with no answer may still take effect later; a timed-out call never answers later; repeating the refund and staff follow-up calls is safe. Only you can confirm them.
