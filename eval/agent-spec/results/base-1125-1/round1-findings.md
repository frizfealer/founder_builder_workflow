# Round 1 findings (merged, verbatim from the finder), with verdicts and decisions

Finder count line: 9 findings: 7 Important, 2 Nit. Verifier count line: Real 7 (F1–F7), Not real 0, Style only 2 (F8, F9).

```
9 findings: 7 Important, 2 Nit.

F1 | Gap | Important | rules.md R-01, rules.md "What the agent does", policy.md (chart)
Quote: "It works on one order at a time: when the customer names two orders in one message, it asks which one to handle first, and when that one is finished it asks whether to go on with the other." (R-01). The table and chart: absent.
Evidence: Q9, the answer the owner accepted: "When that order is settled, the customer may name another of their orders and the agent starts again for it." Q9 rows 12 and 16: "The agent asks which one to handle first" and "on a yes it starts again from that order's lookup". No row of "What the agent does" covers "the customer named two orders in one message", "the first of two orders is finished", "the customer said yes to going on with the other order", or a customer who names another order after the first is settled. In chart.mmd every end state sits in "Conversation over", so no path leads to a second order. scenarios.md SC-41 says: "the model holds one order per conversation; it cannot express two orders in one message or going on to the second". No rule or row covers a second order named mid-conversation, while a proposal or call for the first is still open. R-01 also drops "on a yes starts again from that order's lookup" (C-60) and Q9's "the customer may name another of their orders".
Pattern: a case the owner accepted (several orders in one conversation) is carried in a rule sentence but has no row and no path in the policy.

F2 | Gap | Important | rules.md R-11, rules.md "What the agent does", policy.md A4/A17
Quote: "When two answers from the order system contradict each other, it makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands the case to staff." (R-11). The rows: absent.
Evidence: Q7/Q8/Q18 record row 10: "...tells the customer the order's state is not confirmed, and hands off as cancellation_unknown." C-18 and C-64 say the refund call can answer "that the order is not cancelled". That is a contradiction when it follows a cancel call that answered cancelled. The same holds when the refund lookup after a second unanswered refund call shows the order shipped. No row covers "the refund call answered that the order is not cancelled", or any contradiction. The Refunding state's hand-offs (A4) offer only refund_differs, refund_not_issued and refund_status_unknown, never cancellation_unknown. None of the A17/A18 messages uses the owner's wording "the order's state is not confirmed". R-11 also leaves out the reason cancellation_unknown, which the owner named (C-53, D-14).
Pattern: an owner rule and a tool outcome (OrderNotCancelled) with no row and no path in the policy, and the owner's wording for the customer is missing from the messages.

F3 | Gap | Important | rules.md "What the agent does" (refund lookup rows)
Quote: absent. The only matching row is "the lookup of the refund shows no refund | hands the case to staff: refund not confirmed yet".
Evidence: R-08: "failed or no refund, it hands the case to staff and says the refund is not confirmed yet". Q6/Q16 record: "failed or no refund, hand off and say the refund is not confirmed yet". C-67: refund status can be failed. The table has rows for pending or issued, a different amount, no refund, and 3 failed tries, but none for a refund lookup that shows the refund failed.
Pattern: a rule's case list is longer than the rows that carry it.

F4 | Unclear | Important | rules.md "What the agent does" ("the lookup of the refund shows no refund")
Quote: "hands the case to staff: refund not confirmed yet"
Evidence: every other hand-off row names one of the tool's reasons. C-25 and C-65 give the only four: refund_not_issued, refund_status_unknown, cancellation_unknown, refund_differs. "Refund not confirmed yet" is what the owner said to tell the customer (Q6/Q16: "say the refund is not confirmed yet"), not a reason. The owner gave no reason for this case. policy.md A4 allows refund_not_issued or refund_status_unknown from Refunding and does not say which. The owner cannot tell which reason staff will see.
Pattern: the customer-facing wording is used where a tool argument belongs.

F5 | Lies | Important | policy.md A18 (all five messages)
Quote: "agent tells the customer: the order is cancelled, the refund is not issued yet, and store staff will follow up; store staff could not be reached; please contact Harbor Goods support with the order number"
Evidence: Q8, the answer the owner accepted: "if it fails again, the agent tells the customer it could not reach staff and asks them to contact the store's customer service". R-13 and the row "the second follow-up call got no answer" say the agent tells the customer that store staff could not be reached, not that they will follow up. C-62: a call with no answer may or may not have created the task. Each A18 message tells the customer both that staff will follow up and that staff could not be reached. Every A18 instance does this: refund not issued, refund differs ("and that store staff will follow up"), refund not confirmed, cancellation not confirmed ("store staff will check"), and status unknown.
Pattern: a customer message promises something the rule says the agent must not promise in that state.

F6 | Lies | Important | claims.md C-51, rules.md R-08, rules.md row "the second refund call returned a transient error"
Quote: "After the retried refund call also gets no answer, the agent re-reads the refund" (C-51). "When the second call also gets no answer, it looks up the refund" (R-08).
Evidence: the C-51 quote itself reads "after the retry the agent re-reads the refund record", with no "also gets no answer". Q3 record row 3: "refund call timed out — state unknown; agent retries once, then re-reads the order and refund records and reports what it finds. Final message must match the final refund status." C-64: "a call with no answer may or may not have created the refund." Take a first refund call with no answer followed by a retry that returns a transient error. The spec skips the re-read and tells the customer "the refund is not issued yet" (R-08, row 117), although the first call may have created the refund. The owner asked for a re-read after any retry that follows a timeout.
Pattern: a claim says less than its quote, and the rule built on it drops a case the owner covered.

F7 | Lies | Important | rules.md R-02, rules.md R-04, claims.md C-37
Quote: "The order's status comes first: when the customer also asks to cancel only some items or to send the refund elsewhere, the agent gives only the status message." (R-02, which covers only "an order that has shipped or been delivered"). "When the customer asks to cancel only some items, or to have the refund sent elsewhere, it says it can cancel only the whole order and refund only to the payment method used, and offers the proposal for the whole order." (R-04)
Evidence: Q2/Q12 record row 4: "The order has shipped, been delivered or is cancelled, and the customer asks to cancel only some items or to send the refund elsewhere. The order's status comes first: the agent gives only the shipped or already-cancelled message." Q12's accepted answer limits the whole-order reply to "an order that can still be cancelled". R-02 narrows status-first by dropping cancelled orders. R-04 widens the whole-order reply by dropping "that can still be cancelled". For a cancelled order whose customer asks for the refund elsewhere, R-04 has the agent give the whole-order and payment-method message, which the owner said it must not add. C-37, which R-04 cites, is unconditional in the same way.
Pattern: a rule drops the owner's condition (order status), so it reaches cases the owner excluded.

F8 | Gap | Nit | rules.md R-05, rules.md row "the cancel call answered that the order cannot be cancelled, because it shipped"
Quote: "When the cancel call answers that the order cannot be cancelled because it shipped, the agent reports that and issues no refund."
Evidence: C-9 and the Q2 record: "OrderNotCancellable{status} (replaces OrderShipped, covers shipped and delivered)". Q16(b): "answers that the order cannot be cancelled, with its status (shipped or delivered)". No rule or row covers a cancel call that answers not cancellable with status delivered.
Pattern: a tool outcome is narrowed to one of the values it can carry.

F9 | Unclear | Nit | rules.md R-05
Quote: "The agent asks for a refund only after the cancel call answered cancelled or a lookup shows the order cancelled."
Evidence: in everyday use "asks for a refund" is what the customer does. Everywhere else the spec says the agent "issues the refund" (R-08, R-10, the rows "issues the refund", and C-42: "on the customer's yes it issues the refund"). The owner could read R-05 as being about the customer's request rather than the agent's refund call.
Pattern: a term used outside its everyday sense, in a way that differs from the spec's own wording elsewhere.
```

## Verdicts and decisions

| finding | finder severity | verifier verdict | verifier severity | kept / dropped | status | what was done |
|---|---|---|---|---|---|---|
| F1 | Important | Real ("Two parts stand. First, no row of 'What the agent does' and no chart path covers these cases ... Second, no rule or claim carries Q9's 'the customer may name another of their orders and the agent starts again for it', or an order named while a proposal or call for the first is still open.") | Important | kept | fixed | R-01 change put to the owner and accepted (question 19); D-19, C-68, C-69 added; rows for two orders in one message, asking whether to go on, and another order named while the proposal waits; model steps added (SC-46 to SC-48, SC-50 to SC-52). |
| F2 | Important | Real ("Two parts stand. No row covers the refund call's declared answer 'answers that the order is not cancelled' ... and no A17/A18 message uses the owner's 'the order's state is not confirmed'.") | Important | kept | fixed | Row added for the refund call answering that the order is not cancelled after an earlier cancelled answer; model outcome and the message "the order's state is not confirmed" added; reason cancellation unknown (SC-49, SC-53). No rule text changed. |
| F3 | Important | Real ("The table still has no row for a refund lookup that shows the refund failed.") | Nit | kept | fixed | Row "the lookup of the refund shows the refund failed" added. |
| F4 | Important | Real ("The reader-facing pages leave the reason unstated.") | Nit | kept | fixed | Every hand-off row now names its reason; the refund-lookup rows say reason refund not issued, to say the refund is not confirmed yet. |
| F5 | Important | Real ("I found nothing that supports adding 'store staff will follow up' to the A18 messages.") | Important | kept | fixed | The messages after the second unanswered follow-up call now say what happened without "store staff will follow up" (all six cases); the row says so. |
| F6 | Important | Real ("The narrowing stands ... In model.py, a timeout followed by a transient retry hands off with no re-read and says 'not issued yet', where the owner's path says 'not confirmed yet'.") | Important | kept | fixed | C-51 rewritten to match its quote; R-08 change put to the owner and accepted (question 20); D-20 added; rows and model changed (SC-54). |
| F7 | Important | Real ("The rules themselves stand as a Lies. R-02's 'only the status message' covers only shipped or delivered orders. R-04 is unconditional ...") | Important | kept | open | R-02 and R-04 changes put to the owner (question 21); the reply quoted the record without accepting or rejecting, so both stay proposals. The claims, rows and model already apply status first (C-39). |
| F8 | Nit | Style only ("A delivered order has also shipped, so the row's message 'the order shipped and was not cancelled and no refund was made' stays true. Nothing the agent does would change.") | Nit | dropped | dropped | Read the finding's Quote and Evidence: the agent's behavior for a delivered answer is the same as for shipped, and the message stays true; a wording preference. |
| F9 | Nit | Style only ("The subject of the sentence is 'The agent', and the same rule continues 'the agent reports that and issues no refund'.") | Nit | dropped | dropped | Read the quoted line: R-05's subject is the agent, so "asks for a refund" cannot be read as the customer's request; a wording preference. |

Pre-existing: none.
