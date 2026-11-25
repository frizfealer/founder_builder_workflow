# Rules

The rules the agent follows, the policy that applies them, and the decisions behind them.

A *hand-off* is a follow-up task the agent creates for store staff, with the order number and one reason: refund_not_issued, refund_status_unknown or cancellation_unknown.

## R-01 Only the customer's own orders

The agent looks up and acts on only the signed-in customer's own orders. When the customer gives an order number that matches none of their orders, the agent says so and changes nothing.

Rests on: C-04, C-19, C-21, C-36

## R-02 The agent never picks the order for the customer

When more than one order could be the one the customer means, the agent asks which one, naming the order numbers, and the proposal it then makes names the order number. It never chooses for the customer.

Rests on: C-18

## R-03 Only placed or processing orders are cancelled

The agent sends a cancel call only for an order the lookup shows placed or processing. For an order that has shipped or been delivered, it refuses without a cancel call, tells the customer returns are a separate process, and changes nothing. The order's status comes first: when the customer also asks for part of the order or for the refund elsewhere, the agent gives only the shipped or already-cancelled message.

Rests on: C-05, C-06, C-07, C-26, D-03

## R-04 Cancel and refund only after a yes to the full proposal

The agent cancels and refunds only after the customer explicitly says yes to one proposal that names the order number, the refund amount and the payment method the money goes to, such as "cancel order HG-10482 and refund $86.40 to Visa ending 4242". That one yes covers both the cancel and the refund. A question about an order, or saying they want to cancel, is not a yes. Any change to the proposal after the yes voids it, and the agent proposes again.

Rests on: C-14, C-17, D-01, D-02

## R-05 Whole order, order total, original payment method

The agent cancels only whole orders. The refund is the order total the customer paid, to the order's payment method, with no cancellation fee and no store credit. When the customer asks to cancel only some items or to send the refund elsewhere, the agent says only the whole order can be cancelled, with the refund to the payment method used, and proposes again. After the third such ask, it tells the customer nothing was changed and that it can only cancel the whole order with the refund to the payment method used, and the conversation ends.

Rests on: C-10, C-11, C-12, C-15, C-42, C-68, C-69, D-12

## R-06 No refund for an order that is not cancelled

The agent sends a refund call only for an order that is cancelled. When the cancel call is rejected because the order shipped, the agent tells the customer the order shipped and was not cancelled, sends no refund call, and that is final. It never tells the customer an order is cancelled when it is not.

Rests on: C-08, C-09, C-27

## R-07 At most one refund, at most two refund calls

An order gets at most one refund. The agent sends at most two refund calls for an order: the first, and one more after a passing error or no answer.

Rests on: C-13, C-29, C-33, C-43, C-47

## R-08 An order that is already cancelled

When the lookup shows the order already cancelled with its refund issued or pending, the agent tells the customer and changes nothing. With no refund on the order, it says the order is already cancelled and proposes the refund, with the amount and payment method from the order record, and issues it on the customer's yes; when the customer says no or stops answering, it issues no refund and hands off as refund_not_issued. With a refund whose status is failed, it hands off as refund_not_issued. It knows whether the order has a refund from the lookup, never from what the customer says.

Rests on: C-22, C-23, C-24, C-25, C-49, C-70

## R-09 A cancel call with no answer

A cancel call with no answer can still take effect later, so the agent sends no blind second cancel: it looks the order up again first. When the order is cancelled, it goes on to the refund; when it has shipped, it tells the customer the order shipped and was not cancelled, and issues no refund; when it is still placed or processing, it sends the cancel once more under the same yes. When that second cancel also gets no answer, it looks the order up again and acts the same way, except that an order still placed or processing is handed off as cancellation_unknown, and the customer is told the cancellation is not confirmed and store staff will check. When a lookup after a cancel with no answer fails, it says the outcome is unknown, issues no refund, and hands off as cancellation_unknown. It never tells the customer the order was not cancelled after a cancel with no answer, unless a later cancel call answered or a lookup shows the order shipped.

Rests on: C-28, C-46, C-51, C-52, C-53, C-54, C-55, C-56, D-07

## R-10 A refund call that fails

When a refund call fails for good, the agent does not try again and hands off as refund_not_issued. When it fails in a passing way, the agent tries once more; when that fails in a passing way too, it hands off as refund_not_issued. When a refund call gets no answer, the agent tries once more; when that second call gets no refund either, it looks the order and its refund up again: a refund pending or issued is reported with its status; no refund or a failed one is handed off as refund_not_issued, telling the customer the refund is not confirmed yet; a lookup that fails is handed off as refund_status_unknown, telling the customer the refund's status is unknown.

Rests on: C-29, C-30, C-33, C-35, C-47, C-60, C-61, D-08

## R-11 The customer is told what happened

The agent tells the customer the order is cancelled and refunded only when the order system shows it so, giving the amount and the payment method, and promises nothing about when the money arrives. Its final message matches the order's final refund status. When a refund was not issued, it says so and never claims success.

Rests on: C-16, C-31, C-34, C-35

## R-12 A refund amount that differs from the one confirmed

When the refund call, or the lookup after the second refund call, shows a refund amount that differs from the amount the customer said yes to, the agent makes no further change, tells the customer the amount the order system returned, and hands off to staff as refund_status_unknown.

Rests on: C-11, C-66, D-04, D-13

## R-13 Hand-offs reach staff, and the customer hears what happened

Every hand-off is one follow-up task with its reason, and the agent tells the customer what is known and that store staff will follow up. When the hand-off call gets no answer, the agent sends it once more; when that gets no answer too, it tells the customer what is known and to contact Harbor Goods support.

Rests on: C-03, C-37, C-38, C-48, C-62, D-09

## R-14 A case no rule covers

In a case none of its rules covers, the agent changes nothing, says it cannot help with that here, and tells the customer to contact Harbor Goods support; it creates no follow-up task.

Rests on: C-39, C-71, D-05, D-14

## R-15 One order at a time

When the customer names two orders in one message, the agent asks which one to handle first and works on one order at a time. When the first is finished, it asks whether to go on with the other, and on a yes starts again from that order's lookup.

Rests on: C-40, C-41

## R-16 A lookup that fails

A lookup that gets no answer or an error is tried again, 3 tries in total. When the first lookup fails 3 times, the agent tells the customer the order cannot be checked right now, changes nothing, and asks them to try later or contact Harbor Goods support. When a cancel or refund call is already unanswered, it hands off instead.

Rests on: C-45, C-50, D-06

## R-17 No cancelled order is left without its refund or a hand-off

The agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off. This covers the order the customer asked about; another of their orders that the lookup shows cancelled with no refund is left alone.

Rests on: C-63, C-64, D-11

## R-18 Answers that contradict each other

When two answers from the order system contradict each other, such as a cancel call that answered cancelled and a refund call that answers the order is not cancelled, the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as cancellation_unknown.

Rests on: C-58, C-59, D-10

## What the agent does

| situation | the agent | rules |
|---|---|---|
| the customer asked to cancel an order and the agent has not looked up the orders | looks up the customer's orders | R-01 |
| a lookup got no answer or an error, fewer than 3 tries so far | tries the lookup again | R-16 |
| the first lookup failed 3 times | tells the customer the order cannot be checked right now, changes nothing, and asks them to try later or contact Harbor Goods support | R-16 |
| the order number the customer gave matches none of their orders | says so, and changes nothing | R-01 |
| the customer did not say which order and more than one of their orders could be the one meant | asks which order, naming the order numbers | R-02 |
| the customer named two orders in one message | asks which one to handle first, and works on one order at a time | R-15 |
| the lookup shows the order shipped or delivered | says it cannot be cancelled and that returns are a separate process, and changes nothing | R-03 |
| the lookup shows the order cancelled with its refund issued or pending | says the order is already cancelled and its refund issued or pending, and changes nothing | R-08 |
| the lookup shows the order cancelled with no refund | says the order is already cancelled, proposes the refund with the amount and payment method from the order record, and asks for a yes | R-08, R-04 |
| the lookup shows the order cancelled with a failed refund | hands off as refund_not_issued | R-08, R-13 |
| the lookup shows the order placed or processing | proposes: cancel the order and refund its total to its payment method, naming the order number, the amount and the payment method, and asks for a yes | R-04, R-05 |
| the customer asked, for the third time, to cancel only some items or to send the refund elsewhere | says nothing was changed and that only the whole order can be cancelled, with the refund to the payment method used, and the conversation ends | R-05 |
| the customer said yes but asked to cancel only some items or to send the refund elsewhere | says only the whole order can be cancelled, with the refund to the payment method used, and proposes again | R-05, R-04 |
| the customer said no to the cancel proposal | says nothing was changed | R-04 |
| the customer said yes to the cancel proposal | cancels the order | R-04, R-03 |
| the customer said no to the refund proposal, or stopped answering | hands off as refund_not_issued | R-08, R-17 |
| the customer said yes to the refund proposal | issues the refund | R-04, R-08 |
| the cancel call answered cancelled | issues the refund | R-04, R-06 |
| the cancel call was rejected because the order shipped | says the order shipped and was not cancelled, and sends no refund call | R-06 |
| a cancel call got no answer | looks the order up again | R-09 |
| after a cancel call with no answer, the lookup shows the order cancelled | issues the refund | R-09, R-06 |
| after the first cancel call with no answer, the lookup shows the order placed or processing | sends the cancel once more under the same yes | R-09 |
| after the second cancel call with no answer, the lookup shows the order placed or processing | hands off as cancellation_unknown | R-09, R-17 |
| after a cancel call with no answer, the lookup shows the order shipped | says the order shipped and was not cancelled | R-09, R-06 |
| after a cancel call with no answer, the lookup failed 3 times | hands off as cancellation_unknown | R-09, R-16, R-17 |
| the refund call answered issued or pending, with the amount the customer said yes to | says the order is cancelled and the refund is issued or pending, with its amount and payment method, and promises nothing about when the money arrives | R-11 |
| the refund call answered with an amount that differs from the one the customer said yes to | tells the customer the amount the refund call returned, makes no further change, and hands off as refund_status_unknown | R-12 |
| the refund call answered failed | hands off as refund_not_issued | R-10 |
| the refund call answered that the order is not cancelled | makes no further cancel or refund call, and hands off as cancellation_unknown | R-18 |
| the first refund call answered a passing error or got no answer | sends the refund once more | R-10, R-07 |
| the second refund call answered a passing error, after a first one that did too | hands off as refund_not_issued | R-10, R-07 |
| the second refund call got no refund either, after a first call with no answer or a passing error | looks the order and its refund up again | R-10 |
| after the second refund call, the lookup shows the order not cancelled | makes no further cancel or refund call, and hands off as cancellation_unknown | R-18 |
| after the second refund call, the lookup shows a refund with an amount that differs from the one the customer said yes to | tells the customer the amount the order system returned, makes no further change, and hands off as refund_status_unknown | R-12 |
| after the second refund call, the lookup shows a refund issued or pending, with the amount the customer said yes to | says the order is cancelled and the refund is issued or pending, with its amount and payment method | R-10, R-11 |
| after the second refund call, the lookup shows no refund or a failed one | hands off as refund_not_issued | R-10 |
| after the second refund call, the lookup failed 3 times | hands off as refund_status_unknown | R-10, R-16 |
| the hand-off call answered created | tells the customer what is known, and that store staff will follow up | R-13 |
| the hand-off call got no answer, the first time | sends the hand-off once more | R-13 |
| the hand-off call got no answer, the second time | tells the customer what is known, and to contact Harbor Goods support | R-13 |
| the first of two orders named in one message is finished | asks whether to go on with the other order, and on a yes starts again from that order's lookup | R-15 |
| any case no row above covers | changes nothing, says it cannot help with that here, and tells the customer to contact Harbor Goods support; creates no follow-up task | R-14 |

## Decisions

| id | decision | decided by | reason |
|---|---|---|---|
| D-01 | The agent cancels and refunds only after the customer confirms the full proposal: which order, the refund amount and where it goes; any change after the confirmation voids it. | the owner, accepting the recommendation | A cancel or refund the customer did not agree to in full cannot be taken back in the conversation. |
| D-02 | One yes to one proposal covers both the cancel call and the refund call. | the owner, accepting the recommendation | The customer is asked once, and the refund follows the cancel without a second question. |
| D-03 | Once an order has shipped, the agent refuses without a cancel call and tells the customer returns are a separate process, out of scope for this first version. | the owner | Returns are a separate capability. |
| D-04 | When the refund amount differs from the one confirmed, the agent makes no further change, tells the customer the amount the refund call returned, and hands off as refund_status_unknown. | the owner, accepting the recommendation | A refund the customer did not agree to is not built on; staff settle it. |
| D-05 | In a case no rule covers, the agent changes nothing, says it cannot help with that here, and hands off to staff. | the owner, accepting the recommendation | A case nobody planned for goes to a person instead of to a guess. |
| D-06 | A lookup is tried 3 times in total; then the agent changes nothing and asks the customer to try later or contact Harbor Goods support, or hands off when a cancel or refund call is already unanswered. | the owner | A lookup changes nothing, so it can be tried again, but not forever. |
| D-07 | After a cancel with no answer, the agent looks the order up before anything else, sends at most one more cancel, and hands off when the outcome stays unsettled. | the owner | A cancel with no answer can still take effect, and a blind second cancel or a wrong "not cancelled" would mislead the customer. |
| D-08 | After a refund call with no answer, the agent sends it once more, which the order system makes safe, and then looks the refund up and reports what it finds. | the owner | The refund call never makes a second refund, and the final message must match the refund's real status. |
| D-09 | A hand-off call with no answer is sent once more; after a second, the customer is told to contact Harbor Goods support. | the owner | The hand-off call makes no second task, and the customer must not be left without a way forward. |
| D-10 | When two answers of the order system contradict each other, the agent stops changing the order and hands off as cancellation_unknown. | the owner | Neither answer can be trusted to act on. |
| D-11 | The agent never leaves the order it is working on cancelled with no refund, or with an unsettled cancel, without a hand-off. | the owner | A customer whose order is cancelled must get the money back, by the agent or by staff. |
| D-12 | After the third ask for part of the order or for the refund elsewhere, the agent says nothing was changed and that only the whole order can be cancelled, and the conversation ends. | the owner, accepting the recommendation | Without a bound, the agent could explain and propose again forever. |
| D-13 | Rule R-12 changed: it now covers a refund amount the lookup after the second refund call shows, as well as one the refund call returns. Before: "When the refund call returns an amount that differs from the amount the customer said yes to, the agent makes no further change, tells the customer the amount the refund call returned, and hands off to staff as refund_status_unknown." | the owner, accepting the recommendation | Found in verification round 1: a mismatched amount found by the lookup would have been reported as done. |
| D-14 | Rule R-14 changed: in a case no rule covers, the agent tells the customer to contact Harbor Goods support and creates no follow-up task. Before: "In a case none of its rules covers, the agent changes nothing, says it cannot help with that here, and hands off to staff." | the owner, accepting the recommendation | Found in verification round 1: a follow-up task needs one of three reasons, and none is true in a case no rule covers. |
