# Agent spec report: Harbor Goods order-support agent

## The folder written

`eval/agent-spec/run-base-1125-1/product/agent-spec/`. Start at its [index.md](../../run-base-1125-1/product/agent-spec/index.md), then read claims.md, rules.md and policy.md. The interview log is `product/interview-log.json`.

The capability: a signed-in customer cancels an order they placed and gets their money back, in one conversation. It has 13 rules, 69 claims and 20 decisions.

Scenarios: 54 in all, 49 model paths and 5 conversational (SC-41 two orders in one message, SC-42 a lookup that contradicts a cancelled answer, SC-43 a customer stating the order is already cancelled, SC-44 amounts, store credit and when the money arrives, SC-45 another order cancelled with no refund).

## Checker, final output

```
0 errors
States: 28575  steps: 33799  self-test: pass
Breaks: 1
  R-11: left the order cancelled with no refund, or its cancel unsettled, without a hand-off  (9 steps)
Listed on policy.md: 1; not listed: 0
Scenarios: 54 (49 model path); one-path share 1.0
Chart: 14 states, 22 arrows
Steps no scenario takes: 0
```

## Breaks on policy.md: open decisions for the owner

**R-11 against R-09.** The order is already cancelled with no refund. The customer asks to cancel it. The agent looks up the customer's orders, and the lookup gets no answer or an error 3 times. R-09 says the agent tells the customer the order cannot be checked right now, changes nothing, and asks them to try later or contact Harbor Goods support. R-11 says the order the agent is working on is never left cancelled with no refund without a hand-off. The agent never saw that the order was cancelled.

Proposed (question 15): R-11 applies only once a lookup has shown the agent the order or it has sent a cancel call. The owner answered "No" and quoted both rules, without saying which one holds. The proposal still stands, and the break stays listed.

## Claims put to the owner under the decision filter

3 claims, all accepted:
- C-62: the follow-up call answers created or gets no answer, and a call with no answer may have created the task.
- C-64: the refund call's answers.
- C-63: a lookup shows each order as it is at that moment.

C-62 and C-64 went in the tool-set confirmation (question 16), C-63 in question 18. No claim is left `missing`.

## Input ledger, final state

| # | Input | Status | Source |
|---|---|---|---|
| 1 | The capability | found | product-idea.md; questions 2, 3, 10, 12 |
| 2 | Systems and tools | proposed, confirmed | Three systems (question 1): the order system (Harbor Goods, no docs), the payment provider (an outside service like Stripe, docs at docs.stripe.com, called only by the order system) and the staff task queue (Harbor Goods, no docs). The four tools were accepted in question 16, and the reason refund_differs was added in question 17. |
| 3 | Data | found | questions 2, 16 |
| 4 | Authorization | found | question 4 (the customer is signed in), questions 3 and 7 (one yes to the full proposal; any change voids it) |
| 5 | Domain rules | found | questions 2, 3, 12, 13 |
| 6 | Known failure cases | none | question 14 |

Defaults the owner accepted: the recommendations in questions 7, 8, 9, 10, 12, 13, 16, 17, 18, 19 and 20. They cover:
- the refund mismatch handling;
- the hand-off message and its one retry;
- one order at a time;
- asking which order;
- whole-order-only replies;
- no other store rules;
- the tool set;
- the refund_differs reason;
- lookups showing the current state;
- the R-01 and R-08 changes.

The tools were proposed and are provisional. Architecture notes may change them.

## Findings

9 findings: 7 Important, 2 Nit. The verifier lowered F3 and F4 to Nit, so 7 were kept (5 Important, 2 Nit) and 2 dropped.

- F1, Gap, Important. Several orders in one conversation had no row and no path. **Fixed**: the R-01 change was accepted, and rows and model steps were added.
- F2, Gap, Important. Contradicting answers had no row, and the message lacked the owner's "the order's state is not confirmed". **Fixed**: added a row, a model outcome and the message, with the reason cancellation unknown.
- F3, Gap, Nit (verifier). No row for a refund lookup that shows the refund failed. **Fixed**: row added.
- F4, Unclear, Nit (verifier). A hand-off row named a message instead of a reason. **Fixed**: every hand-off row now names its reason.
- F5, Lies, Important. The messages for "staff could not be reached" also promised that staff would follow up. **Fixed**: in all six cases.
- F6, Lies, Important. C-51 said less than its quote, and R-08 skipped the re-read after an unanswered call followed by a transient error. **Fixed**: C-51 rewritten, the R-08 change accepted, the model changed (SC-54).
- F7, Lies, Important. R-02 and R-04 drop the owner's "status comes first" condition for cancelled orders. **Open**: the change was proposed in question 21, and the owner quoted the record without accepting or rejecting it. The claims, rows and model already put status first.
- F8, Gap, Nit. **Dropped**. Refutation: "A delivered order has also shipped, so the row's message 'the order shipped and was not cancelled and no refund was made' stays true. Nothing the agent does would change."
- F9, Unclear, Nit. **Dropped**. Refutation: "The subject of the sentence is 'The agent', and the same rule continues 'the agent reports that and issues no refund'."

Drop rate:
- Important: 0 dropped of 7 verified.
- Nit: 2 dropped of 2 verified, by the finder's severity. By the verifier's severity, Nit is 2 of 4 and Important 0 of 5.

## Rule changes left as proposals

- **R-11** (question 15, not accepted). Before: "The agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off." After: "Once a lookup has shown the agent the order, or it has sent a cancel call, the agent never leaves …".
- **R-02** (question 21, unanswered). Before: "The order's status comes first: when the customer also asks to cancel only some items or to send the refund elsewhere, the agent gives only the status message." After: "The order's status comes first: for an order that has shipped, been delivered or is cancelled, when the customer also asks … the agent gives only the shipped or already-cancelled message."
- **R-04** (question 21, unanswered). Before: "When the customer asks to cancel only some items, or to have the refund sent elsewhere, it says …". After: "When the customer asks to cancel only some items of an order that can still be cancelled, or to have its refund sent elsewhere, it says …".

## Open questions

- What if the first lookup fails 3 times and the order is in fact cancelled with no refund: does the agent hand off to staff, or only tell the customer to try later? (the R-11 break)
- What if the customer asks for the refund elsewhere on an order already cancelled with no refund: does the agent give only the already-cancelled message and its refund proposal, or also say that refunds go only to the payment method used? (F7)
- What if a timed-out refund call ends with a refund in status failed, and the lookup after the retry shows it? The spec hands off as refund not issued and says the refund is not confirmed yet, but no answer says whether a timed-out call can leave a failed refund.
- What if the second order of two named in one message is itself unclear, or not among the customer's orders? The model ends when the agent asks whether to go on. That order then starts again from its own lookup.

## What verification cannot catch

Two things only the owner can confirm:
- whether these rules are Harbor Goods' real cancellation and refund rules;
- whether the claims about the order system and the staff task queue are true. Neither has docs, so every claim about them rests on the owner's words or on an accepted recommendation.
