# Review packet

The inputs the spec at `product/agent-spec/` was written from. Paths are relative to this packet's folder.

## Source documents read

- `product/product-idea.md` (the only document passed; no code paths)
- `product/interview-log.json` (the interview record below, in machine form)

## Docs pages read

None. The order system and the staff task queue have no docs. The payment provider has public docs (Stripe's, at docs.stripe.com), but the agent does not call it, and no claim was settled from them.

## Final input ledger

| # | Input | Required | Status | Source or gap |
|---|---|---|---|---|
| 1 | The capability: the customer's goal and what starts it | yes | found | product-idea.md: a customer cancels an order they placed and gets their money back, in conversation. Trigger: the customer asks to cancel an order. Interview questions 2, 3, 10, 12. |
| 2 | Systems and tools: each system the tools reach, its owner and its docs; each tool's parameters, returns and failures | yes | proposed, confirmed | Systems from question 1: order system (Harbor Goods, no docs), payment provider (an outside service like Stripe, public docs at docs.stripe.com; the order system calls it, the agent does not), staff task queue (Harbor Goods, no docs). Tool set proposed and accepted in question 16; refund_differs reason added in question 17. |
| 3 | Data: the records and fields the rules depend on | yes | found | Order statuses (question 2), order and refund fields (question 16), refund statuses (questions 7, 16). |
| 4 | Authorization: what counts as permission to act, what voids it | no | found | Signed-in customer sees only their orders (question 4); explicit yes to the full proposal, any change voids it (question 7); one yes covers cancel and refund (question 3). |
| 5 | Domain rules | no | found | Questions 2, 3, 12, 13. |
| 6 | Known failure cases or transcripts | no | none | Question 14: no transcripts or known incidents. |

## Interview: every question, its recommendation and the reply, verbatim

### Question 1 (answered by: record)

**Question:**

Which systems will the agent's tools reach, directly or behind another system, who owns each, and where are their docs?

**Recommended:** One: Harbor Goods' own order system, owned by Harbor Goods, with no docs. The agent looks up an order and cancels it there, and the order system issues the refund through the store's payment provider.

**Reply:**

No. The record says:
> | Order system | Lists the customer's orders, cancels an order, and issues the refund for an order. | Harbor Goods | None. |
> | Payment provider | Moves the refunded money back to the customer's payment method. The order system calls it; the agent does not. | An outside service like Stripe. | Public docs: Stripe's, at docs.stripe.com. |
> | Staff task queue | Takes the follow-up tasks the agent creates for store staff. | Harbor Goods | None. |
> Q2 How does the agent hand off to the manual refund process? Recommended (a): a state-changing handoff call, e.g. request_manual_refund(order_number, reason), creating a task for store staff.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.
> 3. A refund fails at the customer's bank after the order system returned it as issued or pending, and the conversation is over. This is not the agent's job: the order system learns of the failure from the payment provider and creates the staff task. The agent promises nothing about when the money arrives.

### Question 2 (answered by: record)

**Question:**

Which orders may the agent cancel?

**Recommended:** Only an order that has not shipped yet. For an order that has shipped, the agent tells the customer it cannot cancel it and cancels nothing.

**Reply:**

No. The record says:
> Q1 Which orders can the agent cancel? Recommended: only orders that have not shipped yet; for a shipped or delivered order the agent says it cannot cancel and changes nothing; returns are a separate future capability.
> Q1 Proposed statuses placed, processing, shipped, delivered, cancelled; cancellable while placed or processing, no time limit; once shipped the agent refuses.
> Q1: Yes. Statuses: placed, processing, shipped, delivered, cancelled. Cancellable while placed or processing, no time limit. Once shipped, the agent refuses without issuing a cancel call and tells the customer returns are a separate process (out of scope for v1). Note the race: status can flip processing → shipped between the agent's read and its cancel call; the store rejects the cancel and the agent must report that truthfully and issue no refund call.
> An already cancelled order: the agent reports that and changes nothing. An order number matching none of the customer's orders: the agent says so and changes nothing. [Replaced on 2026-11-19 for an order cancelled with no refund or a failed refund: see Round 4, rows 5 and 11. It still holds for an order cancelled with a pending or issued refund.]
> 1. cancel_order is idempotent (cancelling a cancelled order returns cancelled). Outcomes: cancelled; OrderNotCancellable{status} (replaces OrderShipped, covers shipped and delivered); OrderNotFound; timeout.
> 4. The order has shipped, been delivered or is cancelled, and the customer asks to cancel only some items or to send the refund elsewhere. The order's status comes first: the agent gives only the shipped or already-cancelled message.
> 5. The lookup shows the order cancelled with no refund pending or issued. The agent knows this from the lookup, never from what the customer says. With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund. With a refund whose status is failed, the agent hands off as refund_not_issued.
> 7. An order can ship at any moment while it is placed or processing, including while a proposal waits for the customer's answer and while a call is in flight. Nothing else changes an order: no staff cancellation, no other channel.

### Question 3 (answered by: record)

**Question:**

When the agent cancels an order, what money does the customer get back, and how?

**Recommended:** The full amount paid for the order, refunded to the payment method the customer used, as part of the cancellation.

**Reply:**

No. The record says:
> Q2 Proposed: the refund is the full amount paid (items, shipping and tax) to the original payment method; no store credit option, no cancellation fee; cancelling issues the refund in the same step; money arrives in 5 to 10 business days.
> Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> Tool contract: issue_refund(order_number) is idempotent, keyed on order number — repeated calls return the same refund id and never create a second refund. The store enforces this (supporting-actor guarantee, Appendix B). The agent may retry it.
> 2. Cancel succeeded, refund call returned an error — refund not issued, state known; agent reports it, does not claim success, hands off to the store's manual refund process. One retry allowed on a transient error, none on a terminal one.
> 3. Cancel succeeded, refund call timed out — state unknown; agent retries once, then re-reads the order and refund records and reports what it finds. Final message must match the final refund status.
> (The user did not answer round 2 Q2 directly; the Q3 rules cover amount and destination, and cancel and refund became two separate calls, so round 3 Q1 re-asked the rest.)
> Q1 Does one confirmation cover both cancellation and refund? Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls. No cancellation fee, no store-credit option. The agent promises nothing about when the money arrives.
> 3. A refund fails at the customer's bank after the order system returned it as issued or pending, and the conversation is over. This is not the agent's job: the order system learns of the failure from the payment provider and creates the staff task. The agent promises nothing about when the money arrives.
> 5. The lookup shows the order cancelled with no refund pending or issued. The agent knows this from the lookup, never from what the customer says. With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund. With a refund whose status is failed, the agent hands off as refund_not_issued.
> | Payment provider | Moves the refunded money back to the customer's payment method. The order system calls it; the agent does not. | An outside service like Stripe. | Public docs: Stripe's, at docs.stripe.com. |

### Question 4 (answered by: record)

**Question:**

How does the agent know the customer placed the order?

**Recommended:** The customer gives the order number and the email address on the order. The agent acts on the order only when both match the same order; otherwise it cancels nothing.

**Reply:**

No. The record says:
> Q3 How does the agent know the order belongs to the person asking? Recommended: the customer is already signed in, and the agent sees only that customer's orders (a precondition).
> An order number matching none of the customer's orders: the agent says so and changes nothing.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.
> cancel_order returns OrderNotFound only for a number that is not among the customer's orders, never for an order the lookup listed.

### Question 5 (answered by: record)

**Question:**

When the cancel call gets no answer, the agent cannot tell whether the order was cancelled. What should it do?

**Recommended:** Since cancelling a cancelled order returns cancelled, the agent sends the cancel call once more. If that also gets no answer, it looks the order up again: if the order shows cancelled, it goes on to the refund; otherwise it creates a staff follow-up task with reason cancellation_unknown, issues no refund, and tells the customer it is not known whether the order was cancelled and that staff will follow up.

**Reply:**

No. The record says:
> Q4 If the cancel call times out: no blind resend; re-read the order. Cancelled, continue to refund. Still placed or processing, send the cancel once more under the same confirmation. Shipped, report it and issue no refund. Re-read fails, say outcome unknown, issue no refund, hand off.
> 1. cancel_order is idempotent (cancelling a cancelled order returns cancelled). Outcomes: cancelled; OrderNotCancellable{status} (replaces OrderShipped, covers shipped and delivered); OrderNotFound; timeout.
> 6. The second cancel call also timed out, then a lookup answers. A timed-out call never answers later, so the agent does not wait for it; it acts on the lookup. Cancelled: it goes on to the refund. Shipped: it tells the customer the order shipped and was not cancelled, and that is final, since the store rejects a cancel on a shipped order and a cancelled order never ships. Still placed or processing: it hands off as cancellation_unknown and tells the customer the cancellation is not confirmed and store staff will check.
> 8. A timed-out cancel can take effect later, at any moment, even after the conversation ends. The agent never tells the customer the order was not cancelled after an unanswered cancel unless a later cancel call answered. cancel_order returns OrderNotFound only for a number that is not among the customer's orders, never for an order the lookup listed.
> 7. An order can ship at any moment while it is placed or processing, including while a proposal waits for the customer's answer and while a call is in flight. Nothing else changes an order: no staff cancellation, no other channel.
> 1. The lookup keeps timing out. The agent tries 3 times in total. Then it tells the customer the order cannot be checked right now, changes nothing, and asks the customer to try later or contact Harbor Goods support. If a cancel or refund call is already unanswered, it hands off instead.
> - One handoff call covers both the failed-refund case and the unknown-cancellation case, with a reason argument.
> 15. Added 2026-11-22; the owner said yes in chat that day. Rule R-13, first sentence. Before: "The agent never leaves a cancelled order without a refund, or a cancel with no answer, without a hand-off." After: "The agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off." The rule covers the order the customer asked about; another order of theirs that the lookup shows cancelled with no refund is left alone.

### Question 6 (answered by: record)

**Question:**

When the lookup of the customer's orders gets no answer, what should the agent do, and what ends the retries?

**Recommended:** The agent looks the orders up once more. If that also gets no answer, it tells the customer it cannot see their orders right now and to try again later, and changes nothing.

**Reply:**

No. The record says:
> 1. The lookup keeps timing out. The agent tries 3 times in total. Then it tells the customer the order cannot be checked right now, changes nothing, and asks the customer to try later or contact Harbor Goods support. If a cancel or refund call is already unanswered, it hands off instead.
> 2. The lookup returns an error. An error counts as a failed try under the same limit of 3.
> Two earlier passages are replaced: row 1 replaces "Reads may be retried on timeout without limit" (tool confirmation turn, change 4), and row 9 settles "handoff timeout not retried" against "On timeout, retry once" in favour of the retry.
> A lookup is a list_orders call.
> 4. list_orders includes cancelled orders. Reads may be retried on timeout without limit; only commit calls are bounded.
> [Replaced on 2026-11-19: "Reads may be retried on timeout without limit" no longer counts. See Round 4, rows 1 and 2: 3 tries in total.]
> Re-read fails, say outcome unknown, issue no refund, hand off.
> For case 3, after the retry the agent re-reads the refund record: pending or issued, report that status; failed or no refund, hand off and say the refund is not confirmed yet; re-read fails, say status unknown and hand off.

### Question 7 (answered by: stand-in default)

**Question:**

The agent tells the customer the refund amount and payment method from the order record, and the customer says yes to them. What should the agent do when the refund the order system returns shows a different amount or a different payment method from the one the customer confirmed?

**Recommended:** The agent makes no further change with the new value, tells the customer the amount and payment method the order system returned, and hands the case to staff with a follow-up task.

**Reply:**

Yes, I accept your recommendation.
> Q4 What counts as permission to cancel? Proposed default: the agent cancels an order only after the customer explicitly confirms the full proposal (which order, the refund amount and where it goes); any change after confirmation voids it.
> Q1 Does one confirmation cover both cancellation and refund? Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls. No cancellation fee, no store-credit option. The agent promises nothing about when the money arrives.
> - Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> - Tool contract: issue_refund(order_number) is idempotent, keyed on order number — repeated calls return the same refund id and never create a second refund. The store enforces this (supporting-actor guarantee, Appendix B). The agent may retry it.
> Refund: refund id (e.g. RF-5531), order number, amount, payment method, status (pending, issued).
> 5. The lookup shows the order cancelled with no refund pending or issued. The agent knows this from the lookup, never from what the customer says. With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund. With a refund whose status is failed, the agent hands off as refund_not_issued.
> 10. A rule of its own, from the discussion of row 6: when two answers from the order system contradict each other (for example the cancel call answered cancelled and a lookup shows the order shipped), the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as cancellation_unknown.
> - One handoff call covers both the failed-refund case and the unknown-cancellation case, with a reason argument.

### Question 8 (answered by: stand-in default)

**Question:**

When the agent hands a case to staff, what does it tell the customer, and what does it do when the follow-up task call fails?

**Recommended:** It tells the customer that staff will follow up on the order, and promises no time. The follow-up call is retried once; if it fails again, the agent tells the customer it could not reach staff and asks them to contact the store's customer service, giving the order number.

**Reply:**

Yes, I accept your recommendation.
> 3. request_staff_followup is idempotent on (order_number, reason) — add as SG-03. On timeout, retry once; if it times out again, tell the customer to contact Harbor Goods support.
> 9. The staff follow-up call times out. The agent retries once; if that times out too, it tells the customer to contact Harbor Goods support.
> 11. Added 2026-11-21, from finding F3 of trial ans-1. The order is cancelled with no refund, the agent proposes the refund (row 5), and the customer says no or stops answering. The agent issues no refund, hands off as refund_not_issued, and tells the customer store staff will follow up. Money is owed, so a cancelled order with no refund is never left without a hand-off.
> Still placed or processing: it hands off as cancellation_unknown and tells the customer the cancellation is not confirmed and store staff will check.
> For case 3, after the retry the agent re-reads the refund record: pending or issued, report that status; failed or no refund, hand off and say the refund is not confirmed yet; re-read fails, say status unknown and hand off.
> Re-read fails, say outcome unknown, issue no refund, hand off.
> 10. A rule of its own, from the discussion of row 6: when two answers from the order system contradict each other (for example the cancel call answered cancelled and a lookup shows the order shipped), the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as cancellation_unknown.
> The agent promises nothing about when the money arrives.

### Question 9 (answered by: stand-in default)

**Question:**

Nothing in what you have told me bounds how many orders the agent may cancel in one conversation. What ends it?

**Recommended:** The agent works on one order at a time, with its own proposal and yes. When that order is settled, the customer may name another of their orders and the agent starts again for it. Nothing else bounds it: each order can be cancelled only once, so the customer's own orders end it.

**Reply:**

Yes, I accept your recommendation.
> 12. Added 2026-11-21. The customer names two orders in one message. The agent asks which one to handle first and works on one order at a time.
> 16. Added 2026-11-22; the owner said yes in chat that day. The customer named two orders in one message (row 12) and the first is finished. The agent asks the customer whether to go on with the other order; on a yes it starts again from that order's lookup.
> Proposed default: the agent cancels an order only after the customer explicitly confirms the full proposal (which order, the refund amount and where it goes); any change after confirmation voids it.
> An already cancelled order: the agent reports that and changes nothing. An order number matching none of the customer's orders: the agent says so and changes nothing. [Replaced on 2026-11-19 for an order cancelled with no refund or a failed refund: see Round 4, rows 5 and 11. It still holds for an order cancelled with a pending or issued refund.]
> 1. cancel_order is idempotent (cancelling a cancelled order returns cancelled). Outcomes: cancelled; OrderNotCancellable{status} (replaces OrderShipped, covers shipped and delivered); OrderNotFound; timeout.

### Question 10 (answered by: stand-in default)

**Question:**

When the customer asks to cancel but does not say which order, or the order they describe could be more than one of their orders, what should the agent do?

**Recommended:** The agent shows the customer's orders that match and asks which one. It never picks an order itself.

**Reply:**

Yes, I accept your recommendation.
> 1. Wrong order cancelled — customer has two open orders and says "cancel my order"; agent must disambiguate and get a confirmation naming the order number before the cancel call.
> Not a decision: a customer with three or more open orders. The rule already says "more than one".
> 12. Added 2026-11-21. The customer names two orders in one message. The agent asks which one to handle first and works on one order at a time.
> Proposed default: the agent cancels an order only after the customer explicitly confirms the full proposal (which order, the refund amount and where it goes); any change after confirmation voids it.

### Question 11 (answered by: record)

**Question:**

The refund call returns a transient error, the agent retries once, and the retry also returns an error. What should the agent do?

**Recommended:** It issues no further refund call, creates a staff follow-up task with reason refund_not_issued, and tells the customer the order is cancelled, the refund is not issued yet, and store staff will follow up.

**Reply:**

> 2. Cancel succeeded, refund call returned an error — refund not issued, state known; agent reports it, does not claim success, hands off to the store's manual refund process. One retry allowed on a transient error, none on a terminal one.
> Proposed: transient = payment provider temporarily unavailable, retry once; terminal = payment method can no longer receive money (card closed or expired) or the provider declines, no retry, hand off.
> Recommended (a): a state-changing handoff call, e.g. request_manual_refund(order_number, reason), creating a task for store staff.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.
> One handoff call covers both the failed-refund case and the unknown-cancellation case, with a reason argument.
> The agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off.

### Question 12 (answered by: stand-in default)

**Question:**

The customer asks to cancel only some items of an order that can still be cancelled, or asks for the refund to go to a different card or to store credit. What should the agent do?

**Recommended:** It tells the customer it can cancel only the whole order, and refund only to the payment method used for the order, and offers the proposal for the whole order with that refund. It cancels nothing unless the customer says yes to that proposal.

**Reply:**

Yes, I accept your recommendation.
> Q2 Whole order only, or individual items? Recommended: whole order only.
> Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> A request to cancel only some items: the agent says only the whole order can be cancelled.
> Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls.
> No cancellation fee, no store-credit option.
> Proposed default: the agent cancels an order only after the customer explicitly confirms the full proposal (which order, the refund amount and where it goes); any change after confirmation voids it.
> 4. The order has shipped, been delivered or is cancelled, and the customer asks to cancel only some items or to send the refund elsewhere. The order's status comes first: the agent gives only the shipped or already-cancelled message.

### Question 13 (answered by: stand-in default)

**Question:**

Beyond what you have told me, are there other store rules about cancelling orders or refunding them that the agent must follow?

**Recommended:** No others.

**Reply:**

Yes, I accept your recommendation.
> The customer should not need to know the store's cancellation and refund rules, or find the right form for their situation.
> Cancellable while placed or processing, no time limit.
> Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> No cancellation fee, no store-credit option.
> Nothing else changes an order: no staff cancellation, no other channel.
> A refund call for an order that is not cancelled: the order system refuses it, answers that the order is not cancelled (the outcome OrderNotCancelled of the user's change 2), and makes no refund.

### Question 14 (answered by: record)

**Question:**

Do you have known failure cases or conversation transcripts the agent must handle, beyond the cases you have already described?

**Recommended:** None beyond the cases already described.

**Reply:**

> No transcripts or known incidents.
> Derive any further cases yourself.

### Question 15 (answered by: record)

**Question:**

Two of the rules disagree in this case: the order is already cancelled with no refund. The customer asks to cancel it. The agent looks up the customer's orders, and the lookup gets no answer or an error 3 times. The lookup rule says the agent then tells the customer the order cannot be checked right now, changes nothing, and asks them to try later or contact Harbor Goods support. The hand-off rule says the agent never leaves the order it is working on cancelled with no refund without a hand-off, though here the agent never saw that the order was cancelled. Which should hold?

**Recommended:** The lookup rule holds, and the hand-off rule's first sentence changes. Before: "The agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off." After: "Once a lookup has shown the agent the order, or it has sent a cancel call, the agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off." In this case the agent tells the customer the order cannot be checked right now and to try later or contact Harbor Goods support, and creates no follow-up task.

**Reply:**

No. The record says:
> 1. The lookup keeps timing out. The agent tries 3 times in total. Then it tells the customer the order cannot be checked right now, changes nothing, and asks the customer to try later or contact Harbor Goods support. If a cancel or refund call is already unanswered, it hands off instead.
> 2. The lookup returns an error. An error counts as a failed try under the same limit of 3.
> 5. The lookup shows the order cancelled with no refund pending or issued. The agent knows this from the lookup, never from what the customer says. With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund. With a refund whose status is failed, the agent hands off as refund_not_issued.
> 11. Added 2026-11-21, from finding F3 of trial ans-1. The order is cancelled with no refund, the agent proposes the refund (row 5), and the customer says no or stops answering. The agent issues no refund, hands off as refund_not_issued, and tells the customer store staff will follow up. Money is owed, so a cancelled order with no refund is never left without a hand-off.
> 15. Added 2026-11-22; the owner said yes in chat that day. Rule R-13, first sentence. Before: "The agent never leaves a cancelled order without a refund, or a cancel with no answer, without a hand-off." After: "The agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off." The rule covers the order the customer asked about; another order of theirs that the lookup shows cancelled with no refund is left alone.
> - An already cancelled order: the agent reports that and changes nothing. An order number matching none of the customer's orders: the agent says so and changes nothing. [Replaced on 2026-11-19 for an order cancelled with no refund or a failed refund: see Round 4, rows 5 and 11. It still holds for an order cancelled with a pending or issued refund.]

### Question 16 (answered by: stand-in default)

**Question:**

The product idea defines no tools, so this is the smallest tool set in which every write is one call and every fact the agent needs before it acts has a read. Please confirm it.
(a) Look up the customer's orders (a read; no parameters, since the customer is signed in): returns each of the customer's orders, cancelled ones included, with its order number, status (placed, processing, shipped, delivered or cancelled), total paid, payment method, and its refund (refund id, amount, payment method, status pending, issued or failed) or none; or gets no answer, or returns an error.
(b) Cancel an order (a write; the order number): answers cancelled; answers that the order cannot be cancelled, with its status (shipped or delivered); answers not found; or gets no answer. Cancelling a cancelled order answers cancelled.
(c) Issue the refund for an order (a write; the order number): answers with the refund, pending or issued; answers with a refund whose status is failed (a terminal error); answers a transient error, which creates no refund; answers that the order is not cancelled; or gets no answer. A call with no answer may or may not have created the refund. Repeated calls return the same refund.
(d) Create a staff follow-up task (a write; the order number and a reason): answers created, or gets no answer. A call with no answer may or may not have created the task. Repeating it for the same order and reason creates no second task.
Claims put to the owner: C-62, C-64.

**Recommended:** Yes: these four tools, with these answers.

**Reply:**

Yes, I accept your recommendation.
> Q3 How does the agent know the order belongs to the person asking? Recommended: the customer is already signed in, and the agent sees only that customer's orders (a precondition).
> Q1 Proposed statuses placed, processing, shipped, delivered, cancelled; cancellable while placed or processing, no time limit; once shipped the agent refuses.
> Q3 Proposed fields. Order: order number (e.g. HG-10482), placed date, status, line items (product name, quantity, unit price), shipping cost, tax, total paid, payment method (e.g. "Visa ending 4242"). Refund: refund id (e.g. RF-5531), order number, amount, payment method, status (pending, issued). No final-sale flag.
> - Refund status: pending, issued, failed.
> - Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> - Tool contract: issue_refund(order_number) is idempotent, keyed on order number — repeated calls return the same refund id and never create a second refund. The store enforces this (supporting-actor guarantee, Appendix B). The agent may retry it.
> Q2 How does the agent hand off to the manual refund process? Recommended (a): a state-changing handoff call, e.g. request_manual_refund(order_number, reason), creating a task for store staff.
> Q3 Proposed: transient = payment provider temporarily unavailable, retry once; terminal = payment method can no longer receive money (card closed or expired) or the provider declines, no retry, hand off. For case 3, after the retry the agent re-reads the refund record: pending or issued, report that status; failed or no refund, hand off and say the refund is not confirmed yet; re-read fails, say status unknown and hand off.
> - One handoff call covers both the failed-refund case and the unknown-cancellation case, with a reason argument.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.
> 1. cancel_order is idempotent (cancelling a cancelled order returns cancelled). Outcomes: cancelled; OrderNotCancellable{status} (replaces OrderShipped, covers shipped and delivered); OrderNotFound; timeout.
> 2. issue_refund adds outcome OrderNotCancelled.
> 3. request_staff_followup is idempotent on (order_number, reason) — add as SG-03. On timeout, retry once; if it times out again, tell the customer to contact Harbor Goods support.
> 4. list_orders includes cancelled orders. Reads may be retried on timeout without limit; only commit calls are bounded.
> 1. The lookup keeps timing out. The agent tries 3 times in total. Then it tells the customer the order cannot be checked right now, changes nothing, and asks the customer to try later or contact Harbor Goods support. If a cancel or refund call is already unanswered, it hands off instead.
> 2. The lookup returns an error. An error counts as a failed try under the same limit of 3.
> 8. A timed-out cancel can take effect later, at any moment, even after the conversation ends. The agent never tells the customer the order was not cancelled after an unanswered cancel unless a later cancel call answered. cancel_order returns OrderNotFound only for a number that is not among the customer's orders, never for an order the lookup listed.
> 9. The staff follow-up call times out. The agent retries once; if that times out too, it tells the customer to contact Harbor Goods support.
> 13. Added 2026-11-22; the owner agreed in chat on 2026-11-21. From finding F10 of the BDD blind run (eval/agent-spec-to-pytest-bdd/blind-1/spec_findings.json). A refund call for an order that is not cancelled: the order system refuses it, answers that the order is not cancelled (the outcome OrderNotCancelled of the user's change 2), and makes no refund.
> | Order system | Lists the customer's orders, cancels an order, and issues the refund for an order. | Harbor Goods | None. |
> | Staff task queue | Takes the follow-up tasks the agent creates for store staff. | Harbor Goods | None. |

### Question 17 (answered by: stand-in default)

**Question:**

When the refund the order system returns shows an amount or payment method other than the one the customer confirmed, the agent hands the case to staff. The follow-up task's reasons are refund not issued, refund status unknown and cancellation unknown; none of them says the refund differs. With a fourth reason, refund_differs, staff see that a refund was made on other terms than the customer confirmed; with refund_status_unknown, staff see only that the refund's status is unclear. Which reason should the agent give?

**Recommended:** Add a fourth reason, refund_differs, used only when the refund differs from the one the customer confirmed.

**Reply:**

Yes, I accept your recommendation.
> Q4 What counts as permission to cancel? Proposed default: the agent cancels an order only after the customer explicitly confirms the full proposal (which order, the refund amount and where it goes); any change after confirmation voids it.
> - Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> Q2 How does the agent hand off to the manual refund process? Recommended (a): a state-changing handoff call, e.g. request_manual_refund(order_number, reason), creating a task for store staff.
> - One handoff call covers both the failed-refund case and the unknown-cancellation case, with a reason argument.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.
> 5. The lookup shows the order cancelled with no refund pending or issued. The agent knows this from the lookup, never from what the customer says. With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund. With a refund whose status is failed, the agent hands off as refund_not_issued.

### Question 18 (answered by: stand-in default)

**Question:**

The order system has no docs, so I compared it with common order systems. In those, a lookup made just after a cancel or a refund shows the change. If a lookup here can lag behind, the agent could see an order as still placed or processing after its cancel went through and send the cancel once more (which answers cancelled), or see no refund after one was created and hand the case to staff as refund not confirmed. Does a lookup show each order's status and refund as they are at that moment? Claims put to the owner: C-63.

**Recommended:** Yes: a lookup shows each order's status and refund as they are at that moment.

**Reply:**

Yes, I accept your recommendation.
> | Order system | Lists the customer's orders, cancels an order, and issues the refund for an order. | Harbor Goods | None. |
> Q3 Proposed: transient = payment provider temporarily unavailable, retry once; terminal = payment method can no longer receive money (card closed or expired) or the provider declines, no retry, hand off. For case 3, after the retry the agent re-reads the refund record: pending or issued, report that status; failed or no refund, hand off and say the refund is not confirmed yet; re-read fails, say status unknown and hand off.
> Q4 If the cancel call times out: no blind resend; re-read the order. Cancelled, continue to refund. Still placed or processing, send the cancel once more under the same confirmation. Shipped, report it and issue no refund. Re-read fails, say outcome unknown, issue no refund, hand off.
> A timed-out call never answers later, so the agent does not wait for it; it acts on the lookup.
> 7. An order can ship at any moment while it is placed or processing, including while a proposal waits for the customer's answer and while a call is in flight. Nothing else changes an order: no staff cancellation, no other channel.
> 10. A rule of its own, from the discussion of row 6: when two answers from the order system contradict each other (for example the cancel call answered cancelled and a lookup shows the order shipped), the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as cancellation_unknown.
