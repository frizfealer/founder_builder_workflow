# Agent Spec report: Harbor Goods order-support agent

## The folder

- Written: `eval/agent-spec/run-it5-1/product/agent-spec/`. Start at [index.md](../../run-it5-1/product/agent-spec/index.md), then claims.md, rules.md and policy.md.
- 70 claims, 16 rules, 9 decisions.
- 59 scenarios: 54 model path, 5 conversational (two orders in one message, a question that only sounds like a yes, a yes with a change in the same message, a shipped order with a request for part of it, a customer who says the refund already came).

## Checker, final run

```
0 errors
States: 7585  steps: 9158  self-test: pass
Breaks: 0
Listed on policy.md: 0; not listed: 0
Scenarios: 59 (54 model path); one-path share 1.0
Chart: 14 states, 25 arrows
Steps no scenario takes: 0
Only the last row applies: 1 states
  [Looking up the orders] 1
```

Only the last row covers 1 state: the customer asks for something other than cancelling an order. That is the only case where the agent says it cannot help with that here, changes nothing, and hands off with the reason "other".

## Breaks on policy.md

None. No open decision is listed.

## Claims put to the owner under the decision filter

3 claims went to the owner: C-59, C-60 and C-61.

- C-59: what the agent does when the first lookup gets no answer. The owner's record: 3 tries in total, counting errors. Then the agent says the order cannot be checked right now and changes nothing, or hands off if a cancel or refund call is already unanswered.
- C-60: what the agent does when the second cancel call also gets no answer. The owner's record: act on a new lookup. Cancelled: go on to the refund. Shipped: tell the customer the order shipped and was not cancelled, which is final. Still placed or processing: hand off as cancellation unknown.
- C-61: what the agent does when the second hand-off call also gets no answer. The owner's record: send no third call and tell the customer to contact Harbor Goods support. The owner also accepted the recommendation to tell the customer what is known and that staff could not be reached (C-62).

No claim is left `missing`, and no claim is left `spec only`.

## Input ledger, final

| # | Input | Status | Source |
|---|---|---|---|
| 1 | The capability | found | product-idea.md; interview questions 2, 3, 5 |
| 2 | Systems and tools | found | interview questions 1 and 9; payment provider docs at docs.stripe.com/refunds |
| 3 | Data | found | interview question 4 |
| 4 | Authorization | found | interview question 5 |
| 5 | Domain rules | found | interview questions 2, 3, 5, 7, 8, 10, 11, 12 |
| 6 | Known failure cases | found | interview question 6: no transcripts, three known failure cases |

Defaults the owner accepted from a recommendation:
- D-01: what the agent does in a case no rule covers.
- D-02: what it does when the refund amount differs from the amount the customer said yes to.
- D-05: what it does when the second hand-off call gets no answer.
- D-07, D-08, D-09: the round-1 rule changes.

Row 2 started as *proposed*. The owner confirmed the tool set: a lookup of the customer's orders, a cancel call, a refund call, and a hand-off call to staff. The owner also accepted a fourth hand-off reason, "other". These tools are provisional, and the architecture notes may change them.

## Findings

Round 1: 12 findings, 6 Important and 6 Nit at the kept severities. The finder reported 7 Important and 5 Nit. The verifier lowered F5 to Nit.

| id | class | severity | finding | verifier | decision | status |
|---|---|---|---|---|---|---|
| F1 | Gap | Important | two orders in one message had no row; going on to the second order was not in any rule | Real | kept | fixed: R-02 changed (owner accepted), two rows added, model asks about the other order |
| F2 | Lies | Important | success rows said "refund issued" for a pending refund | Real | kept | fixed: R-10 changed (owner accepted), rows report the refund's status, pending or issued |
| F3 | Gap | Important | a refund amount read from the later lookup was never compared with the confirmed amount | Real | kept | fixed: R-11 changed (owner accepted), row and model step added |
| F4 | Gap | Important | the owner's example of contradicting answers, a lookup showing the order shipped, had no row | Real | kept | fixed: R-12 changed (owner accepted), row and model step added |
| F5 | Unclear | Nit (finder: Important) | the "sends the cancel once more" row also matched the case after the second cancel | Not real | kept | fixed: the row now says "after the first cancel call" |
| F6 | Gap | Important | the rows and rules for lookups after a call with no answer named "no answer" but not "or an error" | Real | kept | fixed: R-08 and R-09 changed (owner's record), rows reworded |
| F7 | Unclear | Important | the last row hands off, but the hand-off reasons fit no such case, and the case may have no order | Real | kept | fixed: the owner accepted a fourth reason, "other" (D-09, C-70); the hand-off definition now says "when there is one" |
| F8 | Unclear | Nit | a refund for a different amount was handed off as "refund status unknown", a spec-only choice | Real | kept | fixed: it now uses "other" (C-68, accepted) |
| F9 | Lies | Nit | R-08 widened "unless a later cancel call answered" to "or lookup" | Real | kept | fixed: R-08 now says "or a later lookup showed the order shipped" (owner's record) |
| F10 | Lies | Nit | R-04's message went beyond the owner's words | Real | kept | fixed: R-04 changed (owner accepted) |
| F11 | Unclear | Nit | "passing error" and "lasting error" were used before they were defined | Real | kept | fixed: both are defined at the top of claims.md and rules.md |
| F12 | Lies | Nit | C-05 claimed refund fields its quote did not cover | Style only | kept | fixed: split into C-05 and C-69 |

Drop rate: Important 0 of 6 verified (0%). Nit 0 of 6 verified (0%). No finding was dropped, so there is no refutation to quote.

The verifier's lines on F5 and F12 were not taken as refutations:
- F5: the verifier quoted R-08 and D-04, and the table's own row for the second cancel. Those lines settle what the agent does. But the quoted row still matched the case word for word, so the owner could misread it.
- F12: "Style only" did not fit. A claim that says more than its quote is a defect class, not a matter of phrasing.

Every rule change in round 1 went to the owner in one turn (questions 13 to 16). Each change was accepted, by the recommendation or by the record. No proposal is left open.

## Open questions

- What if a customer whose orders cannot be looked up does have an order cancelled with no refund? After 3 failed lookups the agent changes nothing and asks them to try later or contact support. No hand-off is made, because the agent cannot see the order. The owner's answer (C-59) settles this, but money owed then waits on the customer.
- What if the customer names a third order, or comes back to the second order in a later message? The spec handles two orders named in one message, one at a time. It says nothing about a third.
- What if a refund call with no answer creates a refund for a different amount, and the later lookup shows that refund? The spec hands this off with the reason "other". It does not say what the note to staff contains.
- What if the hand-off reason "other" is not added to the staff task queue? The fourth reason is a proposed change to the tool set (C-70). Until the queue accepts it, two cases have no reason that fits: a refund for a different amount, and a case no rule covers.

## What verification cannot catch

- Whether these rules are Harbor Goods' real cancellation and refund rules. Only the owner can confirm that.
- Whether the order system and the staff task queue, which have no docs, behave as the claims say. This covers the outcomes of each call, that a call with no answer never answers later, and that cancel and hand-off calls can be repeated safely. Only the owner can confirm these.
- Only the payment provider's claims (C-22, C-23) rest on docs.
