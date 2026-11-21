# Round 1 findings

Merged findings of the one finder, verbatim, each with the verifier's verdict line, the decision and the status.

10 findings: 4 Important, 6 Nit.


F1 | Lies | Important | policy.md A4; rules.md R-11; rules.md "What the agent does" row "the refund call answered a refund for an amount different from the one the customer confirmed"
Quote: "agent creates a follow-up task for store staff: the refund amount differs"
Evidence: The owner's tool takes exactly three reasons: "request_staff_followup(order_number, reason) with reasons refund_not_issued, refund_status_unknown, cancellation_unknown" (packet Q1 and Q3 replies; carried as C-23 and in the rules.md definition of *hand-off*: "a reason: refund not issued, refund status unknown, or cancellation unknown"). The owner accepted only "hands the case to staff" for a mismatched amount (Q6) and never named a reason. R-11 and the row also name no reason ("hands the case to staff"). The policy makes up a fourth reason that the tool does not take, and the rules never say which of the three reasons applies.
Pattern: A hand-off whose reason is not one of the owner's three, or a rule that hands off without naming one of the three reasons.


Verifier: F1 | Real | Important | Nothing in the spec names one of the three allowed reasons for an amount that differs. R-11 says only "hands the case to staff". The row "a hand-off is due" says "creates the follow-up task with the order number and its reason" but does not give the reason for this case. model.py's REASON table maps "amount_differs" to "the refund amount differs", a fourth reason the tool does not take (C-23 lists three). An agent built from the policy would make a call the tool rejects.
Decision: kept. Status: fixed. Owner accepted the R-11 change in turn 5 (question 14): the hand-off for a different amount is "refund not issued". Model label and REASON changed to match.

F2 | Gap | Important | rules.md R-11; rules.md "What the agent does" rows "the refund call answered a pending or issued refund" and "the lookup after the refund calls shows a pending or issued refund"; claims.md C-60, C-05
Quote: "When the amount the refund call returns differs from the amount the customer confirmed, the agent makes no further change with the new amount..." (absent for the payment method, and absent for a refund the lookup shows)
Evidence: The customer's yes covers "which order, the refund amount and where it goes" (Q4 reply; C-36). The agent reports "the payment method it went to ... as the refund call returned them" (Q12, accepted; C-63). The refund record carries an amount and a payment method (Q3 reply; C-05). Only a mismatched amount on the refund call's answer has a rule. Two cases have none:
(a) The refund call returns a payment method other than the one confirmed ("Visa ending 4242"). The agent would pass it on as done (row "the refund call answered a pending or issued refund").
(b) After refund calls that timed out, the lookup shows a pending or issued refund whose amount or payment method differs from the confirmed ones. Row "the lookup after the refund calls shows a pending or issued refund" reports it as done, and policy A3 is the only step out of this case.
C-60's column "if it differs from what the customer confirmed" is empty.
Pattern: A value the agent passes on from a tool (amount or payment method, from the refund call or from the lookup) with nothing said about a mismatch with what the customer confirmed.


Verifier: F2 | Real | Important | Part (a) is answered by C-27: "Refunds can only be sent back to the original payment method used in a charge". Together with C-31, "refund payment method = order's payment method", a payment method that differs cannot happen. That also covers the payment method in part (b). What stands is part (b)'s amount: R-11's rule covers only "the amount the refund call returns". No rule or row covers an amount that differs in the lookup after the refund calls. In model.py, "differs" is set only on the refund call's answer, so row "the lookup after the refund calls shows a pending or issued refund" reports it as done.
Decision: kept. Status: fixed. Verifier refuted part (a) with C-27 and C-31 (a refund can go only to the original payment method); I read both and agree, so part (a) is answered. Part (b) stands: owner accepted the R-11 change in turn 5 (question 15) to cover an amount a lookup shows after the refund calls; row and model step added (C-72).

F3 | Lies | Important | rules.md R-13
Quote: "The agent never leaves a cancelled order without a refund, or a cancel with no answer, without a hand-off."
Evidence: No answer and no claim says this. R-13 rests on C-22–C-26, C-58, C-62 and C-71, and none of them states it. The owner's rule for a cancelled order with no refund is: "proposes the refund ... on the customer's yes it issues the refund" (Q2 reply, row 5; C-43). R-02 says "When the customer says no, the agent cancels nothing and refunds nothing." The policy ends that case with no hand-off: A11 goes to "Nothing changed, customer told" and A13 to "Customer left". An agent that follows R-13 as written would create a staff task the owner never asked for when the customer declines or leaves a refund-only proposal.
Pattern: A blanket rule that is wider than the owner's answers and that the spec's own paths contradict.


Verifier: F3 | Real | Important | No answer supports R-13's blanket "never leaves a cancelled order without a refund ... without a hand-off" for a refund-only proposal that the customer declines or walks away from. R-02 and the row "the customer said no | says nothing was cancelled or refunded" settle the "no" case by themselves, but they contradict R-13 rather than support it. The "customer stops answering" case (A13) has no row at all, so R-13 as written would add a staff task there.
Decision: kept. Status: open. Proposed R-13 change put to the owner in turn 5 (question 16); the owner replied "No. The record says: ...". R-13 keeps its text; the proposal stays open in the report.

F4 | Gap | Important | rules.md "What the agent does"; rules.md R-04, R-05, R-11
Quote: absent
Evidence: R-04 says "The agent works on one order at a time" (C-66), but no row says what the agent does in these cases:
(a) The customer names two orders in one message ("cancel HG-1 and HG-2"). No row says which order goes first, or that one yes must not cover both. This is the case behind the owner's known failure "Wrong order cancelled" (Q4 reply).
(b) The customer says "cancel my order" with exactly one open order, or with no open order. Row "the customer said 'cancel my order' and has more than one open order" covers only more than one, and R-04 does too.
(c) While a proposal waits, the customer names a different order without saying yes. Row "the customer said yes and changed the proposal" needs a yes.
(d) The customer asks for store credit or a fee waiver. R-05 says "There is no cancellation fee and no store credit" (C-34), but no row says what the agent tells the customer.
(e) The customer asks when the money will arrive (C-35, R-11). No row says what the agent tells the customer.
Pattern: A case the agent will meet in conversation with no row in "What the agent does".


Verifier: F4 | Real | Important | Two parts are answered. Part (e): R-11 says "It promises nothing about when the money arrives." Part (b) with exactly one open order: the row "the order is open and the customer asked to cancel the whole order | proposes to cancel it ...". What stands: (a) two orders in one message, where R-04's "one order at a time" does not say which goes first or what the agent tells the customer; (b) with no open order; (c) a different order named while the proposal waits, before any yes; (d) what the agent tells a customer who asks for store credit or a fee waiver. R-05 states the fact but gives no message.
Decision: kept. Status: fixed. Verifier answered parts (b, one open order) and (e). Rows added for (a) two orders in one message, (b) "cancel my order" with no open order, (c) another order named before any yes, (d) store credit or a fee waiver; model steps added for (b) and (c); (a) and (d) are conversational scenarios SC-56 and SC-59.

F5 | Gap | Nit | rules.md R-07; rules.md "What the agent does" row "the lookup after a cancel call that timed out failed 3 times"
Quote: "When a cancel call times out, the agent does not resend it: it looks the order up again. Cancelled, it goes on to the refund. Still placed or processing... Shipped..." (absent: the lookup that fails)
Evidence: The owner said: "Re-read fails, say outcome unknown, issue no refund, hand off" (Q4 and Q5 replies; C-46). R-07 rests on C-46 but drops this branch. R-12 says only "it hands off instead", with no message to the customer. The row adds "makes no refund", which neither of the rules it cites (R-12, R-07) says. The customer's message ("it is not known whether the order was cancelled") appears only in claims.md C-46 and policy.md A18/A19.
Pattern: A rule that rests on a claim but drops one of that claim's branches, so a row says more than the rules it cites.


Verifier: F5 | Style only | Nit | Every behavior in the case is already specified. The row "the lookup after a cancel call that timed out failed 3 times | hands off as cancellation unknown; makes no refund", together with R-12's "When a cancel or refund call is already unanswered, it hands off instead", gives the hand-off. R-08, "The agent issues a refund only after a cancel call answered cancelled or a lookup shows the order cancelled", backs "makes no refund". The customer message is in policy A18/A19, "it is not known whether the order was cancelled; no refund was made", and in C-46. R-07 leaving the branch out changes no behavior.
Decision: kept. Status: fixed. Verifier said Style only; the finding's Quote and Evidence name a branch of the owner's answer that R-07 leaves out, which is not a preference about phrasing, so I kept it. R-07 change put to the owner in turn 5 (question 17); the reply quotes the record "Re-read fails, say outcome unknown, issue no refund, hand off." Applied; row now cites R-07, R-12 and gives the message.

F6 | Lies | Nit | rules.md "What the agent does" row "the lookup shows the order cancelled, with a pending or issued refund"; policy.md A8
Quote: "says it is already cancelled and has a refund, with its status; changes nothing"
Evidence: R-11 says: "The agent says the order is refunded only when a refund call or a lookup shows a pending or issued refund, and then gives the amount, the payment method it went to and the refund's status." The row cites R-06 only and drops the amount and the payment method. Policy A8 says the same: "the order is already cancelled and has a refund, with its status".
Pattern: A row (or policy step) whose message to the customer departs from a rule that governs it but that the row does not cite.


Verifier: F6 | Real | Nit | The row matches the rule it cites: R-06 says "says it is already cancelled and changes nothing", and C-39 says the owner's "reports that and changes nothing". But R-11 applies by its own words, since a lookup shows a pending or issued refund and the agent says the order has one. R-11 requires "the amount, the payment method it went to and the refund's status". The row and A8 give only the status, so the two lines conflict on what the agent says.
Decision: kept. Status: fixed. Row and model message for an already cancelled order with a refund now give the amount, the payment method and the status, and the row cites R-11.

F7 | Lies | Nit | rules.md D-09, D-10, D-11, D-12, D-13, D-14, D-15
Quote: "the owner, accepting the recommendation"
Evidence: interview-log.json marks questions 6, 8, 9, 10, 11, 12 and 13 "answered_by": "stand-in default", not "record". The decisions are logged as made by the owner, but the log says a stand-in accepted the default for each of these questions. The claims built on them (C-62, C-63, C-64, C-65, C-66, C-68, C-69) say only "proposed, accepted". (If the eval treats the stand-in's replies as the owner's on purpose, this one drops out.)
Pattern: A decision credited to the owner when the input marks it as a stand-in default.


Verifier: F7 | Style only | Nit | SKILL.md line 20 prescribes this exact wording for an accepted recommendation: log it "decided by 'the owner, accepting the recommendation'". The packet calls the interview log "the same questions and replies as below" and records each reply "copied as given" as "Yes, I accept your recommendation." The decisions and the agent's behavior are the same whoever accepted them. The "stand-in default" marker is an eval detail.
Decision: dropped. Status: dropped. Refutation: SKILL.md line 20, an accepted recommendation is logged "decided by 'the owner, accepting the recommendation'". I read it and agree: in this run every stand-in reply is the owner's reply, so the decisions are the owner's.

F8 | Lies | Nit | rules.md D-04
Quote: "A blind resend could act on an order that has shipped or been cancelled already."
Evidence: The inputs contradict this reason. "cancel_order is idempotent (cancelling a cancelled order returns cancelled)" (Q2 reply; C-12), and "the store rejects a cancel on a shipped order" (Q5 reply, row 6; C-16). A resend cannot act on either kind of order. The owner gave no reason for "no blind resend" (Q4 reply).
Pattern: A decision's reason that the inputs contradict, or that the owner never gave.


Verifier: F8 | Real | Nit | I could not refute it. C-12 says "cancel_order is idempotent (cancelling a cancelled order returns cancelled)" and C-16 says "the store rejects a cancel on a shipped order", so a resend cannot act on either kind of order. The owner gave no reason for D-04. It changes no behavior, but it misstates the owner's own system, so the owner could misread it.
Decision: kept. Status: fixed. D-04's reason now quotes the owner's rule: "no blind resend; re-read the order."

F9 | Unclear | Nit | rules.md R-12; "What the agent does" rows "the first lookup failed 3 times" and "the customer said yes to the proposal"
Quote: "When the first lookup fails 3 times, the agent tells the customer the order cannot be checked right now..."; "or for a refund-only proposal issues the refund"
Evidence: The owner's rule covers any lookup that keeps failing while no cancel or refund call is unanswered (Q5 reply, row 1), and each lookup gets its own 3 tries (Q9, C-65). The spec never defines "first lookup". The owner could read it as "only the conversation's first lookup", which would leave these lookups without a rule: the fresh lookup for another order (R-04: "the agent starts again from the lookup"), and the lookup again after A14 or A16 in the policy. "Refund-only proposal" is also coined without a definition. It means the R-06 refund proposal for an order that is already cancelled.
Pattern: A term the spec coins and never defines where it first appears.


Verifier: F9 | Style only | Nit | "First lookup" is the owner-accepted wording. Q9's reply accepts "Each lookup gets 3 tries: the first one, and each look-up-again after a call with no answer", which C-65 carries. R-12's second sentence covers every other failed lookup: "When a cancel or refund call is already unanswered, it hands off instead". R-04 says a new order "starts again from the lookup". "Refund-only proposal" sits directly under the row that defines it: "the lookup shows the order cancelled, with no refund | says it is already cancelled, proposes the refund ... and asks for a yes".
Decision: kept. Status: fixed. Verifier said Style only; the finding is an undefined coined term ("first lookup", "refund-only proposal"), a defect class, not a phrasing preference, so I kept it. Both terms are now defined in the rules.md opening paragraph.

F10 | Unclear | Nit | policy.md chart (the "Conversation over" group, A3/A8/A18/A19); rules.md R-04
Quote: "Conversation over" (chart.mmd group holding "Refunded, customer told", "Nothing changed, customer told", "Handed to staff, customer told", "Sent to Harbor Goods support")
Evidence: R-04 and row "the customer asks about another order after one is finished" say "when one is finished, the customer may ask about another, and the agent starts again from the lookup" (Q10, accepted). In the policy, every finished order ends in a group labelled "Conversation over", and no arrow leaves it. policy.md never says that one run of the chart is one order. That statement exists only in model.py, line 8. Reading policy.md, the owner would conclude that the conversation ends after one order.
Pattern: A policy label that, read as the owner would read it, contradicts a rule.

Verifier: F10 | Real | Nit | Behavior is settled by R-04 and the row "the customer asks about another order after one is finished | starts again from the lookup". But the group label "Conversation over", with no arrow leaving it, contradicts that for someone reading policy.md. The statement that one run of the chart is one order appears only in model.py line 8, so the owner could misread. That rules out Style only.
Decision: kept. Status: fixed. The chart group is renamed "This order finished", and index.md says the chart follows one order and another order starts again from the lookup.

Verifier count line: Real 7 (F1, F2, F3, F4, F6, F8, F10), Not real 0, Style only 3 (F5, F7, F9).

Totals: 10 merged (4 Important, 6 Nit); 9 kept, 1 dropped (F7, Nit); 0 pre-existing. Fixed 8, open 1 (F3), dropped 1. Drop rate: Important 0/4, Nit 1/6.
