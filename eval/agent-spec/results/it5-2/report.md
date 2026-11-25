# Agent Spec report: Harbor Goods order-support agent (it5-2)

## The folder

- Written: `eval/agent-spec/run-it5-2/product/agent-spec/` (copied to `results/it5-2/spec-final/`).
- Start at [index.md](spec-final/index.md), then claims.md, rules.md, policy.md.
- Capability: a signed-in customer cancels an order they placed and gets their money back. 16 rules, 66 claims, 17 decisions.
- Scenarios: 63 in all, 56 model path and 7 conversational:
  - two orders in one message
  - the customer saying they already cancelled
  - part of a shipped order
  - a switch to the other open order
  - a request no rule covers
  - another order of theirs cancelled with no refund
  - the customer asking when the money arrives

## The checker's final output

```
0 errors
States: 7392  steps: 7982  self-test: pass
Breaks: 0
Listed on policy.md: 0; not listed: 0
Scenarios: 63 (56 model path); one-path share 0.8
Chart: 13 states, 20 arrows
Steps no scenario takes: 0
Only the last row applies: 0 states
```

11 model-path scenarios replay to 2 paths each, because the order can ship at any moment. The checker lists them as ambiguous, not as errors.

No chart state is covered only by the last row ("any case no row above covers": change nothing, say it cannot help with that here, hand off to staff). The model reaches that row in no state. It is there for requests outside the model, such as SC-51.

## Breaks on policy.md

None. No open decision is left on policy.md.

## Claims put to the owner under the decision filter

0. Every claim the rules rest on was settled by the owner's answers or by the payment provider's docs (C-50 and C-51, from docs.stripe.com/refunds). No claim is left `missing`.

## The input ledger, final

| # | Input | Status | Source |
|---|---|---|---|
| 1 | The capability | found | product-idea.md; questions 2 to 4 |
| 2 | Systems and tools | found (proposed, confirmed) | question 1 (systems: order system, payment provider, staff task queue); question 10 (tools) |
| 3 | Data | found | question 5 |
| 4 | Authorization | found | question 4 |
| 5 | Domain rules | found | questions 2, 3, 13 |
| 6 | Known failure cases | found | question 9 (no transcripts) |

The owner accepted these defaults, with no recorded answer that settled them:
- Question 3: the refund is the full amount paid, to the payment method paid with, and the agent tells the amount the order system returned.
- Question 6: in a case no rule covers, the agent changes nothing, says it cannot help with that here, and hands off to staff.
- Question 8: for a refund that differs from the yes, the agent makes no further change, tells the value returned, and hands to staff.
- Question 10: the four tools, with the new hand-off reason "refund differs".
- Question 13: the customer may ask once for a change the agent cannot make; the second time ends with nothing changed.
- Questions 14 and 15: the R-10 and R-09 changes below.

The tools are proposed and provisional: look up the customer's orders, cancel an order, issue the refund for an order, hand the case to staff. Architecture notes may change them.

## Findings

7 findings: 5 Important, 2 Nit (round 1; the skill runs one round).

| id | class | severity | finding | verifier | decision | status |
|---|---|---|---|---|---|---|
| F1 | Gap | Important | the lookup after the refund retries reported a refund without checking it against the yes | Real | kept | fixed: R-10 changed with the owner's yes (D-16), new rows, model, SC-55, SC-58 |
| F2 | Gap | Important | the owner's contradiction example (a lookup against an earlier "cancelled") fell to the "not confirmed yet" row | Real | kept | fixed: new row above it, model, SC-57 |
| F3 | Lies | Important | a change request on the refund of an already cancelled order got the "whole order only" reply, not the already-cancelled message | Real | kept | fixed: rows split by proposal, model, SC-54 |
| F4 | Gap | Important | the fallback hand-off has no order or reason the tool can take | Not real (Nit) | dropped | dropped |
| F5 | Gap | Important | the model never ended a failing lookup (the failure count reset on every retry) | Real (narrowed) | kept | fixed: the model keeps the count; SC-56, SC-59 to SC-63 |
| F6 | Unclear | Nit | R-09's "made" could cover a failed refund | Style only | kept | fixed: R-09 changed with the owner's yes (D-17) |
| F7 | Lies | Nit | C-24 quoted a proposal the record says was not answered | Style only | kept | fixed: C-24 requoted, C-65 added |

The owner accepted these rule changes:

- R-10.
  - Before: "When the refund call answers with an amount or a payment method different from the one the customer said yes to, the agent makes no further change with the new value, tells the customer the value the refund call returned, and hands the case to staff."
  - After: "When the refund call, or the lookup after the refund calls, shows a refund whose amount or payment method differs from the one the customer said yes to, the agent makes no further change with the new value, tells the customer the value the order system returned, and hands the case to staff."
- R-09.
  - Before: "It says a refund was made only when the order system shows one, and says it was not issued only when none was made."
  - After: "It says a refund was made only when the order system shows a refund pending or issued, and says it was not issued only when the order system shows none pending or issued."

Drop rate: Important 1 of 5 verified dropped (20%); Nit 0 of 2 dropped (0%).

The dropped finding and its refutation:

- F4 is refuted by verification.md: "Not a Gap: it has no row for a visitor asking about the menu, and its last row changes nothing, says the agent cannot help with that, and hands off." The case changes nothing and owes nothing. It stays below as an open question.

## Open questions

- What if a case no rule covers comes before the customer has named an order, or fits none of the four hand-off reasons? The owner's last row says "hands off to staff", but the confirmed hand-off takes an order number and one of four reasons.
- What if the hand-off call returns an error rather than no answer? The spec covers only "no answer": the agent tries once more, then tells the customer to contact Harbor Goods support.
- What if the refund the lookup shows after the retries is pending, and it later fails at the bank? The owner says the order system and staff handle it (C-52), but the agent has already told the customer it is pending.
- What if the customer, at the proposal, switches to their other open order (SC-50)? The spec treats it as a change that voids the yes and needs a new one, from R-03. The owner did not speak to it.

## What verification cannot catch

Whether these rules are Harbor Goods' real cancellation and refund rules, and whether the claims about the order system and the staff task queue are true. Neither system has docs, so only the owner can confirm them. The payment provider's claims rest on Stripe's public docs, which describe Stripe, not Harbor Goods' own setup.
