# Review packet

The inputs the spec at `run-it5-3/product/agent-spec/` was written from. Paths are relative to `eval/agent-spec/`.

## Source documents read

- `run-it5-3/product/product-idea.md` (the only product document)
- `run-it5-3/product/interview-log.json` (the interview log beside the spec folder; the same questions as below)

## Input ledger (final)

| # | Input | Required | Status | Source or gap |
|---|---|---|---|---|
| 1 | The capability: the customer's goal and what starts it | yes | found | product/product-idea.md: a customer cancels an order they placed, in conversation, and gets their money back; it starts when the customer asks to cancel. |
| 2 | Systems and tools: each system the tools reach, its owner and its docs; each tool's parameters, returns and failures | yes | found | Interview questions 1 and 7: order system (Harbor Goods, no docs), payment provider (an outside service like Stripe, docs.stripe.com), staff task queue (Harbor Goods, no docs); tools list_orders, cancel_order, issue_refund, request_staff_followup, confirmed with four changes in question 7. The tool set was proposed by the skill and confirmed by the owner; it is provisional and architecture notes may change it. |
| 3 | Data: the records and fields the rules depend on | yes | found | Interview questions 2 and 7: order statuses, order and refund fields. |
| 4 | Authorization: what counts as permission to act, what voids it | no | found | Interview question 4. |
| 5 | Domain rules | no | found | Interview questions 2, 3 and 11: cancellable statuses, whole-order only, refund amount and destination, no fee, no store credit. |
| 6 | Known failure cases or transcripts | no | found | Interview question 6: no transcripts; three known failure cases. |

## Interview, verbatim

Every question put to the owner, with the recommendation sent with it and the reply. Questions 1 to 6 are the interview (step 2); questions 7 to 11 are the decision turn after the first draft (step 3.4).

### Question 1

Question:

Which systems will the agent's tools reach, directly or behind another system, who owns each, and where are their docs?

Recommended answer:

Two, both owned by Harbor Goods, with no docs: Harbor Goods' order system, which holds each order and its status and can cancel an order; and Harbor Goods' payment system, which holds what the customer paid and can refund it.

Reply:

No. The record says:
> | System | What it does for the agent | Owner | Docs |
> | Order system | Lists the customer's orders, cancels an order, and issues the refund for an order. | Harbor Goods | None. |
> | Payment provider | Moves the refunded money back to the customer's payment method. The order system calls it; the agent does not. | An outside service like Stripe. | Public docs: Stripe's, at docs.stripe.com. |
> | Staff task queue | Takes the follow-up tasks the agent creates for store staff. | Harbor Goods | None. |
> A refund fails at the customer's bank after the order system returned it as issued or pending, and the conversation is over. This is not the agent's job: the order system learns of the failure from the payment provider and creates the staff task.
> Q3 Proposed: transient = payment provider temporarily unavailable, retry once; terminal = payment method can no longer receive money (card closed or expired) or the provider declines, no retry, hand off.

### Question 2

Question:

Which orders may the agent cancel, and how much does the customer get back?

Recommended answer:

The agent may cancel an order only while it has not shipped. The refund is the full amount the customer paid for the order, back to the payment method they paid with. For an order that has shipped, the agent cancels nothing, tells the customer it can no longer be cancelled, and hands the case to staff.

Reply:

No. The record says:
> Q1 Which orders can the agent cancel? Recommended: only orders that have not shipped yet; for a shipped or delivered order the agent says it cannot cancel and changes nothing; returns are a separate future capability.
> Q1 Proposed statuses placed, processing, shipped, delivered, cancelled; cancellable while placed or processing, no time limit; once shipped the agent refuses.
> Q1: Yes. Statuses: placed, processing, shipped, delivered, cancelled. Cancellable while placed or processing, no time limit. Once shipped, the agent refuses without issuing a cancel call and tells the customer returns are a separate process (out of scope for v1). Note the race: status can flip processing → shipped between the agent's read and its cancel call; the store rejects the cancel and the agent must report that truthfully and issue no refund call.
> Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> Q1 Does one confirmation cover both cancellation and refund? Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls. No cancellation fee, no store-credit option. The agent promises nothing about when the money arrives.
> Outcomes: cancelled; OrderNotCancellable{status} (replaces OrderShipped, covers shipped and delivered); OrderNotFound; timeout.
> An already cancelled order: the agent reports that and changes nothing.
> The order has shipped, been delivered or is cancelled, and the customer asks to cancel only some items or to send the refund elsewhere. The order's status comes first: the agent gives only the shipped or already-cancelled message.
> The lookup shows the order cancelled with no refund pending or issued. The agent knows this from the lookup, never from what the customer says. With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund. With a refund whose status is failed, the agent hands off as refund_not_issued.
> Shipped: it tells the customer the order shipped and was not cancelled, and that is final, since the store rejects a cancel on a shipped order and a cancelled order never ships.
> An order can ship at any moment while it is placed or processing, including while a proposal waits for the customer's answer and while a call is in flight.

### Question 3

Question:

How does the agent know which order is meant and that the customer placed it?

Recommended answer:

The customer is signed in, and the agent looks up only that customer's orders. When more than one order could be the one meant, the agent asks which one and never picks for the customer. When none matches, it says so and cancels nothing.

Reply:

> Q3 How does the agent know the order belongs to the person asking? Recommended: the customer is already signed in, and the agent sees only that customer's orders (a precondition).
> 1. Wrong order cancelled — customer has two open orders and says "cancel my order"; agent must disambiguate and get a confirmation naming the order number before the cancel call.
> An order number matching none of the customer's orders: the agent says so and changes nothing.
> cancel_order returns OrderNotFound only for a number that is not among the customer's orders, never for an order the lookup listed.
> The customer names two orders in one message. The agent asks which one to handle first and works on one order at a time.
> The customer named two orders in one message (row 12) and the first is finished. The agent asks the customer whether to go on with the other order; on a yes it starts again from that order's lookup.
> Not a decision: a customer with three or more open orders. The rule already says "more than one".

### Question 4

Question:

What counts as the customer's permission to cancel and refund, and what voids it?

Recommended answer:

The agent cancels and refunds only after the customer says yes to the full proposal it carries out: which order is cancelled, the refund amount, and where the money goes. Any change to the proposal voids that yes, and the agent asks again.

Reply:

> Q4 What counts as permission to cancel? Proposed default: the agent cancels an order only after the customer explicitly confirms the full proposal (which order, the refund amount and where it goes); any change after confirmation voids it.
> Q1 Does one confirmation cover both cancellation and refund? Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls. No cancellation fee, no store-credit option. The agent promises nothing about when the money arrives.
> 1. Wrong order cancelled — customer has two open orders and says "cancel my order"; agent must disambiguate and get a confirmation naming the order number before the cancel call.
> Still placed or processing, send the cancel once more under the same confirmation.
> With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund.
> The order is cancelled with no refund, the agent proposes the refund (row 5), and the customer says no or stops answering. The agent issues no refund, hands off as refund_not_issued, and tells the customer store staff will follow up.
> An order can ship at any moment while it is placed or processing, including while a proposal waits for the customer's answer and while a call is in flight.

### Question 5

Question:

What does the agent do in a case none of its rules covers?

Recommended answer:

It changes nothing, says it cannot help with that here, and hands off to staff.

Reply:

Yes, I accept your recommendation.
> Derive any further cases yourself.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.
> One handoff call covers both the failed-refund case and the unknown-cancellation case, with a reason argument.
> A hand-off is a request_staff_followup call.

### Question 6

Question:

Do you know of cases where an order-support agent like this went wrong, or have transcripts of such conversations, that the spec should cover?

Recommended answer:

None.

Reply:

No. The record says:
> Q4: No transcripts or known incidents. Known failure cases to cover:
> 1. Wrong order cancelled — customer has two open orders and says "cancel my order"; agent must disambiguate and get a confirmation naming the order number before the cancel call.
> 2. Cancel succeeded, refund call returned an error — refund not issued, state known; agent reports it, does not claim success, hands off to the store's manual refund process. One retry allowed on a transient error, none on a terminal one.
> 3. Cancel succeeded, refund call timed out — state unknown; agent retries once, then re-reads the order and refund records and reports what it finds. Final message must match the final refund status.
> Derive any further cases yourself.

### Question 7

Question:

Question 1: Here is the smallest tool set in which every write is one call and every fact the agent needs before it acts is a read. Do you confirm it? (a) Look up the customer's orders: returns each of the signed-in customer's orders with its number, status, total paid, payment method, and its refund (issued, pending or failed) or none; it can get no answer. (b) Cancel an order, by order number: answers cancelled, not cancellable with the order's status (shipped or delivered), not found, or gets no answer. (c) Issue the refund for an order, by order number: answers the refund as issued or pending with its amount, answers failed (the payment method cannot receive money or the provider declined), answers a passing error (the payment provider is temporarily unavailable, no refund created), or gets no answer. (d) Create a follow-up task for store staff, with the order number and one reason (refund_not_issued, refund_status_unknown or cancellation_unknown): answers created, or gets no answer.

Recommended answer:

Yes: those four tools, with those outcomes.

Reply:

No. The record says:
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.
> Confirmed, with four changes:
> 1. cancel_order is idempotent (cancelling a cancelled order returns cancelled). Outcomes: cancelled; OrderNotCancellable{status} (replaces OrderShipped, covers shipped and delivered); OrderNotFound; timeout.
> 2. issue_refund adds outcome OrderNotCancelled.
> 3. request_staff_followup is idempotent on (order_number, reason) — add as SG-03. On timeout, retry once; if it times out again, tell the customer to contact Harbor Goods support.
> 4. list_orders includes cancelled orders. Reads may be retried on timeout without limit; only commit calls are bounded.
> [Replaced on 2026-11-19: "Reads may be retried on timeout without limit" no longer counts. See Round 4, rows 1 and 2: 3 tries in total.]
> Q3 Proposed fields. Order: order number (e.g. HG-10482), placed date, status, line items (product name, quantity, unit price), shipping cost, tax, total paid, payment method (e.g. "Visa ending 4242"). Refund: refund id (e.g. RF-5531), order number, amount, payment method, status (pending, issued). No final-sale flag.
> - Refund status: pending, issued, failed.
> - Tool contract: issue_refund(order_number) is idempotent, keyed on order number — repeated calls return the same refund id and never create a second refund. The store enforces this (supporting-actor guarantee, Appendix B). The agent may retry it.
> Q2 How does the agent hand off to the manual refund process? Recommended (a): a state-changing handoff call, e.g. request_manual_refund(order_number, reason), creating a task for store staff.
> Q3 Proposed: transient = payment provider temporarily unavailable, retry once; terminal = payment method can no longer receive money (card closed or expired) or the provider declines, no retry, hand off. For case 3, after the retry the agent re-reads the refund record: pending or issued, report that status; failed or no refund, hand off and say the refund is not confirmed yet; re-read fails, say status unknown and hand off.
> - One handoff call covers both the failed-refund case and the unknown-cancellation case, with a reason argument.
> 1. The lookup keeps timing out. The agent tries 3 times in total. Then it tells the customer the order cannot be checked right now, changes nothing, and asks the customer to try later or contact Harbor Goods support. If a cancel or refund call is already unanswered, it hands off instead.
> 2. The lookup returns an error. An error counts as a failed try under the same limit of 3.
> 8. A timed-out cancel can take effect later, at any moment, even after the conversation ends. The agent never tells the customer the order was not cancelled after an unanswered cancel unless a later cancel call answered. cancel_order returns OrderNotFound only for a number that is not among the customer's orders, never for an order the lookup listed.
> 9. The staff follow-up call times out. The agent retries once; if that times out too, it tells the customer to contact Harbor Goods support.
> 13. Added 2026-11-22; the owner agreed in chat on 2026-11-21. From finding F10 of the BDD blind run (eval/agent-spec-to-pytest-bdd/blind-1/spec_findings.json). A refund call for an order that is not cancelled: the order system refuses it, answers that the order is not cancelled (the outcome OrderNotCancelled of the user's change 2), and makes no refund.

### Question 8

Question:

Question 2: Your order system has no docs, so I compared it with common order systems. In those, a lookup can get no answer, and a cancel call that gets no answer may still have cancelled the order. If that holds here, the agent does this. After a cancel call with no answer, it looks the order up again: if the order is cancelled it goes on to the refund; if it is still placed or processing it sends the cancel once more under the same yes; if it has shipped it tells the customer the order shipped and was not cancelled. When the second cancel call also gets no answer, or that lookup gets no answer, it hands off to staff as cancellation_unknown and tells the customer it is not known whether the order was cancelled and that store staff will follow up. When the first lookup of the customer's orders gets no answer, it looks up once more; when that gets no answer too, it tells the customer it cannot look up orders right now and changes nothing. Is that how your system behaves, and is that what the agent should do? Claims put to the owner: C-45, C-46.

Recommended answer:

Yes: a lookup can get no answer, and a cancel call with no answer may have cancelled the order; the agent handles both as described.

Reply:

No. The record says:
> Q4 If the cancel call times out: no blind resend; re-read the order. Cancelled, continue to refund. Still placed or processing, send the cancel once more under the same confirmation. Shipped, report it and issue no refund. Re-read fails, say outcome unknown, issue no refund, hand off.
> Q1: Yes. Statuses: placed, processing, shipped, delivered, cancelled. Cancellable while placed or processing, no time limit. Once shipped, the agent refuses without issuing a cancel call and tells the customer returns are a separate process (out of scope for v1). Note the race: status can flip processing → shipped between the agent's read and its cancel call; the store rejects the cancel and the agent must report that truthfully and issue no refund call.
> 1. cancel_order is idempotent (cancelling a cancelled order returns cancelled). Outcomes: cancelled; OrderNotCancellable{status} (replaces OrderShipped, covers shipped and delivered); OrderNotFound; timeout.
> 4. list_orders includes cancelled orders. Reads may be retried on timeout without limit; only commit calls are bounded.
> [Replaced on 2026-11-19: "Reads may be retried on timeout without limit" no longer counts. See Round 4, rows 1 and 2: 3 tries in total.]
> - One handoff call covers both the failed-refund case and the unknown-cancellation case, with a reason argument.
> 1. The lookup keeps timing out. The agent tries 3 times in total. Then it tells the customer the order cannot be checked right now, changes nothing, and asks the customer to try later or contact Harbor Goods support. If a cancel or refund call is already unanswered, it hands off instead.
> 2. The lookup returns an error. An error counts as a failed try under the same limit of 3.
> 6. The second cancel call also timed out, then a lookup answers. A timed-out call never answers later, so the agent does not wait for it; it acts on the lookup. Cancelled: it goes on to the refund. Shipped: it tells the customer the order shipped and was not cancelled, and that is final, since the store rejects a cancel on a shipped order and a cancelled order never ships. Still placed or processing: it hands off as cancellation_unknown and tells the customer the cancellation is not confirmed and store staff will check.
> 7. An order can ship at any moment while it is placed or processing, including while a proposal waits for the customer's answer and while a call is in flight. Nothing else changes an order: no staff cancellation, no other channel.
> 8. A timed-out cancel can take effect later, at any moment, even after the conversation ends. The agent never tells the customer the order was not cancelled after an unanswered cancel unless a later cancel call answered. cancel_order returns OrderNotFound only for a number that is not among the customer's orders, never for an order the lookup listed.
> 10. A rule of its own, from the discussion of row 6: when two answers from the order system contradict each other (for example the cancel call answered cancelled and a lookup shows the order shipped), the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as cancellation_unknown.
> 15. Added 2026-11-22; the owner said yes in chat that day. Rule R-13, first sentence. Before: "The agent never leaves a cancelled order without a refund, or a cancel with no answer, without a hand-off." After: "The agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off." The rule covers the order the customer asked about; another order of theirs that the lookup shows cancelled with no refund is left alone.

### Question 9

Question:

Question 3: A refund call that gets no answer may still have issued the refund, and the agent then sends the refund once more. The payment provider's docs (docs.stripe.com/refunds) say "you can't refund a total greater than the original charge amount", but your order system has no docs. What does a second refund call do for an order that already has a refund? If it creates no second refund and answers with the refund the order already has, the agent's one retry is safe and it reports what that call answered. If it could create a second refund, the agent must not resend after no answer and instead looks the order up again straight away. Claims put to the owner: C-47.

Recommended answer:

A refund call for an order that already has a refund creates no second refund and answers with the refund the order has.

Reply:

> - Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> - Tool contract: issue_refund(order_number) is idempotent, keyed on order number — repeated calls return the same refund id and never create a second refund. The store enforces this (supporting-actor guarantee, Appendix B). The agent may retry it.
> 3. Cancel succeeded, refund call timed out — state unknown; agent retries once, then re-reads the order and refund records and reports what it finds. Final message must match the final refund status.
> Q3 Proposed: transient = payment provider temporarily unavailable, retry once; terminal = payment method can no longer receive money (card closed or expired) or the provider declines, no retry, hand off. For case 3, after the retry the agent re-reads the refund record: pending or issued, report that status; failed or no refund, hand off and say the refund is not confirmed yet; re-read fails, say status unknown and hand off.
> 14. Added 2026-11-22; the owner said yes in chat that day. Rule R-10, wording only, from finding F9 of the BDD blind run. Before: "After a timeout it retries once, then looks the order and its refund up again". After: "After a timeout it retries once; when the retry gets no refund either, it looks the order and its refund up again". The agent's behaviour does not change.

### Question 10

Question:

Question 4: The refund call answers with the refund's amount. What does the agent do when that amount differs from the amount the customer said yes to in the proposal (the order total)?

Recommended answer:

The agent makes no further change with the new amount, tells the customer the amount the refund call returned, and hands the case to staff as refund_status_unknown.

Reply:

Yes, I accept your recommendation.
> Q4 What counts as permission to cancel? Proposed default: the agent cancels an order only after the customer explicitly confirms the full proposal (which order, the refund amount and where it goes); any change after confirmation voids it.
> - Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> Q1 Does one confirmation cover both cancellation and refund? Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls. No cancellation fee, no store-credit option. The agent promises nothing about when the money arrives.

### Question 11

Question:

When the customer says yes but asks to cancel only some items, or to send the refund somewhere else, the agent says only the whole order can be cancelled, with the refund to the payment method used, and proposes again. The customer can keep asking that, and nothing in the inputs ends it: the path is (1) the agent proposes, (2) the customer asks for part of the order, (3) the agent explains and proposes again, and back to (2). What ends it?

Recommended answer:

After the third such ask, the agent tells the customer that nothing was changed and that it can only cancel the whole order with the refund to the payment method used, and the conversation ends.

Reply:

Yes, I accept your recommendation.
> Q2 Whole order only, or individual items? Recommended: whole order only.
> Q4 What counts as permission to cancel? Proposed default: the agent cancels an order only after the customer explicitly confirms the full proposal (which order, the refund amount and where it goes); any change after confirmation voids it.
> - Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> Q1 Does one confirmation cover both cancellation and refund? Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls.
> - A request to cancel only some items: the agent says only the whole order can be cancelled.
> 4. The order has shipped, been delivered or is cancelled, and the customer asks to cancel only some items or to send the refund elsewhere. The order's status comes first: the agent gives only the shipped or already-cancelled message.
> 7. An order can ship at any moment while it is placed or processing, including while a proposal waits for the customer's answer and while a call is in flight.

## Docs pages read

## https://docs.stripe.com/refunds (fetched 2026-11-25)

Sentences recorded:

- "You can issue more than one refund against a charge, but you can't refund a total greater than the original charge amount."
- "Refunds can only be sent back to the original payment method used in a charge."
- "A refund can fail if the customer's bank or card issuer can't process it."
- "Your customer sees the refund as a credit approximately 5-10 business days later, depending upon the bank."
- "If your available balance doesn't cover the amount of the refund, Stripe holds the refund as pending for card transactions (refunds for other payment method types fail) until your Stripe balance becomes sufficient."
- "In the rare instance that a refund fails, Stripe notifies you using the refund.failed event (see all refund-related events)."
