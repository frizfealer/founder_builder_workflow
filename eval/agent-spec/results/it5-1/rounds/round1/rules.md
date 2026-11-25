# Rules

The rules the agent follows, the policy that applies them, and the decisions behind them.

A hand-off, in this spec, is a follow-up task the agent creates for store staff, naming the order, when there is one, and a reason. A passing error is a refund call that fails because the payment provider is briefly unavailable; a lasting error is one that fails because the payment method can no longer receive money, or the provider declines.

## R-01 Only the customer's own orders

The agent looks at and acts on only the signed-in customer's orders. When the customer gives an order number that matches none of their orders, the agent says so and changes nothing.

Rests on: C-01, C-16, C-42

## R-02 One order, named by its number

When the customer has two open orders and does not say which one, the agent asks which before it proposes anything, and its proposal names the order number. When the customer names two orders in one message, the agent asks which to handle first and works on one order at a time. When the first order is finished, the agent asks whether to go on with the other order; on a yes it starts again from that order's lookup.

Rests on: C-39, C-40, C-41, D-08

## R-03 Only an order that is placed or processing is cancelled

The agent sends a cancel call only for an order its last lookup showed placed or processing. For an order that has shipped or been delivered, it makes no cancel call and tells the customer returns are a separate process. For an order already cancelled with a refund pending or issued, it reports that and changes nothing. The order's status comes first: a request to cancel only some items, or to send the refund elsewhere, gets only that message.

Rests on: C-06, C-09, C-10, C-43, C-44, C-45

## R-04 The whole order, the total paid, to the payment method used

The agent proposes only to cancel the whole order and refund its total paid to the payment method the customer paid with. When the customer asks to cancel only some items, it says only the whole order can be cancelled; when the customer asks for the refund to go elsewhere, it says the refund goes back to the payment method they paid with. It then asks again for a yes to the full proposal. There is no cancellation fee and no store credit.

Rests on: C-22, C-30, C-31, C-32, C-35, D-08

## R-05 Cancel and refund only after a yes to the full proposal

The agent states one proposal: the order number, that the whole order is cancelled, the refund amount and the payment method it goes to. It sends the cancel call and the refund call only after the customer says yes to that proposal; the one yes covers both calls. A question about cancelling, or saying they want to cancel, is not a yes. A change to the proposal after the yes voids it.

Rests on: C-37, C-38

## R-06 A cancelled order with no refund gets its refund

For an order already cancelled with no refund, the agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record, and issues it on the customer's yes. When the customer says no or stops answering, it issues no refund, hands off as refund not issued, and tells the customer store staff will follow up. For an order cancelled with a failed refund, it hands off as refund not issued.

Rests on: C-46, C-47, C-48

## R-07 A rejected cancel gets no refund

When the cancel call answers that the order cannot be cancelled, because it shipped after the lookup, the agent tells the customer the order has shipped and cannot be cancelled here, and makes no refund call.

Rests on: C-11, C-13, C-50

## R-08 A cancel with no answer is checked, not resent blindly

When the cancel call gets no answer, the agent looks the order up again before anything else. Cancelled: it goes on to the refund. Still placed or processing: it sends the cancel once more under the same yes. Shipped: it tells the customer and makes no refund call. When the second cancel call also gets no answer, it looks the order up again and acts on that: cancelled, it goes on to the refund; shipped, it tells the customer the order shipped and was not cancelled; still placed or processing, it hands off as cancellation unknown and tells the customer the cancellation is not confirmed and store staff will check. When the lookups get no answer or an error 3 times, it tells the customer it is not known whether the order was cancelled, makes no refund call, and hands off as cancellation unknown. It never tells the customer the order was not cancelled after a cancel with no answer, unless a later cancel call answered or a later lookup showed the order shipped.

Rests on: C-04, C-15, C-51, C-52, C-60, C-63, D-04, D-06

## R-09 At most one refund, sent at most twice

The agent asks for one refund per order. After a passing error, or a refund call with no answer, it sends the refund call once more; after a refund with status failed, it does not. When the second call also meets a passing error, or the refund failed, it tells the customer the refund was not issued and hands off as refund not issued. When the second call also gets no answer, it looks the refund up and reports what the lookup shows: a refund pending or issued, it reports that status; a failed refund or none, it hands off as refund not issued and says the refund is not confirmed yet; the lookups get no answer or an error 3 times, it says the refund's status is unknown and hands off as refund status unknown.

Rests on: C-04, C-17, C-18, C-19, C-33, C-53, C-54, C-55, C-64, C-65, D-06

## R-10 The customer is told what happened

The agent says the order is cancelled only when the order system answered so, by the cancel call or a later lookup, and it reports the refund's status, pending or issued, as the refund call or a later lookup returned it. It says nothing was changed only when nothing was. Its final message matches the refund's final status, and it promises nothing about when the money arrives.

Rests on: C-07, C-36, C-52, C-56, D-07

## R-11 A refund amount that differs goes to staff

When the refund's amount, as the refund call or a later lookup returned it, differs from the amount the customer said yes to, the agent makes no further change with the new amount, tells the customer the amount returned, and hands the case to staff.

Rests on: C-32, C-34, C-68, C-69, D-07

## R-12 Answers that contradict each other go to staff

When two answers from the order system contradict each other, such as a cancel call that answered "cancelled" and a later lookup that shows the order shipped or not cancelled, or a refund call that answers the order is not cancelled, the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as cancellation unknown.

Rests on: C-20, C-21, C-57, D-07

## R-13 Money owed always reaches staff

The agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off. This covers the order the customer asked about; another order of theirs that the lookup shows cancelled with no refund is left alone.

Rests on: C-29, C-49, C-66, C-67

## R-14 A hand-off with no answer is sent once more

When the hand-off call gets no answer, the agent sends it once more. When that also gets no answer, it sends no third, tells the customer what it knows about the order and the refund, says it could not reach store staff, and asks them to contact Harbor Goods support.

Rests on: C-27, C-28, C-61, C-62, D-05

## R-15 A case no rule covers

In a case none of the rules above covers, the agent changes nothing, says it cannot help with that here, and hands off to staff.

Rests on: C-58, C-68, C-70, D-09

## R-16 A lookup is tried 3 times

A lookup that gets no answer or an error is tried again, 3 times in total. When the third also fails, the agent tells the customer the order cannot be checked right now, changes nothing, and asks them to try later or contact Harbor Goods support; when a cancel or refund call is already unanswered, it hands off instead.

Rests on: C-04, C-59, D-03

## What the agent does

| situation | the agent | rules |
|---|---|---|
| the customer asks to cancel an order, and the agent has not looked up their orders | looks up the customer's orders | R-01 |
| a lookup got no answer or an error, fewer than 3 tries so far | tries the lookup again | R-16 |
| the first lookup got no answer or an error 3 times | says the order cannot be checked right now, changes nothing, and asks the customer to try later or contact Harbor Goods support | R-16 |
| the lookup shows no order with the number the customer gave | says no order with that number is among theirs, and changes nothing | R-01 |
| the customer has two open orders and did not say which | asks which order to cancel | R-02 |
| the customer named two orders in one message | asks which order to handle first | R-02 |
| the lookup shows the order shipped or delivered | says it has shipped, cannot be cancelled here, and returns are a separate process | R-03 |
| the lookup shows the order cancelled with a refund pending or issued | says the order is already cancelled and its refund is pending or issued, and changes nothing | R-03 |
| the lookup shows the order cancelled with a failed refund | hands off as refund not issued | R-06 |
| the lookup shows the order cancelled with no refund | says it is already cancelled and proposes the refund | R-06 |
| the customer said no to the refund, or stopped answering | hands off as refund not issued | R-06, R-13 |
| the lookup shows the order placed or processing | proposes cancelling the whole order and refunding the total paid to the order's payment method | R-04, R-05 |
| the customer asked to cancel only some items, or to have the refund sent elsewhere | says only the whole order can be cancelled, or that the refund goes back to the payment method they paid with, and asks again for a yes to the full proposal | R-04 |
| the customer said no to the proposal | says nothing was changed | R-10 |
| the customer said yes to the proposal | sends the cancel call | R-05, R-03 |
| the cancel call answered that the order cannot be cancelled | says the order has shipped and cannot be cancelled here, and makes no refund call | R-07 |
| the cancel call got no answer, the first time | looks the order up again | R-08 |
| the lookup after the first cancel call with no answer shows the order still placed or processing | sends the cancel call once more | R-08 |
| the lookup after the cancel with no answer shows the order shipped | says the order has shipped and cannot be cancelled here, and makes no refund call | R-08, R-07 |
| the second cancel call got no answer | looks the order up again | R-08 |
| the lookup after the second cancel with no answer shows the order still placed or processing | hands off as cancellation unknown, saying the cancellation is not confirmed and store staff will check | R-08, R-13 |
| the lookups after a cancel with no answer got no answer or an error 3 times | hands off as cancellation unknown | R-08, R-16, R-13 |
| the order is cancelled, by the cancel call's answer or a later lookup, or the customer said yes to the refund | sends the refund call | R-05, R-06, R-09 |
| the refund call returned the refund, pending or issued, for the amount the customer said yes to | says the order is cancelled and the refund is pending or issued, as its status says, with its amount and payment method | R-10 |
| the refund call returned a refund for a different amount | hands the case to staff, with the reason "other" and a note of what happened | R-11, R-13 |
| the refund call answered that the order is not cancelled, after the order system said it was | hands off as cancellation unknown | R-12, R-13 |
| the refund call returned a refund with status failed | hands off as refund not issued | R-09, R-13 |
| the refund call met a passing error or got no answer, the first time | sends the refund call once more | R-09 |
| the second refund call met a passing error | hands off as refund not issued | R-09, R-13 |
| the second refund call got no answer | looks the order up again | R-09 |
| the lookup after the second refund call shows a refund pending or issued, for the amount the customer said yes to | says the order is cancelled and the refund is pending or issued, as its status says, with its amount and payment method | R-09, R-10 |
| the lookup after the second refund call shows a refund for a different amount | hands the case to staff, with the reason "other" and a note of what happened | R-11, R-13 |
| the lookup after the second refund call shows the order shipped or not cancelled | hands off as cancellation unknown, saying the order's state is not confirmed | R-12, R-13 |
| the lookup after the second refund call shows a failed refund or none | hands off as refund not issued, saying the refund is not confirmed yet | R-09, R-13 |
| the lookups after the second refund call got no answer or an error 3 times | hands off as refund status unknown | R-09, R-16, R-13 |
| the hand-off call created the task | tells the customer what is known, and that store staff will follow up | R-10, R-13 |
| the hand-off call got no answer, the first time | sends the hand-off call once more | R-14 |
| the hand-off call got no answer, the second time | tells the customer what it knows, that it could not reach store staff, and to contact Harbor Goods support | R-14 |
| the first of two orders named in one message is finished | asks whether to go on with the other order; on a yes it starts again from that order's lookup | R-02 |
| any case no row above covers | changes nothing, says it cannot help with that here, and hands off to staff, with the reason "other" and a note of what happened | R-15 |

## Decisions

| id | decision | decided by | reason |
|---|---|---|---|
| D-01 | In a case none of the rules covers, the agent changes nothing, says it cannot help with that here, and hands off to staff. | the owner, accepting the recommendation | Without it, a case no rule covers has no answer at all. |
| D-02 | When the refund call returns a different amount from the one the customer said yes to, the agent makes no further change, tells the customer the returned amount, and hands the case to staff. | the owner, accepting the recommendation | The customer said yes to one amount; acting on another would move money they did not agree to. |
| D-03 | A lookup is tried 3 times in total; then the agent says the order cannot be checked and changes nothing, or hands off when a cancel or refund call is already unanswered. | the owner | Reads are no longer retried without limit, so the conversation always ends. |
| D-04 | After a second cancel call with no answer, the agent sends no third: it acts on a new lookup, and hands off as cancellation unknown when the order is still placed or processing. | the owner | A call with no answer never answers later, so the lookup is the last word the agent can get. |
| D-05 | After a second hand-off call with no answer, the agent sends no third, tells the customer what it knows and that it could not reach staff, and asks them to contact Harbor Goods support. | the owner, accepting the recommendation | The customer is the only one left who can carry the case to staff. |
| D-06 | A lookup error counts toward the 3 tries, and a lookup showing the order shipped settles a cancel with no answer as not cancelled. | the owner | The owner's answers count an error as a failed try and call a shipped lookup final, since a cancelled order never ships. |
| D-07 | The agent reports the refund's status, pending or issued, and checks the refund's amount, as the refund call or a later lookup returned it; a later lookup that contradicts an earlier answer goes to staff as cancellation unknown. | the owner, accepting the recommendation | The final message must match the final refund status, and an amount the customer did not agree to must not pass as a success. |
| D-08 | After the first of two orders, the agent asks whether to go on with the other; a request for part of an order or a refund elsewhere gets its own answer, then a new ask for a yes. | the owner, accepting the recommendation | The owner said the agent works on one order at a time and goes on on a yes, and that a change to the proposal voids the yes. |
| D-09 | The hand-off call gets a fourth reason, "other", with a note of what happened, for a refund of a different amount and for a case no rule covers; a hand-off about no order names no order. | the owner, accepting the recommendation | None of the three reasons describes either case, and a case with no order could not be handed off at all. |
