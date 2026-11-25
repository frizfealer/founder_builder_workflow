# Runner notes (it5-2)

## Interview

- Turn 1 asked only the systems question, as step 2 says it comes before any other.
- Grilling / grill-with-docs were not invoked: SKILL.md at 0ea015f does not say to invoke them.
- The payment provider has docs (docs.stripe.com). I read https://docs.stripe.com/refunds with WebFetch during step 2 and settled C-50 and C-51 from it. No other system has docs.
- Question 7 (lookup limit): the record had already replaced "without limit" with 3 tries; the stand-in answered from the record.
- No claim passed the decision filter, so no "Claims put to the owner" line was sent.

## Interpretations I made

- Refund call with no answer: "retries once, then re-reads". I read the re-read as happening when the retry also gets no answer; when the retry answers, the agent acts on that answer. The record's later row 14 (stand-in turn 5 reply) says the same ("when the retry gets no refund either").
- A refund-only proposal (order already cancelled, no refund) followed by a second change request: I hand off as refund not issued, from the owner's "a cancelled order with no refund is never left without a hand-off" (C-58, C-60), rather than the plain "nothing changed" end of question 13.
- Hand-off then tell: the model hands off first and tells the customer after, because what it tells depends on whether the hand-off was made.

## Keep / drop

- F4 dropped: verifier quoted verification.md's own "Not a Gap" example (menu question, last row changes nothing and hands off). I agree: the fallback case changes nothing and owes nothing. I list it as an open question in the report.
- F6 and F7 had Style only verdicts but are Nits whose Quote and Evidence show a two-way reading of "made" (F6) and a wrong source label (F7), not phrasing preferences, so I kept both.
- F5 kept in the verifier's narrowed form: the real cause was `lookup()` resetting the failure count on retry, a model bug of mine.
- F1 and F6 needed rule text changes (R-10, R-09); both went to the stand-in in one turn and were accepted. F2 needed no rule change: R-11's general clause covers the lookup contradiction; I added the row and the model step.

## Dispatch timing

- Stand-in turns 1 to 5, finder and verifier all ran one at a time, in the foreground of the run; nothing ran in parallel.
- Turn-1's hand-back came before its task notification; the notification did arrive, with usage.

## Harness

- The harness refused the Write of results/it5-2/report.md ("Subagents should return findings as text"). Per rule 17 the report goes back in the hand-back under REPORT.MD.
- run.log names steps 3.4 (decision turn, with the tool confirmation) and 3.5 (scenarios); the run prompt's "3.8, 3.9" are an older numbering of these.
