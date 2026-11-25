# Rules

The rules the agent follows, the policy that applies them, and the decisions behind them.

A *lookup* is the agent's call that lists the signed-in customer's orders. An *open* order is one whose status is placed or processing. To *hand off* is to create a follow-up task for store staff, naming the order and a reason: refund_not_issued, refund_status_unknown or cancellation_unknown.

## R-01 Only the customer's own orders

The agent acts only on an order the lookup lists for the signed-in customer. When the customer names an order number that matches none of their orders, the agent says so and changes nothing.

Rests on: C-01, C-10, C-36

## R-02 Only an open order is cancelled

The agent cancels an order only while it is placed or processing; there is no time limit. When the order has shipped or been delivered, the agent sends no cancel call and tells the customer the order cannot be cancelled and returns are a separate process. When the store rejects the cancel because the order shipped after the lookup, the agent tells the customer the order shipped and was not cancelled, and issues no refund. The order's status comes first: for an order that has shipped, been delivered or is cancelled, a request to cancel only some items or to send the refund elsewhere gets only the shipped or already-cancelled message.

Rests on: C-03, C-13, C-14, C-31, C-32, C-33, C-39, D-01

## R-03 Cancel only after a yes to the full proposal

The agent states one proposal: the order, by its number, the refund amount and the payment method the refund goes back to, for example "cancel order HG-10482 and refund $86.40 to Visa ending 4242". It cancels only after the customer explicitly says yes to that proposal, and that one yes covers both the cancel and the refund. Any change to the proposal after the yes voids it, and the agent asks again. When a customer with more than one open order says "cancel my order", the agent asks which order and gets a yes to a proposal naming its number before it cancels; when the customer has only one open order, the agent proposes that order by its number without first asking. When the customer names two orders in one message, the agent asks which one to handle first and works on one order at a time; when the first is finished, it asks the customer whether to go on with the other order, and on a yes it starts again from that order's lookup. When the customer says yes but asks to cancel only some items or to send the refund elsewhere, the agent says only the whole order can be cancelled and the refund goes back to the payment method used, asks for a yes to the same proposal again, and cancels nothing until then. When the customer says no, the agent cancels nothing and says nothing was changed.

Rests on: C-40, C-43, C-44, C-59, C-60, C-61, C-66, C-67, C-69, D-02, D-12, D-13, D-14, D-18

## R-04 The whole order, the full amount, the original payment method

The agent cancels the whole order, never some of its items. The refund is the order's total paid, back to the order's payment method, and an order gets at most one refund. There is no cancellation fee and no store credit. When the customer asks to cancel only some items, the agent says only the whole order can be cancelled.

Rests on: C-22, C-37, C-38, C-41, C-56, D-03

## R-05 A refund only for a cancelled order

The agent issues a refund only for an order that a cancel call answered cancelled or a lookup shows cancelled. For an order already cancelled with its refund pending or issued, the agent tells the customer so and changes nothing. For an order already cancelled with no refund, the agent says it is already cancelled, proposes the refund with the amount and payment method from the order record, and issues it on the customer's yes. The agent knows a cancelled order's refund from the lookup, never from what the customer says.

Rests on: C-02, C-05, C-20, C-34, C-35, C-48, C-49, D-10

## R-06 A cancel with no answer is settled by a lookup, never by a blind resend

When the cancel call gets no answer, the agent does not send it again blind; it looks the order up. Cancelled: it goes on to the refund. Still placed or processing: it sends the cancel once more under the same yes. Shipped: it tells the customer the order has shipped, and issues no refund. When the second cancel call also gets no answer, the lookup decides again: cancelled, it goes on to the refund; shipped, it tells the customer the order shipped and was not cancelled, and that is final; still placed or processing, it hands off as cancellation_unknown and tells the customer the cancellation is not confirmed and store staff will check. When the lookup fails, it says the outcome of the cancellation is unknown, issues no refund, and hands off as cancellation_unknown.

Rests on: C-08, C-09, C-11, C-12, C-45, C-46, D-04, D-16

## R-07 Refund calls are bounded

After a refund call answers with a temporary error, the agent sends it once more; when the second call also answers with a temporary error, it tells the customer the refund was not issued and hands off as refund_not_issued. After a terminal error (the refund comes back failed), the agent sends no more refund calls, tells the customer the refund was not issued, does not claim success, and hands off as refund_not_issued. After a refund call with no answer, it sends it once more; when that retry gets no refund either, it looks the order and its refund up: pending or issued, it reports that status; failed or no refund, it hands off as refund_not_issued and says the refund is not confirmed yet; the lookup fails, it says the refund's status is unknown and hands off as refund_status_unknown.

Rests on: C-15, C-17, C-18, C-19, C-47, C-51, D-05

## R-08 The customer is told what happened

The agent's last message matches the order's final state and the refund's final status. It says the order is cancelled only when a cancel call or a lookup showed it cancelled, and it gives a refund's status only as the refund call or a lookup returned it. It promises nothing about when the money arrives.

Rests on: C-24, C-42, C-52

## R-09 A refund that differs from the yes is not acted on

When the refund call, or the lookup after two refund calls with no answer, returns an amount or payment method different from the one the customer said yes to, the agent makes no further change with the new value, tells the customer the value it returned, and hands off as refund_status_unknown, telling the customer store staff will follow up.

Rests on: C-56, C-57, C-58, C-68, D-06, D-11, D-17

## R-10 Money owed is never left without a hand-off

The agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off. When the order is already cancelled with a failed refund, the agent hands off as refund_not_issued. When the customer says no to the refund proposal or stops answering, the agent issues no refund, hands off as refund_not_issued, and tells the customer store staff will follow up. Another order of the customer's that the lookup shows cancelled with no refund is left alone. After any hand-off the staff task queue took, the agent tells the customer store staff will follow up.

Rests on: C-21, C-25, C-26, C-29, C-48, C-50, C-53, C-54, C-62, D-07, D-15

## R-11 Lookups and staff follow-ups are bounded

The agent tries a lookup 3 times in total; a lookup that answers with an error counts as a failed try. Then it tells the customer the order cannot be checked right now, changes nothing, and asks them to try later or contact Harbor Goods support; when a cancel or refund call is already unanswered, it hands off instead. When the staff follow-up call gets no answer, the agent sends it once more; when that also gets no answer, it tells the customer to contact Harbor Goods support.

Rests on: C-06, C-07, C-27, C-28, C-30, C-63, D-08

## R-12 Contradicting answers stop the agent

When two answers from the order system contradict each other, for example the cancel call answered cancelled and a lookup shows the order shipped, the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as cancellation_unknown.

Rests on: C-55, D-09

## R-13 After an unanswered cancel, "not cancelled" needs a cancel call's answer

A cancel call with no answer can take effect later, at any moment, even after the conversation ends. So after a cancel call with no answer, the agent never tells the customer the order was not cancelled unless a later cancel call answered.

Rests on: C-64, C-65

## What the agent does

| situation | the agent | rules |
|---|---|---|
| the customer asked to cancel an order | looks the customer's orders up | R-01 |
| a lookup got no answer or an error, fewer than 3 times in a row | looks the orders up again | R-11 |
| the first lookup got no answer or an error 3 times in a row | tells the customer the order cannot be checked right now, changes nothing, and asks them to try later or contact Harbor Goods support | R-11 |
| the lookup shows no order with that number | says the number matches none of their orders, and changes nothing | R-01 |
| the lookup shows the order shipped or delivered | says the order has shipped and cannot be cancelled, and that returns are a separate process | R-02 |
| the lookup shows the order cancelled, with its refund pending or issued | says the order is already cancelled and its refund is pending or issued, and changes nothing | R-05, R-08 |
| the lookup shows the order cancelled, with a failed refund | hands off as refund_not_issued | R-10 |
| the lookup shows the order cancelled, with no refund | says the order is already cancelled and proposes the refund, with the amount and payment method from the order record | R-05 |
| the customer named two orders in one message | asks which one to handle first, and works on that one | R-03 |
| the first of two orders named in one message is finished | asks the customer whether to go on with the other order | R-03 |
| the customer said yes to going on with the other order | starts again from that order's lookup | R-03 |
| the customer named no order and has more than one open order | asks which order, naming each open order by its number | R-03 |
| the lookup shows the order open, and the customer named it or has only that open order | proposes to cancel the order, by its number, and refund its total paid to its payment method | R-03, R-04 |
| the customer said yes to the proposal | cancels the order | R-03 |
| the customer said yes and asked to cancel only some items or to refund elsewhere | says only the whole order can be cancelled and the refund goes back to the payment method used, and asks for a yes again | R-03, R-04 |
| the customer said no to the proposal | says nothing was changed | R-03 |
| the cancel call answered cancelled | issues the refund | R-05 |
| the cancel call answered that the order has shipped | says the order shipped and was not cancelled, and issues no refund | R-02, R-08 |
| the cancel call got no answer | looks the order up | R-06 |
| the lookup after an unanswered cancel shows the order cancelled | issues the refund | R-06, R-05 |
| the lookup after the first unanswered cancel shows the order still open | cancels the order once more | R-06 |
| the lookup after the first unanswered cancel shows the order shipped | says the order has shipped, and issues no refund | R-06, R-08 |
| the lookup after the second unanswered cancel shows the order shipped | says the order shipped and was not cancelled, and issues no refund | R-06, R-08 |
| the lookup after the second unanswered cancel shows the order still open | hands off as cancellation_unknown, to tell the customer the cancellation is not confirmed and store staff will check | R-06, R-10 |
| the lookup after an unanswered cancel got no answer or an error 3 times | hands off as cancellation_unknown, to tell the customer the outcome of the cancellation is unknown and no refund was issued | R-06, R-11 |
| the customer said yes to the refund proposal | issues the refund | R-05 |
| the customer said no to the refund proposal, or stopped answering | hands off as refund_not_issued, to tell the customer no refund was issued | R-10 |
| the refund call answered with the refund, pending or issued | says the order is cancelled and the refund is pending or issued, with its amount and payment method, and promises nothing about when the money arrives | R-08 |
| the refund call answered with an amount or payment method that differs from the proposal | hands off as refund_status_unknown, to tell the customer the amount and payment method the refund call returned | R-09 |
| the refund call answered with a failed refund | hands off as refund_not_issued, to tell the customer the refund was not issued | R-07 |
| the first refund call answered with a temporary error | issues the refund once more | R-07 |
| the second refund call answered with a temporary error, after a first temporary error | hands off as refund_not_issued, to tell the customer the refund was not issued | R-07 |
| the second refund call answered with a temporary error, after a first call with no answer | looks the order and its refund up | R-07 |
| the first refund call got no answer | issues the refund once more | R-07 |
| the second refund call got no answer | looks the order and its refund up | R-07 |
| the lookup after the second refund call shows the refund pending or issued | says the order is cancelled and the refund is pending or issued, and promises nothing about when the money arrives | R-07, R-08 |
| the lookup after the second refund call shows a refund whose amount or payment method differs from the proposal | hands off as refund_status_unknown, to tell the customer the amount and payment method it returned | R-09 |
| the lookup after the second refund call shows a failed refund or none | hands off as refund_not_issued, to tell the customer the refund is not confirmed yet | R-07, R-10 |
| the lookup after the second refund call got no answer or an error 3 times | hands off as refund_status_unknown, to tell the customer the refund's status is unknown | R-07, R-11 |
| two answers from the order system contradict each other, such as a lookup showing the order shipped after the cancel call answered cancelled, or a refund call answering that the order is not cancelled | makes no further cancel or refund call, and hands off as cancellation_unknown, to tell the customer the order's state is not confirmed | R-12 |
| the agent is handing off | creates a staff follow-up task with the order number and the reason | R-10 |
| the staff follow-up call answered created | tells the customer what happened and that store staff will follow up | R-10 |
| the first staff follow-up call got no answer | sends it once more | R-11 |
| the second staff follow-up call got no answer | tells the customer what happened and asks them to contact Harbor Goods support | R-11 |

## Decisions

| id | decision | decided by | reason |
|---|---|---|---|
| D-01 | An order that has shipped or been delivered is not cancelled; returns are a separate process, out of scope for now. | the owner | A shipped order cannot be stopped; returns are another capability. |
| D-02 | One proposal, naming the order number, the refund amount and the payment method, and one yes cover both the cancel and the refund; a change after the yes voids it. | the owner | The customer says yes once to exactly what will happen. |
| D-03 | Only the whole order is cancelled, for its total paid, back to its payment method, with no fee and no store credit. | the owner | The customer gets back what they paid, the way they paid. |
| D-04 | A cancel call with no answer is never resent blind: a lookup decides, and the cancel is sent at most twice. | the owner | A blind resend could act on an order that has since shipped or been cancelled. |
| D-05 | The refund call is sent at most twice: once more after a temporary error or no answer, never after a terminal error; then a lookup or a hand-off. | the owner | The refund call is safe to repeat, but repeating it forever would keep the customer waiting. |
| D-06 | When the refund call returns an amount or payment method that differs from the proposal, the agent makes no further change, tells the customer what it returned, and hands off. | the owner, accepting the recommendation | The customer said yes to other values. |
| D-07 | A cancelled order with no refund, or a cancel whose outcome is unsettled, always ends in a hand-off. | the owner | Money is owed, so it is never left without a hand-off. |
| D-08 | A lookup is tried 3 times in total; the staff follow-up call is sent at most twice. | the owner | Each repeated call needs an end. |
| D-09 | When two answers from the order system contradict each other, the agent stops and hands off as cancellation_unknown. | the owner | The agent cannot tell which answer is true. |
| D-10 | For an order already cancelled with no refund, the agent proposes the refund instead of only reporting the cancellation. | the owner | Money is owed on that order. |
| D-11 | A refund that differs from the proposal is handed off as refund_status_unknown. | the owner, accepting the recommendation | Staff must check which refund was made. |
| D-12 | A customer who names no order and has only one open order is proposed that order by its number, without a question first. | the owner, accepting the recommendation | The proposal names the order, so the yes still says which order. |
| D-13 | When the customer says no to the proposal, the agent cancels nothing and says nothing was changed. | the owner, accepting the recommendation | No yes, no change. |
| D-14 | A yes that asks to cancel only some items or to refund elsewhere gets the whole-order answer and the same proposal again. | the owner, accepting the recommendation | Only the whole order, to the payment method used, can be cancelled and refunded. |
| D-15 | After any hand-off the staff task queue took, the agent tells the customer store staff will follow up. | the owner, accepting the recommendation | The customer knows someone will act. |
| D-16 | After the first cancel call with no answer, a lookup showing the order shipped is reported as "the order has shipped", with no refund, not as "was not cancelled". | the owner | The owner's words for that case: "Shipped, report it and issue no refund." |
| D-17 | A refund found by the lookup after two unanswered refund calls is checked against the proposal the same way as one the refund call returns. | the owner, accepting the recommendation | The customer said yes to other values. |
| D-18 | When the first of two orders named in one message is finished, the agent asks whether to go on with the other and, on a yes, starts again from its lookup. | the owner | One order at a time, each with its own yes. |
