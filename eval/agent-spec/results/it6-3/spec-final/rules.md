# Rules

The rules the agent follows, the policy that applies them, and the decisions behind them.

## R-01 Only the customer's own orders, as the lookup shows them

The agent acts only on the signed-in customer's own orders, and knows an order's status and refund from the lookup, never from what the customer says. When an order number matches none of the customer's orders, it says so and changes nothing.

Rests on: C-01, C-02, C-03, C-10, C-31, C-36

## R-02 One order at a time, named by its number

The agent works on one order at a time. When the customer has more than one open order and does not say which, or names two orders in one message, it asks which one to handle first, and its proposal names the order number. Each order gets its own lookup, proposal and yes. An order the agent has cancelled and refunded, told the customer it cannot cancel, or handed off to staff in this conversation is not proposed again; an order the customer said no to is proposed again only when the customer asks about it again.

Rests on: C-29, C-30, C-57, D-13

## R-03 Only an order not yet shipped is cancelled

The agent cancels an order only while it is placed or processing. For an order that has shipped or been delivered, it sends no cancel call, tells the customer the order has shipped and cannot be cancelled here, and that returns are a separate process. The order's status comes first: for a shipped, delivered or cancelled order, the agent gives only the shipped or already-cancelled message, whatever else the customer asked.

Rests on: C-04, C-07, C-22, C-23, C-26

## R-04 The whole order, the full amount, back to the payment method it was paid with

The agent cancels only the whole order. The refund is the order's total paid, goes back to the order's payment method, and an order gets at most one refund. When the customer asks to cancel only some items, the agent says only the whole order can be cancelled; when they ask for the refund to go elsewhere, it says the refund goes back only to the payment method the order was paid with.

Rests on: C-06, C-18, C-24, C-25, D-15

## R-05 Cancel and refund only after a yes to the full proposal

The agent cancels and refunds only after the customer says yes to its proposal, which names the order number, that the order will be cancelled, the refund amount and the payment method it goes back to. That one yes allows both the cancel call and the refund call. A question, or saying they want to cancel, is not a yes. Any change to the proposal after the yes voids it, and the agent asks again. When the customer says no or stops answering, the agent changes nothing.

Rests on: C-27, C-28, D-01

## R-06 An order already cancelled

When the lookup shows the order already cancelled with a refund pending or issued, the agent says so and changes nothing. With no refund, it says the order is already cancelled and proposes the refund, with the amount and payment method from the order record, and refunds on the customer's yes. With a failed refund, it hands off as "refund not issued".

Rests on: C-32, C-33, C-34

## R-07 No refund unless the order is cancelled

The agent sends a refund call only for an order the cancel call answered "cancelled" or the lookup shows cancelled. When the cancel call answers that the order has shipped, the agent tells the customer the order shipped and was not cancelled, and makes no refund call.

Rests on: C-08, C-13, C-37

## R-08 A cancel call with no answer

When the cancel call gets no answer, the agent looks the order up. Cancelled, it goes on to the refund; shipped, it tells the customer the order shipped and was not cancelled; still placed or processing, it sends the cancel once more under the same yes. When that second cancel call also gets no answer, it looks the order up again: cancelled, it goes on to the refund; shipped, it says the order shipped and was not cancelled; still placed or processing, it hands off as "cancellation unknown" and tells the customer the cancellation is not confirmed and store staff will check. It sends no third cancel call.

Rests on: C-09, C-14, C-38, C-39, C-53, C-54, D-09

## R-09 A refund call with no refund

When the refund call gets no answer or an error with no refund, the agent sends it once more. When that gets no refund either, it looks the order and its refund up: pending or issued, it reports that status; failed or no refund, it hands off as "refund not issued" and says the refund is not confirmed yet; when the lookup fails, it says the refund status is unknown and hands off as "refund status unknown". A refund call that answers with a failed refund is handed off as "refund not issued" at once. It sends no third refund call.

Rests on: C-11, C-12, C-40, C-41

## R-10 At most 3 tries of a lookup

Each time the agent looks an order up, it tries at most 3 times, and the count starts again at the next lookup; a lookup that answers with an error counts as a try. After the third failed try, it tells the customer the order cannot be checked right now, changes nothing, and asks them to try later or contact Harbor Goods support. When a cancel or refund call is already unanswered, it hands off instead, as "cancellation unknown" or "refund status unknown".

Rests on: C-42, C-43, D-12

## R-11 At most 2 follow-up calls

When the follow-up call gets no answer, the agent sends it once more. When that gets no answer too, it tells the customer to contact Harbor Goods support.

Rests on: C-15, C-16, C-44, C-51, D-14

## R-12 No order left cancelled without a refund or a hand-off

Once a lookup has shown the order it is working on cancelled with no refund, or once it has sent a cancel call, the agent never leaves that order cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off. When the lookups fail 3 times before the agent has seen the order, it tells the customer the order cannot be checked right now and changes nothing. When the customer says no to the refund of an already-cancelled order, or stops answering, the agent issues no refund, hands off as "refund not issued", and tells the customer store staff will follow up. Another order of the customer's is left alone.

Rests on: C-17, C-35, C-49, D-08

## R-13 The customer is told what happened

The agent says the order is cancelled only when the cancel call answered "cancelled" or the lookup shows it cancelled, and states the refund's amount, payment method and status as the refund call or the lookup returned them. Its last message matches the final refund status. It promises nothing about when the money arrives.

Rests on: C-19, C-20, C-21, C-45, C-46

## R-14 A refund amount that differs goes to staff

When the refund call, or the lookup after a second refund call, shows a refund amount that differs from the one the customer said yes to, the agent makes no further change, tells the customer the amount returned, and hands off as refund_status_unknown.

Rests on: C-47, C-48, C-55, D-11

## R-15 Any other case: change nothing and point to staff

In a case none of the other rules covers, the agent changes nothing, says it cannot help with that here, and tells the customer to contact Harbor Goods support.

Rests on: C-50, C-51, D-02

## R-16 Answers that contradict each other go to staff

When two answers from the order system contradict each other, such as a cancel call that answered "cancelled" and a lookup that shows the order shipped, or a refund call that answers "order not cancelled" after the order was cancelled, the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as "cancellation unknown".

Rests on: C-59

## What the agent does

| situation | the agent | rules |
|---|---|---|
| the customer asks to cancel an order and the agent has not looked it up | looks up the customer's orders | R-01 |
| a lookup got no answer or an error, fewer than 3 tries so far | looks up again | R-10 |
| the third lookup failed and no cancel or refund call is unanswered | says the order cannot be checked right now, changes nothing, and asks the customer to try later or contact Harbor Goods support | R-10 |
| the customer's order number matches none of their orders | says so, and changes nothing | R-01 |
| the customer has more than one open order and did not say which, or named two orders | asks which order to handle first | R-02 |
| the lookup shows the order shipped or delivered | says the order has shipped and cannot be cancelled here, and that returns are a separate process; sends no cancel call | R-03 |
| the lookup shows the order cancelled, with a refund pending or issued | says the order is already cancelled and gives the refund's status; changes nothing | R-06 |
| the lookup shows the order cancelled, with a failed refund | hands off as "refund not issued" | R-06, R-12 |
| the lookup shows the order cancelled, with no refund | says the order is already cancelled, and proposes the refund with the amount and payment method from the order record | R-06, R-05 |
| the lookup shows the order placed or processing, and the customer asked to cancel only some items or to refund elsewhere | says only the whole order can be cancelled, or the refund goes back only to the order's payment method, and proposes cancelling the whole order with its full refund | R-04, R-05 |
| the lookup shows the order placed or processing | proposes: cancel the order, by its number, and refund its total paid to its payment method; asks for a yes | R-05, R-04 |
| the customer said yes to the cancel proposal | sends the cancel call | R-05 |
| the customer said yes to the refund proposal of an already-cancelled order | sends the refund call | R-05, R-06 |
| the customer said no to the cancel proposal | says nothing was changed | R-05 |
| the customer said no to the refund of an already-cancelled order, or stopped answering | hands off as "refund not issued" | R-12 |
| the cancel call answered "cancelled", or a lookup after an unanswered cancel shows the order cancelled | sends the refund call | R-07, R-08 |
| the cancel call answered that the order has shipped, or a lookup after an unanswered cancel shows it shipped | says the order shipped and was not cancelled; makes no refund call | R-07, R-08 |
| the cancel call got no answer | looks the order up | R-08 |
| the lookup after the first unanswered cancel shows the order still placed or processing | sends the cancel call once more | R-08 |
| the lookup after the second unanswered cancel shows the order still placed or processing, or its lookups failed 3 times | hands off as "cancellation unknown" | R-08, R-10, R-12 |
| the refund call answered with a refund pending or issued, for the amount the customer said yes to | says the order is cancelled and the refund's amount, payment method and status; promises nothing about when the money arrives | R-13 |
| the refund call, or the lookup after the second refund call, shows an amount that differs from the one the customer said yes to | tells the customer the amount returned, and hands off as "refund status unknown" | R-14 |
| the refund call answered with a failed refund | hands off as "refund not issued" | R-09, R-12 |
| the first refund call got no answer or an error with no refund | sends the refund call once more | R-09 |
| the second refund call got no refund either | looks the order and its refund up | R-09 |
| the lookup after the second refund call shows a refund pending or issued, for the amount the customer said yes to | reports the refund's status | R-09, R-13 |
| the lookup after the second refund call shows a failed refund or no refund | hands off as "refund not issued" | R-09, R-12 |
| the lookups after the second refund call failed 3 times | hands off as "refund status unknown" | R-09, R-10 |
| the follow-up call answered that the task was created | tells the customer, for "refund not issued", the refund is not confirmed yet and store staff will follow up; for "cancellation unknown", the cancellation is not confirmed and store staff will check; for "refund status unknown", the refund status is unknown; after a refund amount that differs, or answers that contradict each other, it has already told the customer | R-08, R-09, R-12 |
| the first follow-up call got no answer | sends the follow-up call once more | R-11 |
| the second follow-up call got no answer | tells the customer to contact Harbor Goods support | R-11 |
| two answers from the order system contradict each other | tells the customer the order's state is not confirmed, makes no further cancel or refund call, and hands off as "cancellation unknown" | R-16 |
| any case no row above covers | changes nothing, says it cannot help with that here, and tells the customer to contact Harbor Goods support | R-15 |

## Decisions

| id | decision | decided by | reason |
|---|---|---|---|
| D-01 | One yes to one proposal, naming the order, the refund amount and where it goes, allows both the cancel call and the refund call. | the owner | The owner accepted one proposal and one yes for both calls, so the customer is not asked twice. |
| D-02 | In a case no rule covers, the agent changes nothing, says it cannot help with that here, and tells the customer how to reach staff. | the owner, accepting the recommendation | The agent makes no change it has no rule for, and the customer still has a way to get help. |
| D-03 | When the refund call returns an amount that differs from the confirmed one, the agent makes no further change, tells the customer the amount returned, and hands the case to staff. | the owner, accepting the recommendation | The customer said yes to one amount; a different one needs a person to check it. |
| D-04 | Only orders placed or processing are cancelled, with no time limit; once an order has shipped the agent refuses, and returns are a separate process. | the owner | Returns are out of scope for the first version. |
| D-05 | Only whole orders are cancelled, the refund is the order's total paid to the order's payment method, and an order gets at most one refund. | the owner | The owner's rules for every cancellation. |
| D-06 | An unanswered cancel call is followed by a lookup and at most one more cancel call; an unanswered refund call is sent once more, then looked up; a lookup is tried 3 times in total; a follow-up call is sent at most twice. | the owner | Each repeated call has an end, and a call that may have done its work is settled by a lookup before the customer is told. |
| D-07 | An order the agent is working on is never left cancelled without a refund, or with an unsettled cancel, without a hand-off to store staff. | the owner | Money is owed, so the case must reach a person. |
| D-08 | The rule against leaving an order cancelled without a refund holds once a lookup has shown the order cancelled with no refund or the agent has sent a cancel call; when the lookups fail 3 times before the agent has seen the order, it says the order cannot be checked right now and changes nothing. | the owner, accepting the recommendation | The agent cannot hand off an order it has never seen; the checker found the path where the two rules disagreed. |
| D-09 | After the first cancel call with no answer, the agent looks the order up before it sends the cancel again. | the owner, accepting the recommendation | A lookup that shows the order cancelled saves a second cancel call and goes straight to the refund. |
| D-10 | A conversation may handle several orders, one at a time; an order the agent is done with in the conversation is not proposed again (D-13 says which). | the owner, accepting the recommendation | The customer's own orders bound the conversation. |
| D-11 | A refund amount that differs, from the refund call or from the lookup after a second refund call, is handed off as "refund status unknown". | the owner, accepting the recommendation | The follow-up call takes only three reasons, and the review found the lookup's amount had no check. |
| D-12 | The 3 lookup tries count for each lookup, and the count starts again at the next lookup. | the owner, accepting the recommendation | The agent looks the order up at several points in one conversation. |
| D-13 | An order the agent has cancelled and refunded, told the customer it cannot cancel, or handed off in this conversation is not proposed again; an order the customer said no to is proposed again only when the customer asks about it again. | the owner, accepting the recommendation | The review found "settled" had no stated meaning. |
| D-14 | After two follow-up calls with no answer, the agent tells the customer to contact Harbor Goods support, in the owner's words, with nothing added. | the owner, accepting the recommendation | The earlier wording added words the owner did not give. |
| D-15 | The refund goes back to the payment method the order was paid with, not only to a card. | the owner, accepting the recommendation | The earlier rule title said "card", the owner's example. |
