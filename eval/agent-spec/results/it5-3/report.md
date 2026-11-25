# Agent Spec report: Harbor Goods order-support agent

## The folder

- Written: `eval/agent-spec/run-it5-3/product/agent-spec/`, read from [index.md](spec-final/index.md) (the copy in this results folder; the original is `run-it5-3/product/agent-spec/index.md`). One capability: a signed-in customer cancels an order and gets the money back.
- Scenarios: 51 in all. 44 are model paths and 7 are conversational: two orders in one message, going on with the second order, part of a shipped order, a question that is not a yes, switching to another order after the yes, a customer who says the refund already arrived, and a request no rule covers.

## The checker's final output

```
0 errors
States: 41526  steps: 43219  self-test: pass
Breaks: 0
Listed on policy.md: 0; not listed: 0
Scenarios: 51 (44 model path); one-path share 0.95
  SC-33: ambiguous (2 paths)
  SC-41: ambiguous (2 paths)
Chart: 14 states, 26 arrows
Steps no scenario takes: 0
Only the last row applies: 0 states
```

No chart state is covered only by the last row ("any case no row above covers"). None of the reachable policy depends on it. Only conversational cases outside the model, such as SC-49 (asking to change a delivery address), reach it.

## Breaks on policy.md

None. No open decision is listed on `policy.md`.

## Claims put to the owner under the decision filter

3 claims:

- C-45: a lookup can get no answer or an error.
- C-46: a cancel call with no answer can take effect later.
- C-47: the refund call is keyed on the order number, so a second call makes no second refund.

The owner's record settled all three. No claim is left as kind `missing`, and none is `spec only`.

## The input ledger, final

| # | Input | Status | Source |
|---|---|---|---|
| 1 | The capability | found | product-idea.md |
| 2 | Systems and tools | found | Questions 1 and 7. The order system (Harbor Goods, no docs), the payment provider (an outside service like Stripe, docs.stripe.com) and the staff task queue (Harbor Goods, no docs). Four tools: look up the orders, cancel an order, issue the refund, create a staff follow-up task. |
| 3 | Data | found | Questions 2 and 7: order statuses, and the order and refund fields |
| 4 | Authorization | found | Question 4 |
| 5 | Domain rules | found | Questions 2, 3 and 11 |
| 6 | Known failure cases | found | Question 6: three known cases, no transcripts |

Defaults the owner accepted (stand-in defaults, `answered_by: "stand-in default"`):

- What the agent does in a case no rule covers (question 5).
- The refund-amount mismatch handling (question 10).
- Ending after the third ask for part of an order (question 11).
- Two rule changes from verification: R-12 (question 12) and R-14 (question 13).

The tool set was proposed by this skill and then confirmed with the owner's four changes. It is provisional, and architecture notes may change it.

## Findings

8 findings: 4 Important, 4 Nit. Kept 6 (4 Important, 2 Nit), dropped 2 (both Nit). Full detail is in [round1-findings.md](round1-findings.md).

| id | class | severity | where | status |
|---|---|---|---|---|
| F1 | Gap | Important | R-18 vs the R-10 row: a lookup that contradicts the cancel | open: a row was added, and the change to R-18's text stays a proposal |
| F2 | Gap | Important | R-12: a mismatched amount shown by the lookup | fixed: the owner accepted the R-12 change (D-13) |
| F3 | Gap | Important | R-15 had no row in "What the agent does" | fixed: two rows added |
| F4 | Unclear | Important | R-14: a hand-off with no reason that fits | fixed: the owner accepted the R-14 change (D-14) |
| F5 | Unclear | Nit | the R-02 row was narrower than R-02 | fixed: the row's situation now matches the rule |
| F6 | Unclear | Nit | "passing" and "for good" in R-07 and R-10 | dropped |
| F7 | Unclear | Nit | "refunded" in R-11 | dropped |
| F8 | Lies | Nit | C-27, C-31, C-44: the quotes did not support the claims | fixed |

Drop rate:

- Important: 0 of 4 verified.
- Nit: 2 of 4 verified.

Dropped findings and their refutations:

- F6: "A refund call can fail in a passing way (the payment provider is temporarily unavailable) ... or for good (the payment method can no longer receive money, or the provider declines)" (C-29). claims.md is read before rules.md, so the terms are defined where they first appear.
- F7: "Its final message matches the order's final refund status" (R-11). Every row that tells the customer this says "the refund is issued or pending".

The verifier called F3 Not real and F8 Style only. Both were kept. For F3, the last row of the table reads "any case no row above covers", so R-15 needed rows of its own. For F8, the finding is about quotes that do not support their claims, not about phrasing.

Proposal left open, for the owner:

- R-18 now: "When two answers from the order system contradict each other, such as a cancel call that answered cancelled and a refund call that answers the order is not cancelled, the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as cancellation_unknown."
- R-18 proposed: "When two answers from the order system contradict each other, such as a cancel call that answered cancelled and a refund call or a lookup that shows the order not cancelled, the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as cancellation_unknown, whatever another rule would do with either answer."
- The owner replied with the record's row 10, which names this exact case, but did not accept the wording.

## Open questions

- What if, after both refund calls, the lookup shows the order not cancelled? The table and the model hand off as cancellation_unknown, under R-18 and the owner's row 10. But R-10's text still says "no refund or a failed one is handed off as refund_not_issued", and the R-18 change that would settle which rule wins is unanswered.
- What if the hand-off call fails twice for an order that is cancelled with no refund? The agent tells the customer to contact Harbor Goods support. Staff then get no task, and nothing in the inputs says who learns that the refund is still owed.
- What if a cancel with no answer takes effect after the agent has already handed off as cancellation_unknown, with the order still showing placed or processing? The refund is then owed, and only the staff task covers it.
- What if the customer names two orders in one message, or wants a second order after the first? The model holds one order, so these cases rest on conversational scenarios SC-43 and SC-44 and on R-15's two rows, not on a model path.
- What if a request no rule covers, such as changing the delivery address, needs staff action? Since the owner accepted the R-14 change, the agent sends the customer to Harbor Goods support and creates no follow-up task.

## What verification cannot catch

Two things only the owner can confirm:

- Whether these rules are Harbor Goods' real cancellation and refund rules.
- Whether the claims about the undocumented systems are true: the order system and the staff task queue have no docs.

Their behavior here (time-outs, keyed calls, cancels that take effect late) comes from the owner's record, not from documentation. The payment provider's claims rest on docs.stripe.com/refunds, but the agent reaches it only through the order system.
