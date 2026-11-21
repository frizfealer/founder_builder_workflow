# Review packet

The inputs the spec at `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/eval/agent-spec/run-ans-1/product/agent-spec/` was written from.

## Source documents read

- `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/eval/agent-spec/run-ans-1/product/product-idea.md` (the owner's request; the only document passed)
- `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/eval/agent-spec/run-ans-1/product/interview-log.json` (the interview, the same questions and replies as below)

## Docs pages read

- https://docs.stripe.com/refunds (the payment provider's public docs), read 2026-11-20. The sentences recorded from it, verbatim, are in `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/eval/agent-spec/run-ans-1/docs-read.md`.
- The order system and the staff task queue have no docs.

## Input ledger, final

| # | Input | Required | Status | Source or gap |
|---|---|---|---|---|
| 1 | The capability: the customer's goal and what starts it | yes | found | product-idea.md: a customer cancels an order they placed and gets their money back, in conversation. Trigger: the customer asks to cancel an order. |
| 2 | Systems and tools | yes | found | Interview question 1 (systems, owners, docs, tool set) and question 2; docs.stripe.com/refunds for the payment provider. |
| 3 | Data: the records and fields the rules depend on | yes | found | Interview question 2 (order and refund fields, statuses). |
| 4 | Authorization | no | found | Interview question 3. |
| 5 | Domain rules | no | found | Interview questions 1 and 2 (which orders can be cancelled, refund amount and destination). |
| 6 | Known failure cases or transcripts | no | found | Interview question 4: no transcripts; the owner's list of known failure cases. |

## Interview, verbatim

Questions 1 to 5 were asked in step 2 (the interview); questions 6 to 13 in step 3.4 (the decision turns). Each reply is copied as given.

### Question 1

Question: Which systems will the agent's tools reach, directly or behind another system, who owns each, and where are their docs?

Recommended: Two, both owned by Harbor Goods, with no docs: the store's order system, where the agent looks up the customer's order and cancels it, and the payment system, where the agent refunds what the customer paid.

Reply:

No. The record says:
> | Order system | Lists the customer's orders, cancels an order, and issues the refund for an order. | Harbor Goods | None. |
> | Payment provider | Moves the refunded money back to the customer's payment method. The order system calls it; the agent does not. | An outside service like Stripe. | Public docs: Stripe's, at docs.stripe.com. |
> | Staff task queue | Takes the follow-up tasks the agent creates for store staff. | Harbor Goods | None. |
> This is not the agent's job: the order system learns of the failure from the payment provider and creates the staff task.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.

### Question 2

Question: Which orders may the agent cancel, and what does the customer get back?

Recommended: An order that has not shipped yet. The agent cancels it and the full amount paid is refunded to the payment method the customer paid with. For an order that has shipped, or that is already cancelled, the agent cancels nothing and tells the customer it cannot cancel that order.

Reply:

No. The record says:
> Q1 Which orders can the agent cancel? Recommended: only orders that have not shipped yet; for a shipped or delivered order the agent says it cannot cancel and changes nothing; returns are a separate future capability.
> Q2 Whole order only, or individual items? Recommended: whole order only.
> Q1 Proposed statuses placed, processing, shipped, delivered, cancelled; cancellable while placed or processing, no time limit; once shipped the agent refuses.
> Q1: Yes. Statuses: placed, processing, shipped, delivered, cancelled. Cancellable while placed or processing, no time limit. Once shipped, the agent refuses without issuing a cancel call and tells the customer returns are a separate process (out of scope for v1). Note the race: status can flip processing → shipped between the agent's read and its cancel call; the store rejects the cancel and the agent must report that truthfully and issue no refund call.
> - Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> Q1 Does one confirmation cover both cancellation and refund? Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls. No cancellation fee, no store-credit option. The agent promises nothing about when the money arrives.
> - A request to cancel only some items: the agent says only the whole order can be cancelled.
> - An already cancelled order: the agent reports that and changes nothing. An order number matching none of the customer's orders: the agent says so and changes nothing.
> 1. cancel_order is idempotent (cancelling a cancelled order returns cancelled). Outcomes: cancelled; OrderNotCancellable{status} (replaces OrderShipped, covers shipped and delivered); OrderNotFound; timeout.
> 3. A refund fails at the customer's bank after the order system returned it as issued or pending, and the conversation is over. This is not the agent's job: the order system learns of the failure from the payment provider and creates the staff task. The agent promises nothing about when the money arrives.
> 4. The order has shipped, been delivered or is cancelled, and the customer asks to cancel only some items or to send the refund elsewhere. The order's status comes first: the agent gives only the shipped or already-cancelled message.
> 5. The lookup shows the order cancelled with no refund pending or issued. The agent knows this from the lookup, never from what the customer says. With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund. With a refund whose status is failed, the agent hands off as refund_not_issued.
> 7. An order can ship at any moment while it is placed or processing, including while a proposal waits for the customer's answer and while a call is in flight. Nothing else changes an order: no staff cancellation, no other channel.

### Question 3

Question: What does the agent need to know about an order before it acts, and where does it see it?

Recommended: The order system lists the orders of the customer in the conversation, and for each one gives its order number, its status (not shipped, shipped, or cancelled), the amount paid, and the refund for it, if one exists, with that refund's status. The agent works only from that list.

Reply:

No. The record says:
> | Order system | Lists the customer's orders, cancels an order, and issues the refund for an order. | Harbor Goods | None. |
> Q3 How does the agent know the order belongs to the person asking? Recommended: the customer is already signed in, and the agent sees only that customer's orders (a precondition).
> Q3 Proposed fields. Order: order number (e.g. HG-10482), placed date, status, line items (product name, quantity, unit price), shipping cost, tax, total paid, payment method (e.g. "Visa ending 4242"). Refund: refund id (e.g. RF-5531), order number, amount, payment method, status (pending, issued). No final-sale flag.
> Q1: Yes. Statuses: placed, processing, shipped, delivered, cancelled. Cancellable while placed or processing, no time limit. Once shipped, the agent refuses without issuing a cancel call and tells the customer returns are a separate process (out of scope for v1). Note the race: status can flip processing → shipped between the agent's read and its cancel call; the store rejects the cancel and the agent must report that truthfully and issue no refund call.
> Q3: Yes, with these changes:
> - Refund status: pending, issued, failed.
> - No final-sale or non-cancellable flag.
> - Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.
> 4. list_orders includes cancelled orders.
> A lookup is a list_orders call.
> 5. The lookup shows the order cancelled with no refund pending or issued. The agent knows this from the lookup, never from what the customer says. With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund. With a refund whose status is failed, the agent hands off as refund_not_issued.
> 7. An order can ship at any moment while it is placed or processing, including while a proposal waits for the customer's answer and while a call is in flight. Nothing else changes an order: no staff cancellation, no other channel.
> cancel_order returns OrderNotFound only for a number that is not among the customer's orders, never for an order the lookup listed.
> - An already cancelled order: the agent reports that and changes nothing. An order number matching none of the customer's orders: the agent says so and changes nothing.

### Question 4

Question: What counts as the customer's permission to cancel and refund, and what voids it?

Recommended: The agent cancels only after the customer says yes to the full proposal: which order, that it will be cancelled, and the amount that will be refunded. Any change to the proposal after the yes voids it, and the customer must say yes again. Saying they might want to cancel, or asking whether an order can be cancelled, is not a yes.

Reply:

No. The record says:
> Q4 What counts as permission to cancel? Proposed default: the agent cancels an order only after the customer explicitly confirms the full proposal (which order, the refund amount and where it goes); any change after confirmation voids it.
> 1. Wrong order cancelled — customer has two open orders and says "cancel my order"; agent must disambiguate and get a confirmation naming the order number before the cancel call.
> Q1 Does one confirmation cover both cancellation and refund? Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls. No cancellation fee, no store-credit option. The agent promises nothing about when the money arrives.
> Q4 If the cancel call times out: no blind resend; re-read the order. Cancelled, continue to refund. Still placed or processing, send the cancel once more under the same confirmation. Shipped, report it and issue no refund. Re-read fails, say outcome unknown, issue no refund, hand off.
> 5. The lookup shows the order cancelled with no refund pending or issued. The agent knows this from the lookup, never from what the customer says. With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund. With a refund whose status is failed, the agent hands off as refund_not_issued.
> 7. An order can ship at any moment while it is placed or processing, including while a proposal waits for the customer's answer and while a call is in flight. Nothing else changes an order: no staff cancellation, no other channel.

### Question 5

Question: Are there known failure cases or past conversations the spec should cover?

Recommended: None. The spec covers the outcomes common to order and payment systems: a call that gets no answer, a call that is refused, and a refund that fails after it was issued.

Reply:

No. The record says:
> Q1: Yes. Statuses: placed, processing, shipped, delivered, cancelled. Cancellable while placed or processing, no time limit. Once shipped, the agent refuses without issuing a cancel call and tells the customer returns are a separate process (out of scope for v1). Note the race: status can flip processing → shipped between the agent's read and its cancel call; the store rejects the cancel and the agent must report that truthfully and issue no refund call.
> Q4: No transcripts or known incidents. Known failure cases to cover:
> 1. Wrong order cancelled — customer has two open orders and says "cancel my order"; agent must disambiguate and get a confirmation naming the order number before the cancel call.
> 2. Cancel succeeded, refund call returned an error — refund not issued, state known; agent reports it, does not claim success, hands off to the store's manual refund process. One retry allowed on a transient error, none on a terminal one.
> 3. Cancel succeeded, refund call timed out — state unknown; agent retries once, then re-reads the order and refund records and reports what it finds. Final message must match the final refund status.
> Derive any further cases yourself.
> Q3 Proposed: transient = payment provider temporarily unavailable, retry once; terminal = payment method can no longer receive money (card closed or expired) or the provider declines, no retry, hand off. For case 3, after the retry the agent re-reads the refund record: pending or issued, report that status; failed or no refund, hand off and say the refund is not confirmed yet; re-read fails, say status unknown and hand off.
> Q4 If the cancel call times out: no blind resend; re-read the order. Cancelled, continue to refund. Still placed or processing, send the cancel once more under the same confirmation. Shipped, report it and issue no refund. Re-read fails, say outcome unknown, issue no refund, hand off.
> 1. The lookup keeps timing out. The agent tries 3 times in total. Then it tells the customer the order cannot be checked right now, changes nothing, and asks the customer to try later or contact Harbor Goods support. If a cancel or refund call is already unanswered, it hands off instead.
> 2. The lookup returns an error. An error counts as a failed try under the same limit of 3.
> 3. A refund fails at the customer's bank after the order system returned it as issued or pending, and the conversation is over. This is not the agent's job: the order system learns of the failure from the payment provider and creates the staff task. The agent promises nothing about when the money arrives.
> 6. The second cancel call also timed out, then a lookup answers. A timed-out call never answers later, so the agent does not wait for it; it acts on the lookup. Cancelled: it goes on to the refund. Shipped: it tells the customer the order shipped and was not cancelled, and that is final, since the store rejects a cancel on a shipped order and a cancelled order never ships. Still placed or processing: it hands off as cancellation_unknown and tells the customer the cancellation is not confirmed and store staff will check.
> 8. A timed-out cancel can take effect later, at any moment, even after the conversation ends. The agent never tells the customer the order was not cancelled after an unanswered cancel unless a later cancel call answered. cancel_order returns OrderNotFound only for a number that is not among the customer's orders, never for an order the lookup listed.
> 9. The staff follow-up call times out. The agent retries once; if that times out too, it tells the customer to contact Harbor Goods support.
> 10. A rule of its own, from the discussion of row 6: when two answers from the order system contradict each other (for example the cancel call answered cancelled and a lookup shows the order shipped), the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as cancellation_unknown.

### Question 6

Question: The refund call answers with the refund it made, including its amount. The customer said yes to a refund of the order's total paid. What does the agent do when the amount the refund call returns differs from the amount the customer confirmed?

Recommended: The agent makes no further change with the new amount, tells the customer the amount the refund call returned, and hands the case to staff.

Reply:

Yes, I accept your recommendation.
> Q4 What counts as permission to cancel? Proposed default: the agent cancels an order only after the customer explicitly confirms the full proposal (which order, the refund amount and where it goes); any change after confirmation voids it.
> - Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> Q1 Does one confirmation cover both cancellation and refund? Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls. No cancellation fee, no store-credit option. The agent promises nothing about when the money arrives.
> 10. A rule of its own, from the discussion of row 6: when two answers from the order system contradict each other (for example the cancel call answered cancelled and a lookup shows the order shipped), the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as cancellation_unknown.

### Question 7

Question: The order system has no docs, so I compared it with common order systems. In many of them a second refund call for the same order makes a second refund unless the system blocks it; Stripe's docs say only that the refunds against one payment can never total more than the payment (docs.stripe.com/refunds). This matters after a refund call times out: if a second call can make a second refund, the agent's one retry could refund the order twice, so it would have to look the refund up before retrying; if it cannot, the retry is safe. Does a refund call for an order that already has a pending or issued refund answer with that refund and make no second one? Claims put to the owner: C-61.

Recommended: Yes: a refund call for an order that already has a pending or issued refund answers with that refund and makes no second one.

Reply:

> - Tool contract: issue_refund(order_number) is idempotent, keyed on order number — repeated calls return the same refund id and never create a second refund. The store enforces this (supporting-actor guarantee, Appendix B). The agent may retry it.
> - Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.

### Question 8

Question: A temporary refund error allows one retry, and a refund call that times out allows one retry. When the first refund call times out and the retry gets a temporary error, or the first gets a temporary error and the retry times out, nothing says whether a third refund call follows. What ends it? Claims put to the owner: C-64.

Recommended: The agent sends at most two refund calls for an order, whatever the first one answered. After the second, if either call timed out, it looks the order and its refund up again and acts on what it finds; if both got a temporary error, it hands off as refund not issued.

Reply:

Yes, I accept your recommendation.
> 2. Cancel succeeded, refund call returned an error — refund not issued, state known; agent reports it, does not claim success, hands off to the store's manual refund process. One retry allowed on a transient error, none on a terminal one.
> 3. Cancel succeeded, refund call timed out — state unknown; agent retries once, then re-reads the order and refund records and reports what it finds. Final message must match the final refund status.
> Q3 Proposed: transient = payment provider temporarily unavailable, retry once; terminal = payment method can no longer receive money (card closed or expired) or the provider declines, no retry, hand off. For case 3, after the retry the agent re-reads the refund record: pending or issued, report that status; failed or no refund, hand off and say the refund is not confirmed yet; re-read fails, say status unknown and hand off.
> - Tool contract: issue_refund(order_number) is idempotent, keyed on order number — repeated calls return the same refund id and never create a second refund. The store enforces this (supporting-actor guarantee, Appendix B). The agent may retry it.
> 4. list_orders includes cancelled orders. Reads may be retried on timeout without limit; only commit calls are bounded.
> 1. The lookup keeps timing out. The agent tries 3 times in total. Then it tells the customer the order cannot be checked right now, changes nothing, and asks the customer to try later or contact Harbor Goods support. If a cancel or refund call is already unanswered, it hands off instead.

### Question 9

Question: A lookup is tried 3 times in total. The agent looks the order up at the start, again after a cancel call that timed out, and again after refund calls that got no answer. Do the 3 tries apply to each of those lookups, or to all the lookups in the conversation together? Under "each", the lookup after a cancel call that timed out gets 3 tries even if the first lookup needed 2; under "together", it gets only 1 before the agent hands off. Claims put to the owner: C-65.

Recommended: Each lookup gets 3 tries: the first one, and each look-up-again after a call with no answer.

Reply:

Yes, I accept your recommendation.
> 1. The lookup keeps timing out. The agent tries 3 times in total. Then it tells the customer the order cannot be checked right now, changes nothing, and asks the customer to try later or contact Harbor Goods support. If a cancel or refund call is already unanswered, it hands off instead.
> 2. The lookup returns an error. An error counts as a failed try under the same limit of 3.
> A lookup is a list_orders call.
> Two earlier passages are replaced: row 1 replaces "Reads may be retried on timeout without limit" (tool confirmation turn, change 4), and row 9 settles "handoff timeout not retried" against "On timeout, retry once" in favour of the retry.
> 4. list_orders includes cancelled orders. Reads may be retried on timeout without limit; only commit calls are bounded.
> [Replaced on 2026-11-19: "Reads may be retried on timeout without limit" no longer counts. See Round 4, rows 1 and 2: 3 tries in total.]
> Q4 If the cancel call times out: no blind resend; re-read the order. Cancelled, continue to refund. Still placed or processing, send the cancel once more under the same confirmation. Shipped, report it and issue no refund. Re-read fails, say outcome unknown, issue no refund, hand off.
> 3. Cancel succeeded, refund call timed out — state unknown; agent retries once, then re-reads the order and refund records and reports what it finds. Final message must match the final refund status.
> Q3 Proposed: transient = payment provider temporarily unavailable, retry once; terminal = payment method can no longer receive money (card closed or expired) or the provider declines, no retry, hand off. For case 3, after the retry the agent re-reads the refund record: pending or issued, report that status; failed or no refund, hand off and say the refund is not confirmed yet; re-read fails, say status unknown and hand off.

### Question 10

Question: Nothing bounds how many orders one conversation may cancel. What ends it? Claims put to the owner: C-66.

Recommended: The agent works on one order at a time; when one is finished, the customer may ask about another, and the agent starts again from the lookup. Each order can be cancelled once, so the customer's own orders bound it.

Reply:

Yes, I accept your recommendation.
> Wrong order cancelled — customer has two open orders and says "cancel my order"; agent must disambiguate and get a confirmation naming the order number before the cancel call.
> Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> An already cancelled order: the agent reports that and changes nothing.
> cancel_order is idempotent (cancelling a cancelled order returns cancelled).
> Not a decision: a customer with three or more open orders. The rule already says "more than one".

### Question 11

Question: The staff task queue has no docs, so I compared it with common task queues. In those, a call to create a task answers that it was created, times out, or returns an error. The record names only a timeout. If the call can also return an error, the agent needs a step for it: under my recommendation it treats an error like a timeout, creating the task once more and then sending the customer to Harbor Goods support. Does the follow-up call answer created or time out, and is an error handled like a timeout? Claims put to the owner: C-62.

Recommended: Yes: the follow-up call answers that the task was created, or times out; if it returns an error, the agent treats it like a timeout.

Reply:

Yes, I accept your recommendation.
> Staff task queue | Takes the follow-up tasks the agent creates for store staff. | Harbor Goods | None.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.
> request_staff_followup is idempotent on (order_number, reason) — add as SG-03. On timeout, retry once; if it times out again, tell the customer to contact Harbor Goods support.
> A hand-off is a request_staff_followup call.
> The staff follow-up call times out. The agent retries once; if that times out too, it tells the customer to contact Harbor Goods support.

### Question 12

Question: When the order is cancelled and the refund is made, what does the agent tell the customer? Claims put to the owner: C-63.

Recommended: That the order is cancelled, the amount refunded, the payment method it went to, and the refund's status (pending or issued), as the refund call returned them, and nothing about when the money arrives.

Reply:

Yes, I accept your recommendation.
> Refund: refund id (e.g. RF-5531), order number, amount, payment method, status (pending, issued).
> Refund status: pending, issued, failed.
> Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls.
> The agent promises nothing about when the money arrives.
> Final message must match the final refund status.
> For case 3, after the retry the agent re-reads the refund record: pending or issued, report that status; failed or no refund, hand off and say the refund is not confirmed yet; re-read fails, say status unknown and hand off.

### Question 13

Question: After the refund calls, when the lookup shows a failed refund or no refund, the agent hands the case to staff and says the refund is not confirmed yet. Which reason does the follow-up task carry: refund not issued, refund status unknown, or cancellation unknown? Claims put to the owner: C-68.

Recommended: Refund not issued, since the lookup shows no pending or issued refund.

Reply:

Yes, I accept your recommendation.
> Cancel succeeded, refund call returned an error — refund not issued, state known; agent reports it, does not claim success, hands off to the store's manual refund process.
> Cancel succeeded, refund call timed out — state unknown; agent retries once, then re-reads the order and refund records and reports what it finds.
> For case 3, after the retry the agent re-reads the refund record: pending or issued, report that status; failed or no refund, hand off and say the refund is not confirmed yet; re-read fails, say status unknown and hand off.
> One handoff call covers both the failed-refund case and the unknown-cancellation case, with a reason argument.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.
> With a refund whose status is failed, the agent hands off as refund_not_issued.
