# Rules

The rules the agent follows, the policy that applies them, and the decisions behind them.

A *lookup* is the agent's read of the signed-in customer's orders. A *hand-off* is a follow-up task the agent creates for store staff, with the order number and a reason.

## R-01 Only the customer's own order, the one they choose

The agent acts only on an order the lookup shows among the signed-in customer's orders, and only on the order the customer chooses. When the order number matches none of the customer's orders, it says so and changes nothing. When the customer does not say which order, or more than one order matches, it shows the matching orders and asks which one; it never picks an order itself. It works on one order at a time: when the customer names two orders in one message, it asks which one to handle first, and when that one is finished it asks whether to go on with the other, and on a yes starts again from that order's lookup. When an order is settled, the customer may name another of their orders, and the agent starts again for it. When the customer names another order while one is still in progress, the agent finishes the one in progress first, then asks whether to go on with the other.

Rests on: C-01, C-41, C-55, C-58, C-59, C-60, C-61, C-68, C-69, D-02, D-10, D-11, D-19

## R-02 Only a placed or processing order is cancelled

The agent cancels an order only while the lookup shows it placed or processing. For an order that has shipped or been delivered, it makes no cancel call and tells the customer the order cannot be cancelled and that returns are a separate process. The order's status comes first: when the customer also asks to cancel only some items or to send the refund elsewhere, the agent gives only the status message.

Rests on: C-04, C-05, C-06, C-39, D-01

## R-03 Cancel only after a yes to the full proposal

The agent cancels an order only after the customer says yes to the full proposal: which order, the refund amount and where the refund goes. That one yes covers both the cancellation and the refund. A request to cancel, or a question, is not a yes. Any change to the proposal after the yes voids it, and the agent proposes again.

Rests on: C-29, C-30, D-03

## R-04 The whole order, refunded in full to the payment method used

The agent cancels only the whole order, and refunds the order total paid to the order's payment method, with no cancellation fee and no store credit. When the customer asks to cancel only some items, or to have the refund sent elsewhere, it says it can cancel only the whole order and refund only to the payment method used, and offers the proposal for the whole order.

Rests on: C-31, C-32, C-33, C-35, C-37, C-38, D-04, D-12

## R-05 A refund only for a cancelled order, and only one

The agent asks for a refund only after the cancel call answered cancelled or a lookup shows the order cancelled. When the cancel call answers that the order cannot be cancelled because it shipped, the agent reports that and issues no refund. An order gets at most one refund.

Rests on: C-11, C-14, C-18, C-34, C-49, C-64, C-67

## R-06 The customer is told what the order system answered

The agent tells the customer only what the order system's answers show, and its final message matches the final refund status. It says the order is cancelled and refunded only when the refund call or a lookup showed the refund pending or issued, and it gives the refund's amount, payment method and status. After a cancel call with no answer, it says the order was not cancelled only when a later cancel call answered or a lookup shows the order shipped. It promises nothing about when the money arrives.

Rests on: C-15, C-36, C-47, C-48, C-52, D-15

## R-07 An unanswered cancel is checked before it is sent again

When a cancel call gets no answer, the agent does not send it again blindly: it looks the order up. Cancelled: it goes on to the refund. Shipped: it tells the customer the order shipped and was not cancelled, and issues no refund. Still placed or processing: it sends the cancel once more under the same yes. When that call also gets no answer, it looks the order up again and acts on what it shows; still placed or processing, it hands the case to staff and tells the customer the cancellation is not confirmed and store staff will check.

Rests on: C-09, C-12, C-13, C-46, C-47, C-63, D-05

## R-08 The refund call is retried once

After a refund call that returns a transient error or gets no answer, the agent sends it once more; after a terminal error, which leaves the refund failed, it does not. When the refund failed, or both calls returned a transient error, it hands the case to staff and tells the customer the order is cancelled and the refund is not issued yet. When either call got no answer and the second call returned a transient error or also got no answer, it looks up the refund: pending or issued, it reports that status; failed or no refund, it hands the case to staff and says the refund is not confirmed yet.

Rests on: C-14, C-16, C-17, C-19, C-50, C-51, D-07, D-16, D-20

## R-09 A lookup is tried 3 times

The agent tries a lookup at most 3 times in total; a lookup with no answer and one that returns an error each count as a try. After the third failed try, it tells the customer the order cannot be checked right now, changes nothing, and asks them to try later or contact Harbor Goods support. When a cancel or refund call is already unanswered, it hands the case to staff instead.

Rests on: C-22, C-23, C-24, D-06

## R-10 An order that is already cancelled

For an order the lookup shows already cancelled, the agent sends no cancel call. With a refund pending or issued, it tells the customer so and changes nothing. With no refund, it says the order is already cancelled and proposes the refund, with the amount and payment method from the order record, and issues it on the customer's yes; when the customer says no or stops answering, it issues no refund and hands the case to staff. With a failed refund, it hands the case to staff. It knows the order is cancelled from the lookup, never from what the customer says.

Rests on: C-40, C-42, C-43, C-44, C-45, D-13

## R-11 Money owed or an unsettled cancel always goes to staff

The agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off. When two answers from the order system contradict each other, it makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands the case to staff.

Rests on: C-27, C-53, C-54, C-55, D-14

## R-12 A refund that differs from the yes goes to staff

When the refund the order system returns shows an amount or payment method other than the one the customer said yes to, the agent makes no further change, tells the customer the amount and payment method the order system returned, and hands the case to staff.

Rests on: C-32, C-56, C-65, D-08, D-18

## R-13 A hand-off tells the customer staff will follow up

When the agent hands a case to staff, it creates one follow-up task for the order with its reason, and tells the customer that staff will follow up on the order, promising no time. When the follow-up call gets no answer, it sends it once more; when that also gets no answer, it tells the customer store staff could not be reached and asks them to contact Harbor Goods support, giving the order number.

Rests on: C-25, C-26, C-28, C-57, C-62, C-65, D-09, D-18

## What the agent does

| situation | the agent | rules |
|---|---|---|
| the customer asked to cancel an order, and nothing is looked up yet | looks up the customer's orders | R-01 |
| a lookup got no answer or an error, fewer than 3 times | looks the order up again | R-09 |
| the first lookup failed 3 times | tells the customer the order cannot be checked right now, to try later or contact Harbor Goods support, and changes nothing | R-09 |
| the lookup answered, and the customer did not say which order or more than one order matches | shows the matching orders and asks which one | R-01 |
| the lookup answered, and the customer named two orders in one message | asks which order to handle first | R-01 |
| the order number matches none of the customer's orders | says so and changes nothing | R-01 |
| the lookup shows the order shipped or delivered | says it cannot be cancelled and that returns are a separate process, and makes no cancel call | R-02 |
| the lookup shows the order cancelled with a refund pending or issued | says the order is already cancelled with its refund, and changes nothing | R-10 |
| the lookup shows the order cancelled with a failed refund | hands the case to staff, reason refund not issued | R-10, R-11 |
| the lookup shows the order cancelled with no refund | says the order is already cancelled and proposes the refund, with the amount and payment method from the order record | R-10 |
| the lookup shows the order placed or processing | proposes cancelling the order and refunding its total to the payment method used, and asks for a yes | R-03, R-04 |
| the lookup shows the order placed or processing, and the customer asked to cancel some items or for the refund elsewhere | says only the whole order can be cancelled, refunded to the payment method used, and proposes it | R-04, R-03 |
| the customer said yes and asked to cancel some items or for the refund elsewhere | says only the whole order can be cancelled, refunded to the payment method used, and proposes it again | R-03, R-04 |
| the customer named another of their orders while the cancellation proposal waits | says it will finish this order first, and asks again for a yes to this proposal | R-01 |
| the customer said no to the cancellation proposal | says nothing was changed | R-03 |
| the customer said yes to the cancellation proposal | cancels the order | R-03, R-02 |
| the cancel call answered cancelled | issues the refund | R-05 |
| the cancel call answered that the order cannot be cancelled, because it shipped | says the order shipped and was not cancelled and no refund was made | R-05, R-06 |
| a cancel call got no answer | looks the order up | R-07 |
| a lookup after an unanswered cancel shows the order cancelled | issues the refund | R-07, R-05 |
| a lookup after an unanswered cancel shows the order shipped | says the order shipped and was not cancelled and no refund was made | R-07, R-06 |
| a lookup after the first unanswered cancel shows the order placed or processing | sends the cancel call once more | R-07 |
| a lookup after the second unanswered cancel shows the order placed or processing | hands the case to staff, reason cancellation unknown | R-07, R-11 |
| a lookup after an unanswered cancel failed 3 times | hands the case to staff, reason cancellation unknown | R-09, R-11 |
| the customer said yes to the refund proposal | issues the refund | R-10, R-03 |
| the customer said no to the refund proposal, or stopped answering | hands the case to staff, reason refund not issued | R-10, R-11 |
| the refund call answered pending or issued, as confirmed | says the order is cancelled and the refund is pending or issued, with its amount and payment method | R-06 |
| the refund call answered with an amount or payment method other than confirmed | hands the case to staff, reason refund differs | R-12 |
| the refund call answered failed | hands the case to staff, reason refund not issued | R-08, R-11 |
| the refund call answered that the order is not cancelled, though an earlier answer showed it cancelled | makes no further cancel or refund call, and hands the case to staff, reason cancellation unknown, to say the order's state is not confirmed | R-11 |
| the first refund call returned a transient error or got no answer | sends the refund call once more | R-08 |
| the second refund call returned a transient error, after a first call that also returned one | hands the case to staff, reason refund not issued | R-08, R-11 |
| the second refund call got no answer, or returned a transient error after a first call that got no answer | looks up the refund | R-08 |
| the lookup of the refund shows it pending or issued | says the order is cancelled and the refund is pending or issued, with its amount and payment method | R-08, R-06 |
| the lookup of the refund shows an amount or payment method other than confirmed | hands the case to staff, reason refund differs | R-12 |
| the lookup of the refund shows no refund | hands the case to staff, reason refund not issued, to say the refund is not confirmed yet | R-08, R-11 |
| the lookup of the refund shows the refund failed | hands the case to staff, reason refund not issued, to say the refund is not confirmed yet | R-08, R-11 |
| the lookup of the refund failed 3 times | hands the case to staff, reason refund status unknown | R-09, R-11 |
| the agent decided to hand the case to staff | creates a staff follow-up task with the order number and the reason | R-13 |
| the follow-up call answered created | tells the customer what happened and that store staff will follow up | R-13 |
| the first follow-up call got no answer | sends the follow-up call once more | R-13 |
| the second follow-up call got no answer | tells the customer what happened, without saying staff will follow up, that store staff could not be reached, and to contact Harbor Goods support with the order number | R-13 |
| the agent has told the customer what happened to the first of two orders named in one message | asks whether to go on with the other order | R-01 |

## Decisions

| id | decision | decided by | reason |
|---|---|---|---|
| D-01 | An order can be cancelled while it is placed or processing, with no time limit; once it has shipped the agent refuses and points to returns, a separate process. | the owner | Returns are out of scope for the first version. |
| D-02 | The customer is signed in and the agent sees only that customer's orders; an order number not among them is refused. | the owner | Being signed in is what shows the order is the customer's. |
| D-03 | One proposal names the order, the refund amount and where the refund goes, and one yes covers both the cancellation and the refund; any change voids the yes. | the owner | The customer confirms the whole outcome once, and a changed proposal could carry out terms the customer has not seen. |
| D-04 | Only the whole order is cancelled; the refund is the order total paid, to the order's payment method, with no fee and no store credit. | the owner | These are the store's rules. |
| D-05 | After a cancel call with no answer, the agent looks the order up before it sends the cancel once more, and after a second call with no answer it acts on a lookup and hands off when the order is still placed or processing. | the owner | A cancel with no answer may still take effect, so the agent settles it from the order system before it says anything. |
| D-06 | A lookup is tried 3 times in total; an error counts as a try. | the owner | Without a bound the agent could look the order up forever. |
| D-07 | The refund call is retried once after a transient error or no answer, and never after a terminal error. | the owner | Repeated refund calls never create a second refund, and a terminal error will not change on a retry. |
| D-08 | When the refund returned differs from the one the customer confirmed, the agent makes no further change, tells the customer what the order system returned, and hands the case to staff. | the owner, accepting the recommendation | The customer said yes only to the confirmed amount and payment method. |
| D-09 | A hand-off tells the customer staff will follow up, with no time promised; the follow-up call is retried once, then the customer is sent to Harbor Goods support. | the owner, accepting the recommendation | Without a bound the agent could retry forever, and the customer must not be left without someone to contact. |
| D-10 | The agent works on one order at a time; each order has its own proposal and yes. | the owner, accepting the recommendation | Each order can be cancelled only once, so the customer's own orders end it. |
| D-11 | When it is not clear which order the customer means, the agent shows the matching orders and asks; it never picks one. | the owner, accepting the recommendation | Cancelling the wrong order is the failure the owner named first. |
| D-12 | A request to cancel some items, or to send the refund elsewhere, gets the whole-order proposal with the refund to the payment method used. | the owner, accepting the recommendation | The store cancels only whole orders and refunds only to the original payment method. |
| D-13 | For an order already cancelled with no refund, the agent proposes the refund; when the customer says no or stops answering, it hands the case to staff. | the owner | Money is owed, so a cancelled order with no refund is never left without a hand-off. |
| D-14 | When two answers from the order system contradict each other, the agent stops and hands the case to staff as cancellation unknown. | the owner | The agent cannot tell which answer is true. |
| D-15 | The agent promises nothing about when the money arrives. | the owner | The payment provider, not the store, moves the money. |
| D-16 | When the retried refund call also returns an error, the agent hands the case to staff as refund not issued. | the owner | One retry is allowed on a transient error; after it the refund goes to the store's manual refund process. |
| D-17 | The agent's tools are four: look up the customer's orders, cancel an order, issue the refund for an order, and create a staff follow-up task, with the answers listed in the claims. | the owner, accepting the recommendation | It is the smallest set in which every write is one call and every fact the agent needs before it acts has a read. |
| D-18 | A refund that differs from the one the customer confirmed is handed to staff with its own reason, refund differs. | the owner, accepting the recommendation | Staff then see that a refund was made on other terms than the customer confirmed, not only that its status is unclear. |
| D-19 | When an order is settled the customer may name another, and the agent starts again for it; another order named while one is in progress waits until that one is finished. | the owner, accepting the recommendation | The agent works on one order at a time, and each order has its own proposal and yes. |
| D-20 | After a refund call with no answer, the agent looks the refund up after its one retry unless the retry returned the refund or a failed refund. | the owner, accepting the recommendation | A refund call with no answer may have created the refund, so the final message must match what the order system holds. |
