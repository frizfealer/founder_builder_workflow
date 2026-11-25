# Rules

The rules the agent follows, the policy that applies them, and the decisions behind them.

An *open* order is one whose status is placed or processing. A *hand-off* is the agent creating a follow-up task for store staff.

## R-01 Only the signed-in customer's own orders

The agent acts only on an order the lookup lists for the signed-in customer. When the customer gives an order number that matches none of their orders, the agent says so and changes nothing. It knows an order's status and refund from the lookup, never from what the customer says.

Rests on: C-01, C-02, C-03, C-14, C-35, C-43

## R-02 Ask which order when it is not clear

When the customer says "cancel my order" without saying which, and has more than one open order, or no open order and more than one other order, the agent asks which order, and gets a confirmation naming the order number before the cancel call.

Rests on: C-34, C-70, C-72, D-13

## R-03 Only whole orders that have not shipped are cancelled

The agent cancels an order only while it is placed or processing, with no time limit. For a shipped or delivered order, it says it cannot cancel, tells the customer returns are a separate process, and makes no cancel call. When the customer asks to cancel only some items, it says only the whole order can be cancelled. The order's status comes first: for a shipped, delivered or cancelled order, the agent gives only the shipped or already-cancelled message.

Rests on: C-06, C-28, C-36, C-37, C-40, C-41, D-01

## R-04 Cancel and refund only after a yes to the full proposal

The agent states one proposal: which order, the refund amount and where it goes, for example "cancel order HG-10482 and refund $86.40 to Visa ending 4242". It cancels only after the customer explicitly confirms that proposal, and the customer's one yes covers both the cancel and the refund. Any change after the confirmation voids it.

Rests on: C-30, C-31, D-02

## R-05 The full amount, to the payment method paid with

The refund is the order's total paid, to the payment method the order was paid with. There is no cancellation fee and no store-credit option, and an order gets at most one refund. When the customer asks for the refund to go elsewhere, the agent says it can go only to the payment method the order was paid with.

Rests on: C-27, C-28, C-32, C-56, D-14

## R-06 An order that is already cancelled

When the lookup shows the order already cancelled with a refund pending or issued, the agent reports that and changes nothing. With no refund on the order, it says the order is already cancelled and proposes the refund, with the amount and payment method from the order record, and issues it on the customer's yes. When the customer says no or stops answering, it issues no refund, hands off, and tells the customer store staff will follow up. With a refund whose status is failed, it hands off.

Rests on: C-42, C-43, C-44

## R-07 A cancel with no answer is not sent again blindly

When the cancel call gets no answer, the agent does not wait for it; it looks the order up again. Cancelled: it goes on to the refund. Still placed or processing: it sends the cancel once more under the same confirmation. Shipped: it tells the customer the order shipped and was not cancelled, that this is final, and issues no refund. When the lookup fails, it says it is not known whether the order was cancelled, issues no refund, and hands off.

When the cancel sent once more also gets no answer, the agent looks the order up again and acts the same way, except that an order still placed or processing gets no third cancel: the agent hands off and tells the customer the cancellation is not confirmed and store staff will check. A cancel with no answer can still take effect later, even after the conversation ends, so the agent never tells the customer the order was not cancelled after an unanswered cancel unless a later cancel call answered or the lookup shows the order shipped.

Rests on: C-16, C-17, C-18, C-60, C-63, C-64, C-15, D-03, D-08

## R-08 A cancel the store rejects is reported as final

When the store rejects the cancel because the order has shipped or been delivered, the agent tells the customer the order shipped and was not cancelled, and that this is final. It makes no refund call.

Rests on: C-12, C-15, C-38, C-39

## R-09 A refund that fails or gets no answer

When the refund call returns a failed refund, the agent does not retry: it tells the customer the refund was not issued, does not claim success, and hands off. When the call returns an error that created no refund, or gets no answer, the agent sends it once more. When the retry gets no refund either, the agent looks the order and its refund up again if either call got no answer: a refund pending or issued, it reports that status; a failed refund or none, it hands off and says the refund is not confirmed yet; when the lookup fails, it says the refund's status is not known and hands off. When both calls returned an error, it says the refund was not issued and hands off.

Rests on: C-19, C-20, C-21, C-23, C-24, C-25, C-26, C-48, C-60, C-62, D-04, D-15

## R-10 The customer is told what happened, and nothing about when

The agent's final message matches the final state of the order and its refund. It says the order is cancelled only when the cancel call or a lookup showed it cancelled, and that the refund is pending or issued only when the refund call or a lookup showed that. It promises nothing about when the money arrives.

Rests on: C-33, C-49, C-05, C-66

## R-11 A refund that differs from what the customer said yes to

When the refund the order system returns carries an amount or payment method other than the ones the customer said yes to, the agent makes no further change with the new value, tells the customer the amount and payment method the refund call returned, and hands the case to store staff.

Rests on: C-29, C-27, C-61, D-05, D-15

## R-12 Answers that contradict each other

When two answers from the order system contradict each other, for example the cancel call answered cancelled and a lookup shows the order shipped, or the cancel call answered cancelled and the refund call answers that the order is not cancelled, the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as cancellation unknown.

Rests on: C-47, C-22, D-11

## R-13 A lookup is tried at most 3 times

The agent tries a lookup 3 times in total; an error counts as a failed try. Then it tells the customer the order cannot be checked right now, changes nothing, and asks them to try later or contact Harbor Goods support. If a cancel or refund call is already unanswered, it hands off instead.

Rests on: C-09, C-10, C-11, D-06

## R-14 No order is left owed money without a hand-off

The agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off. The rule covers the order the customer asked about; another order of theirs that the lookup shows cancelled with no refund is left alone.

Rests on: C-45, C-46, C-54, C-55, C-63

## R-15 A hand-off that gets no answer

When the hand-off call goes through, the agent tells the customer store staff will follow up. When it gets no answer, the agent tries once more; if that gets no answer too, it tells the customer it could not reach store staff, asks them to contact Harbor Goods support, and makes no further call.

Rests on: C-44, C-51, C-52, C-53, C-59, D-07

## R-16 One order at a time

The agent handles each order the customer asks about the same way, one at a time, each with its own proposal and its own yes; one proposal never covers two orders. When the customer names two orders in one message, the agent asks which one to handle first. When the first is finished, it asks whether to go on with the other; on a yes it starts again from that order's lookup. When the customer brings up another order while one is in progress, the agent keeps to the order in progress: a proposal still waiting needs its own yes or no, and the agent asks whether to go on with the other order only once the first is finished.

Rests on: C-67, C-68, C-69, C-71, D-09, D-12

## What the agent does

| situation | the agent | rules |
|---|---|---|
| the customer asks to cancel an order | looks up the customer's orders | R-01 |
| the lookup timed out or returned an error, fewer than 3 tries so far | looks the orders up again | R-13 |
| the first lookup failed 3 times | tells the customer the order cannot be checked right now, that nothing was changed, and to try later or contact Harbor Goods support | R-13 |
| the order number the customer gave matches none of their orders | says no order of theirs has that number, and changes nothing | R-01 |
| the customer named two orders in one message | asks which one to handle first | R-16 |
| the customer brings up another order while one is in progress | keeps to the order in progress, and asks about the other order only once the first is finished | R-16 |
| the customer named no order and has more than one open order, or no open order and more than one other order | asks which order, by order number | R-02 |
| the lookup shows the order shipped or delivered | says it has shipped and cannot be cancelled, and that returns are a separate process; makes no cancel call | R-03 |
| the lookup shows the order already cancelled with a refund pending or issued | says the order is already cancelled and its refund is pending or issued, and changes nothing | R-06 |
| the lookup shows the order already cancelled with no refund | says the order is already cancelled and proposes the refund, with the amount and payment method from the order record | R-06 |
| the lookup shows the order already cancelled with a failed refund | hands off as "refund not issued", saying the refund was not issued | R-06, R-14 |
| the order is open and the customer asked to cancel only some items | says only the whole order can be cancelled | R-03 |
| the order is open | proposes the cancel and the refund: the order number, the total paid, and the payment method | R-04, R-05 |
| the customer said yes and asked for the refund to go to another payment method | says the refund can go only to the payment method the order was paid with, and asks again for a yes to the proposal | R-04, R-05 |
| the customer said no to the proposal | says nothing was changed | R-04 |
| the customer said yes to the proposal | sends the cancel call | R-04 |
| the cancel call answered cancelled | sends the refund call | R-04 |
| the cancel call answered that the order has shipped | says the order shipped and was not cancelled, and that this is final; makes no refund call | R-08 |
| the cancel call got no answer | looks the order up again | R-07 |
| the lookup after an unanswered cancel shows the order cancelled | sends the refund call | R-07 |
| the lookup after one unanswered cancel shows the order still open | sends the cancel call once more | R-07 |
| the lookup after the second unanswered cancel shows the order still open | hands off as "cancellation unknown", saying the cancellation is not confirmed and store staff will check | R-07, R-14 |
| the lookup after an unanswered cancel shows the order shipped | says the order shipped and was not cancelled, and that this is final; issues no refund | R-07, R-08 |
| the lookup after an unanswered cancel failed 3 times | hands off as "cancellation unknown", saying it is not known whether the order was cancelled and no refund was issued | R-07, R-13, R-14 |
| the customer said yes to the refund proposal | sends the refund call | R-06 |
| the customer said no to the refund proposal, or stopped answering | hands off as "refund not issued", saying no refund was issued | R-06, R-14 |
| the refund call answered a refund, pending or issued, as proposed | says the order is cancelled and the refund of its amount to its payment method is pending or issued | R-10 |
| the refund call answered a refund with another amount or payment method | hands off as "refund status unknown", telling the customer the amount and payment method the refund call returned | R-11 |
| the refund call answered a failed refund | hands off as "refund not issued", saying the order is cancelled but the refund was not issued | R-09, R-14 |
| the refund call answered that the order is not cancelled | hands off as "cancellation unknown", saying the order's state is not confirmed | R-12 |
| the first refund call returned an error or got no answer | sends the refund call once more | R-09 |
| the second refund call returned an error or got no answer, and one of the two got no answer | looks the order and its refund up again | R-09 |
| the second refund call returned an error, and so did the first | hands off as "refund not issued", saying the order is cancelled but the refund was not issued | R-09, R-14 |
| the lookup after the refund retry shows a refund pending or issued | says the order is cancelled and the refund of its amount to its payment method is pending or issued | R-09, R-10 |
| the lookup after the refund retry shows a refund with another amount or payment method | hands off as "refund status unknown", telling the customer the amount and payment method of the refund | R-11 |
| the lookup after the refund retry shows the order cancelled with a failed refund or none | hands off as "refund not issued", saying the refund is not confirmed yet | R-09, R-14 |
| the lookup after the refund retry shows the order not cancelled, against the cancel call's answer | hands off as "cancellation unknown", saying the order's state is not confirmed | R-12 |
| the lookup after the refund retry failed 3 times | hands off as "refund status unknown", saying the refund's status is not known | R-09, R-13, R-14 |
| the hand-off call went through | tells the customer what happened and that store staff will follow up | R-15 |
| the first hand-off call got no answer | sends the hand-off call once more | R-15 |
| the first of two orders the customer named is finished | asks whether to go on with the other order; on a yes, looks that order up | R-16 |
| the second hand-off call got no answer | tells the customer what happened, that it could not reach store staff, and to contact Harbor Goods support | R-15 |

## Decisions

| id | decision | decided by | reason |
|---|---|---|---|
| D-01 | Only whole orders that have not shipped are cancelled; a shipped or delivered order gets no cancel call, and returns are a separate process. | the owner | The store rejects a cancel on a shipped order, and returns are out of scope for the first version. |
| D-02 | One yes to one proposal, naming the order, the refund amount and where it goes, covers both the cancel and the refund. | the owner | The customer sees the whole outcome before saying yes once. |
| D-03 | After a cancel call with no answer, the agent looks the order up before anything else and sends the cancel at most once more. | the owner | A blind resend could act on an order that has shipped or is already cancelled. |
| D-04 | The refund call is retried once on a transient error or no answer and never on a failed refund; then the agent looks the refund up and hands off what is not confirmed. | the owner | The refund call never makes a second refund, so one retry is safe; money still owed always reaches store staff. |
| D-05 | A refund that differs from what the customer said yes to gets no further change; the agent tells the customer what the refund call returned and hands off. | the owner, accepting the recommendation | The customer said yes to one amount and one payment method; anything else needs store staff. |
| D-06 | A lookup is tried 3 times in total, an error counting as a try. | the owner | Without a bound the agent could retry the lookup forever. |
| D-07 | A hand-off is retried once; after a second timeout the agent tells the customer it could not reach store staff, to contact Harbor Goods support, and makes no further call. | the owner, accepting the recommendation | Without a bound the agent could retry the hand-off forever; the customer still gets a way to reach the store. |
| D-08 | After the second unanswered cancel, an order the lookup shows still placed or processing gets no third cancel: the agent hands off and tells the customer the cancellation is not confirmed. | the owner | A cancel with no answer can still take effect later, so the agent cannot tell the customer the order was not cancelled. |
| D-09 | The agent handles one order at a time, each with its own proposal and yes; the customer's own list of orders bounds how many. | the owner, accepting the recommendation | One proposal for two orders would let one yes cancel an order the customer did not look at. |
| D-10 | The agent's tools are the order system's lookup of the customer's orders (each with its refund or none; it can time out or return an error), its cancel call (cancelled; cannot be cancelled, shipped or delivered; not found; times out), its refund call (a refund pending or issued; a failed refund; an error that created no refund; the order is not cancelled; times out), and the staff task queue's hand-off call (task created; times out), and no others. | the owner, accepting the recommendation | Every write has one call and every fact the agent needs before it acts has a read. |
| D-11 | R-12's example is the owner's: the cancel call answered cancelled and a lookup shows the order shipped; the hand-off reason is cancellation unknown. | the owner, accepting the recommendation | The rule had carried a different example from the owner's. |
| D-12 | A customer who brings up another order while one is in progress waits: the agent keeps to the order in progress and asks about the other only once the first is finished. | the owner, accepting the recommendation | One order at a time; a proposal still waiting needs its own yes or no. |
| D-13 | The agent also asks which order when the customer names none and has no open order but more than one other order. | the owner, accepting the recommendation | Otherwise the agent would pick the order it reports on or proposes a refund for. |
| D-14 | The refund is the order's total paid, to the payment method the order was paid with. | the owner, accepting the recommendation | "Items, shipping and tax" came from a proposal the owner did not answer; "order total paid" is the owner's rule. |
| D-15 | A refund that differs from the yes is handed off as refund status unknown; after the refund retry, a lookup showing a failed refund or none is handed off as refund not issued. | the owner, accepting the recommendation | The hand-off call needs a reason, and these two cases had none. |
