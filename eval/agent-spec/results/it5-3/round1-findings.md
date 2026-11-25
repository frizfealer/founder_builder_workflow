# Round 1 findings

Merged findings of round 1 (one finder), verbatim, with the verifier's verdict and the decision on each.

8 findings: 4 Important, 4 Nit. Kept: 6 (4 Important, 2 Nit). Dropped: 2 (0 Important, 2 Nit). Pre-existing: 0.

Status: fixed 5 (F2, F3, F4, F5, F8), answered 0, open 1 (F1), dropped 2 (F6, F7), Pre-existing 0.

```
F1 | Gap | Important | rules.md R-18, rules.md "What the agent does" (row "after the second refund call, the lookup shows no refund or a failed one")
Quote: "after the second refund call, the lookup shows no refund or a failed one | hands off as refund_not_issued | R-10"
Evidence: Packet Question 8 reply, row 10: "when two answers from the order system contradict each other (for example the cancel call answered cancelled and a lookup shows the order shipped), the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as cancellation_unknown." In the spec, a lookup after a cancel call that answered happens only after two refund calls with no refund (R-10). If that lookup shows the order shipped, placed or processing, the order still has no refund, so the row above matches first. The agent then hands off as refund_not_issued and says "the refund is not confirmed yet", when the owner asked for cancellation_unknown and "the order's state is not confirmed". Staff told refund_not_issued may issue a manual refund on an order that was never cancelled. The only R-18 row in the table is "the refund call answered that the order is not cancelled". No row covers the owner's own example, a lookup that contradicts the cancel call.
Pattern: The table carries a rule for one tool's answer but not for the other answer the owner named, and an earlier, broader row catches the missing case with a different outcome.
```

Verifier verdict:

F1 | Real | Important | I cited R-18: "When two answers from the order system contradict each other ... the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as cancellation_unknown." This answers one part: the owner's Q8 row 10 does have a rule. The rest stands. The table row "after the second refund call, the lookup shows no refund or a failed one | hands off as refund_not_issued" (R-10) still matches the owner's own example, and so does R-10's text "no refund or a failed one is handed off as refund_not_issued". No line says which of the two wins. The only R-18 row is about the refund call. C-56 ("a cancelled order never ships") and C-57 do not make the case impossible, because the owner named this exact contradiction as a case to handle.

Decision: **kept**. Status: **open**.

Verifier: Real. Kept at Important. A row was added to "What the agent does" (after the second refund call, a lookup that shows the order not cancelled is handed off as cancellation_unknown, citing R-18), and the model now has that lookup answer. The change to R-18's text that would say it wins over R-10 was put to the owner (question 14); the owner replied with the record (row 10) and did not accept the wording, so the R-18 change stays a proposal and the finding stays open.

```
F2 | Gap | Important | rules.md R-12; rules.md "What the agent does" (row "after the second refund call, the lookup shows a refund issued or pending"); claims.md C-11
Quote: "When the refund call returns an amount that differs from the amount the customer said yes to, the agent makes no further change ..." and "after the second refund call, the lookup shows a refund issued or pending | says the order is cancelled and the refund is issued or pending, with its amount and payment method | R-10, R-11"
Evidence: Packet Question 10: the owner accepted "makes no further change with the new amount, tells the customer the amount the refund call returned, and hands the case to staff as refund_status_unknown" for a refund amount that differs from the confirmed one. Question 7 (a) and C-66: the lookup also returns the refund with its own amount and payment method. In the spec, R-12 covers only an amount the refund call returns. When the refund is found by the lookup after two refund calls, the agent passes on the lookup's amount and payment method, and nothing says what to do when either differs from the confirmed "refund $86.40 to Visa ending 4242" (Question 4: the yes covers "the refund amount and where it goes"). The agent would report a mismatched refund as done and make no hand-off.
Pattern: An amount or destination passed on from a tool has a mismatch rule for one tool but not for another tool that reports the same figure.
```

Verifier verdict:

F2 | Real | Important | I cited C-42: "Refunds can only be sent back to the original payment method used in a charge." That refutes the payment-method part, since the destination cannot differ. The amount part stands. R-12 and C-11's "if it differs" column cover only "the amount the refund call returned". The row "after the second refund call, the lookup shows a refund issued or pending | says ... with its amount and payment method" passes on the lookup's amount with nothing said about a mismatch. The case can happen: an unanswered refund call can have created the refund, and C-43 only caps the total. This is the Gap class's own example, "an amount passed on from a tool with nothing said about a mismatch".

Decision: **kept**. Status: **fixed**.

Verifier: Real (amount part; the payment-method part refuted by C-42). Kept at Important. R-12 changed after the owner accepted the proposal (question 12, decision D-13); a row and a model step for a lookup amount that differs were added.

```
F3 | Gap | Important | rules.md R-15; rules.md "What the agent does" (no row cites R-15)
Quote: absent
Evidence: Packet Question 3 reply: "The customer names two orders in one message. The agent asks which one to handle first and works on one order at a time." and "the first is finished. The agent asks the customer whether to go on with the other order; on a yes it starts again from that order's lookup." No row in "What the agent does" covers either situation. The last row would apply instead: "changes nothing, says it cannot help with that here, and hands off to staff". So a customer who named two orders would be told the agent cannot help. Worse, after the first order is cancelled and refunded, the customer would never get the answer about the second order, which the agent's "which one first" implied it would handle.
Pattern: A rule that has no row in "What the agent does", so the catch-all row overrides it.
```

Verifier verdict:

F3 | Not real | Important | R-15 says what the agent does in both situations: "When the customer names two orders in one message, the agent asks which one to handle first and works on one order at a time. When the first is finished, it asks whether to go on with the other, and on a yes starts again from that order's lookup." The last row cites R-14, and R-14 is limited to "a case none of its rules covers". R-15 covers this case, so the catch-all does not apply. SC-43 and SC-44 lay out both paths.

Decision: **kept**. Status: **fixed**.

Verifier: Not real, citing R-15's text and R-14's "a case none of its rules covers". Kept: the cited lines do not refute the finding, because the last row of "What the agent does" reads "any case no row above covers", and no row covered R-15's two situations. Two rows citing R-15 were added; R-15's text is unchanged.

```
F4 | Unclear | Important | rules.md R-14, rules.md opening definition, rules.md last row of "What the agent does", rules.md D-05
Quote: "In a case none of its rules covers, the agent changes nothing, says it cannot help with that here, and hands off to staff." and "A *hand-off* is a follow-up task the agent creates for store staff, with the order number and one reason: refund_not_issued, refund_status_unknown or cancellation_unknown."
Evidence: Packet Question 5: the owner accepted "hands off to staff" for cases no rule covers. Question 7 (d): the follow-up tool takes "the order number and one reason (refund_not_issued, refund_status_unknown or cancellation_unknown)". In the cases R-14 is meant for, there may be no order number, and none of the three reasons is true. "Hand off" in R-14 therefore means something the spec's own definition cannot do. A builder must either pick a false reason, which sends staff the wrong task, or skip the hand-off.
Pattern: A coined term used in a rule outside the definition the spec gives it.
```

Verifier verdict:

F4 | Real | Important | I could not refute it. The spec's definition is: "A *hand-off* is a follow-up task ... with the order number and one reason: refund_not_issued, refund_status_unknown or cancellation_unknown." The owner's Q5 reply also says "A hand-off is a request_staff_followup call" and gives only those reasons. In R-14's cases, such as SC-49 (changing the delivery address), none of the three reasons is true, and nothing says which reason to send or what to do with no order number. A builder has to invent the reason.

Decision: **kept**. Status: **fixed**.

Verifier: Real. Kept at Important. R-14 changed after the owner accepted the proposal (question 13, decision D-14): in a case no rule covers, the agent sends the customer to Harbor Goods support and creates no follow-up task. C-71 added; FALLBACK label and last row updated.

```
F5 | Unclear | Nit | rules.md R-02 versus its row in "What the agent does"
Quote: "When more than one order could be the one the customer means, the agent asks which one" and the row "the customer did not say which order and has more than one open order | asks which order, naming the order numbers | R-02"
Evidence: "Open order" is never defined: does it mean placed or processing, or does it also include an order that is cancelled with no refund? R-02 is also wider than the row. Take a customer with one placed order and one shipped order who says "cancel my order": under R-02 the agent asks which one, because the shipped order could be the one meant; under the row it goes straight to proposing the placed one. The owner's case, in Question 3 and Question 6 case 1, was "customer has two open orders".
Pattern: A row's condition, using an undefined coined term, departs from the rule it cites.
```

Verifier verdict:

F5 | Real | Nit | I cited C-18: "When the customer has two open orders and says 'cancel my order'". This answers the term part: "open orders" is the owner's own phrase, so the owner would not misread it. The width part stands. R-02 says "When more than one order could be the one the customer means, the agent asks which one ... It never chooses for the customer", but its row fires only on "more than one open order". A customer with one placed and one shipped order is asked under R-02 but gets the placed order proposed under the row. Nit because the proposal still names the order number and needs a yes.

Decision: **kept**. Status: **fixed**.

Verifier: Real, Nit (the term part refuted by C-18; the width part stands). Kept at Nit. The R-02 row's situation now reads "more than one of their orders could be the one meant", as R-02 says; R-02's text is unchanged.

```
F6 | Unclear | Nit | rules.md R-07, R-10, and rows "the first refund call answered a passing error ...", "the second refund call answered a passing error ..."
Quote: "one more after a passing error or no answer" (R-07); "When a refund call fails for good ... When it fails in a passing way" (R-10)
Evidence: Packet Question 1 and Question 7: the owner's terms were "transient = payment provider temporarily unavailable" and "terminal = payment method can no longer receive money (card closed or expired) or the provider declines". rules.md never says what "passing" and "for good" mean; only claims.md C-29 does. The owner reading the rules page cannot tell which refund failures get a retry.
Pattern: A coined term with no one-line definition where it first appears on the page the owner reads.
```

Verifier verdict:

F6 | Not real | Nit | The terms are defined where they first appear in the reading order. index.md says to read claims.md first, and C-29 defines both: "A refund call can fail in a passing way (the payment provider is temporarily unavailable) ... or for good (the payment method can no longer receive money, or the provider declines)". R-07 and R-10 both cite C-29. "Passing" and "for good" are also used in their everyday senses (temporary and permanent), which match the owner's transient and terminal.

Decision: **dropped**. Status: **dropped**.

Verifier: Not real. Refutation quoted: C-29, "A refund call can fail in a passing way (the payment provider is temporarily unavailable) ... or for good (the payment method can no longer receive money, or the provider declines)". Dropped: I read C-29; claims.md is read before rules.md, so both terms are defined where they first appear, and R-07 and R-10 cite C-29.

```
F7 | Unclear | Nit | rules.md R-11
Quote: "The agent tells the customer the order is cancelled and refunded only when the order system shows it so, giving the amount and the payment method"
Evidence: Packet Question 7 (c) and Question 9: a successful refund call answers "issued or pending", and the owner asked the agent to "report that status". In everyday use, "refunded" means the money is back. R-11 can be read as letting the agent say "refunded" for a pending refund, although the table rows correctly say "issued or pending".
Pattern: A rule's word for what the customer is told is broader than the statuses the owner asked the agent to report.
```

Verifier verdict:

F7 | Not real | Nit | The same rule adds two things: "promises nothing about when the money arrives" and "Its final message matches the order's final refund status". The second rests on C-34 (Q6 case 3: "Final message must match the final refund status"). Every row that tells the customer this says "the refund is issued or pending". So neither the agent nor the owner can take "refunded" to mean the money is back.

Decision: **dropped**. Status: **dropped**.

Verifier: Not real. Refutation quoted: R-11, "Its final message matches the order's final refund status", and every row that tells the customer says "the refund is issued or pending". Dropped: I read R-11 and the rows; the same rule binds the message to the refund status, so no agent built from it says "refunded" for a pending refund.

```
F8 | Lies | Nit | claims.md C-27, C-44, C-31
Quote: C-27 "When the cancel call is rejected because the order shipped, the agent tells the customer the order shipped and was not cancelled, and that is final."; C-44 "A refund can fail after it was issued, when the customer's bank or card issuer cannot process it."; C-31 "A refund call that works returns the refund as issued or pending."
Evidence: C-27 quotes Question 8 row 6, which is about a lookup that shows the order shipped after a second cancel call got no answer, not about a rejected cancel call. C-44 quotes Stripe ("A refund can fail if the customer's bank or card issuer can't process it."), which says nothing about "after it was issued"; that part is the owner's Question 1 remark, not the docs. C-31 quotes the bank-failure remark from Question 1 rather than the tool outcome the owner confirmed in Question 7 (c). Each claim states more than, or something other than, its quoted source.
Pattern: A claim's quote does not itself support the claim as written; it needs the correct quote or source.
```

Verifier verdict:

F8 | Style only | Nit | The mis-sourced quotes are real, but each claim's content is supported elsewhere in the inputs:
- C-27: Q2 says "the store rejects the cancel and the agent must report that truthfully and issue no refund call".
- C-44: the owner's Q1 remark says a refund "fails at the customer's bank after the order system returned it as issued or pending".
- C-31: its own quote already says the order system "returned it as issued or pending", and Q7 (c) confirms it.
No rule rests on C-44. R-06 and R-11 get the same behavior from these other sources. So agent behavior does not change, and the owner would not misread the claims.

Decision: **kept**. Status: **fixed**.

Verifier: Style only, Nit. Kept: the finding is not a preference about phrasing; its Quote and Evidence show three claims whose quotes do not support them as written. Fixed: C-27 now states what its quote says; C-44 now states the Stripe sentence; C-31 now quotes the tool outcome confirmed in question 7 (source proposed, accepted).
