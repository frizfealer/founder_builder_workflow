# Round 1 findings (it6-3)

Finder count line: "10 findings: 4 Important, 6 Nit."
Verifier count line: "Count: 7 Real, 1 Not real, 2 Style only."
Kept 9, dropped 1. Drop rate: Important 0/4, Nit 1/6.

Each finding below is the finder's text, verbatim, followed by the verifier's verdict line (verbatim), the decision and the outcome.

---

F1 | Gap | Important | rules.md R-14, "What the agent does" row "the refund call answered with an amount that differs...", claims.md C-55
Quote: "When the refund call returns an amount that differs from the one the customer said yes to, the agent makes no further change, tells the customer the amount the refund call returned, and hands the case to staff."
Evidence: The hand-off is a follow-up call. Per C-15 it needs one of three reasons: refund_not_issued, refund_status_unknown or cancellation_unknown. The owner turned down a fourth reason, refund_amount_differs (Q10: "No. The record says: ... The reason is one of `refund_not_issued`, `refund_status_unknown`, or `cancellation_unknown`"). The owner also turned down refund_not_issued for this case (Q14: "No. The record says: ..."). The spec logs the reason as "missing ... nobody" (C-55), yet R-14 and its table row still tell the agent to hand off. This is a case where money has already moved by a wrong amount, and an agent built from the spec cannot make the call it is told to make. Q14's reply ends by quoting the contradiction rule, which "hands off as cancellation_unknown". That may be the owner's answer, but no rule or decision records it, so it has to go back to the owner.
Pattern: A rule requires a tool call whose required argument is recorded as unresolved. Every hand-off must name a reason the follow-up call accepts.

Verifier: F1 | Real | Important | I could not refute it. claims.md C-55 itself records the follow-up reason for this hand-off as "missing ... nobody". C-15 and the owner's reply to Q10 allow only three reasons. The owner said "No" to the refund_not_issued recommendation in Q14. model.py fills the gap with an invented reason, `reason_open`. R-14 and its row in "What the agent does" still tell the agent to make a follow-up call it cannot fill in, in a case where money has already moved.
Decision: kept (Important).
Outcome: fixed. Rule change put to the owner in the step-4.5 turn (interview question 16); accepted. R-14 now hands off as refund_status_unknown; C-55 is now a proposed-accepted claim; D-11 logged; model uses refund_status_unknown.

---

F2 | Gap | Important | rules.md R-09, "What the agent does" row "the lookup after the second refund call shows a refund pending or issued"
Quote: "pending or issued, it reports that status"; row: "the lookup after the second refund call shows a refund pending or issued | reports the refund's status | R-09, R-13"
Evidence: After a confirmed cancel-and-refund, the refund amount can reach the agent from the lookup instead of the refund call (Q8: "after the retry the agent re-reads the refund record: pending or issued, report that status"). R-14 checks only an amount "the refund call returns". Nothing says what the agent does when the lookup's refund amount differs from the amount the customer said yes to (Q7: hand the case to staff). The agent would report a wrong amount as final.
Pattern: An amount passed on from a tool with no mismatch check. Every path that reports a refund the customer confirmed, from the refund call or from a lookup, needs the R-14 check.

Verifier: F2 | Real | Important | I could not refute it. R-14, D-03 and the R-14 row of "What the agent does" all apply only to an amount "the refund call returns". R-09 ("pending or issued, it reports that status") and its row ("the lookup after the second refund call shows a refund pending or issued | reports the refund's status") have no amount check. R-13 makes it worse: it tells the agent to state the amount "as the refund call or the lookup returned them". model.py has a branch for a differing amount after the lookup, but it never runs, because a refund call that gets no answer and still makes a refund always makes one for the confirmed amount there. Nothing in rules.md carries that branch. Q10 confirms the lookup returns the refund's amount.
Decision: kept (Important).
Outcome: fixed. Same accepted R-14 change (question 16) covers the lookup after a second refund call; the R-09 lookup row now reads "for the amount the customer said yes to" and the R-14 row covers both sources; the model gained "refund call gets no answer (refund of another amount made)", so the lookup branch is reachable; scenarios SC-49 and SC-50 added.

---

F3 | Unclear | Important | rules.md R-10, "What the agent does" rows "a lookup got no answer or an error, fewer than 3 tries so far" and "the third lookup failed..."
Quote: "The agent tries a lookup at most 3 times; a lookup that answers with an error counts as a try. After the third failed try..."
Evidence: The agent looks the order up at several points: the first lookup (R-01), after each unanswered cancel call (R-08, twice), after the second refund call (R-09), and once per order when the conversation handles several (R-02, C-57: "each with its own lookup"). The rule never says whether the 3 tries count per lookup or across the conversation, or whether a lookup that answers resets the count. Read across the conversation, two failed tries at the first lookup followed by one failure after an unanswered cancel would end the lookups early and force a hand-off. The owner said only "The lookup keeps timing out. The agent tries 3 times in total" (Q8).
Pattern: A retry limit with no stated scope. Each limit should say what it counts and when the count starts again.

Verifier: F3 | Real | Important | Some table rows answer part of this. "the lookups after the second refund call failed 3 times" and "the lookup after the second unanswered cancel ... or its lookups failed 3 times" count tries per occasion, but only for those two lookups. model.py also says the count is per occasion (`tries: int = 0 # failed lookups in this ctx`, reset in `lookup()`), but model.py is not on the owner's reading list in index.md. What still stands: rules.md never says whether R-10 counts per lookup or per conversation for the first lookup, for the lookup after the first unanswered cancel, or across several orders (R-02, C-57).
Decision: kept (Important).
Outcome: fixed. Rule change put to the owner (question 17), accepted: "Each time the agent looks an order up, it tries at most 3 times, and the count starts again at the next lookup". D-12 logged. The model already counted per lookup.

---

F4 | Unclear | Important | rules.md R-02, R-12; claims.md C-57; Decisions D-10
Quote: "an order already settled in the conversation is not proposed again" (R-02); "a cancel whose outcome no later cancel call or lookup settled" (R-12)
Evidence: "Settled" is never defined. It is used in two different senses: an order done with in the conversation (R-02, C-57, D-10) and a cancel outcome confirmed by a later call (R-12). The owner cannot tell whether an order the customer said no to, or one that was handed off, or one where the follow-up call failed (R-11), counts as "settled". So the owner cannot tell whether the agent will propose it again if the customer comes back to it later. The term comes from the Q13 recommendation, which gives no definition either.
Pattern: A term coined without a one-line definition where it first appears, and used in two senses.

Verifier: F4 | Real | Important | The R-12 use of "settled" ("a cancel whose outcome no later cancel call or lookup settled") is the owner's own wording, from Q3 row 15, in its everyday sense. That part of the finding is refuted. What stands: in R-02, C-57 and D-10, "an order already settled in the conversation is not proposed again" is never defined. Q13 does not define it either. An agent built from the spec could not tell whether an order the customer said no to, or one that was handed off, may be proposed again.
Decision: kept (Important), for R-02, C-57 and D-10; the R-12 part refuted as the verifier says.
Outcome: fixed. Rule change put to the owner (question 18), accepted: R-02 now names which orders are not proposed again. D-13 logged; C-57 and D-10 no longer use "settled".

---

F5 | Lies | Nit | policy.md A14, A15
Quote: "agent tells the customer: the refund amount needs a check; store staff will follow up" and "agent tells the customer: the refund amount needs a check; contact Harbor Goods support"
Evidence: This wording comes from the Q14 recommendation ("refund_not_issued, and the agent tells the customer the refund amount needs a check and store staff will follow up"), which the owner answered "No". R-14 and the owner's Q7 answer say only that the agent "tells the customer the amount the refund call returned, and hands the case to staff".
Pattern: Customer-facing wording taken from a recommendation the owner turned down.

Verifier: F5 | Real | Nit | I could not refute it. "the refund amount needs a check" in A14 and A15 is the wording of the Q14 recommendation, which the owner answered "No". The owner's wording (Q7, carried into R-14 and C-48) is only "tells the customer the amount the refund call returned, and hands the case to staff". model.py's `HANDOFF_SAYS["reason_open"]` is where the extra wording comes from.
Decision: kept (Nit).
Outcome: fixed. The model's messages after a hand-off now use only the owner's words per reason; after a differing amount the agent has already told the amount and adds nothing (policy.md regenerated).

---

F6 | Lies | Nit | policy.md A14, A15; rules.md R-11, "What the agent does" rows "the follow-up call answered that the task was created" and "the second follow-up call got no answer"
Quote: "agent tells the customer: the cancellation is not confirmed; store staff will follow up"; R-11: "it tells the customer to contact Harbor Goods support, with what it knows about the order and its refund."
Evidence: The spec's customer messages depart from the owner's words in three places:
- Q3 row 6 says "tells the customer the cancellation is not confirmed and store staff will check". R-08 keeps "will check"; policy.md A14 says "will follow up".
- For contradicting answers, the owner's message is "tells the customer the order's state is not confirmed" (Q14 reply, R-16). policy.md has no such line; the cancellation_unknown hand-off offers only "the cancellation is not confirmed".
- Q9's owner wording is "tell the customer to contact Harbor Goods support". R-11 adds "with what it knows about the order and its refund", and row 135 adds "what is not confirmed", which the owner did not say.
Pattern: The words the agent tells the customer differ from the owner's words.

Verifier: F6 | Real | Nit | Sub-point (b) is refuted. The owner's line for answers that contradict each other is carried by R-16 and its row: "tells the customer the order's state is not confirmed". It is missing from policy.md because that state is never reached, as SC-46 says: "the contradiction cannot be reached". Sub-points (a) and (c) stand: (a) For cancellation_unknown, Q3 row 6 and C-39 say "store staff will check". A14 and the "task was created" row say "will follow up". (c) Q9 says only "tell the customer to contact Harbor Goods support". R-11 adds "with what it knows about the order and its refund", and its row adds "what is not confirmed".
Decision: kept (Nit), sub-points (a) and (c); sub-point (b) refuted as the verifier says.
Outcome: fixed. (a) the cancellation_unknown message is now "the cancellation is not confirmed and store staff will check" and the "task created" row gives each reason's message in the owner's words; (c) R-11 change put to the owner (question 19, answered from the record with the owner's passages); applied as D-14; the "second follow-up call" row now says only "tells the customer to contact Harbor Goods support".

---

F7 | Lies | Nit | claims.md C-19
Quote: "A refund can fail at the customer's bank after it was issued."
Evidence: The quoted source is "A refund can fail if the customer's bank or card issuer can't process it." (docs.stripe.com/refunds, "Handle failed refunds"). The quote says nothing about "after it was issued". The timing comes from the owner (Q1 point 3), not from the docs the claim cites.
Pattern: The claim says more than its quote.

Verifier: F7 | Style only | Nit | The content of C-19 is the owner's own: Q1 point 3 says "A refund fails at the customer's bank after the order system returned it as issued or pending". C-20 says acting on it "is not the agent's job". The defect is only that the claim cites the Stripe quote instead of the owner's words. It changes no agent behavior, and the owner would not misread it.
Decision: kept (Nit). The finding is a claim that says more than its quote, a Lies case by definition, not a preference about phrasing.
Outcome: fixed. C-19 now says what its quote says. The same pattern fixed in C-11 (quote extended to the passage that says repeated calls return the same refund), C-32 (quote extended to "An already cancelled order: the agent reports that and changes nothing. ...") and C-47 (claim narrowed to what its quote says).

---

F8 | Lies | Nit | rules.md R-04 title
Quote: "R-04 The whole order, the full amount, back to the card it was paid with"
Evidence: The owner's rule is "refund payment method = order's payment method" (Q2/Q3). The body of R-04 and C-24 say "payment method". The title narrows that to "card", which is only the owner's example ("Visa ending 4242").
Pattern: The wording narrows the owner's term.

Verifier: F8 | Style only | Nit | Only the title of R-04 says "card". The body says "goes back to the order's payment method" and "the refund goes back only to the payment method the order was paid with". C-24 says the same, and so does the R-04 row. The title changes no behavior, and the body leaves no room to misread it.
Decision: kept (Nit). The title narrows the owner's term ("payment method" to "card"); that is the Lies class, not a preference about phrasing.
Outcome: fixed. Title change put to the owner (question 19), answered from the record with the owner's "refund payment method = order's payment method"; applied as D-15.

---

F9 | Unclear | Nit | rules.md R-03, claims.md C-26
Quote: "for a shipped, delivered or cancelled order, the agent gives only the shipped or already-cancelled message, whatever else the customer asked."
Evidence: For an order cancelled with no refund, R-06 and Q3 row 5 say the agent "says the order is already cancelled and proposes the refund". Read literally, R-03 says the agent gives "only" the already-cancelled message when such a customer also asks to send the refund elsewhere, which drops the refund proposal. "Already-cancelled message" is not defined to include the proposal. The wording is the owner's (Q3 row 4), but the spec does not say how it fits with R-06.
Pattern: A term ("the already-cancelled message") whose content varies by case and is not defined where it is used.

Verifier: F9 | Not real | Nit | "What the agent does" settles the case. The row "the lookup shows the order cancelled, with no refund | says the order is already cancelled, and proposes the refund with the amount and payment method from the order record" applies whatever the customer asked. The some-items and refund-elsewhere row applies only when "the lookup shows the order placed or processing". The owner's own record keeps the same two lines side by side (Q3 row 4 "only the shipped or already-cancelled message" and row 5 "says the order is already cancelled and proposes the refund"), so the owner would not misread their own wording.
Decision: dropped. Refutation: "the lookup shows the order cancelled, with no refund | says the order is already cancelled, and proposes the refund with the amount and payment method from the order record". Reason: I read the row; it applies whatever else the customer asked, the some-items / refund-elsewhere row is limited to placed or processing orders, and R-03's sentence is the owner's own wording (Q3 row 4) beside the owner's row 5, so the case is settled in the table.
Outcome: dropped.

---

F10 | Unclear | Nit | policy.md A10, A11, A12, A13
Quote: "A12 | Proposal waiting for yes | Looking up the order | customer says yes"; "A10 | Proposal waiting for yes | Looking up the order | customer stops answering"; "A13 | Proposal waiting for yes | Customer left | customer stops answering"
Evidence: After a yes, a no or no reply, the chart returns to a state named "Looking up the order". An owner reading this would think the agent looks the order up again, but no rule says so: R-05 and the table row "the customer said yes to the cancel proposal | sends the cancel call" go straight to the call. The same step, "customer stops answering", also leads to two different states (A10 and A13), and nothing tells the owner which case is which: a refund proposal for an already-cancelled order, which needs a hand-off under R-12, or a cancel proposal.
Pattern: A state or step name that does not mean what the state does. Names should describe the state, and each step label should be unique.

Verifier: F10 | Real | Nit | I could not refute it. A12 ("customer says yes") goes back to "Looking up the order", which chart.mmd puts inside the "Before the yes" group. That happens only because model.py's `chart()` maps every pre-call agent state to that name. A10 and A13 have the same label, "customer stops answering", with nothing in policy.md to tell the refund proposal (which leads to a hand-off) from the cancel proposal. The rows of "What the agent does" settle the behavior, but not the owner's reading of the chart.
Decision: kept (Nit).
Outcome: fixed. New chart state "Customer answered" after a yes or no; the two steps are now "customer stops answering the cancel proposal" and "customer stops answering the refund proposal"; phases renamed "Before the answer" / "After the answer"; scenario World lines updated.

---

Pre-existing: none of the findings concerns a line that came from the inputs unchanged; all were lines this run wrote.
Open after the round: none of the ten findings is left open. One input surfaced in the step-4.5 replies is carried only as claim C-60 (the agent asks whether to go on with the other order); R-02 does not yet say it, and changing R-02's text again needs the owner (there is no second round).
