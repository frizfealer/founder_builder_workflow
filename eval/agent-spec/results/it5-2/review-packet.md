# Review packet

## Inputs

The source documents read, and the only product document:

- `eval/agent-spec/run-it5-2/product/product-idea.md`

The interview log, verbatim, is also at `eval/agent-spec/run-it5-2/product/interview-log.json`.

Docs pages read (the payment provider's public docs, named by the owner in question 1):

- https://docs.stripe.com/refunds, sections "Refund destinations" and "Handle failed refunds". Sentences used:
  - "Refunds can only be sent back to the original payment method used in a charge."
  - "A refund can fail if the customer's bank or card issuer can't process it."
  - "You can issue more than one refund against a charge, but you can't refund a total greater than the original charge amount."
  - "Your customer sees the refund as a credit approximately 5-10 business days later, depending upon the bank."

No other system has docs (order system and staff task queue: none, per question 1).

## Input ledger, final

| # | Input | Required | Status | Source or gap |
|---|---|---|---|---|
| 1 | The capability: the customer's goal and what starts it | yes | found | product-idea.md; questions 2, 3 and 5: a signed-in customer asks, in conversation, to cancel an order they placed and get their money back. |
| 2 | Systems and tools: each system the tools reach, its owner and its docs; each tool's parameters, returns and failures | yes | found (proposed, confirmed) | Systems: question 1. Tools: proposed in question 10 and confirmed by the owner; outcomes in questions 2, 5, 7, 11 and 12. The tools are provisional; architecture notes may change them. |
| 3 | Data: the records and fields the rules depend on | yes | found | Question 5: the order and refund records and their fields. |
| 4 | Authorization: what counts as permission to act, what voids it | no | found | Question 4. |
| 5 | Domain rules | no | found | Questions 2, 3 and 13. |
| 6 | Known failure cases or transcripts | no | found | Question 9: no transcripts; the failure cases listed there. |

## Interview, verbatim

Every question as sent to the owner, with its recommended answer and the owner's reply. Questions 1 to 9 are the interview; questions 10 to 13 are the decision turn after the first check, question 10 being the tool confirmation.

### Question 1

Question:

Which systems will the agent's tools reach, directly or behind another system, who owns each, and where are their docs?

Recommended answer:

Harbor Goods' order system, owned by Harbor Goods, which holds the customer's orders and can cancel them, and whatever system issues the refund to the customer's payment, which the order system may reach on the agent's behalf. I have no docs for either.

Reply:

No. The record says:
> | Order system | Lists the customer's orders, cancels an order, and issues the refund for an order. | Harbor Goods | None. |
> | Payment provider | Moves the refunded money back to the customer's payment method. The order system calls it; the agent does not. | An outside service like Stripe. | Public docs: Stripe's, at docs.stripe.com. |
> | Staff task queue | Takes the follow-up tasks the agent creates for store staff. | Harbor Goods | None. |
> This is not the agent's job: the order system learns of the failure from the payment provider and creates the staff task.

### Question 2

Question:

Which orders may the agent cancel?

Recommended answer:

Only an order the order system shows as not yet shipped. For an order that has shipped, the agent cancels nothing and tells the customer the order has already shipped and cannot be cancelled here.

Reply:

No. The record says:
> Q1 Which orders can the agent cancel? Recommended: only orders that have not shipped yet; for a shipped or delivered order the agent says it cannot cancel and changes nothing; returns are a separate future capability.
> Q1 Proposed statuses placed, processing, shipped, delivered, cancelled; cancellable while placed or processing, no time limit; once shipped the agent refuses.
> Q1: Yes. Statuses: placed, processing, shipped, delivered, cancelled. Cancellable while placed or processing, no time limit. Once shipped, the agent refuses without issuing a cancel call and tells the customer returns are a separate process (out of scope for v1). Note the race: status can flip processing → shipped between the agent's read and its cancel call; the store rejects the cancel and the agent must report that truthfully and issue no refund call.
> An already cancelled order: the agent reports that and changes nothing. An order number matching none of the customer's orders: the agent says so and changes nothing. [Replaced on 2026-11-19 for an order cancelled with no refund or a failed refund: see Round 4, rows 5 and 11. It still holds for an order cancelled with a pending or issued refund.]
> 1. cancel_order is idempotent (cancelling a cancelled order returns cancelled). Outcomes: cancelled; OrderNotCancellable{status} (replaces OrderShipped, covers shipped and delivered); OrderNotFound; timeout.
> 4. The order has shipped, been delivered or is cancelled, and the customer asks to cancel only some items or to send the refund elsewhere. The order's status comes first: the agent gives only the shipped or already-cancelled message.
> 5. The lookup shows the order cancelled with no refund pending or issued. The agent knows this from the lookup, never from what the customer says. With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund. With a refund whose status is failed, the agent hands off as refund_not_issued.
> 7. An order can ship at any moment while it is placed or processing, including while a proposal waits for the customer's answer and while a call is in flight. Nothing else changes an order: no staff cancellation, no other channel.

### Question 3

Question:

When an order is cancelled, how much money goes back to the customer, and how?

Recommended answer:

The full amount the customer paid for the order, back to the payment method they paid with. The agent asks the order system to issue the refund right after the cancel succeeds, and tells the customer the amount the order system says it refunded.

Reply:

Yes, I accept your recommendation.
> A customer should be able to use natural-language conversation
> to cancel an order they placed and get their money back.
> Q2 Proposed: the refund is the full amount paid (items, shipping and tax) to the original payment method; no store credit option, no cancellation fee; cancelling issues the refund in the same step; money arrives in 5 to 10 business days.
> - Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> - Tool contract: issue_refund(order_number) is idempotent, keyed on order number — repeated calls return the same refund id and never create a second refund. The store enforces this (supporting-actor guarantee, Appendix B). The agent may retry it.
> 3. Cancel succeeded, refund call timed out — state unknown; agent retries once, then re-reads the order and refund records and reports what it finds. Final message must match the final refund status.
> (The user did not answer round 2 Q2 directly; the Q3 rules cover amount and destination, and cancel and refund became two separate calls, so round 3 Q1 re-asked the rest.)
> Q1 Does one confirmation cover both cancellation and refund? Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls. No cancellation fee, no store-credit option. The agent promises nothing about when the money arrives.
> Q4 If the cancel call times out: no blind resend; re-read the order. Cancelled, continue to refund. Still placed or processing, send the cancel once more under the same confirmation. Shipped, report it and issue no refund. Re-read fails, say outcome unknown, issue no refund, hand off.
> 3. A refund fails at the customer's bank after the order system returned it as issued or pending, and the conversation is over. This is not the agent's job: the order system learns of the failure from the payment provider and creates the staff task. The agent promises nothing about when the money arrives.
> 13. Added 2026-11-22; the owner agreed in chat on 2026-11-21. From finding F10 of the BDD blind run (eval/agent-spec-to-pytest-bdd/blind-1/spec_findings.json). A refund call for an order that is not cancelled: the order system refuses it, answers that the order is not cancelled (the outcome OrderNotCancelled of the user's change 2), and makes no refund.
> | Order system | Lists the customer's orders, cancels an order, and issues the refund for an order. | Harbor Goods | None. |
> | Payment provider | Moves the refunded money back to the customer's payment method. The order system calls it; the agent does not. | An outside service like Stripe. | Public docs: Stripe's, at docs.stripe.com. |

### Question 4

Question:

What counts as the customer's permission to cancel, and how does the agent know the order is theirs?

Recommended answer:

The customer is signed in, and the order system lists only that customer's orders, so an order it lists is theirs. The agent cancels only after the customer says yes to the full proposal: which order, and the refund amount and where it goes. Any change to the proposal after the yes voids that yes, and the agent asks again.

Reply:

> Q3 How does the agent know the order belongs to the person asking? Recommended: the customer is already signed in, and the agent sees only that customer's orders (a precondition).
> Q4 What counts as permission to cancel? Proposed default: the agent cancels an order only after the customer explicitly confirms the full proposal (which order, the refund amount and where it goes); any change after confirmation voids it.
> 1. Wrong order cancelled — customer has two open orders and says "cancel my order"; agent must disambiguate and get a confirmation naming the order number before the cancel call.
> Q1 Does one confirmation cover both cancellation and refund? Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls. No cancellation fee, no store-credit option. The agent promises nothing about when the money arrives.
> Q4 If the cancel call times out: no blind resend; re-read the order. Cancelled, continue to refund. Still placed or processing, send the cancel once more under the same confirmation. Shipped, report it and issue no refund. Re-read fails, say outcome unknown, issue no refund, hand off.
> An already cancelled order: the agent reports that and changes nothing. An order number matching none of the customer's orders: the agent says so and changes nothing.
> 8. A timed-out cancel can take effect later, at any moment, even after the conversation ends. The agent never tells the customer the order was not cancelled after an unanswered cancel unless a later cancel call answered. cancel_order returns OrderNotFound only for a number that is not among the customer's orders, never for an order the lookup listed.
> 12. Added 2026-11-21. The customer names two orders in one message. The agent asks which one to handle first and works on one order at a time.

### Question 5

Question:

What does the order system show about an order that the agent can rely on?

Recommended answer:

The order's number, its items, its status (placed, shipped, delivered or cancelled), the amount paid, and the payment method.

Reply:

No. The record says:
> Q3 Proposed fields. Order: order number (e.g. HG-10482), placed date, status, line items (product name, quantity, unit price), shipping cost, tax, total paid, payment method (e.g. "Visa ending 4242"). Refund: refund id (e.g. RF-5531), order number, amount, payment method, status (pending, issued). No final-sale flag.
> Q1: Yes. Statuses: placed, processing, shipped, delivered, cancelled. Cancellable while placed or processing, no time limit.
> Q3: Yes, with these changes:
> - Refund status: pending, issued, failed.
> - No final-sale or non-cancellable flag.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.
> 4. list_orders includes cancelled orders. Reads may be retried on timeout without limit; only commit calls are bounded.
> 5. The lookup shows the order cancelled with no refund pending or issued. The agent knows this from the lookup, never from what the customer says. With no refund on the order, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund. With a refund whose status is failed, the agent hands off as refund_not_issued.
> | Order system | Lists the customer's orders, cancels an order, and issues the refund for an order. | Harbor Goods | None. |

### Question 6

Question:

What does the agent do in a case none of its rules covers?

Recommended answer:

It changes nothing, says it cannot help with that here, and hands off to staff.

Reply:

Yes, I accept your recommendation.
> Derive any further cases yourself.

### Question 7

Question:

You said reads may be retried on timeout without limit. Then nothing ends a lookup of the customer's orders that keeps timing out: the agent would look again and again while the customer waits, both before any cancel and when it re-reads the order after a cancel call with no answer. What ends it?

Recommended answer:

The agent tries the lookup at most 3 times in all. If the third try also gets no answer before any cancel was sent, it tells the customer it cannot see their orders right now, changes nothing, and asks them to try again later. If it was re-reading after a cancel call with no answer, it tells the customer it is not known whether the order was cancelled, issues no refund, and hands the case to staff.

Reply:

No. The record says:
> 4. list_orders includes cancelled orders. Reads may be retried on timeout without limit; only commit calls are bounded.
> [Replaced on 2026-11-19: "Reads may be retried on timeout without limit" no longer counts. See Round 4, rows 1 and 2: 3 tries in total.]
> Two earlier passages are replaced: row 1 replaces "Reads may be retried on timeout without limit" (tool confirmation turn, change 4), and row 9 settles "handoff timeout not retried" against "On timeout, retry once" in favour of the retry. A lookup is a list_orders call. A hand-off is a request_staff_followup call.
> 1. The lookup keeps timing out. The agent tries 3 times in total. Then it tells the customer the order cannot be checked right now, changes nothing, and asks the customer to try later or contact Harbor Goods support. If a cancel or refund call is already unanswered, it hands off instead.
> 2. The lookup returns an error. An error counts as a failed try under the same limit of 3.
> Q4 If the cancel call times out: no blind resend; re-read the order. Cancelled, continue to refund. Still placed or processing, send the cancel once more under the same confirmation. Shipped, report it and issue no refund. Re-read fails, say outcome unknown, issue no refund, hand off.
> For case 3, after the retry the agent re-reads the refund record: pending or issued, report that status; failed or no refund, hand off and say the refund is not confirmed yet; re-read fails, say status unknown and hand off.

### Question 8

Question:

When the refund call answers with an amount or a payment method different from the one the customer said yes to, what does the agent do?

Recommended answer:

The agent makes no further change with the new value, tells the customer the value the refund call returned, and hands the case to staff.

Reply:

Yes, I accept your recommendation.
> Proposed default: the agent cancels an order only after the customer explicitly confirms the full proposal (which order, the refund amount and where it goes); any change after confirmation voids it.
> - Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> Q1 Does one confirmation cover both cancellation and refund? Proposed: the agent states one proposal (e.g. "cancel order HG-10482 and refund $86.40 to Visa ending 4242"); the customer's one "yes" authorizes both calls.
> 10. A rule of its own, from the discussion of row 6: when two answers from the order system contradict each other (for example the cancel call answered cancelled and a lookup shows the order shipped), the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as cancellation_unknown.

### Question 9

Question:

Do you have known failure cases or past conversation transcripts the agent must handle, beyond those you have described?

Recommended answer:

None beyond those already described: the customer with two open orders who says "cancel my order", the order that ships between the lookup and the cancel call, a cancel call or a refund call with no answer, and a refund that fails at the bank after the conversation.

Reply:

No. The record says:
> Q4: No transcripts or known incidents. Known failure cases to cover:
> 1. Wrong order cancelled — customer has two open orders and says "cancel my order"; agent must disambiguate and get a confirmation naming the order number before the cancel call.
> 2. Cancel succeeded, refund call returned an error — refund not issued, state known; agent reports it, does not claim success, hands off to the store's manual refund process. One retry allowed on a transient error, none on a terminal one.
> 3. Cancel succeeded, refund call timed out — state unknown; agent retries once, then re-reads the order and refund records and reports what it finds. Final message must match the final refund status.
> Derive any further cases yourself.
> Note the race: status can flip processing → shipped between the agent's read and its cancel call; the store rejects the cancel and the agent must report that truthfully and issue no refund call.
> 3. A refund fails at the customer's bank after the order system returned it as issued or pending, and the conversation is over. This is not the agent's job: the order system learns of the failure from the payment provider and creates the staff task. The agent promises nothing about when the money arrives.

### Question 10

Question:

Your inputs define no tools, so here is the smallest tool set in which every write has one call and every fact the agent needs before it acts has a read. Please confirm it.
- Look up the customer's orders: returns each of the signed-in customer's orders, cancelled ones included, each with its refund or no refund; or gets no answer or an error.
- Cancel an order (order number): answers cancelled, answers that the order cannot be cancelled with its status (shipped or delivered), answers not found, or gets no answer; a cancel with no answer may take effect later.
- Issue the refund for an order (order number): answers the refund (amount, payment method, status pending or issued); on a terminal error answers a refund with status failed; on a transient error makes no refund; answers that the order is not cancelled; or gets no answer. A repeated call returns the same refund and never makes a second one.
- Hand the case to staff (order number, reason): the reasons are refund not issued, refund status unknown, cancellation unknown, and one new reason, refund differs, for a refund whose amount or payment method differs from the one the customer said yes to. It answers created or gets no answer.

Recommended answer:

Yes, these four tools, with the new hand-off reason refund differs.

Reply:

Yes, I accept your recommendation.
> Proposed set shown to the user: list_orders() (returns each order with its refund or null), cancel_order(order_number), issue_refund(order_number) (supplied), request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown; terminal refund error returns a refund with status failed, transient error creates none; handoff timeout not retried [replaced by the user's change 3 below and Round 4, row 9: retry once]; SG-02 (store staff work every follow-up task) added.
> Confirmed, with four changes:
> 1. cancel_order is idempotent (cancelling a cancelled order returns cancelled). Outcomes: cancelled; OrderNotCancellable{status} (replaces OrderShipped, covers shipped and delivered); OrderNotFound; timeout.
> 2. issue_refund adds outcome OrderNotCancelled.
> 3. request_staff_followup is idempotent on (order_number, reason) — add as SG-03. On timeout, retry once; if it times out again, tell the customer to contact Harbor Goods support.
> 4. list_orders includes cancelled orders. Reads may be retried on timeout without limit; only commit calls are bounded.
> [Replaced on 2026-11-19: "Reads may be retried on timeout without limit" no longer counts. See Round 4, rows 1 and 2: 3 tries in total.]
> Q3 How does the agent know the order belongs to the person asking? Recommended: the customer is already signed in, and the agent sees only that customer's orders (a precondition).
> Q4 What counts as permission to cancel? Proposed default: the agent cancels an order only after the customer explicitly confirms the full proposal (which order, the refund amount and where it goes); any change after confirmation voids it.
> - Refund status: pending, issued, failed.
> - Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> - Tool contract: issue_refund(order_number) is idempotent, keyed on order number — repeated calls return the same refund id and never create a second refund. The store enforces this (supporting-actor guarantee, Appendix B). The agent may retry it.
> Q2 How does the agent hand off to the manual refund process? Recommended (a): a state-changing handoff call, e.g. request_manual_refund(order_number, reason), creating a task for store staff.
> Q3 Proposed: transient = payment provider temporarily unavailable, retry once; terminal = payment method can no longer receive money (card closed or expired) or the provider declines, no retry, hand off. For case 3, after the retry the agent re-reads the refund record: pending or issued, report that status; failed or no refund, hand off and say the refund is not confirmed yet; re-read fails, say status unknown and hand off.
> - One handoff call covers both the failed-refund case and the unknown-cancellation case, with a reason argument.
> 1. The lookup keeps timing out. The agent tries 3 times in total. Then it tells the customer the order cannot be checked right now, changes nothing, and asks the customer to try later or contact Harbor Goods support. If a cancel or refund call is already unanswered, it hands off instead.
> 2. The lookup returns an error. An error counts as a failed try under the same limit of 3.
> 8. A timed-out cancel can take effect later, at any moment, even after the conversation ends. The agent never tells the customer the order was not cancelled after an unanswered cancel unless a later cancel call answered. cancel_order returns OrderNotFound only for a number that is not among the customer's orders, never for an order the lookup listed.
> 9. The staff follow-up call times out. The agent retries once; if that times out too, it tells the customer to contact Harbor Goods support.
> 13. Added 2026-11-22; the owner agreed in chat on 2026-11-21. From finding F10 of the BDD blind run (eval/agent-spec-to-pytest-bdd/blind-1/spec_findings.json). A refund call for an order that is not cancelled: the order system refuses it, answers that the order is not cancelled (the outcome OrderNotCancelled of the user's change 2), and makes no refund.
> | Order system | Lists the customer's orders, cancels an order, and issues the refund for an order. | Harbor Goods | None. |
> | Staff task queue | Takes the follow-up tasks the agent creates for store staff. | Harbor Goods | None. |

### Question 11

Question:

After a cancel call with no answer, the agent looks the order up again and, if it is still placed or processing, sends the cancel once more. Nothing says what happens when that second cancel also gets no answer. The shortest path: the customer says yes; the cancel call gets no answer; the lookup shows the order still placed or processing; the agent sends the cancel once more; that call also gets no answer. What does the agent do then?

Recommended answer:

It sends no third cancel and issues no refund, hands the case to staff as a cancellation unknown, and tells the customer it is not known whether the order was cancelled and that no refund was issued.

Reply:

No. The record says:
> Q4 If the cancel call times out: no blind resend; re-read the order. Cancelled, continue to refund. Still placed or processing, send the cancel once more under the same confirmation. Shipped, report it and issue no refund. Re-read fails, say outcome unknown, issue no refund, hand off.
> 6. The second cancel call also timed out, then a lookup answers. A timed-out call never answers later, so the agent does not wait for it; it acts on the lookup. Cancelled: it goes on to the refund. Shipped: it tells the customer the order shipped and was not cancelled, and that is final, since the store rejects a cancel on a shipped order and a cancelled order never ships. Still placed or processing: it hands off as cancellation_unknown and tells the customer the cancellation is not confirmed and store staff will check.
> 8. A timed-out cancel can take effect later, at any moment, even after the conversation ends. The agent never tells the customer the order was not cancelled after an unanswered cancel unless a later cancel call answered. cancel_order returns OrderNotFound only for a number that is not among the customer's orders, never for an order the lookup listed.
> 1. The lookup keeps timing out. The agent tries 3 times in total. Then it tells the customer the order cannot be checked right now, changes nothing, and asks the customer to try later or contact Harbor Goods support. If a cancel or refund call is already unanswered, it hands off instead.
> 15. Added 2026-11-22; the owner said yes in chat that day. Rule R-13, first sentence. Before: "The agent never leaves a cancelled order without a refund, or a cancel with no answer, without a hand-off." After: "The agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off." The rule covers the order the customer asked about; another order of theirs that the lookup shows cancelled with no refund is left alone.
> - One handoff call covers both the failed-refund case and the unknown-cancellation case, with a reason argument.

### Question 12

Question:

A hand-off that gets no answer is tried once more. Nothing says what happens when the second try also gets no answer. The shortest path: the refund call answers failed; the agent hands the case to staff and the call gets no answer; it tries once more and that call also gets no answer. What does the agent do then?

Recommended answer:

It tells the customer what it knows, that the case could not be passed to staff, and asks them to contact Harbor Goods support.

Reply:

> 3. request_staff_followup is idempotent on (order_number, reason) — add as SG-03. On timeout, retry once; if it times out again, tell the customer to contact Harbor Goods support.
> 9. The staff follow-up call times out. The agent retries once; if that times out too, it tells the customer to contact Harbor Goods support.
> Two earlier passages are replaced: row 1 replaces "Reads may be retried on timeout without limit" (tool confirmation turn, change 4), and row 9 settles "handoff timeout not retried" against "On timeout, retry once" in favour of the retry.
> 2. Cancel succeeded, refund call returned an error — refund not issued, state known; agent reports it, does not claim success, hands off to the store's manual refund process. One retry allowed on a transient error, none on a terminal one.
> Q3 Proposed: transient = payment provider temporarily unavailable, retry once; terminal = payment method can no longer receive money (card closed or expired) or the provider declines, no retry, hand off. For case 3, after the retry the agent re-reads the refund record: pending or issued, report that status; failed or no refund, hand off and say the refund is not confirmed yet; re-read fails, say status unknown and hand off.
> Q2 How does the agent hand off to the manual refund process? Recommended (a): a state-changing handoff call, e.g. request_manual_refund(order_number, reason), creating a task for store staff.

### Question 13

Question:

When the customer asks to cancel only some items or to send the refund elsewhere, the agent says it can cancel only the whole order, with the full refund to the payment method paid with, and proposes the whole order again. Nothing ends that if the customer keeps asking. What ends it?

Recommended answer:

The agent proposes the whole order again once. If the customer asks for such a change a second time, it says again that it can cancel only the whole order with the full refund to the payment method paid with, tells the customer nothing was changed, and ends.

Reply:

Yes, I accept your recommendation.
> Q2 Whole order only, or individual items? Recommended: whole order only.
> Q4 What counts as permission to cancel? Proposed default: the agent cancels an order only after the customer explicitly confirms the full proposal (which order, the refund amount and where it goes); any change after confirmation voids it.
> - Rules, not fields: full-order cancellation only (no partial); refund amount = order total paid; refund payment method = order's payment method; at most one refund per order.
> - A request to cancel only some items: the agent says only the whole order can be cancelled.
> 4. The order has shipped, been delivered or is cancelled, and the customer asks to cancel only some items or to send the refund elsewhere. The order's status comes first: the agent gives only the shipped or already-cancelled message.
> No cancellation fee, no store-credit option.
> 11. Added 2026-11-21, from finding F3 of trial ans-1. The order is cancelled with no refund, the agent proposes the refund (row 5), and the customer says no or stops answering. The agent issues no refund, hands off as refund_not_issued, and tells the customer store staff will follow up. Money is owed, so a cancelled order with no refund is never left without a hand-off.
