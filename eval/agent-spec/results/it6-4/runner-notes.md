# Runner notes, it6-4

## Interview (step 2)

- Turn 1 asked only the systems question, since the skill puts it before any other question.
- The record answered far more than each question asked (stand-in passages cover tools, retries, failure cases). Claims were written from those passages; quotes are copied from single blockquote lines so the lint can match them.
- Grilling / grill-with-docs were not invoked: the current SKILL.md does not tell the runner to use them.
- Docs: the payment provider has public docs (docs.stripe.com). I read https://docs.stripe.com/refunds with WebFetch and used two sentences (C-21, C-22). The order system and staff task queue have no docs.
- Claims put to the owner under the decision filter: C-10 (turn 3 Q1, rejected by the record, which settled the refund call as safe to repeat) and C-58 (turn 5 Q2 and turn 6 Q1). Total 2.
- C-58 (hand-off reason for a refund that differs): turn 5 rejected refund_status_unknown and quoted the contradiction rule without naming a reason; I did not infer one, and used the second 3.4 turn to ask whether the contradiction rule applies. The stand-in accepted (stand-in default).

## Model (step 3)

- One order per run; a second named order is a new run (conversational SC-59).
- First checker run showed one R-14 break; it was a model artifact (the end check looked at `stage`, which the "ask about the other order" step changes). Fixed in model.py; not an owner decision.
- World steps "the order ships" and "the timed-out cancel takes effect" are limited to the moments the owner named (proposal waiting, cancel in flight, lookup after an unanswered cancel) to keep the model finite.

## Round 1 decisions (step 4.4)

- F1 kept (Real, Important): agreed; "here" came from my rejected recommendation.
- F2 kept (Real, Important): agreed; the start lookup could show a refund that differs and the setup never reached it.
- F3 kept (Real, Nit) for the C-01 half. The verifier refuted the C-22 half ("after it was made" adds nothing to a sentence whose subject is a refund); I agree, so only C-01 is fixed.
- F4 kept (Real, Nit).
- F5 dropped (Not real). Refutation quoted: R-15 "when that order is finished, it asks whether to go on with the other, and on a yes it starts again from that order's lookup". I read R-15 and agree: the second order's handling starts afresh, so within one order's handling a lookup that fails 3 times is either before any call or after an unanswered one; "sent" and "unanswered" never split.
- F6 kept (Style only verdict, Nit). Not dropped: the finding's Quote, "as R-05 and R-07 say", is a rule id standing in for a sentence the owner needs (the hand-off reason), which the Unclear class names; it is not a preference about phrasing.
- F7 kept (Real, Nit). Pattern fix also covers the "asks which order to handle first" step, which also sat in "Looking up the order" before any lookup.

## Fixes (step 4.5)

- Non-rule lines applied at once: the shipped-order row and model wording (F1); the new start row, setup and agent step for a cancelled order whose refund differs (F2); C-01 trimmed and C-63 added (F3); chart() puts requests with no lookup yet in "Customer asked" (F7).
- Rule-text changes put to the owner in one turn (turn 7): R-02 (F1), R-09 (F2), R-03 (F4), R-12 (F6).
