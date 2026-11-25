# Review packet

The inputs the spec at eval/agent-spec/run-it6-3/product/agent-spec/ was written from.

## Input ledger (final)

| # | Input | Required | Status | Source or gap |
|---|---|---|---|---|
| 1 | The capability: the customer's goal and what starts it | yes | found | product-idea.md: a signed-in customer cancels an order they placed and gets their money back, in conversation. Trigger: the customer asks to cancel an order. |
| 2 | Systems and tools: each system the tools reach, its owner and its docs; each tool's parameters, returns and failures | yes | found (proposed, confirmed by the owner in the decision turn) | Interview questions 1 and 10: order system (Harbor Goods, no docs), payment provider (an outside service like Stripe, public docs at docs.stripe.com, called by the order system only), staff task queue (Harbor Goods, no docs; question 10's reply also names staff_tasks.md, owned by support operations, and question 15's reply gives Harbor Goods, none; staff_tasks.md was not supplied). Tools: list_orders(), cancel_order(order_number), issue_refund(order_number), request_staff_followup(order_number, reason). The tools are provisional; architecture notes may change them. |
| 3 | Data: the records and fields the rules depend on | yes | found | Interview question 2: order and refund fields, statuses. |
| 4 | Authorization: what counts as permission to act, what voids it | no | found | Interview question 4: the customer's explicit confirmation of the full proposal; any change voids it; one yes covers both calls. |
| 5 | Domain rules | no | found | Interview questions 2, 3, 7, 8, 9, 11, 13 and 14: which orders can be cancelled, whole-order only, refund amount and destination, retries and hand-offs. |
| 6 | Known failure cases or transcripts | no | none | Interview question 6: no transcripts or known incidents. |

## Interview, verbatim

Every question put to the owner, in the order asked, with the recommended answer and the reply.

### Question 1

**Question:**

Which systems will the agent's tools reach, directly or behind another system, who owns each, and where are their docs?

**Recommended:** One: Harbor Goods' online store order system, owned by Harbor Goods, with no docs. Its calls look up an order, cancel it, and refund the customer's payment.

**Reply:**

No. The record says:
> | Order system | Lists the customer's orders, cancels an order, and issues the refund for an order. | Harbor Goods | None. |
> | Payment provider | Moves the refunded money back to the customer's payment method. The order system calls it; the agent does not. | An outside service like Stripe. | Public docs: Stripe's, at docs.stripe.com. |
> | Staff task queue | Takes the follow-up tasks the agent creates for store staff. | Harbor Goods | None. |
> Q2 How does the agent hand off to the manual refund process? Recommended (a): a state-changing handoff call, e.g. request_manual_refund(order_number, reason), creating a task for store staff.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.
> 3. A refund fails at the customer's bank after the order system returned it as issued or pending, and the conversation is over. This is not the agent's job: the order system learns of the failure from the payment provider and creates the staff task. The agent promises nothing about when the money arrives.

### Question 2

**Question:**

What does the agent need to know about the customer's orders, and which fields do the rules read?

**Recommended:** The agent reads the customer's own orders from the order system: for each order, its order number, its status (not yet shipped, shipped, delivered or cancelled), the amount paid, and its refund, if any. The agent acts only on an order the customer picks from their own orders.

**Reply:**

No. The record says:
> Q3 How does the agent know the order belongs to the person asking? Recommended: the customer is already signed in, and the agent sees only that customer's orders (a precondition).
> Q1 Proposed statuses placed, processing, shipped, delivered, cancelled; cancellable while placed or processing, no time limit; once shipped the agent refuses.
> Q3 Proposed fields. Order: order number (e.g. HG-10482), placed date, status, line items (product name, quantity, unit price), shipping cost, tax, total paid, payment method (e.g. "Visa ending 4242"). Refund: refund id (e.g. RF-5531), order number, amount, payment method, status (pending, issued). No final-sale flag.
> Q1: Yes. Statuses: placed, processing, shipped, delivered, cancelled. Cancellable while placed or processing, no time limit.
> Q3: Yes, with these changes:
> - Refund status: pending, issued, failed.
> - No final-sale or non-cancellable flag.
> - Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.
> 4. list_orders includes cancelled orders.
> An order number matching none of the customer's orders: the agent says so and changes nothing.
> A lookup is a list_orders call.
> 5. The lookup shows the order cancelled with no refund pending or issued. The agent knows this from the lookup, never from what the customer says. With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund. With a refund whose status is failed, the agent hands off as refund_not_issued.
> cancel_order returns OrderNotFound only for a number that is not among the customer's orders, never for an order the lookup listed.
> | Order system | Lists the customer's orders, cancels an order, and issues the refund for an order. | Harbor Goods | None. |

### Question 3

**Question:**

Which orders may the agent cancel and refund?

**Recommended:** Only an order that has not shipped. For an order that has shipped, the agent cancels nothing, says it cannot cancel a shipped order here, and tells the customer how to reach staff.

**Reply:**

No. The record says:
> Q1 Which orders can the agent cancel? Recommended: only orders that have not shipped yet; for a shipped or delivered order the agent says it cannot cancel and changes nothing; returns are a separate future capability.
> Q1 Proposed statuses placed, processing, shipped, delivered, cancelled; cancellable while placed or processing, no time limit; once shipped the agent refuses.
> Q1: Yes. Statuses: placed, processing, shipped, delivered, cancelled. Cancellable while placed or processing, no time limit. Once shipped, the agent refuses without issuing a cancel call and tells the customer returns are a separate process (out of scope for v1). Note the race: status can flip processing → shipped between the agent's read and its cancel call; the store rejects the cancel and the agent must report that truthfully and issue no refund call.
> - Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> - A request to cancel only some items: the agent says only the whole order can be cancelled.
> - An already cancelled order: the agent reports that and changes nothing. An order number matching none of the customer's orders: the agent says so and changes nothing. [Replaced on 2026-11-19 for an order cancelled with no refund or a failed refund: see Round 4, rows 5 and 11. It still holds for an order cancelled with a pending or issued refund.]
> Shipped, report it and issue no refund.
> 1. cancel_order is idempotent (cancelling a cancelled order returns cancelled). Outcomes: cancelled; OrderNotCancellable{status} (replaces OrderShipped, covers shipped and delivered); OrderNotFound; timeout.
> 2. issue_refund adds outcome OrderNotCancelled.
> 4. The order has shipped, been delivered or is cancelled, and the customer asks to cancel only some items or to send the refund elsewhere. The order's status comes first: the agent gives only the shipped or already-cancelled message.
> 5. The lookup shows the order cancelled with no refund pending or issued. The agent knows this from the lookup, never from what the customer says. With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund. With a refund whose status is failed, the agent hands off as refund_not_issued.
> 6. The second cancel call also timed out, then a lookup answers. A timed-out call never answers later, so the agent does not wait for it; it acts on the lookup. Cancelled: it goes on to the refund. Shipped: it tells the customer the order shipped and was not cancelled, and that is final, since the store rejects a cancel on a shipped order and a cancelled order never ships. Still placed or processing: it hands off as cancellation_unknown and tells the customer the cancellation is not confirmed and store staff will check.
> 7. An order can ship at any moment while it is placed or processing, including while a proposal waits for the customer's answer and while a call is in flight. Nothing else changes an order: no staff cancellation, no other channel.
> 11. Added 2026-11-21, from finding F3 of trial ans-1. The order is cancelled with no refund, the agent proposes the refund (row 5), and the customer says no or stops answering. The agent issues no refund, hands off as refund_not_issued, and tells the customer store staff will follow up. Money is owed, so a cancelled order with no refund is never left without a hand-off.
> 13. Added 2026-11-22; the owner agreed in chat on 2026-11-21. From finding F10 of the BDD blind run (eval/agent-spec-to-pytest-bdd/blind-1/spec_findings.json). A refund call for an order that is not cancelled: the order system refuses it, answers that the order is not cancelled (the outcome OrderNotCancelled of the user's change 2), and makes no refund.
> 15. Added 2026-11-22; the owner said yes in chat that day. Rule R-13, first sentence. Before: "The agent never leaves a cancelled order without a refund, or a cancel with no answer, without a hand-off." After: "The agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off." The rule covers the order the customer asked about; another order of theirs that the lookup shows cancelled with no refund is left alone.

### Question 4

**Question:**

What counts as the customer's go-ahead to cancel the order and refund it?

**Recommended:** The agent cancels and refunds only after the customer says yes to the full proposal: which order, that it will be cancelled, and the amount to be refunded. Any change to the proposal voids that yes, and the agent asks again.

**Reply:**

No. The record says:
> Q4 What counts as permission to cancel? Proposed default: the agent cancels an order only after the customer explicitly confirms the full proposal (which order, the refund amount and where it goes); any change after confirmation voids it.
> 1. Wrong order cancelled — customer has two open orders and says "cancel my order"; agent must disambiguate and get a confirmation naming the order number before the cancel call.
> Q1 Does one confirmation cover both cancellation and refund? Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls.
> Still placed or processing, send the cancel once more under the same confirmation.
> With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund.
> An order can ship at any moment while it is placed or processing, including while a proposal waits for the customer's answer and while a call is in flight.
> 11. Added 2026-11-21, from finding F3 of trial ans-1. The order is cancelled with no refund, the agent proposes the refund (row 5), and the customer says no or stops answering. The agent issues no refund, hands off as refund_not_issued, and tells the customer store staff will follow up. Money is owed, so a cancelled order with no refund is never left without a hand-off.
> 12. Added 2026-11-21. The customer names two orders in one message. The agent asks which one to handle first and works on one order at a time.

### Question 5

**Question:**

What does the agent do in a case none of its rules covers?

**Recommended:** It changes nothing, says it cannot help with that here, and tells the customer how to reach staff.

**Reply:**

Yes, I accept your recommendation.
> Derive any further cases yourself.

### Question 6

**Question:**

Do you have known failure cases or past transcripts of customers trying to cancel an order, beyond the cases you have described?

**Recommended:** None beyond the cases already described.

**Reply:**

> Q4 Known failure cases or transcripts? Recommended: none.
> Q4: No transcripts or known incidents.
> Derive any further cases yourself.

### Question 7

**Question:**

The refund call returns the amount refunded. When that amount differs from the amount the customer said yes to, what does the agent do?

**Recommended:** The agent makes no further change with the new amount, tells the customer the amount the refund call returned, and hands the case to staff.

**Reply:**

Yes, I accept your recommendation.
> Q4 What counts as permission to cancel? Proposed default: the agent cancels an order only after the customer explicitly confirms the full proposal (which order, the refund amount and where it goes); any change after confirmation voids it.
> - Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> Q1 Does one confirmation cover both cancellation and refund? Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls.

### Question 8

**Question:**

Your order system has no docs, so I compared it with common order and payment systems. In those, a refund call that gets no answer may still have created the refund, and sending it again can refund twice. If that holds here, the agent never resends an unanswered refund call; it looks the order up once instead. If the lookup shows a refund pending or issued, it tells the customer the amount and where it goes; if it shows a failed refund, it hands off as refund_not_issued; if it shows no refund, or the lookup gets no answer, it hands off as refund_status_unknown and tells the customer store staff will check. Is that how your system behaves, and is that what the agent should do? Claims put to the owner: C-11.

**Recommended:** Yes: an unanswered refund call may have created the refund; the agent sends no second refund call, looks the order up once and acts on what the lookup shows, as above.

**Reply:**

No. The record says:
> - Tool contract: issue_refund(order_number) is idempotent, keyed on order number — repeated calls return the same refund id and never create a second refund. The store enforces this (supporting-actor guarantee, Appendix B). The agent may retry it.
> 3. Cancel succeeded, refund call timed out — state unknown; agent retries once, then re-reads the order and refund records and reports what it finds. Final message must match the final refund status.
> For case 3, after the retry the agent re-reads the refund record: pending or issued, report that status; failed or no refund, hand off and say the refund is not confirmed yet; re-read fails, say status unknown and hand off.
> 14. Added 2026-11-22; the owner said yes in chat that day. Rule R-10, wording only, from finding F9 of the BDD blind run. Before: "After a timeout it retries once, then looks the order and its refund up again". After: "After a timeout it retries once; when the retry gets no refund either, it looks the order and its refund up again". The agent's behaviour does not change.
> 1. The lookup keeps timing out. The agent tries 3 times in total. Then it tells the customer the order cannot be checked right now, changes nothing, and asks the customer to try later or contact Harbor Goods support. If a cancel or refund call is already unanswered, it hands off instead.
> 2. The lookup returns an error. An error counts as a failed try under the same limit of 3.

### Question 9

**Question:**

The staff follow-up call is retried once when it gets no answer. Nothing says what happens when the second call also gets no answer. What ends it?

**Recommended:** After a second follow-up call with no answer, the agent makes no further call, tells the customer it could not pass the case to store staff, and gives them the way to reach staff themselves.

**Reply:**

> 3. request_staff_followup is idempotent on (order_number, reason) — add as SG-03. On timeout, retry once; if it times out again, tell the customer to contact Harbor Goods support.
> 9. The staff follow-up call times out. The agent retries once; if that times out too, it tells the customer to contact Harbor Goods support.

### Question 10

**Question:**

Please confirm the agent's tool set. Each line is a claim about a system the spec will rely on.
- Lookup, list_orders(), order system: returns each of the signed-in customer's orders, cancelled orders included, with its status, total paid, payment method and its refund (amount, payment method, status pending, issued or failed) or no refund; or gets no answer or an error.
- Cancel call, cancel_order(order_number), order system: answers cancelled; not cancellable, with the status (shipped or delivered); not found; or gets no answer. Cancelling an order already cancelled answers cancelled.
- Refund call, issue_refund(order_number), order system: answers with the refund (pending or issued, with its amount and payment method); with a failed refund when the error is final; with an error and no refund when the error is passing; with "order not cancelled" for an order that is not cancelled; or gets no answer. A repeated call returns the same refund. The agent treats a passing error like no answer: it sends the call once more.
- Follow-up call, request_staff_followup(order_number, reason), staff task queue: reasons refund_not_issued, refund_status_unknown, cancellation_unknown, plus a fourth reason, refund_amount_differs, for a refund whose amount differs from the one the customer said yes to; answers task created, or gets no answer. A repeated call for the same order and reason creates one task.

**Recommended:** Yes, these four calls are the tool set, with the fourth follow-up reason refund_amount_differs added.

**Reply:**

No. The record says:
> **Staff follow-up**: `request_staff_followup(order_number, reason)` creates a task in the staff queue. The reason is one of `refund_not_issued`, `refund_status_unknown`, or `cancellation_unknown`. A second request for the same order and reason does not create a second task.
> Docs: `staff_tasks.md`. Owned by: support operations.
> Order: what was bought, the total, and the payment method. Refund: the amount and the payment method it goes back to. `list_orders()` returns each of the signed-in customer's orders, cancelled orders included, with its status, its total, its payment method and its refund, if one exists.
> `cancel_order(order_number)`: if the order is placed or processing, the system cancels it and answers cancelled. If it has shipped, it answers not cancellable. A shipped or delivered order can't be cancelled here.
> `issue_refund(order_number)`: if an order is cancelled, the system starts a refund to the original payment method. A second call for the same order returns the same refund; it does not create another.
> **Question:** Do you confirm the tool set? Yes to all.

### Question 11

**Question:**

When the first cancel call gets no answer, does the agent look the order up before it sends the cancel again, or send it again at once? The choice changes this path: the customer says yes; the cancel call gets no answer; then either (a) the agent looks the order up, sees it cancelled, and goes straight to the refund, sending no second cancel call; or (b) the agent sends the cancel call again at once, and looks the order up only after a second call with no answer. Claims put to the owner: C-53.

**Recommended:** (a): after the first cancel call with no answer, the agent looks the order up; it sends the cancel once more only when the lookup shows the order still placed or processing.

**Reply:**

Yes, I accept your recommendation.
> If the cancel call gets no answer, the agent looks the order up again before trying anything else.

### Question 12

**Question:**

Two of the rules disagree on this path: the order is already cancelled with no refund; the customer asks to cancel it; the agent looks up the customer's orders, and the lookup gets no answer or an error three times; the agent tells the customer the order cannot be checked right now, changes nothing, and asks them to try later or contact Harbor Goods support. The rule on lookups allows that, but the rule "The agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off." is broken, because the agent never saw the order and could not hand it off. I recommend this change to that rule. Before: "The agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off." After: "Once a lookup has shown the order it is working on cancelled with no refund, or once it has sent a cancel call, the agent never leaves that order cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off. When the lookups fail 3 times before the agent has seen the order, it tells the customer the order cannot be checked right now and changes nothing."

**Recommended:** Yes, change the rule as shown.

**Reply:**

Yes, I accept your recommendation.
> No order may be left cancelled with no refund and no hand-off.

### Question 13

**Question:**

Nothing bounds how many orders one conversation handles: after one order is settled, the customer may ask about another. What ends it?

**Recommended:** No bound beyond the customer's own orders: the agent handles one order at a time, each with its own lookup, proposal and yes, and an order already settled in the conversation is not proposed again.

**Reply:**

Yes, I accept your recommendation.

### Question 14

**Question:**

You chose that when the refund call returns an amount that differs from the one the customer said yes to, the agent makes no further change, tells the customer the amount returned, and hands the case to staff. The staff follow-up call takes only three reasons: refund_not_issued, refund_status_unknown and cancellation_unknown. Which reason does that hand-off use? Under refund_not_issued, staff see that the refund the customer agreed to was not issued as agreed; under refund_status_unknown, staff see a refund whose state needs checking.

**Recommended:** refund_not_issued, and the agent tells the customer the refund amount needs a check and store staff will follow up.

**Reply:**

No. The record says:
> Q4 What counts as permission to cancel? Proposed default: the agent cancels an order only after the customer explicitly confirms the full proposal (which order, the refund amount and where it goes); any change after confirmation voids it.
> Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> Q1 Does one confirmation cover both cancellation and refund? Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.
> With a refund whose status is failed, the agent hands off as refund_not_issued.
> A rule of its own, from the discussion of row 6: when two answers from the order system contradict each other (for example the cancel call answered cancelled and a lookup shows the order shipped), the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as cancellation_unknown.

### Question 15

**Question:**

You named staff_tasks.md as the docs of the staff follow-up, owned by support operations, while the systems list gave the staff task queue as owned by Harbor Goods with no docs. staff_tasks.md is not among the documents I was given. Can you supply it?

**Recommended:** No; the claims about the staff task queue rest on what you said in this interview, and the queue's owner is Harbor Goods' support operations.

**Reply:**

> | Staff task queue | Takes the follow-up tasks the agent creates for store staff. | Harbor Goods | None. |

## Docs pages read

- https://docs.stripe.com/refunds (the payment provider's public docs), read on 2026-11-25. Sentences used:
  - "Refund destinations": "Refunds can only be sent back to the original payment method used in a charge."
  - "Handle failed refunds": "A refund can fail if the customer's bank or card issuer can't process it."
  - "Trace a refund": "Your customer sees the refund as a credit approximately 5-10 business days later, depending upon the bank."
  - "Issue refunds": "You can issue more than one refund against a charge, but you can't refund a total greater than the original charge amount."
- The order system and the staff task queue have no docs supplied.

## Source documents and code read

- eval/agent-spec/run-it6-3/product/product-idea.md (the only product document)
- eval/agent-spec/run-it6-3/product/interview-log.json (the interview below, as JSON)

No code paths were passed.
