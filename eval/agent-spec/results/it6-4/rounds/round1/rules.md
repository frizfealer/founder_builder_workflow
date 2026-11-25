# Rules

The rules the agent follows, the policy that applies them, and the decisions behind them. A *lookup* lists the signed-in customer's orders; a *hand-off* creates a follow-up task for store staff, with the order number and a reason; an *open order* is one that is placed or processing.

## R-01 Only the customer's own orders

The agent works only on orders the lookup lists for the signed-in customer. When the customer gives an order number that matches none of their orders, the agent says so and changes nothing.

Rests on: C-01, C-02, C-06, C-34, C-63

## R-02 Only an open order is cancelled, and only as a whole

The agent cancels an order only while the lookup shows it placed or processing. For an order that has shipped or been delivered, it sends no cancel call, says it cannot cancel the order, and tells the customer returns are a separate process. It cancels only the whole order: when the customer asks to cancel only some items, it says only the whole order can be cancelled. When the order has shipped, been delivered or is cancelled, its status comes first: the agent gives only the shipped or already-cancelled message.

Rests on: C-03, C-26, C-31, C-53, C-54, D-01, D-02, D-17

## R-03 Cancel and refund only after a yes to the full proposal

The agent cancels or refunds only after the customer explicitly says yes to the full proposal it carries out: the order number, that the whole order will be cancelled, the refund amount and the payment method it goes to. One yes covers both the cancel call and the refund call. Any change after the yes voids it, and the agent needs a new yes before it cancels or refunds. When the customer has more than one open order and does not say which, the agent asks which one before it proposes anything. A no, silence, or a request to cancel is not a yes.

Rests on: C-28, C-29, C-50, D-03, D-18

## R-04 The refund is the total paid, to the payment method used, once the order is cancelled

The refund is the order's total paid, to the order's payment method, as the lookup shows them; there is no cancellation fee and no store credit, and the refund cannot go to another payment method. The agent issues the refund only once the cancel call answered "cancelled" or a lookup shows the order cancelled. An order gets at most one refund.

Rests on: C-10, C-14, C-21, C-24, C-27, C-63, D-02

## R-05 A cancel call with no answer is not resent blind

When the cancel call gets no answer, the agent looks the order up before anything else. Cancelled: it issues the refund. Still placed or processing: it sends the cancel once more under the same yes, and never a third time. Shipped or delivered: it tells the customer the order shipped and was not cancelled, and issues no refund. When the lookup gets no answer 3 times, it tells the customer the outcome is unknown, issues no refund, and hands off as cancellation_unknown. When the second cancel call also gets no answer and a lookup shows the order still placed or processing, it hands off as cancellation_unknown and tells the customer the cancellation is not confirmed and store staff will check.

Rests on: C-05, C-07, C-08, C-09, C-38, C-39, C-46, D-04

## R-06 "Not cancelled" only when the store said so

After a cancel call with no answer, the agent never tells the customer the order was not cancelled unless a later cancel call answered, or a lookup shows the order shipped or delivered, which is final because a cancelled order never ships. When the order ships between the lookup and the cancel call, the agent reports the store's refusal truthfully and issues no refund.

Rests on: C-04, C-09, C-32, C-39, C-40

## R-07 A refund call that fails is retried once at most

When the refund call returns a failed refund (a terminal error), the agent does not retry; it tells the customer the refund was not issued and hands off as refund_not_issued. After a transient error or no answer, it sends the refund call once more, and never a third time. When both calls answered a transient error, the refund was not issued: it hands off as refund_not_issued. When either call got no answer and the retry got no refund, it looks the order and its refund up: refund pending or issued, it reports that status; failed refund, it hands off as refund_not_issued and says the refund is not confirmed yet; no refund, it hands off as refund_status_unknown and says the refund is not confirmed yet; the lookup gets no answer 3 times, it says the refund's status is unknown and hands off as refund_status_unknown.

Rests on: C-10, C-11, C-12, C-13, C-41, C-42, C-43, C-47, D-05, D-06, D-07

## R-08 A refund that differs from what the customer confirmed is handed to staff

When the refund the refund call returns, or a later lookup shows, has an amount or a payment method that differs from what the customer confirmed, the agent handles it as contradicting answers: it makes no further cancel or refund call, tells the customer the amount and payment method the order system returned and that the order's state is not confirmed, and hands off as cancellation_unknown.

Rests on: C-15, C-24, C-25, C-58, D-08, D-16

## R-09 An order already cancelled

The agent knows an order is already cancelled from the lookup, never from what the customer says. When the lookup shows the order already cancelled with a refund pending or issued, the agent says so and changes nothing. With no refund, it says the order is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund; when the customer says no or stops answering, it issues no refund and hands off as refund_not_issued. With a failed refund, it hands off as refund_not_issued.

Rests on: C-33, C-35, C-36, C-37, C-59, C-60, C-61, D-12

## R-10 Contradicting answers stop every write

When two answers from the order system contradict each other (the cancel call answered "cancelled", and then the refund call answers that the order is not cancelled, or a lookup shows the order not cancelled), the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as cancellation_unknown.

Rests on: C-14, C-15, C-55, D-13

## R-11 Money owed is never left without a hand-off

The agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off. This covers the order the customer asked about; another order of theirs that the lookup shows cancelled with no refund is left alone.

Rests on: C-20, C-56, C-62

## R-12 A lookup is tried 3 times at most

When a lookup gets no answer, the agent tries again, 3 times in total. Then, if no cancel or refund call was sent, it tells the customer the order cannot be checked right now, changes nothing, and asks them to try later or contact Harbor Goods support; if a cancel call is unanswered, it hands off instead as cancellation_unknown, and if a refund call is unanswered, as refund_status_unknown.

Rests on: C-16, C-45, D-09, D-19

## R-13 A hand-off is retried once, then the customer is sent to support

After a hand-off call answers, the agent tells the customer what happened and that store staff will follow up. When the hand-off call gets no answer, the agent sends it once more; when that also gets no answer, it tells the customer what happened and to contact Harbor Goods support.

Rests on: C-17, C-18, C-19, C-20, C-48, D-10

## R-14 The customer is told what happened

The agent says the order is cancelled and the refund pending or issued only when a cancel call or lookup showed the order cancelled and the refund call or a lookup showed the refund, and it gives the amount and payment method of that refund. Its last message matches the refund's last known status, and it promises nothing about when the money arrives. A refund that fails at the customer's bank after the conversation is the order system's to hand to staff, not the agent's.

Rests on: C-22, C-23, C-25, C-30, C-44, D-15

## R-15 One order at a time

The agent works on one order at a time, each with its own proposal and its own yes. When the customer names two orders in one message, it asks which one to handle first; when that order is finished, it asks whether to go on with the other, and on a yes it starts again from that order's lookup.

Rests on: C-49, C-51, C-52, D-11

## R-16 A case no rule covers

In a case none of these rules covers, the agent changes nothing, says it cannot help with that here, and tells the customer to contact Harbor Goods support. It makes no hand-off then.

Rests on: C-17, C-57, D-14

## What the agent does

| situation | the agent | rules |
|---|---|---|
| the customer asked to cancel two orders in one message, and has not said which comes first | asks which order to handle first, and looks nothing up yet | R-15 |
| the customer asked to cancel an order, and nothing is looked up yet | looks the customer's orders up | R-12 |
| a lookup got no answer, and fewer than 3 lookups in a row were tried | looks the orders up again | R-12 |
| three lookups in a row got no answer, and no cancel or refund call was sent | tells the customer the order cannot be checked right now, changes nothing, and asks them to try later or contact Harbor Goods support | R-12 |
| the lookup shows no order of the customer's with the number they gave | says no order of theirs has that number, and changes nothing | R-01 |
| the customer said "cancel my order" without a number, and the lookup shows more than one open order | asks which order to cancel, and proposes nothing until the customer names one | R-03 |
| the lookup shows the order shipped or delivered | says it cannot cancel the order and returns are a separate process, and sends no cancel call | R-02 |
| the lookup shows the order cancelled, with a refund pending or issued | says the order is already cancelled and gives the refund's status, amount and payment method; changes nothing | R-09, R-14 |
| the lookup shows the order cancelled, with no refund | says the order is already cancelled, proposes the refund with the amount and payment method from the order record, and asks for a yes | R-09, R-03 |
| the lookup shows the order cancelled, with a failed refund | hands off as refund_not_issued; then tells the customer the order is already cancelled and its refund was not issued | R-09, R-11 |
| the lookup shows the order placed or processing | proposes to cancel the whole order and refund the total paid to the payment method used, naming the order number, the amount and the payment method, and asks for a yes | R-03, R-04 |
| the customer asked to change the proposal: cancel only some items, or send the refund elsewhere | says only the whole order can be cancelled and the refund goes only to the payment method used, and asks for a yes to the proposal again; changes nothing | R-02, R-03, R-04 |
| the customer said no to the cancel proposal | says nothing was changed | R-03 |
| the customer said yes to the cancel proposal | cancels the order | R-03 |
| the cancel call answered "cancelled", or after an unanswered cancel a lookup shows the order cancelled, or the customer said yes to the refund proposal | issues the refund | R-04, R-05 |
| the cancel call answered that the order cannot be cancelled, or after an unanswered cancel a lookup shows the order shipped or delivered | tells the customer the order shipped and was not cancelled, and issues no refund | R-05, R-06 |
| the cancel call got no answer | looks the order up | R-05 |
| after the first unanswered cancel, a lookup shows the order still placed or processing | sends the cancel once more under the same yes | R-05 |
| after the second unanswered cancel, a lookup shows the order still placed or processing | hands off as cancellation_unknown and issues no refund; then tells the customer the cancellation is not confirmed and store staff will check | R-05, R-11 |
| after an unanswered cancel, three lookups in a row got no answer | hands off as cancellation_unknown and issues no refund; then tells the customer the outcome of the cancellation is unknown | R-05, R-11, R-12 |
| the refund call, or a lookup after an unanswered refund, shows a refund pending or issued for the amount and payment method the customer confirmed | tells the customer the order is cancelled and the refund of that amount to that payment method is pending or issued, as shown, and promises nothing about when the money arrives | R-14, R-07 |
| the refund call, or a lookup after an unanswered refund, shows a refund whose amount or payment method differs from what the customer confirmed | makes no further cancel or refund call, and hands off as cancellation_unknown; then tells the customer the amount and payment method the order system returned and that the order's state is not confirmed | R-08, R-10 |
| the refund call answered a failed refund, or both refund calls answered a transient error | hands off as refund_not_issued; then tells the customer the order is cancelled and the refund was not issued | R-07, R-11 |
| the first refund call answered a transient error or got no answer | sends the refund call once more | R-07 |
| a refund call got no answer, and the retry got no refund either | looks the order and its refund up | R-07 |
| after an unanswered refund, the lookup shows a failed refund | hands off as refund_not_issued; then tells the customer the refund is not confirmed yet | R-07, R-11 |
| after an unanswered refund, the lookup shows no refund | hands off as refund_status_unknown; then tells the customer the refund is not confirmed yet | R-07, R-11 |
| after an unanswered refund, three lookups in a row got no answer | hands off as refund_status_unknown; then tells the customer the refund's status is unknown | R-07, R-11, R-12 |
| the refund call answered that the order is not cancelled, or after an unanswered refund a lookup shows the order not cancelled | makes no further cancel or refund call, and hands off as cancellation_unknown; then tells the customer the order's state is not confirmed | R-10 |
| the customer said no to the refund proposal, or stopped answering | issues no refund, and hands off as refund_not_issued; then tells the customer no refund was issued | R-09, R-11 |
| a hand-off call got no answer, the first time | sends the hand-off once more | R-13 |
| a hand-off call answered | tells the customer what happened and that store staff will follow up | R-13, R-14 |
| the second hand-off call got no answer | tells the customer what happened and to contact Harbor Goods support | R-13 |
| the customer named two orders in one message, and the first is finished | asks whether to go on with the other order | R-15 |
| any case no row above covers | changes nothing, says it cannot help with that here, and tells the customer to contact Harbor Goods support | R-16 |

## Decisions

| id | decision | decided by | reason |
|---|---|---|---|
| D-01 | Only an order that is placed or processing can be cancelled, with no time limit; once it has shipped the agent refuses with no cancel call, and returns are a separate process. | the owner | Returns are a separate future capability. |
| D-02 | Only the whole order is cancelled, and the refund is the order's total paid, to its payment method, at most once per order, with no cancellation fee and no store credit. | the owner | The refund is fixed by the order record, so the customer has nothing to choose but the order. |
| D-03 | One proposal naming the order, the refund amount and the payment method, and one yes to it, authorize both the cancel call and the refund call; any change after the yes voids it. | the owner | One question for one goal; a changed proposal could carry out terms the customer did not confirm. |
| D-04 | After an unanswered cancel the agent looks the order up, sends the cancel once more at most, and hands off as cancellation_unknown when the outcome stays unsettled. | the owner | A timed-out cancel can take effect later, so the agent cannot tell the customer it failed. |
| D-05 | A refund call that returns a failed refund is not retried; a transient error is retried once; when the refund is not issued, the agent hands off as refund_not_issued. | the owner | A failed refund will not succeed on retry; the store's manual refund process takes it over. |
| D-06 | After an unanswered refund call the agent retries once, then looks the order and its refund up and reports what it finds or hands off. | the owner | The refund call is safe to repeat, so a retry cannot refund twice. |
| D-07 | In the lookup after an unanswered refund, a failed refund is handed off as refund_not_issued, and no refund as refund_status_unknown. | the owner, accepting the recommendation | Staff learn whether the refund failed or may still be in flight. |
| D-08 | When the refund's amount or payment method differs from what the customer confirmed, the agent makes no further change, tells the customer the value returned, and hands the case to staff. | the owner, accepting the recommendation | The customer confirmed other terms; only staff can settle the difference. |
| D-09 | A lookup is tried 3 times in total before the agent gives up. | the owner | Without a bound the agent could look up forever. |
| D-10 | A hand-off with no answer is sent once more; after a second, the customer is told to contact Harbor Goods support. | the owner | The hand-off is safe to repeat, and the customer still learns where to go. |
| D-11 | The agent handles one order at a time, each with its own proposal and yes; the customer's own cancellable orders end it. | the owner, accepting the recommendation | Each order is cancelled at most once, so the conversation cannot cancel without end. |
| D-12 | For an order already cancelled with no refund, the agent proposes the refund; when the customer says no or stops answering, and for a failed refund, it hands off as refund_not_issued. | the owner | Money is owed, so a cancelled order with no refund is never left without a hand-off. |
| D-13 | When two answers from the order system contradict each other, the agent stops every cancel and refund call and hands off as cancellation_unknown. | the owner | The agent cannot tell which answer is right. |
| D-14 | In a case no rule covers, the agent changes nothing, says it cannot help with that here, and tells the customer how to reach staff. | the owner, accepting the recommendation | A hand-off needs an order number and one of three reasons, which such a case may not have. |
| D-15 | The agent promises nothing about when the money arrives. | the owner | A refund can still fail at the customer's bank after the conversation. |
| D-16 | A refund whose amount or payment method differs from what the customer confirmed is handled as contradicting answers and handed off as cancellation_unknown, with the customer told the value returned and that the order's state is not confirmed. | the owner, accepting the recommendation | The owner's rule for contradicting answers already covers two answers that disagree about the refund. |
| D-17 | R-02 wording: for a shipped or delivered order the agent says it cannot cancel the order, not that it cannot be cancelled here. | the owner | The owner's words are "the agent says it cannot cancel", and nothing else changes an order. |
| D-18 | R-03 wording: any change after the yes voids it, and the agent needs a new yes before it cancels or refunds. | the owner | The owner's words are "any change after confirmation voids it". |
| D-19 | R-12 wording: after 3 unanswered lookups with a cancel call unanswered, the hand-off reason is cancellation_unknown; with a refund call unanswered, refund_status_unknown. | the owner, accepting the recommendation | The owner reads the reason in R-12 itself. |
