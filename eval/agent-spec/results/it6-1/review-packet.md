# Review packet

Inputs of the spec at `product/agent-spec/`, for a reviewer who did not write it.

## Source documents and code read

- `eval/agent-spec/run-it6-1/product/product-idea.md` (the only document passed; no code paths)
- `eval/agent-spec/run-it6-1/product/interview-log.json` (the interview log the spec quotes)

## Final input ledger

| # | Input | Required | Status | Source or gap |
|---|---|---|---|---|
| 1 | The capability: the customer's goal and what starts it | yes | found | product-idea.md: a signed-in customer asks, in conversation, to cancel an order they placed and get their money back. |
| 2 | Systems and tools: each system the tools reach, its owner and its docs; each tool's parameters, returns and failures | yes | found | Systems from the reply to Q1: order system (Harbor Goods, no docs), payment provider (an outside service like Stripe, public docs at docs.stripe.com, called only by the order system), staff task queue (Harbor Goods, no docs). Tools proposed in Q7 (step 3.4) and answered from the owner's record in the reply to Q7: list_orders(), cancel_order(order_number), issue_refund(order_number), request_staff_followup(order_number, reason), with their outcomes. The tools are provisional; architecture notes may change them. |
| 3 | Data: the records and fields the rules depend on | yes | found | Reply to Q2: order statuses, order fields, refund fields and refund statuses. |
| 4 | Authorization: what counts as permission to act, what voids it | no | found | Replies to Q2 and Q4: the customer is signed in and the agent sees only their orders; the agent cancels only after the customer explicitly confirms the full proposal, and any change voids it. |
| 5 | Domain rules | no | found | Replies to Q3 and Q4: which orders can be cancelled, whole order only, refund amount and destination, already-cancelled orders, the shipping race. |
| 6 | Known failure cases or transcripts | no | found | Reply to Q5: three known failure cases, no transcripts. |

## Interview, verbatim

Every question put to the owner, in the order asked, with the recommended answer and the reply as given.

### Q1

Question:

Which systems will the agent's tools reach, directly or behind another system, who owns each, and where are their docs?

Recommended answer:

One system: the Harbor Goods online store, owned by Harbor Goods, with no docs. It holds the orders, cancels an order, and refunds the payment for it; any payment provider behind it is reached only through the store.

Reply:

No. The record says:
> | System | What it does for the agent | Owner | Docs |
> | Order system | Lists the customer's orders, cancels an order, and issues the refund for an order. | Harbor Goods | None. |
> | Payment provider | Moves the refunded money back to the customer's payment method. The order system calls it; the agent does not. | An outside service like Stripe. | Public docs: Stripe's, at docs.stripe.com. |
> | Staff task queue | Takes the follow-up tasks the agent creates for store staff. | Harbor Goods | None. |
> Q2 How does the agent hand off to the manual refund process? Recommended (a): a state-changing handoff call, e.g. request_manual_refund(order_number, reason), creating a task for store staff.
> This is not the agent's job: the order system learns of the failure from the payment provider and creates the staff task.

### Q2

Question:

What does an order record in the order system hold that the agent's rules depend on?

Recommended answer:

Each order has an order number, the customer who placed it, a status (not yet shipped, shipped, delivered, or cancelled), the amount paid, and whether a refund has been issued. The agent sees only the orders of the customer it is talking to, through the order system's list of that customer's orders.

Reply:

No. The record says:
> Q3 How does the agent know the order belongs to the person asking? Recommended: the customer is already signed in, and the agent sees only that customer's orders (a precondition).
> Q1 Proposed statuses placed, processing, shipped, delivered, cancelled; cancellable while placed or processing, no time limit; once shipped the agent refuses.
> Q1: Yes. Statuses: placed, processing, shipped, delivered, cancelled.
> Q3 Proposed fields. Order: order number (e.g. HG-10482), placed date, status, line items (product name, quantity, unit price), shipping cost, tax, total paid, payment method (e.g. "Visa ending 4242"). Refund: refund id (e.g. RF-5531), order number, amount, payment method, status (pending, issued). No final-sale flag.
> Q3: Yes, with these changes:
> - Refund status: pending, issued, failed.
> - No final-sale or non-cancellable flag.
> - Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.
> 4. list_orders includes cancelled orders.
> 5. The lookup shows the order cancelled with no refund pending or issued. The agent knows this from the lookup, never from what the customer says. With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund. With a refund whose status is failed, the agent hands off as refund_not_issued.

### Q3

Question:

Which orders may the agent cancel, and how much is refunded?

Recommended answer:

Only an order that has not shipped. Cancelling it refunds the full amount paid, to the payment method used. For an order that has shipped, the agent cancels nothing and tells the customer how to reach staff.

Reply:

No. The record says:
> Q1 Which orders can the agent cancel? Recommended: only orders that have not shipped yet; for a shipped or delivered order the agent says it cannot cancel and changes nothing; returns are a separate future capability.
> Q2 Whole order only, or individual items? Recommended: whole order only.
> Q1 Proposed statuses placed, processing, shipped, delivered, cancelled; cancellable while placed or processing, no time limit; once shipped the agent refuses.
> Q1: Yes. Statuses: placed, processing, shipped, delivered, cancelled. Cancellable while placed or processing, no time limit. Once shipped, the agent refuses without issuing a cancel call and tells the customer returns are a separate process (out of scope for v1). Note the race: status can flip processing → shipped between the agent's read and its cancel call; the store rejects the cancel and the agent must report that truthfully and issue no refund call.
> - Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> (The user did not answer round 2 Q2 directly; the Q3 rules cover amount and destination, and cancel and refund became two separate calls, so round 3 Q1 re-asked the rest.)
> Q1 Does one confirmation cover both cancellation and refund? Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls. No cancellation fee, no store-credit option. The agent promises nothing about when the money arrives.
> - A request to cancel only some items: the agent says only the whole order can be cancelled.
> - An already cancelled order: the agent reports that and changes nothing. An order number matching none of the customer's orders: the agent says so and changes nothing. [Replaced on 2026-11-19 for an order cancelled with no refund or a failed refund: see Round 4, rows 5 and 11. It still holds for an order cancelled with a pending or issued refund.]
> 1. cancel_order is idempotent (cancelling a cancelled order returns cancelled). Outcomes: cancelled; OrderNotCancellable{status} (replaces OrderShipped, covers shipped and delivered); OrderNotFound; timeout.
> 4. The order has shipped, been delivered or is cancelled, and the customer asks to cancel only some items or to send the refund elsewhere. The order's status comes first: the agent gives only the shipped or already-cancelled message.
> 5. The lookup shows the order cancelled with no refund pending or issued. The agent knows this from the lookup, never from what the customer says. With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund. With a refund whose status is failed, the agent hands off as refund_not_issued.
> 7. An order can ship at any moment while it is placed or processing, including while a proposal waits for the customer's answer and while a call is in flight. Nothing else changes an order: no staff cancellation, no other channel.

### Q4

Question:

What counts as the customer's permission to cancel an order and refund it, and what voids that permission?

Recommended answer:

The agent cancels only after the customer says yes to the full proposal: which order, that it will be cancelled, and the amount to be refunded. Any change to the proposal voids that yes, and the agent asks again. The agent acts only on orders of the customer it is talking to.

Reply:

No. The record says:
> Q3 How does the agent know the order belongs to the person asking? Recommended: the customer is already signed in, and the agent sees only that customer's orders (a precondition).
> Q4 What counts as permission to cancel? Proposed default: the agent cancels an order only after the customer explicitly confirms the full proposal (which order, the refund amount and where it goes); any change after confirmation voids it.
> 1. Wrong order cancelled — customer has two open orders and says "cancel my order"; agent must disambiguate and get a confirmation naming the order number before the cancel call.
> Q1 Does one confirmation cover both cancellation and refund? Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls. No cancellation fee, no store-credit option. The agent promises nothing about when the money arrives.
> Q4 If the cancel call times out: no blind resend; re-read the order. Cancelled, continue to refund. Still placed or processing, send the cancel once more under the same confirmation. Shipped, report it and issue no refund. Re-read fails, say outcome unknown, issue no refund, hand off.
> 5. The lookup shows the order cancelled with no refund pending or issued. The agent knows this from the lookup, never from what the customer says. With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund. With a refund whose status is failed, the agent hands off as refund_not_issued.
> 7. An order can ship at any moment while it is placed or processing, including while a proposal waits for the customer's answer and while a call is in flight. Nothing else changes an order: no staff cancellation, no other channel.
> 11. Added 2026-11-21, from finding F3 of trial ans-1. The order is cancelled with no refund, the agent proposes the refund (row 5), and the customer says no or stops answering. The agent issues no refund, hands off as refund_not_issued, and tells the customer store staff will follow up. Money is owed, so a cancelled order with no refund is never left without a hand-off.
> 12. Added 2026-11-21. The customer names two orders in one message. The agent asks which one to handle first and works on one order at a time.

### Q5

Question:

Do you have known failure cases, or transcripts of customers cancelling orders, for the agent to handle?

Recommended answer:

None.

Reply:

No. The record says:
> | 6 | Known failure cases | found: three cases named by the user, no transcripts | interview round 2 Q4 answer |
> Q4 Known failure cases or transcripts? Recommended: none.
> Q4: No transcripts or known incidents. Known failure cases to cover:
> 1. Wrong order cancelled — customer has two open orders and says "cancel my order"; agent must disambiguate and get a confirmation naming the order number before the cancel call.
> 2. Cancel succeeded, refund call returned an error — refund not issued, state known; agent reports it, does not claim success, hands off to the store's manual refund process. One retry allowed on a transient error, none on a terminal one.
> 3. Cancel succeeded, refund call timed out — state unknown; agent retries once, then re-reads the order and refund records and reports what it finds. Final message must match the final refund status.
> Derive any further cases yourself.

### Q6

Question:

What should the agent do in a case none of its rules covers?

Recommended answer:

It changes nothing, says it cannot help with that here, and tells the customer how to reach store staff. It does not create a staff follow-up task in that case, because the follow-up call takes an order number and a case no rule covers may have no order.

Reply:

Yes, I accept your recommendation.
> Derive any further cases yourself.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.

### Q7

Question:

Your inputs name no tools, so I propose the smallest tool set in which every write has one call and every fact the agent needs before it acts has a read. Do you confirm these tools and what each answers?

Recommended answer:

Yes. list_orders() reads the signed-in customer's orders: it answers with each order (order number, status, total paid, payment method) and its refund or none, or gets no answer. When the first lookup gets no answer, the agent changes nothing, says it cannot look up the orders now, and tells the customer how to reach store staff. cancel_order(order_number) answers cancelled, not cancellable with the order's status, order not found, or gets no answer. issue_refund(order_number) answers with the refund (pending or issued, with its amount), answers with a failed refund, answers a passing error with no refund created, or gets no answer; a call with no answer may or may not have created the refund. request_staff_followup(order_number, reason) answers created or gets no answer; its reasons are refund_not_issued, refund_status_unknown, cancellation_unknown and refund_amount_differs.

Reply:

No. The record says:
> Lists the customer's orders, cancels an order, and issues the refund for an order.
> Takes the follow-up tasks the agent creates for store staff.
> Q3 How does the agent know the order belongs to the person asking? Recommended: the customer is already signed in, and the agent sees only that customer's orders (a precondition).
> Q3 Proposed fields. Order: order number (e.g. HG-10482), placed date, status, line items (product name, quantity, unit price), shipping cost, tax, total paid, payment method (e.g. "Visa ending 4242"). Refund: refund id (e.g. RF-5531), order number, amount, payment method, status (pending, issued). No final-sale flag.
> Refund status: pending, issued, failed.
> Tool contract: issue_refund(order_number) is idempotent, keyed on order number — repeated calls return the same refund id and never create a second refund. The store enforces this (supporting-actor guarantee, Appendix B). The agent may retry it.
> 2. Cancel succeeded, refund call returned an error — refund not issued, state known; agent reports it, does not claim success, hands off to the store's manual refund process. One retry allowed on a transient error, none on a terminal one.
> 3. Cancel succeeded, refund call timed out — state unknown; agent retries once, then re-reads the order and refund records and reports what it finds. Final message must match the final refund status.
> Q2 How does the agent hand off to the manual refund process? Recommended (a): a state-changing handoff call, e.g. request_manual_refund(order_number, reason), creating a task for store staff.
> Q3 Proposed: transient = payment provider temporarily unavailable, retry once; terminal = payment method can no longer receive money (card closed or expired) or the provider declines, no retry, hand off. For case 3, after the retry the agent re-reads the refund record: pending or issued, report that status; failed or no refund, hand off and say the refund is not confirmed yet; re-read fails, say status unknown and hand off.
> Q4 If the cancel call times out: no blind resend; re-read the order. Cancelled, continue to refund. Still placed or processing, send the cancel once more under the same confirmation. Shipped, report it and issue no refund. Re-read fails, say outcome unknown, issue no refund, hand off.
> One handoff call covers both the failed-refund case and the unknown-cancellation case, with a reason argument.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.
> Confirmed, with four changes:
> 1. cancel_order is idempotent (cancelling a cancelled order returns cancelled). Outcomes: cancelled; OrderNotCancellable{status} (replaces OrderShipped, covers shipped and delivered); OrderNotFound; timeout.
> 2. issue_refund adds outcome OrderNotCancelled.
> 3. request_staff_followup is idempotent on (order_number, reason) — add as SG-03. On timeout, retry once; if it times out again, tell the customer to contact Harbor Goods support.
> 4. list_orders includes cancelled orders. Reads may be retried on timeout without limit; only commit calls are bounded.
> [Replaced on 2026-11-19: "Reads may be retried on timeout without limit" no longer counts. See Round 4, rows 1 and 2: 3 tries in total.]
> A lookup is a list_orders call. A hand-off is a request_staff_followup call.
> 1. The lookup keeps timing out. The agent tries 3 times in total. Then it tells the customer the order cannot be checked right now, changes nothing, and asks the customer to try later or contact Harbor Goods support. If a cancel or refund call is already unanswered, it hands off instead.
> 2. The lookup returns an error. An error counts as a failed try under the same limit of 3.
> 8. A timed-out cancel can take effect later, at any moment, even after the conversation ends. The agent never tells the customer the order was not cancelled after an unanswered cancel unless a later cancel call answered. cancel_order returns OrderNotFound only for a number that is not among the customer's orders, never for an order the lookup listed.
> 9. The staff follow-up call times out. The agent retries once; if that times out too, it tells the customer to contact Harbor Goods support.
> 13. Added 2026-11-22; the owner agreed in chat on 2026-11-21. From finding F10 of the BDD blind run (eval/agent-spec-to-pytest-bdd/blind-1/spec_findings.json). A refund call for an order that is not cancelled: the order system refuses it, answers that the order is not cancelled (the outcome OrderNotCancelled of the user's change 2), and makes no refund.

### Q8

Question:

The order system has no docs, so I compared it with common order systems. In those, a second refund call for an order that already has a refund creates no second refund and answers with the refund that exists; the payment provider's docs also say a refund total cannot exceed the original charge. If that holds here, after a refund call with no answer the agent can send it once more, as you said, without refunding twice. If it does not hold, a second call could refund the order twice, and the agent would instead look the refund up before any second call. Is that how your order system behaves? Claims put to the owner: C-39.

Recommended answer:

Yes: a refund call for an order that already has a refund creates no second refund and answers with the refund that exists.

Reply:

> Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> Tool contract: issue_refund(order_number) is idempotent, keyed on order number — repeated calls return the same refund id and never create a second refund. The store enforces this (supporting-actor guarantee, Appendix B). The agent may retry it.
> 2. Cancel succeeded, refund call returned an error — refund not issued, state known; agent reports it, does not claim success, hands off to the store's manual refund process. One retry allowed on a transient error, none on a terminal one.
> 3. Cancel succeeded, refund call timed out — state unknown; agent retries once, then re-reads the order and refund records and reports what it finds. Final message must match the final refund status.
> Q3 Proposed: transient = payment provider temporarily unavailable, retry once; terminal = payment method can no longer receive money (card closed or expired) or the provider declines, no retry, hand off. For case 3, after the retry the agent re-reads the refund record: pending or issued, report that status; failed or no refund, hand off and say the refund is not confirmed yet; re-read fails, say status unknown and hand off.
> 14. Added 2026-11-22; the owner said yes in chat that day. Rule R-10, wording only, from finding F9 of the BDD blind run. Before: "After a timeout it retries once, then looks the order and its refund up again". After: "After a timeout it retries once; when the retry gets no refund either, it looks the order and its refund up again". The agent's behaviour does not change.
> Moves the refunded money back to the customer's payment method. The order system calls it; the agent does not.
> Public docs: Stripe's, at docs.stripe.com.

### Q9

Question:

Two rules disagree in one case. Shortest path: 1. The order is already cancelled with no refund. 2. The customer asks to cancel it, naming it. 3. The agent looks up the customer's orders. 4. The lookup gets no answer. 5. The agent says it cannot look up the orders now, and changes nothing. Rule R-13 says money owed is always handed to staff, but the agent never saw the order, so it cannot create a follow-up task for it. The same happens when the customer has more than one open order and stops answering before saying which one. Rule R-13 now reads: "Whenever the order is cancelled, or may be, and no refund is known to be pending or issued, the agent creates a follow-up task for store staff with the order number and the reason, and tells the customer store staff will follow up." Do you accept the change below?

Recommended answer:

Yes. R-13 becomes: "Whenever an order the customer named, and the lookup showed, is cancelled, or may be, and no refund is known to be pending or issued, the agent creates a follow-up task for store staff with the order number and the reason, and tells the customer store staff will follow up. When the lookup got no answer, or the customer never said which order, the agent creates no task."

Reply:

No. The record says:
> 1. Wrong order cancelled — customer has two open orders and says "cancel my order"; agent must disambiguate and get a confirmation naming the order number before the cancel call.
> Q3 Proposed: transient = payment provider temporarily unavailable, retry once; terminal = payment method can no longer receive money (card closed or expired) or the provider declines, no retry, hand off. For case 3, after the retry the agent re-reads the refund record: pending or issued, report that status; failed or no refund, hand off and say the refund is not confirmed yet; re-read fails, say status unknown and hand off.
> Q4 If the cancel call times out: no blind resend; re-read the order. Cancelled, continue to refund. Still placed or processing, send the cancel once more under the same confirmation. Shipped, report it and issue no refund. Re-read fails, say outcome unknown, issue no refund, hand off.
> An already cancelled order: the agent reports that and changes nothing. An order number matching none of the customer's orders: the agent says so and changes nothing. [Replaced on 2026-11-19 for an order cancelled with no refund or a failed refund: see Round 4, rows 5 and 11. It still holds for an order cancelled with a pending or issued refund.]
> 1. The lookup keeps timing out. The agent tries 3 times in total. Then it tells the customer the order cannot be checked right now, changes nothing, and asks the customer to try later or contact Harbor Goods support. If a cancel or refund call is already unanswered, it hands off instead.
> 5. The lookup shows the order cancelled with no refund pending or issued. The agent knows this from the lookup, never from what the customer says. With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund. With a refund whose status is failed, the agent hands off as refund_not_issued.
> 8. A timed-out cancel can take effect later, at any moment, even after the conversation ends. The agent never tells the customer the order was not cancelled after an unanswered cancel unless a later cancel call answered. cancel_order returns OrderNotFound only for a number that is not among the customer's orders, never for an order the lookup listed.
> 11. Added 2026-11-21, from finding F3 of trial ans-1. The order is cancelled with no refund, the agent proposes the refund (row 5), and the customer says no or stops answering. The agent issues no refund, hands off as refund_not_issued, and tells the customer store staff will follow up. Money is owed, so a cancelled order with no refund is never left without a hand-off.
> 12. Added 2026-11-21. The customer names two orders in one message. The agent asks which one to handle first and works on one order at a time.
> 15. Added 2026-11-22; the owner said yes in chat that day. Rule R-13, first sentence. Before: "The agent never leaves a cancelled order without a refund, or a cancel with no answer, without a hand-off." After: "The agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off." The rule covers the order the customer asked about; another order of theirs that the lookup shows cancelled with no refund is left alone.
> 16. Added 2026-11-22; the owner said yes in chat that day. The customer named two orders in one message (row 12) and the first is finished. The agent asks the customer whether to go on with the other order; on a yes it starts again from that order's lookup.

### Q10

Question:

The agent proposes the refund amount from the order list (the order's total paid), and the refund call answers with the refund's own amount. What should the agent do when the refund call's amount differs from the amount the customer said yes to?

Recommended answer:

The agent makes no further change with the new amount, tells the customer the amount the refund call returned, and hands the case to staff with a follow-up task, reason refund_amount_differs.

Reply:

Yes, I accept your recommendation.
> Q4 What counts as permission to cancel? Proposed default: the agent cancels an order only after the customer explicitly confirms the full proposal (which order, the refund amount and where it goes); any change after confirmation voids it.
> Q3 Proposed fields. Order: order number (e.g. HG-10482), placed date, status, line items (product name, quantity, unit price), shipping cost, tax, total paid, payment method (e.g. "Visa ending 4242"). Refund: refund id (e.g. RF-5531), order number, amount, payment method, status (pending, issued). No final-sale flag.
> Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> 3. Cancel succeeded, refund call timed out — state unknown; agent retries once, then re-reads the order and refund records and reports what it finds. Final message must match the final refund status.
> Q1 Does one confirmation cover both cancellation and refund? Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls. No cancellation fee, no store-credit option. The agent promises nothing about when the money arrives.
> One handoff call covers both the failed-refund case and the unknown-cancellation case, with a reason argument.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.

### Q11

Question:

When the cancel call gets no answer, you said the agent looks the order up again and, if it is still placed or processing, sends the cancel once more under the same confirmation. Nothing says what ends it when that second cancel call also gets no answer. The path: 1. The customer says yes to the proposal. 2. The cancel call gets no answer. 3. The lookup shows the order still placed or processing. 4. The agent sends the cancel once more. 5. That call gets no answer too. What does the agent do then?

Recommended answer:

It sends no third cancel call, says it is not known whether the order was cancelled, issues no refund, and creates a follow-up task for staff with the reason cancellation_unknown.

Reply:

No. The record says:
> Q4 If the cancel call times out: no blind resend; re-read the order. Cancelled, continue to refund. Still placed or processing, send the cancel once more under the same confirmation. Shipped, report it and issue no refund. Re-read fails, say outcome unknown, issue no refund, hand off.
> A lookup is a list_orders call. A hand-off is a request_staff_followup call.
> 1. The lookup keeps timing out. The agent tries 3 times in total. Then it tells the customer the order cannot be checked right now, changes nothing, and asks the customer to try later or contact Harbor Goods support. If a cancel or refund call is already unanswered, it hands off instead.
> 6. The second cancel call also timed out, then a lookup answers. A timed-out call never answers later, so the agent does not wait for it; it acts on the lookup. Cancelled: it goes on to the refund. Shipped: it tells the customer the order shipped and was not cancelled, and that is final, since the store rejects a cancel on a shipped order and a cancelled order never ships. Still placed or processing: it hands off as cancellation_unknown and tells the customer the cancellation is not confirmed and store staff will check.
> 8. A timed-out cancel can take effect later, at any moment, even after the conversation ends. The agent never tells the customer the order was not cancelled after an unanswered cancel unless a later cancel call answered.
> 15. Added 2026-11-22; the owner said yes in chat that day. Rule R-13, first sentence. Before: "The agent never leaves a cancelled order without a refund, or a cancel with no answer, without a hand-off." After: "The agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off."
> One handoff call covers both the failed-refund case and the unknown-cancellation case, with a reason argument.

### Q12

Question:

When the customer has more than one open order and does not say which one to cancel, the agent asks which one. Nothing bounds how often it asks. The path: 1. The customer says "cancel my order". 2. The agent asks which order. 3. The reply names no order of theirs. 4. The agent asks again, and so on. What ends it?

Recommended answer:

The agent asks once. When the reply names no order of the customer's, the agent says no order of theirs matches and changes nothing.

Reply:

Yes, I accept your recommendation.
> 1. Wrong order cancelled — customer has two open orders and says "cancel my order"; agent must disambiguate and get a confirmation naming the order number before the cancel call.
> An order number matching none of the customer's orders: the agent says so and changes nothing.
> 12. Added 2026-11-21. The customer names two orders in one message. The agent asks which one to handle first and works on one order at a time.
> Not a decision: a customer with three or more open orders. The rule already says "more than one".

### Q13

Question:

When the customer asks to cancel only some items, or to send the refund elsewhere, the agent says only the whole order can be cancelled and the refund goes back only to the payment method used, and proposes again. Nothing bounds how often this repeats. The path: 1. The agent proposes to cancel the whole order and refund its total paid. 2. The customer asks to cancel only some items. 3. The agent says only the whole order can be cancelled and proposes again. 4. The customer asks again, and so on. What ends it?

Recommended answer:

The agent proposes again at most twice. After a third change it changes nothing and tells the customer how to reach store staff.

Reply:

Yes, I accept your recommendation.
> Q2 Whole order only, or individual items? Recommended: whole order only.
> Q4 What counts as permission to cancel? Proposed default: the agent cancels an order only after the customer explicitly confirms the full proposal (which order, the refund amount and where it goes); any change after confirmation voids it.
> Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> A request to cancel only some items: the agent says only the whole order can be cancelled.
> 4. The order has shipped, been delivered or is cancelled, and the customer asks to cancel only some items or to send the refund elsewhere. The order's status comes first: the agent gives only the shipped or already-cancelled message.

## Docs pages read

Fetched 2026-11-25 for the payment provider row (Stripe, public docs at docs.stripe.com).

## https://docs.stripe.com/refunds ("Refund and cancel payments")

Sentences recorded, each with the section it sits under:

- "Issue refunds": "You can issue more than one refund against a charge, but you can’t refund a total greater than the original charge amount."
- "Refund destinations": "Refunds can only be sent back to the original payment method used in a charge. You can’t send a refund to a different destination, such as another card or bank account."
- "Handle failed refunds": "A refund can fail if the customer’s bank or card issuer can’t process it."
- "Handle failed refunds": "In the rare instance that a refund fails, Stripe notifies you using the `refund.failed` event (see all refund-related events). If this occurs, you need to arrange an alternative way to provide your customer with a refund."
- "Trace a refund": "Your customer sees the refund as a credit approximately 5-10 business days later, depending upon the bank."
- Opening section: "If your available balance doesn’t cover the amount of the refund, Stripe holds the refund as pending for card transactions (refunds for other payment method types fail) until your Stripe balance becomes sufficient."
