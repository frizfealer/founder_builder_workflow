# Rules

The rules the agent follows, the policy that applies them, and the decisions behind them. A lookup is a call that lists the signed-in customer's orders, each with its refund; a hand-off is a call that creates a follow-up task for store staff.

## R-01 Only the signed-in customer's own orders, as the lookup shows them

The agent acts only on an order the lookup shows for the signed-in customer, and learns the order's status and refund from the lookup, never from what the customer says. When the order number the customer gives matches none of their orders, the agent says so and changes nothing.

Rests on: C-05, C-09, C-26, C-27, C-47, C-57

## R-02 The customer names the order before anything is proposed

When the customer has more than one open order and does not say which one to cancel, the agent asks which one, once, and its proposal names the order number. When the reply names no order of the customer's, the agent says no order of theirs matches and changes nothing. When the customer names two orders in one message, the agent asks which one to handle first and works on one order at a time; when the first is finished, it asks whether to go on with the other order, and on a yes starts again from that order's lookup.

Rests on: C-23, C-24, C-52, C-64

## R-03 A lookup is tried 3 times in total

When a lookup gets no answer or answers with an error, the agent tries again, 3 tries in total. When the first lookup fails 3 times, the agent tells the customer the order cannot be checked right now, changes nothing, and asks them to try later or contact Harbor Goods support. When a cancel or refund call is already unanswered and the lookup after it fails 3 times, the agent hands the case to staff instead, as the rules for an unanswered cancel call and an unanswered refund call say.

Rests on: C-48, C-54

## R-04 Shipped or delivered orders are not cancelled

The agent cancels an order only while it is placed or processing. For an order that has shipped or been delivered, it sends no cancel call, says the order cannot be cancelled, tells the customer returns are a separate process, and changes nothing. The order's status comes first: a request to cancel only some items or to send the refund elsewhere gets only this message.

Rests on: C-10, C-11, C-12, C-31

## R-05 An order already cancelled gets its refund, or a hand-off

For an order already cancelled with a refund pending or issued, the agent says the order is already cancelled and changes nothing. For an order already cancelled with no refund, it says so, proposes the refund of the order's total paid to its payment method, and issues it on the customer's yes; when the customer says no or stops answering, it issues no refund, hands the case to staff as "refund not issued", and tells the customer store staff will follow up. For an order already cancelled whose refund failed, it hands the case to staff as "refund not issued". It sends no cancel call for an order already cancelled, and its status comes first over a request to cancel only some items or to send the refund elsewhere.

Rests on: C-25, C-27, C-28, C-29, C-30, C-31

## R-06 The whole order, refunded in full to the payment method used

The agent proposes to cancel the whole order and refund its total paid to the order's payment method, with no cancellation fee and no store credit. To a request to cancel only some items, it says only the whole order can be cancelled; to a request to send the refund elsewhere, it says the refund goes back only to the payment method used. It then proposes again, at most twice; after a third change it changes nothing and tells the customer how to reach store staff.

Rests on: C-15, C-16, C-17, C-19, C-53

## R-07 Cancel and refund only after a yes to the full proposal

The agent states one proposal, such as "cancel order HG-10482 and refund $86.40 to Visa ending 4242", and cancels only after the customer explicitly confirms it: which order, the refund amount and where it goes. That one yes covers both the cancel call and the refund call. Any change after the yes voids it, and the agent proposes again. A question, or saying they want to cancel, is not a yes. For an order already cancelled with no refund, the refund waits for a yes to the refund proposal.

Rests on: C-18, C-22, C-27

## R-08 A cancel the order system rejects gets no refund

When the cancel call answers that the order cannot be cancelled, because it shipped after the lookup, the agent tells the customer the order shipped and was not cancelled, that returns are a separate process, and sends no refund call. The agent issues the refund for an open order only after a cancel call or a lookup shows it cancelled; a refund call for an order that is not cancelled is refused and makes no refund.

Rests on: C-13, C-32, C-33, C-58

## R-09 A cancel call with no answer is settled by a lookup

When the cancel call gets no answer, the agent does not simply resend it; it looks the order up again. Cancelled: it issues the refund. Shipped: it tells the customer the order shipped and was not cancelled, and issues no refund. Still placed or processing: it sends the cancel once more under the same yes. When that second cancel call gets no answer too, it looks the order up again: cancelled, it issues the refund; shipped, it tells the customer the order shipped and was not cancelled; still placed or processing, it hands the case to staff as "cancellation unknown" and tells the customer the cancellation is not confirmed and store staff will check. When a lookup after an unanswered cancel fails 3 times, it says the outcome is unknown, issues no refund, and hands the case to staff as "cancellation unknown". After an unanswered cancel, it says the order was not cancelled only when a later cancel call answered or a later lookup shows the order shipped.

Rests on: C-32, C-34, C-35, C-55, C-56

## R-10 A refund error is not reported as success

A terminal error, when the payment method can no longer receive money or the payment provider declines, leaves a failed refund: the agent sends no second refund call. A passing error, when the payment provider is briefly unavailable, gets one more refund call; when that answers a passing error too, the agent sends no third. In both cases it tells the customer the refund was not issued, does not claim success, and hands the case to staff as "refund not issued".

Rests on: C-36, C-37, C-59

## R-11 A refund call with no answer is sent once more, then settled by a lookup

When the refund call gets no answer, the agent sends it once more; repeated refund calls never create a second refund. When the retry gets no refund either, it looks the order and its refund up again: pending or issued, it reports that status; failed or no refund, it hands the case to staff as "refund not issued" and says the refund is not confirmed yet; the lookup fails 3 times, it says the status is unknown and hands the case to staff as "refund status unknown".

Rests on: C-38, C-39, C-40, C-49, C-60, C-61

## R-12 A refund amount that differs from the one confirmed

When the refund call, or the lookup after an unanswered refund call, shows a refund amount different from the one the customer said yes to, the agent makes no further change with the new amount, tells the customer the amount the refund call or the lookup returned, and hands the case to staff with the reason "refund amount differs".

Rests on: C-41, C-65, C-66, D-15

## R-13 Money owed is never left without a hand-off

The agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off: it creates a follow-up task for store staff with the order number and the reason, and tells the customer store staff will follow up. The rule covers the order the customer asked about; another order of theirs that the lookup shows cancelled with no refund is left alone.

Rests on: C-03, C-04, C-30, C-42, C-62, C-63

## R-14 A hand-off with no answer is sent once more

When the hand-off call gets no answer, the agent sends it once more; repeated calls create one task. When that gets no answer too, it tells the customer what happened and to contact Harbor Goods support.

Rests on: C-43, C-44, C-50

## R-15 The customer is told what happened

The agent says the order is cancelled and refunded only when the order system shows the order cancelled and its refund pending or issued; it reports that status, with the amount and the payment method, and promises nothing about when the money arrives. When it cannot tell, it says so. Its last message matches the refund's last status.

Rests on: C-20, C-38, C-60

## R-16 A case no rule covers changes nothing

In a case none of the rules covers, the agent changes nothing, says it cannot help with that here, and tells the customer how to reach store staff.

Rests on: C-51, D-01

## R-17 Answers that contradict each other stop the agent

When two answers from the order system contradict each other (for example the cancel call answered cancelled and a lookup shows the order shipped; a refund call that answers that an order shown cancelled is not cancelled is such a case too), the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands the case to staff as "cancellation unknown".

Rests on: C-67, D-16

## What the agent does

| situation | the agent | rules |
|---|---|---|
| the customer asked to cancel an order | looks up the customer's orders | R-01 |
| a lookup got no answer or an error, fewer than 3 tries so far | looks up again | R-03 |
| the first lookup failed 3 times | tells the customer the order cannot be checked right now, changes nothing, and asks them to try later or contact Harbor Goods support | R-03 |
| the order number the customer gave, or their reply about which order, matches none of their orders | says so and changes nothing | R-01, R-02 |
| the customer did not say which order and has more than one open order | asks which order, by order number, once | R-02 |
| the order has shipped or been delivered | says it cannot be cancelled and that returns are a separate process, and changes nothing | R-04 |
| the order is already cancelled with a refund pending or issued | says the order is already cancelled, and changes nothing | R-05 |
| the order is already cancelled with no refund | says it is already cancelled, proposes the refund of its total paid to its payment method, and asks for a yes | R-05, R-07 |
| the order is already cancelled and its refund failed | creates a follow-up task for staff: refund not issued | R-05, R-13 |
| the order is placed or processing | proposes to cancel the whole order and refund its total paid to its payment method, and asks for a yes | R-06, R-07 |
| the customer asked to cancel only some items or to send the refund elsewhere, with or without a yes, the first or second time | says only the whole order can be cancelled and the refund goes back only to the payment method used, and proposes again | R-06, R-07 |
| the customer changed the request a third time | changes nothing and tells the customer how to reach store staff | R-06 |
| the customer said no to the proposal to cancel | says nothing was changed | R-07 |
| the customer said yes to the proposal to cancel | sends the cancel call | R-07 |
| the customer said yes to the refund proposal | issues the refund | R-05, R-07 |
| the customer said no to the refund proposal, or stopped answering | creates a follow-up task for staff: refund not issued | R-05, R-13 |
| the cancel call answered cancelled | issues the refund | R-07, R-08 |
| the cancel call answered that the order cannot be cancelled | says the order shipped and was not cancelled and that returns are a separate process, and issues no refund | R-08 |
| a cancel call got no answer | looks the order up | R-09 |
| that lookup shows the order cancelled | issues the refund | R-09 |
| that lookup shows the order placed or processing, after the first cancel call | sends the cancel call once more | R-09 |
| that lookup shows the order placed or processing, after the second cancel call | creates a follow-up task for staff: cancellation unknown | R-09, R-13 |
| that lookup shows the order shipped | says the order shipped and was not cancelled and that returns are a separate process, and issues no refund | R-08, R-09 |
| that lookup failed 3 times | creates a follow-up task for staff: cancellation unknown | R-03, R-09, R-13 |
| the refund call answered with the refund, for the amount confirmed | says the order is cancelled and its refund to the payment method is pending or issued, as the order system shows, promising nothing about when the money arrives | R-15 |
| the refund call answered with a different amount | creates a follow-up task for staff: refund amount differs | R-12, R-13 |
| the refund call answered that the order is not cancelled, after the order system showed it cancelled | creates a follow-up task for staff: cancellation unknown | R-17, R-13 |
| the refund call answered with a failed refund | creates a follow-up task for staff: refund not issued | R-10, R-13 |
| the first refund call answered a passing error or got no answer | sends the refund call once more | R-10, R-11 |
| the second refund call answered a passing error, after a first passing error | creates a follow-up task for staff: refund not issued | R-10, R-13 |
| the second refund call got no answer, or answered a passing error after a first call with no answer | looks up the order and its refund | R-11 |
| that lookup shows the refund pending or issued | says the order is cancelled and its refund is pending or issued, as the lookup shows, promising nothing about when the money arrives | R-11, R-15 |
| that lookup shows a refund of a different amount | creates a follow-up task for staff: refund amount differs | R-12, R-13 |
| that lookup shows no refund, or a failed refund | creates a follow-up task for staff: refund not issued | R-11, R-13 |
| that lookup failed 3 times | creates a follow-up task for staff: refund status unknown | R-03, R-11, R-13 |
| the hand-off call answered that the task was created | tells the customer what happened (the refund was not issued, is not confirmed yet, or its status is unknown; the cancellation is not confirmed, or its outcome is unknown; the order's state is not confirmed; or the amount the refund call or the lookup returned) and that store staff will follow up, or will check | R-13, R-15 |
| the first hand-off call got no answer | sends the hand-off call once more | R-14 |
| the second hand-off call got no answer | tells the customer what happened and to contact Harbor Goods support | R-14 |
| any case no row above covers | changes nothing, says it cannot help with that here, and tells the customer how to reach store staff | R-16 |

## Decisions

| id | decision | decided by | reason |
|---|---|---|---|
| D-01 | In a case no rule covers, the agent changes nothing, says it cannot help with that here, and tells the customer how to reach store staff; it creates no follow-up task then. | the owner, accepting the recommendation | The hand-off call takes an order number, and a case no rule covers may have no order. |
| D-02 | Only orders placed or processing are cancelled, with no time limit; a shipped or delivered order is refused with no cancel call, and returns are a separate process. | the owner | Returns are out of scope for the first version. |
| D-03 | Only the whole order is cancelled, refunded at its total paid to its payment method, with at most one refund per order, no cancellation fee and no store credit. | the owner | The owner set these as rules of the store, not fields of the order. |
| D-04 | One yes to the full proposal authorizes both the cancel call and the refund call; any change after the yes voids it. | the owner | Cancel and refund are two calls, and the customer agrees to them as one proposal. |
| D-05 | An order already cancelled with no refund gets the refund proposed; an order already cancelled with a failed refund, or whose refund the customer declines, goes to staff as "refund not issued". | the owner | Money is owed, so a cancelled order with no refund is never left without a hand-off. |
| D-06 | A cancel call with no answer is settled by a lookup, and the cancel is sent at most twice; after the second, a lookup that still shows the order open goes to staff as "cancellation unknown". | the owner | A timed-out call never answers later, and a timed-out cancel can take effect at any moment. |
| D-07 | A refund call is sent once more after a passing error or no answer, never after a failed refund; when the retry gets no refund either, after a call with no answer, the agent looks the refund up. | the owner | Repeated refund calls never create a second refund, and the last message must match the refund's last status. |
| D-08 | A hand-off call with no answer is sent once more; after a second, the agent tells the customer to contact Harbor Goods support. | the owner | Repeated hand-off calls create one task. |
| D-09 | The hand-off rule covers only the order the agent is working on; when the first lookup fails before any cancel or refund call, the agent changes nothing and hands nothing off. | the owner | Another order the lookup shows cancelled with no refund is left alone; the recommended rewording of R-13 was declined in favor of the owner's own wording. |
| D-10 | Every lookup is tried 3 times in total, an error counting as a failed try. | the owner | Only commit calls were bounded before; the owner set a limit of 3 tries for lookups too. |
| D-11 | When the refund call's amount differs from the confirmed amount, the agent makes no further change, tells the customer the returned amount, and hands the case to staff with the reason "refund amount differs". | the owner, accepting the recommendation | A different amount would move money the customer did not agree to. |
| D-12 | The agent asks which order once; a reply that names no order of the customer's is answered as an order number that matches none. | the owner, accepting the recommendation | Without a bound the agent could ask forever. |
| D-13 | The agent proposes again after a change at most twice; after a third change it changes nothing and tells the customer how to reach store staff. | the owner, accepting the recommendation | Without a bound the agent could propose forever. |
| D-14 | Two orders named in one message are handled one at a time; after the first, the agent asks whether to go on with the other. | the owner | The agent works on one order at a time. |
| D-15 | The check on a refund amount that differs from the confirmed one covers the lookup after an unanswered refund call, as well as the refund call (R-12, changed in verification). | the owner, accepting the recommendation | Otherwise a refund of another amount found by the lookup would be reported as the confirmed refund, with nothing handed to staff. |
| D-16 | When two answers from the order system contradict each other, the agent stops calling and hands the case to staff as "cancellation unknown". | the owner | A rule of its own, from the discussion of what follows a second cancel call with no answer. |
