# Round 1 findings

Finder count line: 14 findings: 3 Important, 11 Nit.

Verifier count line: Count: Real 6 (F1, F2, F3, F5, F9, F13), Not real 2 (F4, F14), Style only 6 (F6, F7, F8, F10, F11, F12).

Kept 10, dropped 4. Important: 3 verified, 0 dropped. Nit: 11 verified, 4 dropped.

## F1

```
F1 | Gap | Important | rules.md R-06, R-07, R-09, R-11, R-12, R-13; claims.md C-43, C-44, C-47, C-61, C-62, C-63
Quote: R-12 "the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off." (Every other hand-off in the rules also ends with a bare "hands off".)
Evidence: The hand-off call needs a reason (C-50: "request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown"). The owner named the reason in four places, and the spec drops it from both the claim and the rule each time:
- Q3 reply row 5: "With a refund whose status is failed, the agent hands off as refund_not_issued." C-43 and R-06 say only "hands off".
- Q5 reply row 11: "hands off as refund_not_issued, and tells the customer store staff will follow up." C-44 and R-06 say only "hands off".
- Q10/Q11 reply: "Still placed or processing: it hands off as cancellation_unknown". C-63 and R-07 say only "the agent hands off".
- Q6/Q7 reply row 10: "...and hands off as cancellation_unknown." C-47 and R-12 say only "hands off".
For other hand-offs no reason is given anywhere: R-07 when the lookup after an unanswered cancel fails, R-09 for a failed refund, for two errors and for a lookup that fails, and R-13's "hands off instead". The spec itself logs C-61 (the reason for a refund that differs, R-11) and C-62 (the reason for a failed refund or none after the retry, R-09) as "missing | nobody". No question in the interview asked about either one. An agent built from this spec has to make up the reason argument on every hand-off.
Pattern: The spec carries a required tool argument that the owner gave in his own words (or left unasked) as a bare verb, so the owner's value is lost and the open cases are never put to him.
```

Verifier: F1 | Real | Important | rules.md carries no hand-off reason for any case. claims.md C-43, C-44, C-47 and C-63 drop the owner's "hands off as refund_not_issued" and "hands off as cancellation_unknown" from the claim text, although their quotes keep them. model.py does carry the owner's reasons for those cases, for example `hand_off(s, "refund_not_issued", ("already_failed",) …)` and `hand_off(s, "cancellation_unknown", ("not_confirmed",) …)`, so that part is settled in the model. Two parts stand. First, rules.md and the "What the agent does" table never say which reason to use. Second, the spec itself leaves two cases open: C-61 and C-62 are logged "missing | nobody", and model.py writes `"reason not named"` for the refund that differs (R-11) and for the lookup after the refund retry that shows a failed refund or none (R-09). An agent built from the spec has to make up the reason in those two cases.

Decision: kept (severity Important). Status: fixed. Claims C-43, C-44, C-47 and C-63 now carry the owner's reasons; every hand-off row of "What the agent does" names its reason; the two cases with no reason went to the owner (round-1 owner turn, Q17), who accepted refund status unknown for a refund that differs and refund not issued for a failed refund or none after the retry (C-61, C-62, D-15); model.py uses those reasons. The rule bodies keep "hands off" with no reason, since rules carry no interface detail.

## F2

```
F2 | Gap | Important | rules.md R-12; rules.md "What the agent does" rows after the refund retry
Quote: "for example the cancel call answered cancelled and the refund call answers that the order is not cancelled"
Evidence: The owner's example is a different case: "when two answers from the order system contradict each other (for example the cancel call answered cancelled and a lookup shows the order shipped)" (packet Q6 reply row 10; again in Q7 and Q11). The only lookup after a cancel answered cancelled is the lookup after the refund retry. Its rows (rules.md lines 140–143) cover only refund outcomes: "shows a refund pending or issued", "another amount or payment method", "a failed refund or none", "failed 3 times". No row covers that lookup showing the order shipped or still open. In the owner's own example, the agent would follow the "failed refund or none" row and say "the refund is not confirmed yet". The owner asked for "the order's state is not confirmed" and cancellation_unknown.
Pattern: The spec swaps the owner's example for another one, so the case the owner actually named gets no row.
```

Verifier: F2 | Real | Important | R-12 ("When two answers from the order system contradict each other … tells the customer the order's state is not confirmed, and hands off") and SC-65 ("Cancel answered cancelled, a lookup shows the order shipped", Rules: R-12, R-15) settle what the agent does in the owner's example, so that part is answered. Two parts stand. No row of "What the agent does" covers the lookup after the refund retry showing the order shipped or still open; the checklist requires that "A row that branches on a lookup covers every result". And the existing row "the lookup after the refund retry shows a failed refund or none | hands off, saying the refund is not confirmed yet" also matches a shipped order with no refund. That row gives different words from what the owner asked for.

Decision: kept (severity Important). Status: fixed. Added the row "the lookup after the refund retry shows the order not cancelled, against the cancel call's answer" (hands off as cancellation unknown, saying the order's state is not confirmed) and narrowed the failed-or-none row to an order shown cancelled; model.py has the contradicting lookup as a system step and SC-65 is now a model path. R-12's example was put to the owner before and after (Q14) and accepted (D-11).

## F3

```
F3 | Gap | Important | rules.md R-16; rules.md "What the agent does"; policy.md chart steps
Quote: "When the customer names two orders in one message, the agent asks which one to handle first. When the first is finished, it asks whether to go on with the other; on a yes it starts again from that order's lookup."
Evidence: The owner gave both behaviours (Q13 reply: "The customer names two orders in one message. The agent asks which one to handle first..."; "The agent asks the customer whether to go on with the other order; on a yes it starts again from that order's lookup."). No row of "What the agent does" (rules.md lines 107–146) covers either one. policy.md has no step for "names two orders" (A2 lists only four requests) and no arrow from any end state back to a lookup. A second order the customer brings up mid-conversation, for example while a proposal waits for a yes or while a call is in flight, has no rule and no row. Q13's accepted answer ("each order the customer asks about ... one at a time") does not say what happens to the order already in progress.
Pattern: The owner's rule appears only as prose and never reaches the table or the chart. The case "another order mid-flow" is not covered at all.
```

Verifier: F3 | Real | Important | R-16, C-68, C-69 and SC-61/SC-62 settle two cases: two orders named in one message ("asks which one to handle first") and going on after the first ("on a yes it starts again from that order's lookup"). Two parts stand. Neither case has a row of "What the agent does" or a step in the chart, which verification.md names as a Gap ("such as two requests in one message or a second order named mid-conversation"). And a second order raised while a proposal waits or a call is in flight has no rule beyond "one at a time".

Decision: kept (severity Important). Status: fixed. Added rows for two orders named in one message, another order brought up mid-conversation, and going on after the first is finished. The mid-conversation case went to the owner as an addition to R-16 (Q15), accepted (C-71, D-12); SC-70 added as a conversational scenario.

## F4

```
F4 | Gap | Nit | rules.md "What the agent does", row on another payment method; policy.md
Quote: "the customer said yes and asked for the refund to go to another payment method | says the refund can go only to the payment method the order was paid with, and asks again for a yes to the proposal"
Evidence: R-05 covers any request: "When the customer asks for the refund to go elsewhere, the agent says it can go only to the payment method the order was paid with." The row covers only a yes combined with that request. These cases have no row: an open order where the customer asks for another payment method in the opening request; a customer who answers the proposal with only that request; the same request during R-06's refund proposal. policy.md has no arrow for this request from "Proposal waiting for yes".
Pattern: A table row is narrower than the rule it cites, and the rule has no arrow in the chart.
```

Verifier: F4 | Not real | Nit | R-05: "When the customer asks for the refund to go elsewhere, the agent says it can go only to the payment method the order was paid with." The rule covers the request at any point: in the opening request, as the customer's only answer to the proposal, or during R-06's refund proposal. For shipped or cancelled orders, C-41 says "the order's status comes first: the agent gives only the shipped or already-cancelled message." The row is one instance of the rule, not the only one.

Decision: dropped (severity Nit). Status: dropped. I read R-05 and agree: "When the customer asks for the refund to go elsewhere, the agent says it can go only to the payment method the order was paid with" says what the agent does whenever the request comes; the row is one instance.

## F5

```
F5 | Gap | Nit | rules.md R-02; "What the agent does" row "the customer has more than one open order and named none"
Quote: "When the customer has more than one open order and says \"cancel my order\" without saying which, the agent asks which order"
Evidence: The lookup lists every order, cancelled ones included (Q2 reply: "list_orders includes cancelled orders"), and an order can be cancelled with no refund (Q3 reply row 5). No row covers a customer who says "cancel my order" with no open order and several shipped or cancelled orders. No row covers one open order alongside an order cancelled with no refund. In both cases the agent is not told which order it is reporting on or proposing for.
Pattern: The disambiguation rule covers only open orders, while the lookup returns orders in every status.
```

Verifier: F5 | Real | Nit | One part is settled. For one open order next to an order cancelled with no refund, C-46 says "Another order of the customer's that the lookup shows cancelled with no refund is left alone", and SC-68 shows that path. The other part stands. A customer with no open order and several shipped or cancelled orders who says "cancel my order" has no rule. R-02 applies only to "more than one open order", so nothing says which order the agent reports on or proposes a refund for.

Decision: kept (severity Nit). Status: fixed. R-02 change put to the owner before and after (Q16), accepted (C-72, D-13); row widened; model.py gains the step "customer with no open order and more than one other order asks to cancel, naming none"; SC-69 added.

## F6

```
F6 | Lies | Nit | claims.md C-27
Quote: "| C-27 | The refund is the full amount paid for the order, items, shipping and tax, to the payment method the order was paid with. | money | | owner's words | the refund is the full amount paid (items, shipping and tax) to the original payment method |"
Evidence: Packet Q4 reply: "Q2 Proposed: the refund is the full amount paid (items, shipping and tax)..." followed by "(The user did not answer round 2 Q2 directly; the Q3 rules cover amount and destination...)". The quote comes from a proposal the owner never answered, yet the source column says "owner's words". The owner's actual words are "refund amount = order total paid; refund payment method = order's payment method" (C-28). R-05 repeats "items, shipping and tax".
Pattern: A proposal the owner never answered is recorded as the owner's words.
```

Verifier: F6 | Style only | Nit | The source label is wrong, but the amount is the same. C-28, from the owner's own words, gives "refund amount = order total paid; refund payment method = order's payment method". C-04 lists "line items …, shipping cost, tax, total paid". The agent refunds the total paid either way.

Decision: kept (severity Nit). Status: fixed. Kept at Nit: a source column naming an unanswered proposal as the owner's words is a sourcing defect, not a preference about phrasing. C-27 now quotes the owner's "refund amount = order total paid; refund payment method = order's payment method"; R-05's "items, shipping and tax" was put to the owner before and after (Q16), accepted (D-14).

## F7

```
F7 | Lies | Nit | claims.md C-55
Quote: "When a refund fails at the payment provider after the conversation, the order system learns of it from the payment provider and creates the staff task; the agent has no part in it."
Evidence: Packet Q1 reply: "This is not the agent's job: the order system learns of the failure from the payment provider and creates the staff task." The owner gave this in answer to "How does the agent hand off to the manual refund process?" "After the conversation" is not in the quote. The quote conflicts with the later record, where the agent hands off failed refunds ("hands off to the store's manual refund process", Q6 reply; the refund_not_issued reason). The spec settles that conflict by narrowing the claim. It never asked the owner and logged no decision.
Pattern: A claim says more than its quote, and so quietly settles a contradiction in the owner's record.
```

Verifier: F7 | Style only | Nit | "After the conversation" changes nothing the agent does. During the conversation, R-09 and R-06 make the agent hand off failed refunds, which matches the owner's later answers (Q6 reply: "hands off to the store's manual refund process"; Q3 row 5: "hands off as refund_not_issued"). After the conversation the agent cannot act at all. The narrowing is the only reading that fits the owner's record.

Decision: kept (severity Nit). Status: fixed. Kept at Nit: a claim that says more than its quote is a Lies defect the class names, not phrasing. C-55 now says only what its quote says. Whether the order system also creates a staff task when the refund call itself answers failed is left as an open question in the report.

## F8

```
F8 | Lies | Nit | claims.md C-05
Quote: "A refund record holds the refund id, order number, amount, payment method and a status of pending or issued."
Evidence: Q12 reply: "Refund status: pending, issued, failed." Also "terminal refund error returns a refund with status failed". C-66 and C-20 say the same, and R-10 rests on C-05.
Pattern: One claim keeps a superseded part of the record that other claims contradict.
```

Verifier: F8 | Style only | Nit | The same file says the opposite one claim later. C-66: "A refund's status is pending, issued or failed." C-20: "A terminal refund error returns a refund with status failed". Every rule handles a failed refund (R-06, R-09), and the owner named "failed" himself, so he would not misread it.

Decision: kept (severity Nit). Status: fixed. Kept at Nit: C-05 says what its own quote says, but R-10 rested on C-05 alone for the refund's status; R-10 now also rests on C-66 ("Refund status: pending, issued, failed.").

## F9

```
F9 | Lies | Nit | policy.md A22
Quote: "| A22 | Handing to staff | Nothing changed, customer told | agent tells the customer: the cancellation is not confirmed; store staff will check |"
Evidence: Q10/Q11 reply: "A timed-out cancel can take effect later, at any moment, even after the conversation ends." C-17 and R-07 say the same. The order may have been cancelled, yet the end state is named "Nothing changed". Every other completed hand-off goes to "Handed to staff, customer told" (A20).
Pattern: A chart state's name asserts a fact that the rules say is unknown.
```

Verifier: F9 | Real | Nit | I could not refute it. A22's step text ("the cancellation is not confirmed; store staff will check") only restates the step and does not make the state name true. The cancel may still take effect (C-17), and SC-55 shows it taking effect during the hand-off while still ending in "Nothing changed, customer told". The name also hides that a hand-off went through. It changes no behavior, but the owner could misread the chart.

Decision: kept (severity Nit). Status: fixed. model.py's chart now sends the "cancellation is not confirmed; store staff will check" end to "Handed to staff, customer told"; policy.md and chart.mmd regenerated.

## F10

```
F10 | Lies | Nit | rules.md R-14 title
Quote: "## R-14 No order is left owed money without a hand-off"
Evidence: The body, approved by the owner (Q6 reply row 15), reads: "The rule covers the order the customer asked about; another order of theirs that the lookup shows cancelled with no refund is left alone." The title widens the rule to every order, which the owner explicitly excluded. It also leaves out the unsettled-cancel case, which involves no money owed.
Pattern: A rule's title says more than its body and more than the owner.
```

Verifier: F10 | Style only | Nit | The body directly under the title limits it: "The rule covers the order the customer asked about; another order of theirs that the lookup shows cancelled with no refund is left alone." The body also names the unsettled-cancel case. The body governs, so behavior is unchanged, and the owner reads the qualification right away.

Decision: dropped (severity Nit). Status: dropped. I read the finding's Quote and Evidence and agree it is about phrasing: the body directly under the title says "The rule covers the order the customer asked about; another order of theirs that the lookup shows cancelled with no refund is left alone."

## F11

```
F11 | Unclear | Nit | claims.md C-57
Quote: "A refund can fail at the customer's bank after it is issued; the money comes back within up to 30 days."
Evidence: docs.stripe.com/refunds (packet, Docs pages read): "The bank returns the refunded amount to Stripe, and Stripe adds it back to your Stripe account balance. This process can take up to 30 days from requesting the refund." The money goes back to the store's balance, not to the customer. The owner could read "comes back" as the customer being repaid.
Pattern: A paraphrase of a docs passage drops who receives the money.
```

Verifier: F11 | Style only | Nit | No rule rests on C-57; grep finds it only in claims.md. The sentence opens "A refund can fail at the customer's bank after it is issued", so "comes back" cannot mean the customer is repaid. R-10 ("promises nothing about when the money arrives") keeps it out of anything the agent says.

Decision: kept (severity Nit). Status: fixed. Kept at Nit: "the money comes back" drops who receives the money, which the docs sentence states; not a preference about phrasing. C-57 now says the bank returns the money to the store's Stripe balance.

## F12

```
F12 | Unclear | Nit | rules.md "What the agent does"
Quote: "| the first lookup failed 3 times | tells the customer the order cannot be checked right now..."
Evidence: R-13 counts tries per lookup ("tries a lookup 3 times in total"). "The first lookup failed 3 times" reads as self-contradictory: one lookup cannot fail three times. Coined, the term "first lookup" is never defined. It is also unclear whether it covers the new lookup after "Told only whole orders" (policy.md A15) or the lookup for a second order (R-16).
Pattern: A coined term appears with no one-line definition.
```

Verifier: F12 | Style only | Nit | R-13 settles every lookup the same way: "The agent tries a lookup 3 times in total … Then it tells the customer the order cannot be checked right now … If a cancel or refund call is already unanswered, it hands off instead." That includes the lookup after A15 and a second order's lookup. The row just above ("fewer than 3 tries so far") shows that "failed 3 times" means three failed tries. "First" is set against the rows "after an unanswered cancel" and "after the refund retry".

Decision: dropped (severity Nit). Status: dropped. I read the finding's Quote and Evidence and agree it is about phrasing: R-13 says "The agent tries a lookup 3 times in total", and the row above it reads "fewer than 3 tries so far", so "failed 3 times" reads as three failed tries; "first" is set against the rows "after an unanswered cancel" and "after the refund retry".

## F13

```
F13 | Unclear | Nit | claims.md C-65; rules.md D-10
Quote: "with the outcomes C-02, C-09, C-10, C-12, C-20, C-22, C-23 and C-59 give them, and no others" (C-65); "with the outcomes claims.md lists" (D-10)
Evidence: The owner accepted a sentence that names each outcome (Q12 question: "answers cancelled, answers that the order cannot be cancelled... answers that the task was created or times out"). The spec replaces that list with claim ids, so the owner has to look up eight claims to check what he accepted.
Pattern: Ids stand in for a sentence the owner needs to read.
```

Verifier: F13 | Real | Nit | I could not refute it. C-65 replaces the outcome sentence the owner accepted in Q12 with eight claim ids, and D-10 points to "the outcomes claims.md lists". verification.md names this as Unclear: "a rule id standing in for a sentence the owner would need to read".

Decision: kept (severity Nit). Status: fixed. C-65 and D-10 now name each call and its outcomes in words.

## F14

```
F14 | Gap | Nit | claims.md (absent)
Quote: absent
Evidence: Q3 reply: "- No final-sale or non-cancellable flag." Q7/Q12 reply: "No final-sale flag." No claim and no rule carries this. C-04 lists the order's fields but does not say that none of them blocks a cancel.
Pattern: A recorded answer is carried by no claim or rule.
```

Verifier: F14 | Not real | Nit | Two claims carry the answer. C-06: "it can be cancelled while placed or processing, with no time limit." C-04 gives the full order record, "order number, placed date, status, line items, shipping cost, tax, total paid and payment method", with no flag. R-03 repeats the status condition, so nothing else blocks a cancel.

Decision: dropped (severity Nit). Status: dropped. I read C-06 and agree: "An order's status is placed, processing, shipped, delivered or cancelled; it can be cancelled while placed or processing, with no time limit." With C-04's full field list, nothing else blocks a cancel.
