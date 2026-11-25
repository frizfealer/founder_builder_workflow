# Runner notes (base-1125-2)

## Steps 1-2
- Grilling / grill-with-docs not invoked: SKILL.md at 68f3599 does not say to invoke them.
- Systems question sent alone in turn 1 (the skill says "before any other question").
- Row 6 (failure cases) asked once (Q9) as the skill says for an optional row.
- Docs: the payment provider has public docs (docs.stripe.com); I read https://docs.stripe.com/refunds and recorded three sentences as docs claims (C-22, C-23, C-24). The agent never calls the provider, so no owner question needed it.
- The stand-in's replies quote a record that mentions tool names (list_orders, cancel_order, issue_refund, request_staff_followup) and earlier rule ids (R-10, R-13, "Round 4 row 9"). I used the content, not those ids.
- Question text in interview-log.json drops my "Qn. " numbering prefix; the log's own n carries the number.

## Step 3
- Row 2 started as proposed; the record named the calls, so the 3.4 tool-set question confirms them as system claims and puts the three spec-only system claims (C-12, C-16, C-28).
- Step 3.3 first run: 0 errors, 0 breaks, so step 3.4 had no break to put.
- The contradiction rule (R-12) and the whole-order rule (R-04, partial cancel) cannot be expressed by the model: a cancelled order never ships (C-14), so two contradicting answers are unreachable. Both get conversational scenarios.
- Chart fix: a customer who leaves after the agent said "only the whole order" was charted as "Nothing cancelled, customer told"; changed to "Customer left".
- Step 3.4 turn 1 (Q10-Q13): tool set, the mismatch reason, four policy choices. All accepted as stand-in default. The replies brought new owner facts (a lookup error counts as a failed try; an unanswered cancel can take effect later; never say "not cancelled" after an unanswered cancel unless a later cancel call answered; two orders in one message). Those became C-63 to C-67 and a model step "the unanswered cancel takes effect".
- Step 3.4 turn 2 (Q14): the new "never say not cancelled" line contradicts row 6. The owner answered "No" and quoted both, so it stays open. I wrote it as rule R-13 so the checker lists the break on policy.md as an open decision; I did not pick a side.

## Step 4
- One finder and one verifier, both opus, run one after the other. The skill allows only one round.
- Drops: F4, F10, F11, F13. In each case I read the line the verifier quoted and agreed it refutes the finding (round1-findings.md gives each reason).
- Kept against a Style only verdict: F9 and F14. Neither is a preference about phrasing: F9 is a missing row, and F14 is the Unclear class "an id standing in for a sentence".
- Direct fixes, no rule text changed: F2 (row wording), F3 (rows plus a model flag), F9 (row), F12 (C-06), F14 (C-35, C-56).
- Rule-text changes put to the owner in one turn (Q15 to Q18):
  - Q15: answered with record quotes only, no yes or no. The quotes ("Shipped, report it and issue no refund." and "never tells ... not cancelled unless a later cancel call answered") are the owner's words for the proposed After text, so I applied it as D-16, decided by "the owner". I recorded this in trial.json warnings.
  - Q16: accepted.
  - Q17: rejected. The owner gave its own rule for going on with the second order; I applied that rule. The mid-proposal switch stays open.
  - Q18: rejected, so F7 and F8 stay open.
- F1 status is "fixed": the first-cancel case it named is fixed. The second-cancel case is the R-13 break, open from Q14.
- I made path mistakes running build_log.py from results/ (exit 2, twice) and reran it from eval/agent-spec. It is a runner helper, not a skill script, so script_errors is 0.

## Step 5
- The harness refused the report.md write, so the report goes back in the hand-back under REPORT.MD.
