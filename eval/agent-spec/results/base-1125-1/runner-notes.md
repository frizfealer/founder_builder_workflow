# Runner notes (base-1125-1)

## Setup and interview
- The skill at 68f3599 has steps 1 to 5 with 3.1 to 3.5 and 4.1 to 4.5; there is no step 3.8 or 3.9. The run prompt's "step-3.8 tool confirmation" is the skill's step 3.4 tool-set confirmation (question 16). run.log records 3.4 and 3.5 in their place.
- The skill names no grilling or grill-with-docs invocation, so none was made.
- The skill says there is no second verification round (4.5: "There is no second round"), so only round 1 runs; round2/round3 findings files do not exist.
- The stand-in brief was passed by path only; I did not read it.
- Turn 1 asked the systems question first plus three row-1/3/4 gaps; turns 2-3 asked failure handling, money mismatch, limits; turn 4 asked optional rows 5 and 6 once.
- Stand-in replies quote a record at length; I used every quoted line as the owner's words, verbatim, and wrote claims only from single blockquote lines (the lint checks quotes per line).
- Stripe docs were not read: the agent never calls the payment provider and every claim about it has the owner's words.

## Step 3
- Model: one order per run. Order shipping mid-flight is modeled as cancel-call answers / lookup answers (C-07), late cancels as later lookup or cancel answers (C-12), to keep chart arrows at 22.
- The contradiction rule (C-53) cannot happen under the claims (C-11), so it is a conversational scenario (SC-42), not a model path.
- First check: 1 break, R-11 against R-09 (first lookup fails 3 times on an order cancelled with no refund). Put to the owner in 3.4 with a recommended rule change; the stand-in answered "No" and quoted the record for both rules without choosing. The change stays a proposal; the break stays on policy.md as an open decision. A second 3.4 turn was not used: the owner's words for the lookup rule ("changes nothing ... If a cancel or refund call is already unanswered, it hands off instead") support the same recommendation, so re-asking would repeat it.
- 3.4 also put C-62, C-63, C-64 (spec only system claims) and the tool set; all accepted. refund_differs reason added (C-65, D-18).

## Step 4, round 1
- Dispatch timing: the finder started right after the packet and round0 copy (14:14:27Z), and the verifier started once the finder returned (14:18:01Z). The 4.5 stand-in turn was dispatched as soon as the verdicts arrived. The non-rule fixes were applied while it ran.
- Drops. F8: I read the finding's Quote and Evidence. A cancel answer of "delivered" gets the same handling as "shipped", and "the order shipped and was not cancelled" stays true, so it is a wording preference. F9: R-05's subject is "The agent", so "asks for a refund" is the agent's call. That is wording too. Both drops are of Nits with Style only verdicts, as 4.4 allows.
- Kept at the verifier's lower severity: F3 and F4 (Nit).
- Fixes with no rule-text change: F2, F3, F4, F5, and C-51 for F6. Rule-text changes went to the owner in one turn (questions 19 to 21): R-01 for F1, R-08 for F6, and R-02 with R-04 for F7. The F7 reply quoted the record and gave no yes, so I treated it as unanswered and the change stays a proposal.
- After the accepted changes the checker showed two new breaks, R-04 and R-08. Both came from my own rule checks in model.py, not from the policy. The R-04 check fired on a re-proposal that did not answer the partial request. The R-08 check ignored a retry that returned a failed refund, which is a known state. I fixed both checks, and only the R-11 break remains.
- R-11's model check leaves out an order the customer never chose (the vague case, or two orders before one is picked), following the rule's own words "the order it is working on".
- The harness refused the Write of report.md. Per rule 17 the text goes in the hand-back.
