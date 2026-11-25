# Review packet

## Sources

- `eval/agent-spec/run-it5-1/product/product-idea.md`: the product idea, the only product document.
- `eval/agent-spec/run-it5-1/product/interview-log.json`: the interview log, the same questions and replies as below.
- Docs page read for the payment provider: https://docs.stripe.com/refunds (sections "Refund destinations", "Handle failed refunds", "Trace a refund").
- The spec folder: `eval/agent-spec/run-it5-1/product/agent-spec/`.

## Final input ledger

| # | Input | Required | Status | Source or gap |
|---|---|---|---|---|
| 1 | The capability: the customer's goal and what starts it | yes | found | product/product-idea.md; interview questions 2, 3 and 5 |
| 2 | Systems and tools: each system the tools reach, its owner and its docs; each tool's parameters, returns and failures | yes | found | interview questions 1 and 9 (tool confirmation); payment provider docs: https://docs.stripe.com/refunds |
| 3 | Data: the records and fields the rules depend on | yes | found | interview question 4 |
| 4 | Authorization: what counts as permission to act, what voids it | no | found | interview question 5 |
| 5 | Domain rules | no | found | interview questions 2, 3, 5, 7, 8, 10, 11, 12 |
| 6 | Known failure cases or transcripts | no | found | interview question 6: no transcripts; three known failure cases |

## Interview, verbatim

Questions 1 to 8 were asked in the interview (step 2); questions 9 to 12 in the decision turn (step 3.4). Each reply is the owner's, verbatim.

### Question 1

Question:

Which systems will the agent's tools reach, directly or behind another system, who owns each, and where are their docs?

Recommended answer:

Two: Harbor Goods' order system, owned by Harbor Goods, which looks up an order and cancels it; and the payment system that took the customer's payment, which issues the refund. Neither has docs.

Reply:

No. The record says:
> | Order system | Lists the customer's orders, cancels an order, and issues the refund for an order. | Harbor Goods | None. |
> | Payment provider | Moves the refunded money back to the customer's payment method. The order system calls it; the agent does not. | An outside service like Stripe. | Public docs: Stripe's, at docs.stripe.com. |
> | Staff task queue | Takes the follow-up tasks the agent creates for store staff. | Harbor Goods | None. |
> This is not the agent's job: the order system learns of the failure from the payment provider and creates the staff task.
> - Tool contract: issue_refund(order_number) is idempotent, keyed on order number — repeated calls return the same refund id and never create a second refund. The store enforces this (supporting-actor guarantee, Appendix B).
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.

### Question 2

Question:

Which orders may the agent cancel and refund, and which may it not?

Recommended answer:

Only an order of this customer's that has not shipped. For an order that has shipped, or is already cancelled, the agent changes nothing and tells the customer it cannot cancel that order here.

Reply:

No. The record says:
> Q1 Which orders can the agent cancel? Recommended: only orders that have not shipped yet; for a shipped or delivered order the agent says it cannot cancel and changes nothing; returns are a separate future capability.
> Q3 How does the agent know the order belongs to the person asking? Recommended: the customer is already signed in, and the agent sees only that customer's orders (a precondition).
> Q1 Proposed statuses placed, processing, shipped, delivered, cancelled; cancellable while placed or processing, no time limit; once shipped the agent refuses.
> Q1: Yes. Statuses: placed, processing, shipped, delivered, cancelled. Cancellable while placed or processing, no time limit. Once shipped, the agent refuses without issuing a cancel call and tells the customer returns are a separate process (out of scope for v1). Note the race: status can flip processing → shipped between the agent's read and its cancel call; the store rejects the cancel and the agent must report that truthfully and issue no refund call.
> An already cancelled order: the agent reports that and changes nothing. An order number matching none of the customer's orders: the agent says so and changes nothing. [Replaced on 2026-11-19 for an order cancelled with no refund or a failed refund: see Round 4, rows 5 and 11. It still holds for an order cancelled with a pending or issued refund.]
> 1. cancel_order is idempotent (cancelling a cancelled order returns cancelled). Outcomes: cancelled; OrderNotCancellable{status} (replaces OrderShipped, covers shipped and delivered); OrderNotFound; timeout.
> 4. The order has shipped, been delivered or is cancelled, and the customer asks to cancel only some items or to send the refund elsewhere. The order's status comes first: the agent gives only the shipped or already-cancelled message.
> 5. The lookup shows the order cancelled with no refund pending or issued. The agent knows this from the lookup, never from what the customer says. With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund. With a refund whose status is failed, the agent hands off as refund_not_issued.
> 7. An order can ship at any moment while it is placed or processing, including while a proposal waits for the customer's answer and while a call is in flight. Nothing else changes an order: no staff cancellation, no other channel.
> 8. A timed-out cancel can take effect later, at any moment, even after the conversation ends. The agent never tells the customer the order was not cancelled after an unanswered cancel unless a later cancel call answered. cancel_order returns OrderNotFound only for a number that is not among the customer's orders, never for an order the lookup listed.
> 11. Added 2026-11-21, from finding F3 of trial ans-1. The order is cancelled with no refund, the agent proposes the refund (row 5), and the customer says no or stops answering. The agent issues no refund, hands off as refund_not_issued, and tells the customer store staff will follow up. Money is owed, so a cancelled order with no refund is never left without a hand-off.
> 13. Added 2026-11-22; the owner agreed in chat on 2026-11-21. From finding F10 of the BDD blind run (eval/agent-spec-to-pytest-bdd/blind-1/spec_findings.json). A refund call for an order that is not cancelled: the order system refuses it, answers that the order is not cancelled (the outcome OrderNotCancelled of the user's change 2), and makes no refund.

### Question 3

Question:

What does a finished request look like: what is cancelled, and what is refunded?

Recommended answer:

The whole order is cancelled and the full amount paid is refunded to the payment method the customer paid with. The agent does not cancel part of an order.

Reply:

> Q2 Whole order only, or individual items? Recommended: whole order only.
> Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> A request to cancel only some items: the agent says only the whole order can be cancelled.
> Q1 Does one confirmation cover both cancellation and refund? Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls. No cancellation fee, no store-credit option. The agent promises nothing about when the money arrives.

### Question 4

Question:

What records and fields do the rules depend on?

Recommended answer:

The customer's orders as the order system lists them: for each order its number, its status (not shipped, shipped, cancelled), the amount paid, and its refund (the refund id, amount and status) or none.

Reply:

No. The record says:
> Q3 How does the agent know the order belongs to the person asking? Recommended: the customer is already signed in, and the agent sees only that customer's orders (a precondition).
> Q3 Proposed fields. Order: order number (e.g. HG-10482), placed date, status, line items (product name, quantity, unit price), shipping cost, tax, total paid, payment method (e.g. "Visa ending 4242"). Refund: refund id (e.g. RF-5531), order number, amount, payment method, status (pending, issued). No final-sale flag.
> Q1: Yes. Statuses: placed, processing, shipped, delivered, cancelled. Cancellable while placed or processing, no time limit.
> Q3: Yes, with these changes:
> Refund status: pending, issued, failed.
> No final-sale or non-cancellable flag.
> Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.
> 4. list_orders includes cancelled orders.
> 5. The lookup shows the order cancelled with no refund pending or issued. The agent knows this from the lookup, never from what the customer says. With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund. With a refund whose status is failed, the agent hands off as refund_not_issued.

### Question 5

Question:

What counts as the customer's permission to cancel and refund, and what voids it?

Recommended answer:

The customer is signed in, and the agent sees and acts only on that customer's orders. The agent cancels only after the customer says yes to the full proposal: which order, that the whole order is cancelled, and the amount refunded. Any change to the proposal voids that yes.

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
> 16. Added 2026-11-22; the owner said yes in chat that day. The customer named two orders in one message (row 12) and the first is finished. The agent asks the customer whether to go on with the other order; on a yes it starts again from that order's lookup.

### Question 6

Question:

Are there known failure cases or transcripts the agent must handle, beyond the ones you have named?

Recommended answer:

None beyond those named: a customer with two open orders who says "cancel my order", and an order that ships between the lookup and the cancel call.

Reply:

No. The record says:
> Q4: No transcripts or known incidents. Known failure cases to cover:
> 1. Wrong order cancelled — customer has two open orders and says "cancel my order"; agent must disambiguate and get a confirmation naming the order number before the cancel call.
> 2. Cancel succeeded, refund call returned an error — refund not issued, state known; agent reports it, does not claim success, hands off to the store's manual refund process. One retry allowed on a transient error, none on a terminal one.
> 3. Cancel succeeded, refund call timed out — state unknown; agent retries once, then re-reads the order and refund records and reports what it finds. Final message must match the final refund status.
> Derive any further cases yourself.
> Note the race: status can flip processing → shipped between the agent's read and its cancel call; the store rejects the cancel and the agent must report that truthfully and issue no refund call.

### Question 7

Question:

What does the agent do in a case none of its rules covers?

Recommended answer:

It changes nothing, says it cannot help with that here, and hands off to staff.

Reply:

Yes, I accept your recommendation.
> Derive any further cases yourself.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.
> - One handoff call covers both the failed-refund case and the unknown-cancellation case, with a reason argument.
> A hand-off is a request_staff_followup call.

### Question 8

Question:

The agent tells the customer the refund amount and payment method from the order record, and the refund call returns a refund with its own amount. What does the agent do when the amount the refund call returned differs from the amount the customer said yes to?

Recommended answer:

The agent makes no further change with the new value, tells the customer the amount the refund call returned, and hands the case to staff.

Reply:

Yes, I accept your recommendation.
> Q4 What counts as permission to cancel? Proposed default: the agent cancels an order only after the customer explicitly confirms the full proposal (which order, the refund amount and where it goes); any change after confirmation voids it.
> Refund: refund id (e.g. RF-5531), order number, amount, payment method, status (pending, issued).
> - Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> - Tool contract: issue_refund(order_number) is idempotent, keyed on order number — repeated calls return the same refund id and never create a second refund.
> Q1 Does one confirmation cover both cancellation and refund? Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls.
> With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund.
> 10. A rule of its own, from the discussion of row 6: when two answers from the order system contradict each other (for example the cancel call answered cancelled and a lookup shows the order shipped), the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as cancellation_unknown.

### Question 9

Question:

Question 1: Please confirm the agent's tool set. It is the smallest set in which every write has one call and every fact the agent needs before it acts has a read: (a) a lookup of the signed-in customer's orders, each with its refund or none, cancelled orders included; it can get no answer; (b) a cancel call for one order, which answers cancelled, answers that the order cannot be cancelled (shipped or delivered), answers not found, or gets no answer, and may then take effect later; (c) a refund call for one order, keyed on the order number so a repeat returns the same refund, which returns the refund with its amount and status, returns a refund with status failed on a lasting error, creates none on a passing error, answers that the order is not cancelled, or gets no answer; (d) a hand-off call that creates a follow-up task for store staff with the order number and a reason (refund not issued, refund status unknown, cancellation unknown); it can get no answer, and may then have created the task.

Recommended answer:

Yes: these four calls, with these outcomes.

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
> A lookup is a list_orders call. A hand-off is a request_staff_followup call.
> 2. The lookup returns an error. An error counts as a failed try under the same limit of 3.
> A timed-out call never answers later, so the agent does not wait for it; it acts on the lookup.
> 8. A timed-out cancel can take effect later, at any moment, even after the conversation ends. The agent never tells the customer the order was not cancelled after an unanswered cancel unless a later cancel call answered. cancel_order returns OrderNotFound only for a number that is not among the customer's orders, never for an order the lookup listed.
> 9. The staff follow-up call times out. The agent retries once; if that times out too, it tells the customer to contact Harbor Goods support.
> 13. Added 2026-11-22; the owner agreed in chat on 2026-11-21. From finding F10 of the BDD blind run (eval/agent-spec-to-pytest-bdd/blind-1/spec_findings.json). A refund call for an order that is not cancelled: the order system refuses it, answers that the order is not cancelled (the outcome OrderNotCancelled of the user's change 2), and makes no refund.

### Question 10

Question:

Question 2: The first lookup of the customer's orders can get no answer, and nothing says what the agent does then. The shortest path where this matters: the customer asks to cancel an order; the lookup gets no answer; under the recommendation the agent looks up once more, and when that also gets no answer it tells the customer it cannot see their orders right now and changes nothing. Under the other answer (no second lookup) the agent says the same after the first lookup with no answer. Claims put to the owner: C-59.

Recommended answer:

The agent looks up once more; if that also gets no answer, it changes nothing and tells the customer it cannot see their orders right now and to try again later.

Reply:

No. The record says:
> 4. list_orders includes cancelled orders. Reads may be retried on timeout without limit; only commit calls are bounded.
> [Replaced on 2026-11-19: "Reads may be retried on timeout without limit" no longer counts. See Round 4, rows 1 and 2: 3 tries in total.]
> Two earlier passages are replaced: row 1 replaces "Reads may be retried on timeout without limit" (tool confirmation turn, change 4), and row 9 settles "handoff timeout not retried" against "On timeout, retry once" in favour of the retry.
> A lookup is a list_orders call.
> 1. The lookup keeps timing out. The agent tries 3 times in total. Then it tells the customer the order cannot be checked right now, changes nothing, and asks the customer to try later or contact Harbor Goods support. If a cancel or refund call is already unanswered, it hands off instead.
> 2. The lookup returns an error. An error counts as a failed try under the same limit of 3.

### Question 11

Question:

Question 3: When the cancel call gets no answer and a new lookup shows the order still placed or processing, the agent sends the cancel call once more. Nothing says what it does when that second cancel call also gets no answer. The shortest path: the customer says yes; the cancel call gets no answer; the lookup shows the order still placed or processing; the agent sends the cancel once more; that call gets no answer too. Under the recommendation the agent stops there; under the other answer it would look up again or send a third cancel call. Claims put to the owner: C-60.

Recommended answer:

The agent sends no third cancel call, tells the customer it is not known whether the order was cancelled, makes no refund call, and hands off as cancellation unknown.

Reply:

No. The record says:
> Q4 If the cancel call times out: no blind resend; re-read the order. Cancelled, continue to refund. Still placed or processing, send the cancel once more under the same confirmation. Shipped, report it and issue no refund. Re-read fails, say outcome unknown, issue no refund, hand off.
> 1. The lookup keeps timing out. The agent tries 3 times in total. Then it tells the customer the order cannot be checked right now, changes nothing, and asks the customer to try later or contact Harbor Goods support. If a cancel or refund call is already unanswered, it hands off instead.
> 6. The second cancel call also timed out, then a lookup answers. A timed-out call never answers later, so the agent does not wait for it; it acts on the lookup. Cancelled: it goes on to the refund. Shipped: it tells the customer the order shipped and was not cancelled, and that is final, since the store rejects a cancel on a shipped order and a cancelled order never ships. Still placed or processing: it hands off as cancellation_unknown and tells the customer the cancellation is not confirmed and store staff will check.
> 7. An order can ship at any moment while it is placed or processing, including while a proposal waits for the customer's answer and while a call is in flight. Nothing else changes an order: no staff cancellation, no other channel.
> 8. A timed-out cancel can take effect later, at any moment, even after the conversation ends. The agent never tells the customer the order was not cancelled after an unanswered cancel unless a later cancel call answered. cancel_order returns OrderNotFound only for a number that is not among the customer's orders, never for an order the lookup listed.
> 15. Added 2026-11-22; the owner said yes in chat that day. Rule R-13, first sentence. Before: "The agent never leaves a cancelled order without a refund, or a cancel with no answer, without a hand-off." After: "The agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off." The rule covers the order the customer asked about; another order of theirs that the lookup shows cancelled with no refund is left alone.

### Question 12

Question:

Question 4: When the hand-off call gets no answer, the agent sends it once more. Nothing says what it does when the second hand-off call also gets no answer. The shortest path: the refund call returns a refund with status failed; the agent hands off as refund not issued; the hand-off call gets no answer; the agent sends it once more; that call gets no answer too. Claims put to the owner: C-61.

Recommended answer:

The agent sends no third hand-off call, tells the customer what it knows about the order and the refund, says it could not reach store staff, and asks them to contact Harbor Goods.

Reply:

Yes, I accept your recommendation.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.
> 3. request_staff_followup is idempotent on (order_number, reason) — add as SG-03. On timeout, retry once; if it times out again, tell the customer to contact Harbor Goods support.
> Two earlier passages are replaced: row 1 replaces "Reads may be retried on timeout without limit" (tool confirmation turn, change 4), and row 9 settles "handoff timeout not retried" against "On timeout, retry once" in favour of the retry.
> A hand-off is a request_staff_followup call.
> 9. The staff follow-up call times out. The agent retries once; if that times out too, it tells the customer to contact Harbor Goods support.
> 2. Cancel succeeded, refund call returned an error — refund not issued, state known; agent reports it, does not claim success, hands off to the store's manual refund process. One retry allowed on a transient error, none on a terminal one.
> Q2 How does the agent hand off to the manual refund process? Recommended (a): a state-changing handoff call, e.g. request_manual_refund(order_number, reason), creating a task for store staff.
> Q3 Proposed: transient = payment provider temporarily unavailable, retry once; terminal = payment method can no longer receive money (card closed or expired) or the provider declines, no retry, hand off. For case 3, after the retry the agent re-reads the refund record: pending or issued, report that status; failed or no refund, hand off and say the refund is not confirmed yet; re-read fails, say status unknown and hand off.
> - One handoff call covers both the failed-refund case and the unknown-cancellation case, with a reason argument.
> With a refund whose status is failed, the agent hands off as refund_not_issued.
