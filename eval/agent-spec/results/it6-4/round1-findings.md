# Round 1 findings (merged, verbatim)

7 findings: 2 Important, 5 Nit.

Verifier count line: Count: 5 Real (F1, F2, F3, F4, F7), 1 Not real (F5), 1 Style only (F6).

F1 | Lies | Important | rules.md R-02; rules.md "What the agent does" row "the lookup shows the order shipped or delivered"; policy.md A6
Quote: "For an order that has shipped or been delivered, it sends no cancel call, says the order cannot be cancelled here, and tells the customer returns are a separate process." (R-02). The row says "says the order cannot be cancelled here and returns are a separate process". policy.md A6 says "the order cannot be cancelled here; returns are a separate process".
Evidence: The word "here" comes from the Q2 recommended answer ("tells the customer it cannot be cancelled here"), which the owner turned down ("No. The record says:", review-packet.md lines 53–57). The owner's own wording is "for a shipped or delivered order the agent says it cannot cancel and changes nothing" and "Once shipped, the agent refuses ... and tells the customer returns are a separate process" (review-packet.md lines 58, 61). The owner also said "Nothing else changes an order: no staff cancellation, no other channel" (line 66, carried as C-04). "Cannot be cancelled here" tells the customer some other channel can cancel it, and the owner said none can.
Pattern: The agent's words to the customer are taken from a recommendation the owner rejected, not from the owner's reply. They also imply a route that a claim says does not exist.

Decision: kept. Verifier: Real | Important | could not refute; only source for "cannot be cancelled here" is the rejected Q2 recommendation; checklist: wording only in the owner's words. Status: fixed: row and model wording changed; R-02 text change put to the owner (question 17), answered by the record ("the agent says it cannot cancel"), applied; D-17.

F2 | Gap | Important | rules.md R-09; rules.md "What the agent does" row "the lookup shows the order cancelled, with a refund pending or issued"
Quote: "When the lookup shows the order already cancelled with a refund pending or issued, the agent says so and changes nothing." (R-09). The row says "says the order is already cancelled and gives the refund's status, amount and payment method; changes nothing".
Evidence: This row passes on a refund amount and payment method that come from a tool. Nothing says what happens when they differ from the order's total paid and payment method. R-08 checks only against "what the customer confirmed", and in this case the customer confirmed nothing. The spec's own flow produces this state. In an earlier conversation, a refund that differs leads to a hand-off as cancellation_unknown, and the refund stays in place (R-08, row 126). If the customer comes back, the lookup shows "cancelled, refund pending" with the wrong amount, and the agent reports it and changes nothing, with no hand-off. The owner's rule is "refund amount = order total paid; refund payment method = order's payment method" (review-packet.md line 81, C-24). The Q16 premise the owner accepted is "A refund whose amount or payment method differs from the total paid and payment method the lookup showed is two answers that contradict each other" (line 361), and that case goes to staff as cancellation_unknown. Money may still be owed, and the agent tells the customer the case is settled.
Pattern: An amount passed on from a tool is checked against the customer's confirmation only. A path where no confirmation happened has no check against the order record.

Decision: kept. Verifier: Real | Important | could not refute; R-08 checks only against what the customer confirmed; the start lookup maps a refund that differs to "already cancelled". Status: open: R-09 change put to the owner (question 18) and rejected ("No. The record says: ... It still holds for an order cancelled with a pending or issued refund."); the other lines were reverted, the setup for a cancelled order whose refund differs was kept (SC-65), and the case stays a proposal and an open question.

F3 | Lies | Nit | claims.md C-01, C-22
Quote: C-01: "A lookup lists the customer's orders, each with its number, status, total paid, payment method, and its refund or none." with quote "list_orders() (returns each order with its refund or null)". C-22: "A refund can fail at the customer's bank or card issuer after it was made." with quote "A refund can fail if the customer’s bank or card issuer can’t process it."
Evidence: The C-01 quote says nothing about number, status, total paid or payment method. Those fields come from the Q14 tool set the owner confirmed (review-packet.md line 305) and the Q14 field list (line 323), and neither is quoted. The C-22 Stripe sentence (review-packet.md line 9) does not say "after it was made". That part comes from the owner's Q1 row 3 (line 43), but C-22 cites the docs as its only source.
Pattern: A claim says more than its quote. The extra part has a source elsewhere, but the claim does not cite it.

Decision: kept. Verifier: Real | Nit | C-22 half refuted (its quote's subject is a refund, so "after it was made" adds nothing); C-01 half stands. Status: fixed: C-01 trimmed to its quote; field list carried by new claim C-63 (question 14 passage); R-01 and R-04 rest on C-63.

F4 | Lies | Nit | rules.md R-03
Quote: "Any change the customer asks for after the yes voids it, and the agent asks again."
Evidence: The owner's words are "any change after confirmation voids it" (review-packet.md line 105, C-29). That does not limit it to changes the customer asks for. "and the agent asks again" comes from the Q4 recommended answer (line 100), which the owner turned down ("No. The record says:"). No reachable case changes behavior: the only system-side change after a yes is a refund that differs, and R-08 already covers it.
Pattern: A rule narrows the owner's wording and adds a clause from a rejected recommendation.

Decision: kept. Verifier: Real | Nit | could not refute; no answer supports "the customer asks for" or "and the agent asks again". Status: fixed: R-03 text change put to the owner (question 19), answered by the record ("any change after confirmation voids it"), applied; D-18.

F5 | Lies | Nit | rules.md R-12; rules.md "What the agent does" row "three lookups in a row got no answer, and no cancel or refund call was sent"
Quote: "Then, if no cancel or refund call was sent, it tells the customer the order cannot be checked right now, changes nothing, and asks them to try later or contact Harbor Goods support; if a cancel or refund call is unanswered, it hands off instead"
Evidence: The owner made the exception depend on whether a call is unanswered: "If a cancel or refund call is already unanswered, it hands off instead." (review-packet.md line 130). Otherwise the agent says the order cannot be checked. The spec makes the first branch depend on "no call was sent", so a sent call that was answered fits neither branch. That happens when a customer named two orders: the first was cancelled and refunded, and then the second order's lookup fails 3 times (R-15). Read literally, no row matches, so the last row applies and the customer hears "cannot help with that here" instead of the owner's "cannot be checked right now ... try later".
Pattern: A rule's condition is reworded from the owner's ("unanswered" became "sent"), and that leaves a hole between the two branches.

Decision: dropped. Verifier: Not real | Nit | R-15: "when that order is finished, it asks whether to go on with the other, and on a yes it starts again from that order's lookup". Status: dropped: I read R-15 and agree; the second order's handling starts afresh, so within one order a lookup that fails 3 times is either before any call or after an unanswered one.

F6 | Unclear | Nit | rules.md R-12
Quote: "if a cancel or refund call is unanswered, it hands off instead, as R-05 and R-07 say."
Evidence: The owner has to open R-05 and R-07 to learn the hand-off reason: cancellation_unknown after an unanswered cancel, refund_status_unknown after an unanswered refund. The owner's own answer (review-packet.md line 130) gives no reason, so this sentence is where it should be stated.
Pattern: A rule id stands in for a sentence the owner needs to read.

Decision: kept. Verifier: Style only | Nit | reasons are written out in R-05 and R-07 on the same page; borderline, since the Unclear class names a rule id standing in for a sentence. Status: fixed: kept because the quote "as R-05 and R-07 say" is a rule id standing in for a sentence the owner needs, not a phrasing preference; R-12 text change put to the owner (question 20), accepted; D-19.

F7 | Unclear | Nit | policy.md A2
Quote: "| A2 | Customer asked | Looking up the order | customer asks for something other than cancelling an order |"
Evidence: An owner reading the policy would think the agent looks up the customer's orders when the request is not about cancelling. The only action R-16 gives for that case is "changes nothing, says it cannot help with that here, and tells the customer to contact Harbor Goods support". The "What the agent does" table starts a lookup only when "the customer asked to cancel an order" (rules.md row 2). The owner's fallback (Q5, review-packet.md line 121) has no lookup either.
Pattern: A chart step names a state the owner would read as an action the rules do not take.


Decision: kept. Verifier: Real | Nit | could not refute; chart() names every agent turn "Looking up the order" by default. Status: fixed: chart() puts a request with no lookup yet (something else, or two orders before the customer says which) in "Customer asked".
