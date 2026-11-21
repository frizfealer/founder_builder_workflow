# Agent Spec report: Harbor Goods order-support agent

## The folder

- Written: `eval/agent-spec/run-ans-1/product/agent-spec/`. Start at [index.md](../../run-ans-1/product/agent-spec/index.md) (copy: [spec-final/index.md](spec-final/index.md)).
- One capability: a signed-in customer cancels an order and gets the money back.
- Scenarios: 65. 58 are model paths and 7 are conversational.
- Model: `eval/agent-spec/run-ans-1/product/agent-spec/model.py`.
- The interview log is `eval/agent-spec/run-ans-1/product/interview-log.json`: 17 questions in 5 turns.

## The checker's final output

```
0 errors
States: 8831  steps: 11693  self-test: pass
Breaks: 0
Listed on policy.md: 0; not listed: 0
Scenarios: 65 (58 model path); one-path share 0.93
  SC-16: ambiguous (2 paths)
  SC-18: ambiguous (2 paths)
  SC-20: ambiguous (2 paths)
  SC-33: ambiguous (2 paths)
Chart: 14 states, 22 arrows
Steps no scenario takes: 0
```

Four model paths match 2 paths each. In each one, "the order ships" can happen before or after an agent step in the same chart state. This is not an error.

## Breaks listed on policy.md

None. No open decision comes from the checker.

## Claims put to the owner under the decision filter

7 claims: C-61, C-62, C-63, C-64, C-65, C-66, C-68.

- C-61: a repeated refund call returns the same refund. The record answered this one: "issue_refund(order_number) is idempotent, keyed on order number".
- The other six took the recommended answer: C-62 (follow-up call outcomes), C-63 (what the customer is told on success), C-64 (at most two refund calls), C-65 (3 tries for each lookup), C-66 (one order at a time), C-68 (the hand-off reason when the refund is not confirmed).
- Claims left `missing`: none.
- Claims left `spec only`: C-60 (the refund call answers with the refund it made, with amount, payment method and status) and C-67 (a no cancels and refunds nothing).

## Input ledger, final state

| # | Input | Status | Source |
|---|---|---|---|
| 1 | The capability | found | product-idea.md |
| 2 | Systems and tools | found | The interview names three systems: the order system (Harbor Goods, no docs), the payment provider (Stripe-like, behind the order system, docs at docs.stripe.com/refunds, read), and the staff task queue (Harbor Goods, no docs). It names four tools: list orders, cancel an order, issue the refund, create a staff follow-up. |
| 3 | Data | found | The interview gives the order and refund fields and their statuses. |
| 4 | Authorization | found | One explicit yes to the full proposal covers both the cancel and the refund. Any change voids the yes. |
| 5 | Domain rules | found | Only placed or processing orders can be cancelled, whole orders only, refund of the total paid to the order's payment method, at most one refund. |
| 6 | Failure cases | found | No transcripts. The owner listed known failure cases. |

The owner accepted these recommended defaults:

- what to do when the amount differs (C-69)
- the hand-off reason when the amount differs (C-73)
- an amount a lookup shows that differs (C-72)
- follow-up errors are handled like timeouts (C-62)
- what the customer is told on success (C-63)
- at most two refund calls (C-64)
- 3 tries for each lookup (C-65)
- one order at a time (C-66)
- "refund not issued" as the reason when the refund is not confirmed (C-68)

The tool set comes from the owner's record, not from a proposal. Like any tool set, it may still change when the architecture notes are written.

## Findings

10 findings: 4 Important, 6 Nit. 9 were kept and 1 was dropped. Round 1 is the only round; the skill has no second round.

| id | class | severity | status |
|---|---|---|---|
| F1 | Lies | Important | Fixed. The owner accepted the R-11 change: a refund for a different amount is handed off as "refund not issued". |
| F2 | Gap | Important | Fixed. The owner accepted the R-11 change: an amount a lookup shows after the refund calls is handled the same way. Part (a), a different payment method, is answered by C-27 and C-31. |
| F3 | Lies | Important | Open. The owner rejected the proposed R-13 change ("No. The record says: ..."). |
| F4 | Gap | Important | Fixed. Rows were added for two orders in one message, "cancel my order" with no open order, another order named before any yes, and store credit or a fee waiver. Parts (b, one open order) and (e) were already answered. |
| F5 | Gap | Nit | Fixed. R-07 now covers the failed lookup after a cancel call that timed out. The owner's record says: "Re-read fails, say outcome unknown, issue no refund, hand off." |
| F6 | Lies | Nit | Fixed. An already cancelled order with a refund is now reported with its amount, payment method and status. |
| F7 | Lies | Nit | Dropped. |
| F8 | Lies | Nit | Fixed. D-04's reason now quotes the owner's rule. |
| F9 | Unclear | Nit | Fixed. "First lookup" and "refund-only proposal" are now defined. |
| F10 | Unclear | Nit | Fixed. The chart group is renamed "This order finished", and index.md says the chart follows one order. |

Drop rate: Important 0/4, Nit 1/6.

F7 was dropped on this refutation: "SKILL.md line 20 prescribes this exact wording for an accepted recommendation: log it "decided by 'the owner, accepting the recommendation'"."

The verifier also rated F5 and F9 Style only. I kept both. Each names a missing branch or an undefined term, not a preference about phrasing.

The full findings and verdicts are in [round1-findings.md](round1-findings.md).

## Open questions

- **R-13 and a refund-only proposal (F3).** What if the customer says no to the refund proposal for an order that is already cancelled with no refund, or stops answering? R-13 says "The agent never leaves a cancelled order without a refund ... without a hand-off", so a staff task would be due. The model and the row for a no end with no hand-off. I proposed narrowing R-13 to cases where a cancel or refund call the agent sent is left unsettled. The owner rejected that text and quoted, among other lines, "An already cancelled order: the agent reports that and changes nothing." The rule's text and the policy still disagree here, and only the owner can settle it.
- **Contradicting answers (R-14).** What if the order system gives two answers that contradict each other? The model's order system always answers consistently, so this rule is checked only by the conversational scenario SC-54.
- **Two orders in one message.** What if the customer names two orders in one message? The new row (the agent asks which to cancel first and works on one at a time) comes from the accepted "one order at a time" (C-66). The owner has not confirmed the wording.

## What verification cannot catch

The lint, the checker, the finder and the verifier test whether the spec says what the owner's answers say. They cannot test two things, and only the owner can confirm them:

- whether these rules are Harbor Goods' real cancellation and refund rules
- whether the claims about the two systems with no docs are true: the order system (cancel idempotency, timeouts that take effect later, refund call outcomes) and the staff task queue (follow-up outcomes and idempotency)
