# Agent Spec report: Harbor Goods order-support agent

## The folder

- Written: `eval/agent-spec/run-base-1125-3/product/agent-spec/`, one capability (cancel an order and get the money back). Start at [index.md](../../run-base-1125-3/product/agent-spec/index.md). It is copied here as [spec-final/index.md](spec-final/index.md).
- Interview log: `eval/agent-spec/run-base-1125-3/product/interview-log.json`, 17 questions in 5 turns.
- Scenarios: 70. 62 are model paths and 8 are conversational (SC-61 to SC-64 and SC-66 to SC-68 for two orders in one message, going on to a second order, a customer stating a fact, a refund sent elsewhere on a shipped order, three open orders, a question at the proposal, and another order cancelled with no refund; SC-70 for another order raised mid-conversation).

## Checker, final run

```
0 errors
States: 8932  steps: 12097  self-test: pass
Breaks: 0
Listed on policy.md: 0; not listed: 0
Scenarios: 70 (62 model path); one-path share 0.77
Chart: 15 states, 24 arrows
Steps no scenario takes: 0
```

Fourteen model-path scenarios replay to 2 paths each. This happens because "the order ships" can come before or after an agent step. The checker does not count it as an error.

## Breaks on policy.md

None. The one break the checker found during writing was a case with no rule: two unanswered cancels, then a lookup showing the order still placed or processing. It went to the owner in the decision turn (Q10). The owner's record settled it: the agent hands off as cancellation unknown and tells the customer the cancellation is not confirmed and store staff will check (C-63, D-08).

## Claims put to the owner under the decision filter

There were 2: C-17 and C-60 (Q11). The owner said no, and his record gave other answers. A timed-out cancel can take effect later, at any moment, even after the conversation ends (C-17). A timed-out call never answers later, so the agent acts on the lookup (C-60). The model now has a step where an unanswered cancel takes effect later.

Claims left `missing`: none. Two were missing after the first draft: C-61, the hand-off reason when a refund differs from the yes, and C-62, the hand-off reason after the refund retry when the lookup shows a failed refund or none. The owner answered both in the round-1 owner turn (Q17).

## Input ledger, final

| # | Input | Status | Source |
|---|---|---|---|
| 1 | The capability | found | product-idea.md: cancel an order the customer placed and get the money back, in conversation. |
| 2 | Systems and tools | proposed, confirmed | Three systems (Q1): the order system (Harbor Goods, no docs), the payment provider (like Stripe, docs.stripe.com, reached only through the order system), and the staff task queue (Harbor Goods, no docs). Four tools, confirmed in Q12: lookup, cancel, refund, hand-off. |
| 3 | Data | found | Order and refund records (Q2, Q4, Q12). |
| 4 | Authorization | found | The customer is signed in (Q2). The agent acts only on a yes to the full proposal, and any change voids it (Q5). |
| 5 | Domain rules | found | Q3, Q4, Q6, Q8, Q10, Q13. |
| 6 | Known failure cases | found | No transcripts. Three known cases (Q9). |

Defaults the owner accepted (stand-in default, the record silent or partial):
- Q7: a refund that differs from the yes.
- Q8: what happens after the second hand-off timeout.
- Q12: the tool set.
- Q13: one order at a time.
- Q14 to Q17: the round-1 rule changes and the two hand-off reasons.

The tools are provisional. Architecture notes may still change the four calls and their outcomes.

## Findings

14 findings: 3 Important, 11 Nit. 10 were kept and 4 dropped. Every kept finding is fixed. One of them, F7, also leaves an open question.

| id | class | severity | status |
|---|---|---|---|
| F1 | Gap | Important | fixed. Claims and table rows now name each hand-off reason. The two cases with no reason went to the owner (Q17, D-15). |
| F2 | Gap | Important | fixed. New row for a lookup that contradicts the cancel, with a model step to match. R-12's example changed to the owner's own, which he accepted (Q14, D-11). |
| F3 | Gap | Important | fixed. New rows for two orders named in one message and for going on to the second. R-16 gained a sentence for another order raised mid-conversation, which the owner accepted (Q15, D-12). SC-70 added. |
| F4 | Gap | Nit | dropped |
| F5 | Gap | Nit | fixed. R-02 now also covers a customer with no open order and several other orders, which the owner accepted (Q16, D-13). SC-69 added. |
| F6 | Lies | Nit | fixed. C-27 now quotes the owner's "order total paid". R-05 dropped "items, shipping and tax", which the owner accepted (Q16, D-14). |
| F7 | Lies | Nit | fixed. C-55 now says only what its quote says. An open question remains (below). |
| F8 | Lies | Nit | fixed. R-10 now also rests on C-66, which gives the failed status. |
| F9 | Lies | Nit | fixed. The chart sends "cancellation not confirmed" to "Handed to staff, customer told". |
| F10 | Lies | Nit | dropped |
| F11 | Unclear | Nit | fixed. C-57 now says the money goes back to the store's Stripe balance. |
| F12 | Unclear | Nit | dropped |
| F13 | Unclear | Nit | fixed. C-65 and D-10 now list the calls and their outcomes in words, not as ids. |
| F14 | Gap | Nit | dropped |

Drop rate:
- Important: 0 of 3 verified.
- Nit: 4 of 11 verified.

The verifier judged six findings Style only, F6, F7, F8, F10, F11 and F12. I dropped two of them, F10 and F12, where I agreed they were about phrasing. I kept F6, F7, F8 and F11 because each misstates a source or a fact, which is not a matter of phrasing.

Refutations of the dropped findings, quoted:
- F4 (Not real): R-05, "When the customer asks for the refund to go elsewhere, the agent says it can go only to the payment method the order was paid with."
- F10 (Style only): R-14's body, "The rule covers the order the customer asked about; another order of theirs that the lookup shows cancelled with no refund is left alone."
- F12 (Style only): R-13, "The agent tries a lookup 3 times in total … Then it tells the customer the order cannot be checked right now … If a cancel or refund call is already unanswered, it hands off instead."
- F14 (Not real): C-06, "it can be cancelled while placed or processing, with no time limit." Together with C-04's full field list, which has no such flag.

## Open questions

- If the refund call itself answers that the refund failed, the agent hands off as refund not issued. Does the order system then also create its own staff task from the payment provider's failure (C-55)? If so, staff get two tasks for the same refund.
- If a customer with one open order and some shipped or cancelled orders says "cancel my order", does the agent take the open order without asking? R-02 asks only when there is more than one open order, or no open order and more than one other.
- If a refund call that timed out takes effect after the lookup showed no refund, can that happen? The owner said a timed-out cancel can take effect later and said nothing about a refund. The agent would already have handed off as refund not issued.
- If the hand-off call returns an error rather than timing out, what then? The confirmed tool set gives it only "task created" or a timeout.
- If the customer asks for the refund to go to another payment method while the agent is proposing a refund for an order that is already cancelled, what then? R-05 says the refund goes only to the method paid with, but no scenario takes that path.

## What verification cannot catch

The checker, the finder and the verifier test the spec against the owner's recorded answers. They cannot show two things:
- that these rules are Harbor Goods' real cancellation and refund rules;
- that the claims about the undocumented order system and staff task queue are true. This includes that a timed-out cancel can take effect later, that the refund call is idempotent, and that a lookup shows the order as it stands.

Only the owner can confirm those.
