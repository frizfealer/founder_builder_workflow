# Round 1 findings (step 4.3 finder, step 4.4 verifier, step 4.5 answers)

Finder count line: 6 findings: 3 Important, 3 Nit.
Verifier count line: 3 Real (F2, F3, F5), 1 Not real (F1), 2 Style only (F4, F6).
Decisions: 5 kept, 1 dropped. Kept: F2, F3 (Important); F4, F5, F6 (Nit). Dropped: F1.

Each finding below is the finder's text verbatim, followed by the verifier's line verbatim and the decision.

---

```
F1 | Gap | Important | rules.md R-05, claims.md C-31, rules.md "What the agent does" (rows for the refund proposal)
Quote: "It sends no cancel call for an order already cancelled, and its status comes first over a request to cancel only some items or to send the refund elsewhere." (R-05); "the agent gives only the shipped or already-cancelled message." (C-31); the refund proposal state has rows only for "the customer said yes to the refund proposal" and "the customer said no to the refund proposal, or stopped answering"
Evidence: Owner, row 11 (packet Q4 reply): "Money is owed, so a cancelled order with no refund is never left without a hand-off." Owner, Q3 reply: the older "already cancelled order: the agent reports that and changes nothing" was "[Replaced on 2026-11-19 for an order cancelled with no refund or a failed refund: see Round 4, rows 5 and 11.]" Row 4's "already-cancelled message" was written against that replaced behaviour. In the spec, the "only" message gives no refund proposal and no hand-off in two cases. (a) The customer asks to cancel only some items of an order that is cancelled with no refund or a failed refund, or asks for its refund to go elsewhere. (b) While the refund proposal waits for a yes, the customer asks for the refund to go elsewhere. The policy has no arrow out of "Refund proposal waiting for yes" except A17 and A18. Row 115 would wrongly propose cancelling the whole order again. The last row (R-16) changes nothing and creates no task (D-01), so money stays owed with no hand-off.
Pattern: a rule's status-first precedence copied from an owner answer that a later answer replaced for some statuses, with no row for the replaced case. The cancelled-with-no-or-failed-refund order needs its own row for a partial or elsewhere request, both at the start and during the refund proposal.
```

Verifier: F1 | Not real | Important | R-05 says what the agent does for both statuses the finding names: "For an order already cancelled with no refund, it says so, proposes the refund of the order's total paid to its payment method, and issues it on the customer's yes; when the customer says no or stops answering, it issues no refund, hands the case to staff as "refund not issued" ... For an order already cancelled whose refund failed, it hands the case to staff as "refund not issued". It sends no cancel call for an order already cancelled, and its status comes first over a request to cancel only some items or to send the refund elsewhere." So in case (a) the status-first clause applies this handling, not a bare message; the "only ... message" wording is in C-31, not in the rule. In case (b), R-05 sends no cancel call and R-07 says "the refund waits for a yes to the refund proposal". R-13 closes off the harm the finding claims (the last row ending with no task): "The agent never leaves the order it is working on cancelled with no refund ... without a hand-off: it creates a follow-up task for store staff". The weak point is a third change made during the refund proposal. There the row "the customer changed the request a third time" ("changes nothing and tells the customer how to reach store staff") collides with R-13. The finding does not raise that case, and R-13 decides it. C-31's "only" wording also departs from R-05, but that would be a Lies finding, not this Gap.

Decision: **dropped**. Refutation: R-05, "For an order already cancelled with no refund, it says so, proposes the refund ... its status comes first over a request to cancel only some items or to send the refund elsewhere", with R-13, "The agent never leaves the order it is working on cancelled with no refund ... without a hand-off". Reason: I read both lines. For case (a) R-05 says what the agent does: the already-cancelled handling (refund proposal or hand-off) comes first. For case (b) R-06 says what the agent says to a request to send the refund elsewhere, and R-13 makes the hand-off certain if the refund is not issued, so the last row is never what the agent ends on while money is owed. The finding does not fit the Gap class.
Status: dropped.

---

```
F2 | Gap | Important | rules.md R-11, R-12, R-15; "What the agent does" row "that lookup shows the refund pending or issued"
Quote: "When the refund call answers with an amount different from the one the customer said yes to, ..." (R-12); "that lookup shows the refund pending or issued | says the order is cancelled and its refund is pending or issued, as the lookup shows, promising nothing about when the money arrives" (row); "it reports that status, with the amount and the payment method" (R-15)
Evidence: Owner, Q10 (accepted): when the refund's amount "differs from the amount the customer said yes to", the agent "makes no further change with the new amount, tells the customer the amount the refund call returned, and hands the case to staff ... refund_amount_differs." The lookup returns each order "with its refund" (C-47), and the refund has an amount (Q2 reply, refund fields). R-12 covers only an amount from the refund call. In R-11's path (refund call unanswered, retry gets no refund, lookup finds a refund pending or issued), the agent passes on the lookup's refund amount as success. Nothing says what happens when that amount differs from the confirmed one, and no hand-off is created.
Pattern: a mismatch check applied to one tool that returns an amount but not to another tool that returns the same amount. Every source of the refund amount needs the R-12 check.
```

Verifier: F2 | Real | Important | Not refutable. R-12 checks only "When the refund call answers with an amount different". The R-11 path ends at the row "that lookup shows the refund pending or issued", and R-15 then passes on the lookup's amount ("it reports that status, with the amount and the payment method"). C-47 (lookup) has an empty "if it differs from what the customer confirmed" column. The verification checklist names this exact Gap: "an amount passed on from a tool with nothing said about a mismatch". The spec itself says an amount can differ (C-41, R-12). Nothing stops a refund with a different amount, created by an unanswered first call, from surfacing through the lookup.

Decision: **kept**, Important.
Status: **fixed**. The fix changes R-12's text, so it went to the owner as a proposal (interview-log Q14, before and after shown); the owner accepted the recommendation. R-12 now covers the refund call and the lookup after an unanswered refund call. Added money claim C-65 (the lookup's refund amount, with its "if it differs" cell), C-66 (the reason "refund amount differs"), decision D-15, the row "that lookup shows a refund of a different amount", the model's hidden outcome "refund call gets no answer (refund created, different amount)" and lookup answer "order list shows a refund of a different amount", an R-15 check that a refund of another amount is never reported as the confirmed one, and scenarios SC-54, SC-56. Pattern searched: the refund amount reaches the agent from the refund call, the retry and the lookup; all three are now covered.

---

```
F3 | Lies | Important | claims.md C-42
Quote: "One hand-off call covers every case the agent hands to staff, with the order number and a reason: refund not issued, refund status unknown, or cancellation unknown."
Evidence: The quote it cites lists three reasons and does not say "every case". The owner's record says "One handoff call covers both the failed-refund case and the unknown-cancellation case" (packet Q7 reply). R-12, D-11 and row "the refund call answered with a different amount" hand off with a fourth reason, "refund amount differs", accepted in Q10. Anyone building the hand-off tool's reasons from C-42 leaves out the reason R-12 needs, so the R-12 hand-off fails.
Pattern: a claim that lists a tool's allowed values, not updated after a later answer added a value, and worded as complete ("every case").
```

Verifier: F3 | Real | Important | Not refutable. C-42's quote lists three reasons and does not contain "every case". R-12, D-11, A5/A19 and SC-23 all hand off with "refund amount differs", the reason the Q10 stand-in accepted, so C-42's "every case" with three reasons contradicts the spec's own rules. Those rules decide what the agent does, but not what the tool claim says the tool accepts. The severity rests on someone building the tool's reasons from C-42, and the ledger calls the tools "provisional", so Nit is defensible.

Decision: **kept**, Important (the verifier's severity).
Status: **fixed**. C-42 now says only what its quote says: "The hand-off call takes the order number and a reason: refund not issued, refund status unknown, or cancellation unknown." The fourth reason has its own claim, C-66, quoting the accepted answer of Q10, and R-12 rests on it.

---

```
F4 | Lies | Nit | claims.md C-45, C-46, C-41
Quote: "A refund that fails at the payment provider after the conversation reaches the order system, which creates the staff task; the agent has no part in it." (C-45); "A refund can fail after it is issued, when the customer's bank or card issuer cannot process it." (C-46); "The refund amount the agent proposes is the order's total paid, from the lookup; the refund call answers with the refund's own amount." (C-41)
Evidence: C-45's quote (packet Q1 reply), "This is not the agent's job: the order system learns of the failure from the payment provider and creates the staff task.", has no "after the conversation". The spec added that condition to reconcile the quote with R-10. C-46's Stripe quote ("A refund can fail if the customer's bank or card issuer can't process it.", packet, Docs pages read) has no "after it is issued". C-41's quote column holds only the Q10 recommendation about what to do on a mismatch. It does not hold the facts the claim states, which come from the Q10 question text.
Pattern: a claim that states a condition or fact its own quote does not contain.
```

Verifier: F4 | Style only | Nit | No rule rests on C-45 or C-46: a grep of every "Rests on" line shows neither. C-41 rests under R-12, and R-12's behavior matches C-41's quote exactly. Its facts are also carried by C-16 ("refund amount = order total paid") and the Q10 question text. The packet's Stripe line "Stripe notifies you using the `refund.failed` event" gives some support to C-46's "after it is issued". No agent behavior changes, and the owner would not misread the added conditions.

Decision: **kept**, Nit. The verdict is Style only; I read the finding's Quote and Evidence and do not agree it is a preference about phrasing: each claim states a condition its own quote does not contain, which is the Lies class ("a claim says more than its quote").
Status: **fixed**. C-45 now reads "When a refund fails at the payment provider, the order system learns of the failure and creates the staff task; this is not the agent's job."; C-46 reads "A refund can fail when the customer's bank or card issuer cannot process it."; C-41's quote is now the Q10 question passage that states its facts ("The agent proposes the refund amount from the order list (the order's total paid), and the refund call answers with the refund's own amount."), and its "if it differs" cell carries the accepted answer. Pattern searched over every claim's text against its quote; no other instance found.

---

```
F5 | Lies | Nit | rules.md D-01, D-11, D-12, D-13
Quote: "the owner, accepting the recommendation" (decided by, for all four)
Evidence: eval/agent-spec/run-it6-1/product/interview-log.json gives "answered_by": "stand-in default" for questions 6, 10, 12 and 13, the answers behind D-01, D-11, D-12 and D-13. Every other question reads "record". The owner never made these four decisions. A stand-in accepted the defaults. The claims mark the same answers "proposed, accepted" (C-41, C-51, C-52, C-53), but the Decisions table credits the owner.
Pattern: a decision credited to the owner when the log records a stand-in default. These need a "decided by" the owner can tell apart, so they know to confirm them.
```

Verifier: F5 | Real | Nit | Not refutable. interview-log.json, a source the packet lists, gives "answered_by": "stand-in default" for questions 6, 10, 12 and 13. D-01, D-11, D-12 and D-13 say "the owner, accepting the recommendation". The definitions name this exact case as Lies: "a decision is logged as the owner's when the owner never made it". No behavior changes.

Decision: **kept**, Nit.
Status: **answered**. An input supports the line: the reply to each of Q6, Q10, Q12 and Q13 is the owner's reply in this run, and each reads "Yes, I accept your recommendation."; the skill names exactly this case "the owner, accepting the recommendation" in the Decisions table. The report lists these decisions as defaults the owner accepted, so the owner can confirm them. D-15 (Q14) is the same case.

---

```
F6 | Unclear | Nit | claims.md C-36 (first use), also C-37, C-59, rules.md R-10, rows "the first refund call answered a passing error ..." and "the second refund call answered a passing error ..."
Quote: "A refund call that meets a terminal error leaves a refund with the status failed; a passing error creates no refund." (C-36)
Evidence: The owner's word is "transient" ("terminal refund error returns a refund with status failed, transient error creates none"; "transient = payment provider temporarily unavailable, retry once", packet Q7 reply). "Passing error" is a term the spec made up. Where it first appears (C-36) it has no definition, and the definition only comes 23 claims later in C-59. R-10 defines it inline, but C-36 and C-37 use it first.
Pattern: a made-up term that replaces the owner's own word and has no one-line definition where it first appears.
```

Verifier: F6 | Style only | Nit | C-36's own quote cell, in the same row as the term's first use, gives the owner's word: "terminal refund error returns a refund with status failed, transient error creates none". C-37 likewise has "One retry allowed on a transient error" beside "retries once on a passing error". "Passing" is used in its everyday sense, a near-synonym of transient, and is set against "terminal". R-10, which every relevant row of "What the agent does" cites, defines it inline: "A passing error, when the payment provider is briefly unavailable". No behavior changes, and the owner would not misread it. "Terminal error" is just as undefined until C-59, and the finding leaves it out.

Decision: **kept**, Nit. The verdict is Style only; I read the finding's Quote and Evidence and do not agree it is a preference about phrasing: it is a coined term with no one-line definition where it first appears, which the skill's Plain-words rule requires.
Status: **fixed**. C-36, where both terms first appear, now defines each in one line: a terminal error "(one that will not go away: the payment method can no longer receive money, or the payment provider declines)" and a passing error "(the owner's "transient" error: the payment provider is briefly unavailable)". The verifier's note that "terminal error" had the same defect is fixed by the same edit. R-10's text was left as it was; it already defines both terms.

---

Pre-existing: none (no earlier round). Open: none from this round.

Also applied in step 4.5, not from a finding: the owner's reply to Q14 quoted a recorded rule no claim carried ("when two answers from the order system contradict each other ..."). It is now claim C-67, rule R-17 (owner's words), decision D-16, a row of "What the agent does", the model outcome "refund call answers that the order is not cancelled", and scenarios SC-53, SC-55, SC-57.
