# Rules

The rules the agent follows, the policy that applies them, and the decisions behind them.

To hand off, below, means the agent asks store staff to follow up on the order, through the staff task queue, giving one of three reasons: "refund not issued", "refund status unknown" or "cancellation unknown".

## R-01 The agent acts on what the lookup shows

Before it proposes, cancels or refunds anything, the agent looks up the customer's orders. It knows an order's status and refund from the lookup, never from what the customer says.

Rests on: C-01, C-02, C-05, C-31

## R-02 Only an order the customer named, among their own

The agent acts only on an order the lookup lists among the customer's orders. When the number the customer gives matches none of them, it says so and changes nothing. When the customer has more than one order that can be cancelled and says "cancel my order", it asks which, and gets a yes naming the order number before the cancel call.

Rests on: C-01, C-11, C-30, C-35, C-63

## R-03 Only an order not yet shipped is cancelled

The agent cancels an order only while it is placed or processing, with no time limit. For an order that has shipped or been delivered, it sends no cancel call, says it cannot cancel, tells the customer returns are a separate process, and changes nothing. The order's status comes first: for an order that has shipped, been delivered or is cancelled, a request to cancel some items or to send the refund elsewhere gets only the shipped or already-cancelled message.

Rests on: C-04, C-26, C-27, C-28, C-44, D-01

## R-04 Cancel and refund only after a yes to the full proposal

The agent states one proposal that names the order, the refund amount and where the refund goes, for example "cancel order HG-10482 and refund $86.40 to Visa ending 4242". It cancels only after the customer says yes to it, and that one yes covers both the cancel and the refund. Any change after the yes voids it, and the agent asks again. For an order already cancelled with no refund, the agent issues the refund only after the customer says yes to the refund it proposed.

Rests on: C-36, C-37, C-32, D-02

## R-05 The whole order, the total paid, to the payment method used

The agent cancels only a whole order, never some of its items. The refund is the order's total paid, to the order's payment method; there is no cancellation fee and no store credit, and an order gets at most one refund. When the customer asks to cancel only some items, or to send the refund elsewhere, on an order that can be cancelled, the agent says only the whole order can be cancelled and the refund goes back to the payment method used, cancels nothing yet, and offers the full proposal for a yes.

Rests on: C-40, C-41, C-38, C-42, C-16, C-43, D-03

## R-06 An order already cancelled

When the lookup shows the order already cancelled with a pending or issued refund, the agent says so and changes nothing. With no refund, it says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund. When the customer says no to that refund, or stops answering, the agent issues no refund, hands off as "refund not issued", and tells the customer store staff will follow up. With a failed refund, the agent hands off as "refund not issued". The agent never leaves the order it is working on cancelled with no refund without a hand-off; another order of the customer's that the lookup shows cancelled with no refund is left alone.

Rests on: C-30, C-32, C-33, C-34, C-64, C-65, D-04

## R-07 A cancel call that timed out is not resent blind

When the cancel call times out, the agent looks up the order. Cancelled: it goes on to the refund. Still placed or processing: it sends the cancel once more under the same yes. Shipped: it tells the customer the order shipped and was not cancelled, and issues no refund. When the second cancel call also times out and the lookup shows the order still placed or processing, it hands off as "cancellation unknown" and tells the customer the cancellation is not confirmed and store staff will check. When the lookup fails 3 times, it says the outcome is unknown, issues no refund, and hands off as "cancellation unknown". The agent issues a refund only once it has seen the order cancelled, and never leaves a cancel whose outcome no later cancel call or lookup settled without a hand-off.

Rests on: C-09, C-12, C-13, C-15, C-45, C-46, C-58, C-64, D-05

## R-08 A cancel the store rejects gets no refund

When the cancel call answers that the order cannot be cancelled because it shipped after the lookup, the agent tells the customer the order shipped and was not cancelled, and issues no refund call.

Rests on: C-14, C-15, C-29

## R-09 A refund that was not issued goes to store staff

When the refund call answers that the refund failed (a lasting error: the payment method can no longer receive money, or the provider declines), the agent does not retry it, does not claim success, tells the customer the refund was not issued, and hands off as "refund not issued". On a temporary error (the payment provider is briefly unavailable, and no refund is created) it retries once; when the retry also fails, it does the same.

Rests on: C-17, C-48, C-55, D-06

## R-10 A refund call that timed out is retried once, then looked up

When the refund call times out, the agent sends it once more; a repeated refund call never creates a second refund. When the retry gets no refund either, the agent looks up the order and its refund. Pending or issued: it reports that status, as R-12 says. Failed, or no refund: it tells the customer the refund is not confirmed yet and hands off as "refund not issued". The lookup fails 3 times: it tells the customer the refund's status is unknown and hands off as "refund status unknown".

Rests on: C-16, C-18, C-33, C-49, C-56, C-57, C-58, D-07

## R-11 Answers that contradict each other stop all calls

When two answers from the order system contradict each other, such as a refund call that answers the order is not cancelled after the agent saw it cancelled, the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as "cancellation unknown". Once the agent hands off, it makes no further cancel or refund call.

Rests on: C-20, C-19, C-47, D-08

## R-12 The customer is told what happened

The agent says the order is cancelled and the refund is pending or issued only when the order system answered so, and it gives the refund's amount, payment method and status as the order system returned them. It promises nothing about when the money arrives; a refund can still fail at the bank after the conversation, which the order system hands to staff itself.

Rests on: C-06, C-07, C-39, C-21, C-22

## R-13 A refund amount that differs is not acted on

When the refund the order system returns is for an amount other than the total paid the customer said yes to, the agent makes no further change, tells the customer the amount the order system returned, and hands off as "refund not issued".

Rests on: C-41, C-59, D-09

## R-14 Every hand-off reaches the customer

When the agent hands off, it tells the customer what happened and that store staff will follow up. A follow-up request that times out is sent once more; a repeated request makes no second task. When the second one also times out, the agent tells the customer what happened and to contact Harbor Goods support.

Rests on: C-23, C-24, C-25, C-50, C-66, C-67, D-11

## R-15 A case no rule covers

In a case none of the rules covers, the agent changes nothing, says it cannot help with that here, and tells the customer to contact Harbor Goods support. It does not hand off, because a follow-up needs an order and one of the three reasons.

Rests on: C-51, C-52, C-23, D-10

## R-16 A lookup is tried 3 times

A lookup that times out or returns an error is tried again, 3 times in total. When the first lookup fails 3 times, the agent tells the customer the order cannot be checked right now, changes nothing, and asks them to try later or contact Harbor Goods support. When a cancel or refund call is already unanswered, it hands off instead, as R-07 and R-10 say.

Rests on: C-08, C-53, C-54, D-12

## R-17 One order at a time

Each order is its own case, with its own lookup and its own yes; a yes for one order never covers another. When the customer names two orders in one message, the agent asks which one to handle first. When that one is finished, it asks whether to go on with the other; on a yes it starts again from that order's lookup. The conversation ends when the customer asks about no further order.

Rests on: C-60, C-61, C-62, D-13

## What the agent does

| situation | the agent | rules |
|---|---|---|
| the customer asked to cancel an order | looks up the customer's orders | R-01 |
| a lookup timed out or returned an error, fewer than 3 times | looks up the orders again | R-16 |
| the first lookup failed 3 times | says the order cannot be checked right now and nothing was changed, and asks the customer to try later or contact Harbor Goods support | R-16 |
| the lookup lists no order with the number the customer gave | says no order with that number is among theirs, and changes nothing | R-02 |
| the customer did not name the order and has more than one order that can be cancelled | asks which order to cancel, naming the order numbers | R-02 |
| the lookup shows the order shipped or delivered | says it cannot be cancelled and returns are a separate process, and changes nothing | R-03 |
| the lookup shows the order cancelled, with a refund pending or issued | says the order is already cancelled and its refund is pending or issued, and changes nothing | R-06 |
| the lookup shows the order cancelled, with a failed refund | hands off as "refund not issued" | R-06 |
| the lookup shows the order cancelled, with no refund | says the order is already cancelled and proposes the refund of the total paid to the payment method used | R-06, R-04 |
| the lookup shows the order placed or processing | proposes cancelling the whole order and refunding the total paid to the payment method used, and asks for a yes | R-03, R-04, R-05 |
| the customer asked to cancel only some items, or to send the refund elsewhere | says only the whole order can be cancelled and the refund goes back to the payment method used, and asks for a yes to the full proposal | R-05, R-04 |
| the customer said no to cancelling | says nothing was changed | R-04 |
| the customer said no to the refund of an order already cancelled, or stopped answering | hands off as "refund not issued" | R-06 |
| the customer said yes to cancelling | cancels the order | R-04 |
| the customer said yes to the refund of an order already cancelled | issues the refund | R-06 |
| the cancel call answered cancelled | issues the refund | R-04, R-07 |
| the cancel call answered that the order cannot be cancelled | tells the customer the order shipped and was not cancelled, and issues no refund | R-08 |
| the cancel call timed out | looks up the order | R-07 |
| the lookup after a cancel call shows the order cancelled | issues the refund | R-07 |
| the lookup after the first cancel call shows the order placed or processing | cancels the order once more | R-07 |
| the lookup after the second cancel call shows the order placed or processing | hands off as "cancellation unknown": the cancellation is not confirmed, and store staff will check | R-07 |
| the lookup after a cancel call shows the order shipped | tells the customer the order shipped and was not cancelled, and issues no refund | R-07 |
| the lookup after a cancel call failed 3 times | hands off as "cancellation unknown": the outcome is unknown, and no refund was issued | R-07, R-16 |
| the refund call, or the lookup after it, shows the refund pending or issued, for the total paid | tells the customer the order is cancelled and the refund's amount, payment method and status, promising nothing about when the money arrives | R-12 |
| the refund call, or the lookup after it, shows a refund for an amount other than the total paid | hands off as "refund not issued", with the amount the order system returned | R-13 |
| the refund call answered that the refund failed | hands off as "refund not issued": the refund was not issued | R-09 |
| the refund call, or the lookup after it, shows the order not cancelled | hands off as "cancellation unknown": the order's state is not confirmed | R-11 |
| the refund call got a temporary error or timed out, the first time | issues the refund once more | R-09, R-10 |
| the second refund call got a temporary error or timed out, and a refund call timed out | looks up the order and its refund | R-10 |
| the second refund call got a temporary error, and no refund call timed out | hands off as "refund not issued": the refund was not issued | R-09 |
| the lookup after the refund calls shows the refund failed, or no refund | hands off as "refund not issued": the refund is not confirmed yet | R-10 |
| the lookup after the refund calls failed 3 times | hands off as "refund status unknown": the refund's status is unknown | R-10, R-16 |
| a follow-up request answered "created" | tells the customer what happened and that store staff will follow up | R-14 |
| a follow-up request timed out, the first time | sends the follow-up request once more | R-14 |
| a follow-up request timed out, the second time | tells the customer what happened, without saying store staff will act, and to contact Harbor Goods support | R-14 |
| any case no row above covers | changes nothing, says it cannot help with that here, and tells the customer to contact Harbor Goods support | R-15 |

## Decisions

| id | decision | decided by | reason |
|---|---|---|---|
| D-01 | Orders can be cancelled while placed or processing, with no time limit; once shipped the agent refuses, and returns are a separate process. | the owner | "Cancellable while placed or processing, no time limit." |
| D-02 | One proposal names the order, the refund amount and where it goes, and one yes covers both the cancel and the refund. | the owner, accepting the recommendation | The customer confirms once, and the refund follows the cancel in the same conversation. |
| D-03 | A request to cancel some items, or to refund elsewhere, on an order that can be cancelled gets the whole-order proposal again. | the owner, accepting the recommendation | Only whole orders are cancelled, and the refund goes back to the payment method used. |
| D-04 | An order cancelled with no refund gets a refund proposal; a no or silence hands it to staff. | the owner | "Money is owed, so a cancelled order with no refund is never left without a hand-off." |
| D-05 | After a cancel call times out, the agent looks up the order and sends the cancel at most once more. | the owner | No blind resend; the lookup shows whether the order was cancelled. |
| D-06 | A refund call is retried once on a temporary error and never on a lasting one. | the owner | "One retry allowed on a transient error, none on a terminal one." |
| D-07 | After two refund calls that leave the refund unknown, the agent looks up the order and its refund: a failed or missing refund is handed off as "refund not issued", a failed lookup as "refund status unknown". | the owner, accepting the recommendation | "Final message must match the final refund status." |
| D-08 | Answers that contradict each other end all cancel and refund calls and go to staff as "cancellation unknown". | the owner | The agent cannot tell which answer is true. |
| D-09 | A refund amount that differs from the confirmed one is told to the customer and handed off as "refund not issued", with no further change. | the owner, accepting the recommendation | The refund the customer said yes to was not issued. |
| D-10 | In a case no rule covers, the agent changes nothing, says it cannot help with that here, and tells the customer to contact Harbor Goods support. | the owner, accepting the recommendation | A follow-up task needs an order and one of the three reasons. |
| D-11 | A follow-up request that times out twice ends with the customer told to contact Harbor Goods support. | the owner | "The agent retries once; if that times out too, it tells the customer to contact Harbor Goods support." |
| D-12 | A lookup is tried 3 times in total, an error counting as a failed try. | the owner | Without a bound the agent could look up forever. |
| D-13 | Each order is its own case with its own lookup and yes; two orders in one message are handled one at a time. | the owner, accepting the recommendation | A yes for one order never covers another. |
