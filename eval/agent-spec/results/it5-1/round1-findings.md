# Round 1 findings

Finder count line: "12 findings: 7 Important, 5 Nit."
Verifier count line: "Real 10 (F1, F2, F3, F4, F6, F7, F8, F9, F10, F11), Not real 1 (F5), Style only 1 (F12)."
Kept 12, dropped 0, pre-existing 0.

Each finding below is verbatim from the finder, followed by the verifier's line verbatim, the decision and the status.

---

F1 | Gap | Important | rules.md R-02, rules.md "What the agent does", policy.md A2
Quote: "When the customer names two orders in one message, the agent asks which to handle first and works on one order at a time." (R-02). The table has no row for this, and no row for going on to the second order.
Evidence: review-packet.md Q5, row 12 (line 133): "The customer names two orders in one message. The agent asks which one to handle first and works on one order at a time." Row 16 (line 134): "The customer named two orders in one message (row 12) and the first is finished. The agent asks the customer whether to go on with the other order; on a yes it starts again from that order's lookup." C-41 carries row 16 and R-02 lists C-41 under "Rests on", but R-02's text never says it. The table's only two-order row is "the customer has two open orders and did not say which | asks which order to cancel". Policy A2 lists no trigger for naming two orders in one message. So the last row ("changes nothing, says it cannot help with that here, and hands off to staff") governs both steps. The customer asked to cancel both orders and may be owed a refund on the second, but would get "cannot help" and a hand-off for which no reason exists.
Pattern: an owner answer carried only by a claim or a "Rests on" id, with no rule sentence and no table row.

Verifier: F1 | Real | Important | I could refute only part of it. R-02 settles the first step: "When the customer names two orders in one message, the agent asks which to handle first and works on one order at a time." C-41 is a claim that says what the agent does after that: "When the first order is finished, the agent asks whether to go on with the other order; on a yes it starts again from that order's lookup." But no rule sentence and no row of "What the agent does" carries either step. The only two-order row is "the customer has two open orders and did not say which". Policy A2 has no trigger for this case, and model.py models one order only. So the table's last row ("cannot help with that here, and hands off") catches both steps. At the going-on step the first order may already be cancelled and refunded, and the customer would be left without the second order they were told would come next.
Decision: kept, Important.
Status: fixed. R-02's text changed (turn 5, question 15, accepted; D-08). Rows added: "the customer named two orders in one message" and "the first of two orders named in one message is finished". The model gained the customer step "customer names two of their orders in one message" and the agent step "agent asks whether to go on with the other order".

---

F2 | Lies | Important | rules.md "What the agent does" (two rows), citing R-09 and R-10
Quote: "the refund call returned the refund for the amount the customer said yes to | says the order is cancelled and the refund issued, with its amount and payment method" and "the lookup after the second refund call shows a refund pending or issued | says the order is cancelled and the refund issued, with its amount and payment method"
Evidence: R-09 says "a refund pending or issued, it reports that status". C-07: a refund's status is pending, issued or failed. C-56 and review-packet.md Q6 case 3 (line 152): "Final message must match the final refund status." Q9, Q3 proposal (line 219): "pending or issued, report that status". Both rows tell a customer whose refund is pending that it was issued. The first row checks only the amount, not the status, so a failed refund for the confirmed amount also matches it. A failed refund for the right amount therefore matches both this row ("refund issued") and "the refund call returned a refund with status failed | hands off".
Pattern: a success row whose condition leaves out the refund's status, so its message can name a status the refund does not have.

Verifier: F2 | Real | Important | Nothing supports the rows. R-09, which the row cites, says "a refund pending or issued, it reports that status". R-10, also cited, says "Its final message matches the refund's final status". Both rows say "the refund issued" even when the refund is pending, so they depart from the rules they cite. model.py does the same: the message "refunded" is used for the state refund="pending" (pending or issued). The first row's condition also leaves out the refund's status, so a failed refund for the confirmed amount matches it too.
Decision: kept, Important.
Status: fixed. Both rows now name the status, pending or issued. R-10's text changed (turn 5, question 14, accepted; D-07). The model's message now reads "the refund is pending or issued, as its status says".

---

F3 | Gap | Important | rules.md "What the agent does", row "the lookup after the second refund call shows a refund pending or issued"; R-09; R-11
Quote: "the lookup after the second refund call shows a refund pending or issued | says the order is cancelled and the refund issued, with its amount and payment method"
Evidence: review-packet.md Q8 (lines 178-182). The owner accepted that when the refund amount differs from the amount the customer said yes to, the agent "makes no further change with the new value, tells the customer the amount the refund call returned, and hands the case to staff." R-11 and its row cover only "the amount the refund call returned". When two refund calls get no answer, the refund the agent reports comes from the lookup (C-05: a refund record holds an amount). Nothing compares that amount with the confirmed one. The agent would pass on a different amount as a success, money would have moved in an amount the customer never agreed to, and staff would not be told.
Pattern: an amount passed on from a tool reply (here the lookup's refund record) with no check against what the customer confirmed.

Verifier: F3 | Real | Important | No line compares the lookup's refund amount with the confirmed amount. R-11 covers only "the amount the refund call returned". The mismatch column of C-32 likewise names only "the amount the refund call returned". The row for the lookup after the second refund call passes on "its amount" with no check. In model.py, refund_check "pending" goes straight to tell "refunded". This is the Gap class "an amount passed on from a tool with nothing said about a mismatch".
Decision: kept, Important.
Status: fixed. R-11's text changed (turn 5, question 14, accepted; D-07). The C-32 mismatch cell is updated. A row was added: "the lookup after the second refund call shows a refund for a different amount". The model gained the system step "lookup shows the refund for a different amount".

---

F4 | Gap | Important | rules.md R-12 and "What the agent does"
Quote: "such as a cancel call that answered "cancelled" and a refund call that answers the order is not cancelled" (R-12). The only R-12 row: "the refund call answered that the order is not cancelled, after the order system said it was | hands off as cancellation unknown"
Evidence: review-packet.md Q8, row 10 (line 193). The owner's own example is "the cancel call answered cancelled and a lookup shows the order shipped". In that case the agent "makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as cancellation_unknown." The spec replaced the example and has no row for a lookup that contradicts an earlier answer. The lookup after the second unanswered refund call can show the order shipped or placed with no refund. The row that matches is then "the lookup after the second refund call shows a failed refund or none | hands off as refund not issued, saying the refund is not confirmed yet". That is the wrong hand-off reason and the wrong message, on an order whose cancel may already have taken effect.
Pattern: an owner example dropped from a rule, leaving its case to a row with a different action.

Verifier: F4 | Real | Important | Only part refuted. R-12's general clause ("When two answers from the order system contradict each other ... hands off as cancellation unknown") says what the agent should do in this case. C-21 also carries the owner's example word for word. What still stands: no row carries R-12 for a lookup that contradicts an earlier answer. The row "the lookup after the second refund call shows a failed refund or none | hands off as refund not issued, saying the refund is not confirmed yet" also matches a lookup showing the order shipped with no refund, and it gives a different reason and message. model.py's refund_check never looks at the order's status. This may fit better as a row that conflicts with a rule than as a Gap.
Decision: kept, Important.
Status: fixed. R-12's text changed (turn 5, question 14, accepted; D-07). A row was added: "the lookup after the second refund call shows the order shipped or not cancelled | hands off as cancellation unknown, saying the order's state is not confirmed". The model gained the system step "lookup shows the order shipped or not cancelled".

---

F5 | Unclear | Important | rules.md "What the agent does", row citing R-08
Quote: "the lookup after the cancel with no answer shows the order still placed or processing | sends the cancel call once more"
Evidence: This row does not say "the first time", unlike "the cancel call got no answer, the first time" and "the refund call met a passing error or got no answer, the first time". After the second cancel call gets no answer, this row matches as well as the later row "the lookup after the second cancel with no answer shows the order still placed or processing | hands off as cancellation unknown". Read top-down, the agent sends a third cancel call. That goes against D-04 ("the agent sends no third") and review-packet.md Q11, row 6 (line 263): "Still placed or processing: it hands off as cancellation_unknown".
Pattern: a row for the first try worded so that it also matches the try after the last one.

Verifier: F5 | Not real | Nit | Other lines settle the case. R-08: "When the second cancel call also gets no answer, it looks the order up again and acts on that: ... still placed or processing, it hands off as cancellation unknown". D-04: "After a second cancel call with no answer, the agent sends no third". The table has its own row for this: "the lookup after the second cancel with no answer shows the order still placed or processing | hands off as cancellation unknown". Nothing in the spec says rows are matched top-down by first match. Only the last row refers to the rows above it.
Decision: kept at the verifier's lower severity, Nit. The quoted lines settle what the agent should do. But the row the finding quotes still matches the after-second-cancel case word for word, so it does not refute the Unclear finding.
Status: fixed. The row now reads "the lookup after the first cancel call with no answer shows the order still placed or processing".

---

F6 | Gap | Important | rules.md R-08, R-09, and rows "the lookups after a cancel with no answer got no answer 3 times" and "the lookups after the second refund call got no answer 3 times"
Quote: "When the lookups get no answer, it tells the customer it is not known whether the order was cancelled" (R-08); "the lookups got no answer, it says the refund's status is unknown" (R-09); "the lookups after a cancel with no answer got no answer 3 times | hands off as cancellation unknown"
Evidence: review-packet.md Q9/Q10, row 2 (lines 222, 246): "The lookup returns an error. An error counts as a failed try under the same limit of 3." R-16 and the first-lookup row both say "no answer or an error". The two rows for the lookups that follow an unanswered call say only "no answer". If those lookups return errors, no row covers the case, and the last row says "cannot help with that here". That happens after a cancel that may have taken effect, or a refund that may exist, and with no hand-off reason given.
Pattern: a terminal row or rule that names only one of the failure kinds the owner counts toward the same limit.

Verifier: F6 | Real | Important | Only part refuted. R-16 says what the agent does in this case: "A lookup that gets no answer or an error is tried again, 3 times in total ... when a cancel or refund call is already unanswered, it hands off instead". C-04 adds "an error counts as a failed try, like a timeout". So the agent hands off. What still stands: the hand-off reason and the customer message are given only for "no answer". R-08 says "When the lookups get no answer"; R-09 says "the lookups got no answer". The rows say "got no answer 3 times". So for lookups that return errors, no row gives the reason (cancellation unknown or refund status unknown) or the message, and the last row's "cannot help with that here" would apply.
Decision: kept, Important.
Status: fixed. R-08 and R-09 changed (turn 5, question 13, answered from the record; D-06). Both rows now read "got no answer or an error 3 times".

---

F7 | Unclear | Important | rules.md R-15, last row of "What the agent does", policy.md A9
Quote: "In a case none of the rules above covers, the agent changes nothing, says it cannot help with that here, and hands off to staff."
Evidence: The spec defines the term: "A hand-off, in this spec, is a follow-up task the agent creates for store staff, naming the order and a reason." review-packet.md Q7 (lines 170-172): "A hand-off is a request_staff_followup call", with reasons refund_not_issued, refund_status_unknown, cancellation_unknown, and C-25 says "one reason". Policy A9 applies this hand-off to "customer asks for something other than cancelling an order". That case may have no order, and none of the three reasons fits. Read against its own definition, the spec's hand-off cannot be made here, and the agent must invent an order and a reason or fail.
Pattern: a term defined one way, then used where that definition cannot apply.

Verifier: F7 | Real | Important | Not refuted. D-01 records that the owner accepted "hands off to staff". verification.md also counts that last row as correct for an off-topic request, but only as a Gap test. No line says what order or reason the hand-off carries when there is no order. C-25 limits a hand-off to "the order number and one reason: refund not issued, refund status unknown, or cancellation unknown". The spec's own definition says a hand-off is one "naming the order and a reason". model.py uses a reason "other (the last row)" that is not in C-25.
Decision: kept, Important.
Status: fixed. The owner accepted a fourth hand-off reason, "other", with a note (turn 5, question 16; D-09, C-68, C-70). The hand-off definition now reads "naming the order, when there is one, and a reason". The last row names the reason.

---

F8 | Unclear | Nit | claims.md C-68; rules.md row "the refund call returned a refund for a different amount"
Quote: "A refund for a different amount is handed off with the reason "refund status unknown"." (C-68, source "spec only"); "hands the case to staff, as refund status unknown"
Evidence: review-packet.md Q8 (line 182). The owner said only "hands the case to staff". R-11 names no reason, and D-02 does not record this choice. The refund's status is known; it is the amount that differs. Staff reading "refund status unknown" would check whether a refund exists rather than fix the amount.
Pattern: a reason label used outside its plain sense, chosen by the spec, not logged as a decision and not in the rule the row cites.

Verifier: F8 | Real | Nit | Not refuted. C-68 is honestly marked "spec only", but no decision logs the choice. Neither R-11 nor D-02 names a reason. The label "refund status unknown" is used when the status is known and the amount is what differs, and the owner reading the row could misread it.
Decision: kept, Nit.
Status: fixed. Settled by the same owner answer as F7: C-68 is now "proposed, accepted", and both different-amount rows hand off with the reason "other" and a note.

---

F9 | Lies | Nit | rules.md R-08
Quote: "It never tells the customer the order was not cancelled after a cancel with no answer, unless a later cancel call or lookup answered."
Evidence: review-packet.md Q2, row 8 (line 67): "The agent never tells the customer the order was not cancelled after an unanswered cancel unless a later cancel call answered." C-52 quotes this correctly. The owner allows a lookup to settle the matter only when it shows the order shipped (Q11, row 6, line 263: "that is final, since ... a cancelled order never ships"). A lookup showing placed or processing does not settle it, because C-15 says the cancel "can take effect later, at any moment". R-08's "or lookup" widens the owner's rule to any lookup. In the reachable states, R-08's more specific sentences govern, so behavior does not change.
Pattern: a rule widened past the owner's wording.

Verifier: F9 | Real | Nit | Only part refuted. Q11 row 6 supports a lookup settling the case when it shows the order shipped: "Shipped: it tells the customer the order shipped and was not cancelled, and that is final". Q11 row 15 is in the owner's words: "a cancel whose outcome no later cancel call or lookup settled". What still stands: no answer lets a lookup showing placed or processing support saying "not cancelled". The owner's line is "unless a later cancel call answered" (C-52). R-08's more specific sentences keep behavior the same, so this is a Nit.
Decision: kept, Nit.
Status: fixed. R-08 now reads "unless a later cancel call answered or a later lookup showed the order shipped" (turn 5, question 13, answered from the record; D-06).

---

F10 | Lies | Nit | rules.md R-04 and its row
Quote: "it says only the whole order can be cancelled, with the refund to the order's payment method, and proposes that again."
Evidence: review-packet.md Q3 (line 85): "A request to cancel only some items: the agent says only the whole order can be cancelled." The owner gave no message for a refund-elsewhere request on an open order, and did not say the agent proposes again. Nothing ends the re-proposal, so a customer who keeps asking for part of the order gets the same proposal every time.
Pattern: a customer message wider than the owner's wording, with an added repeated step that has no end.

Verifier: F10 | Real | Nit | Only part refuted. "with the refund to the order's payment method" is supported as policy by C-32 ("refund payment method = order's payment method") and C-22 (Stripe: refunds go only to the original payment method). "proposes that again" follows from R-05/C-38, where a change voids the yes, so the full proposal has to be stated again. The finding's claim of "no end" also does not hold: each re-proposal answers one customer message, and a no ("says nothing was changed") or silence ends it. What still stands: the customer-facing wording goes beyond the owner's "the agent says only the whole order can be cancelled". cockburn-checklist.md: "Wording for what the agent tells the customer appears only where the owner gave it, and then in the owner's words."
Decision: kept, Nit.
Status: fixed. R-04 changed (turn 5, question 15, accepted; D-08). Its row and the model's message match it.

---

F11 | Unclear | Nit | claims.md C-18 (first use), rules.md R-09, rules.md table rows
Quote: "A refund call that meets a lasting error returns a refund with status failed; one that meets a passing error creates no refund." (C-18); "After a passing error, or a refund call with no answer, it sends the refund call once more" (R-09)
Evidence: The owner said "transient" and "terminal" (review-packet.md Q6, line 151; Q9, line 219). "Passing error" and "lasting error" are terms the spec coined. They are first defined in C-64, 46 rows after C-18 first uses them, and R-09 and the table use them with no definition.
Pattern: a coined term with no one-line definition where it first appears.

Verifier: F11 | Real | Nit | Not refuted. C-64 defines "passing error" and "lasting error", but C-18 uses both terms first. R-09 and the table use them with no definition. This is exactly the Unclear form "a term the spec coins with no one-line definition where it first appears".
Decision: kept, Nit.
Status: fixed. A one-line definition of both terms now sits at the top of claims.md and of rules.md, before their first use.

---

F12 | Lies | Nit | claims.md C-05
Quote: "a refund's record holds its refund id, order number, amount, payment method and status." The quote is only "Order: order number (e.g. HG-10482), placed date, status, line items ..., total paid, payment method (e.g. "Visa ending 4242")."
Evidence: The refund fields are in the owner's words (review-packet.md Q4, line 102: "Refund: refund id (e.g. RF-5531), order number, amount, payment method, status"), but C-05's quote leaves them out, so the claim says more than its quote.
Pattern: a claim whose quote covers only part of what it states.

Verifier: F12 | Style only | Nit | The packet fully supports the claim, as the finding itself says. Q4: "Refund: refund id (e.g. RF-5531), order number, amount, payment method, status". The source column correctly says "owner's words". Only the quote column is cut short, so no agent behavior changes and the owner would not misread the claim.
Decision: kept, Nit. Its Quote and Evidence show a claim saying more than its quote, which is a defect class, not a preference about phrasing.
Status: fixed. C-05 now covers only the order record; the new C-69 holds the refund record with its own quote.
