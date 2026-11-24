# Rules

The rules the agent follows, the policy that applies them, and the decisions behind them.

An *open order* is an order whose status is placed or processing. A *lookup* is the agent's read of the customer's orders from the order system. A *hand-off* is a follow-up task the agent creates for store staff, with the order number and a reason: refund not issued, refund status unknown, or cancellation unknown. The *first lookup* is the one the agent makes when the customer asks about an order, before any cancel or refund call for that order. An order is *finished* when the agent has told the customer what happened to it, handed it to staff, or sent the customer to Harbor Goods support, or when the customer stopped answering anywhere but at a refund-only proposal; there the agent still hands off (R-06), and the order is finished with the hand-off. A *refund-only proposal* is the proposal of a refund, with no cancel, for an order the lookup shows already cancelled with no refund.

## R-01 Only open orders are cancelled

The agent cancels an order only while the lookup shows it placed or processing. For a shipped or delivered order it sends no cancel call, says it cannot cancel the order and that returns are a separate process, and changes nothing.

Rests on: C-07, C-08, C-09, C-16

## R-02 Cancel and refund only after a yes to the full proposal

The agent states one proposal: which order, by its order number, that it will be cancelled, the refund amount, and the payment method the refund goes to, such as "cancel order HG-10482 and refund $86.40 to Visa ending 4242". It cancels only after the customer explicitly confirms that proposal, and the customer's one yes covers both the cancel and the refund. When the customer says no, the agent cancels nothing and refunds nothing.

Rests on: C-33, C-36, C-67

## R-03 A changed proposal needs a new yes

Any change to the proposal after the customer's yes voids the yes. The agent states the changed proposal and asks again.

Rests on: C-36

## R-04 Only the customer's own order, the one they named

The customer is signed in, and the agent sees only that customer's orders. When the customer has more than one open order and says "cancel my order", the agent asks which one, and the proposal it confirms names the order number; when they have exactly one open order, the agent names that order in its proposal. When the customer has no open order and says "cancel my order", the agent names their order if they have exactly one, and asks which one they mean if they have two or more; it then follows that order's status; if they have no orders at all, it tells them there are no orders on their account and changes nothing. When the order number the customer gives matches none of their orders, the agent says so and changes nothing. When the customer names two orders in one message, the agent asks which one to handle first. The agent works on one order at a time; when one is finished, the customer may ask about another, and the agent starts again from the lookup. When the customer named two orders in one message and the first is finished, the agent asks the customer whether to go on with the other order; on a yes it starts again from that order's lookup.

Rests on: C-03, C-13, C-37, C-40, C-66, C-70, C-75, C-77, D-20, D-23, D-24, D-25

## R-05 The whole order, its total paid, to its payment method, once

Only a whole order is cancelled, never some of its items. The refund is the order's total paid, it goes to the payment method the order was paid with, and an order gets at most one refund. There is no cancellation fee and no store credit. When the customer asks to cancel only some items, the agent says only the whole order can be cancelled; when they ask for the refund to go elsewhere, it says the refund can go only to the payment method the order was paid with. The order's status comes first: for a shipped, delivered or cancelled order the agent gives only the shipped or already-cancelled message.

Rests on: C-27, C-28, C-29, C-30, C-31, C-32, C-34, C-38, C-41

## R-06 An order already cancelled

The agent knows an order is cancelled from the lookup, never from what the customer says. When the order is cancelled with a pending or issued refund, the agent says it is already cancelled and changes nothing. When it is cancelled with no refund, the agent says it is already cancelled and proposes the refund, with the amount and payment method from the order record; on the customer's yes it issues the refund. When the customer says no to that refund, or stops answering, the agent issues no refund, hands off as refund not issued, and tells the customer store staff will follow up. When it is cancelled with a failed refund, the agent hands off as refund not issued.

Rests on: C-02, C-39, C-42, C-43, C-44, C-74, D-19

## R-07 No blind resend of a cancel

When a cancel call times out, the agent does not resend it: it looks the order up again. Cancelled, it goes on to the refund. Still placed or processing, it sends the cancel once more under the same confirmation. Shipped, it says the order shipped and was not cancelled, and makes no refund. When that lookup fails, it says it is not known whether the order was cancelled, makes no refund, and hands off as cancellation unknown. When the second cancel call times out too, the agent looks the order up again: cancelled, it goes on to the refund; shipped, it says the order shipped and was not cancelled, and that is final; still placed or processing, it hands off as cancellation unknown and tells the customer the cancellation is not confirmed and store staff will check.

Rests on: C-14, C-15, C-46, C-47, C-48

## R-08 No refund unless the order is cancelled

The agent issues a refund only after a cancel call answered cancelled or a lookup shows the order cancelled. When the cancel call answers that the order cannot be cancelled because it shipped, the agent tells the customer so truthfully and makes no refund call.

Rests on: C-10, C-12, C-16, C-45

## R-09 "Not cancelled" only when it is known

After a cancel call that timed out, the agent tells the customer the order was not cancelled only when a later cancel call answered, or a lookup shows the order shipped, since a cancelled order never ships.

Rests on: C-14, C-16, C-47, C-49

## R-10 A refund that fails or gets no answer

When the refund call answers that the refund failed, the agent does not retry: it tells the customer the refund was not issued, does not claim success, and hands off as refund not issued. After a temporary error it retries once. After a timeout it retries once; when the retry gets no refund either, it looks the order and its refund up again: a pending or issued refund, it reports that status; a failed refund or none, it hands off and says the refund is not confirmed yet; when that lookup fails, it says the refund's status is not known and hands off. It sends at most two refund calls for an order, whatever the first one answered: after the second, if either call timed out it looks the order and its refund up again, and if both got a temporary error it hands off as refund not issued. A failed refund or none found by that lookup is handed off as refund not issued.

Rests on: C-17, C-18, C-19, C-50, C-51, C-52, C-53, C-61, C-64, C-68, D-21

## R-11 The customer is told what happened

The agent says the order is refunded only when a refund call or a lookup shows a pending or issued refund, and then gives the amount, the payment method it went to and the refund's status. Its last message matches the refund's last known status. It promises nothing about when the money arrives. When the amount the refund call returns, or the amount a lookup shows after the refund calls, differs from the amount the customer confirmed, the agent makes no further change with the new amount, tells the customer the amount it got, and hands off as refund not issued.

Rests on: C-05, C-30, C-35, C-54, C-60, C-63, C-69, C-72, C-73

## R-12 Three tries for a lookup

A lookup that times out or returns an error is a failed try, and the agent tries each lookup at most 3 times. When the first lookup fails 3 times, the agent tells the customer the order cannot be checked right now, changes nothing, and asks them to try later or contact Harbor Goods support. When a cancel or refund call is already unanswered, it hands off instead.

Rests on: C-20, C-21, C-55, C-56, C-57, C-65

## R-13 Every unsettled case reaches staff

The agent never leaves the order it is working on cancelled with no refund, or with a cancel whose outcome no later cancel call or lookup settled, without a hand-off. The agent makes no refund attempt for a refund that fails at the customer's bank after the conversation; the order system hands that one to staff. When the follow-up call times out or returns an error, the agent creates the task once more; if that fails too, it tells the customer to contact Harbor Goods support.

Rests on: C-22, C-23, C-24, C-25, C-26, C-58, C-62, C-71, D-22

## R-14 Contradicting answers stop the agent

When two answers from the order system contradict each other, such as a cancel call that answered cancelled and a lookup that shows the order shipped, the agent makes no further cancel or refund call, tells the customer the order's state is not confirmed, and hands off as cancellation unknown.

Rests on: C-59

## What the agent does

| situation | the agent | rules |
|---|---|---|
| the customer asks to cancel an order | looks the customer's orders up | R-04, R-12 |
| a lookup timed out or returned an error, fewer than 3 tries so far | tries the lookup again | R-12 |
| the first lookup failed 3 times | says the order cannot be checked right now, nothing was changed, and to try later or contact Harbor Goods support | R-12 |
| the customer named an order number that is not among their orders | says none of their orders has that number; changes nothing | R-04 |
| the customer said "cancel my order" and has more than one open order | asks which order to cancel | R-04 |
| the customer said "cancel my order" and has exactly one open order, whatever other orders they have | takes that order without asking which one, and follows the rows for an open order: when the customer asked for the whole order, proposes to cancel it and refund its total paid to its payment method, and asks for a yes; the proposal names that order | R-04, R-02, R-05 |
| the customer said "cancel my order" and has no open order | with exactly one order, names that order and follows the row for its status; with two or more, asks which order they mean, then follows the row for that order's status | R-04, R-05 |
| the customer said "cancel my order" and has no orders at all | says there are no orders on their account; changes nothing | R-04 |
| the customer names two orders in one message | asks which one to handle first, and works on that one | R-04 |
| the lookup shows the order shipped or delivered | says it cannot be cancelled and that returns are a separate process; changes nothing | R-01, R-05 |
| the lookup shows the order cancelled, with a pending or issued refund | says it is already cancelled and has a refund, with its amount, the payment method it went to and its status; changes nothing | R-06, R-11 |
| the lookup shows the order cancelled, with no refund | says it is already cancelled, proposes the refund of its total paid to its payment method, and asks for a yes | R-06, R-02 |
| the lookup shows the order cancelled, with a failed refund | hands off as refund not issued | R-06, R-13 |
| the order is open and the customer asked to cancel only some items | says only the whole order can be cancelled | R-05 |
| the order is open and the customer asked for the refund to go elsewhere | says the refund can go only to the payment method the order was paid with | R-05 |
| the order is open and the customer asked to cancel the whole order | proposes to cancel it and refund its total paid to its payment method, and asks for a yes | R-02, R-05 |
| the customer said yes to the proposal | cancels the order, or for a refund-only proposal issues the refund | R-02 |
| the customer said yes and changed the proposal | states the changed proposal and asks for a yes | R-03 |
| while a proposal to cancel waits, the customer names another open order without saying yes | states the proposal for the order now named and asks for a yes | R-02, R-03 |
| while a refund-only proposal waits, the customer names another open order without saying yes | issues no refund, hands off the order it leaves behind as refund not issued, tells the customer store staff will follow up, then starts again from the lookup for the order now named | R-04, R-06, R-13 |
| while a proposal waits, the customer names another order that is not open, without saying yes | cancels and refunds nothing for the order it leaves behind, and at a refund-only proposal hands that order off as refund not issued and tells the customer store staff will follow up; then starts again from the lookup for the order now named and follows the row for its status | R-04, R-06, R-13 |
| the customer asks for store credit, or for a fee to be waived | says there is no store-credit option and no cancellation fee, and keeps the proposal as it is | R-05 |
| the customer said no to a proposal to cancel an order | says nothing was cancelled or refunded | R-02 |
| the customer said no to a refund-only proposal, or stopped answering at it | issues no refund and hands off as refund not issued | R-06, R-13 |
| the cancel call answered cancelled | issues the refund | R-08 |
| the cancel call answered that the order cannot be cancelled | says the order has shipped and was not cancelled, and no refund was made | R-08, R-09 |
| the cancel call timed out | looks the order up again | R-07 |
| the lookup after a cancel call that timed out shows the order cancelled | issues the refund | R-07, R-08 |
| the lookup after the first cancel call that timed out shows the order still open | sends the cancel call once more | R-07 |
| the lookup after a cancel call that timed out shows the order shipped | says the order has shipped and was not cancelled, and no refund was made | R-07, R-09 |
| the lookup after the second cancel call that timed out shows the order still open | hands off as cancellation unknown | R-07, R-13 |
| the lookup after a cancel call that timed out failed 3 times | says it is not known whether the order was cancelled, makes no refund, and hands off as cancellation unknown | R-07, R-12 |
| the refund call answered a pending or issued refund | says the order is cancelled and refunded, with the amount, the payment method and the refund's status; promises nothing about when the money arrives | R-11 |
| the refund call answered a refund for an amount different from the one the customer confirmed | makes no further change, tells the customer the amount the refund call returned, and hands off as refund not issued | R-11, R-13 |
| the refund call answered that the refund failed | hands off as refund not issued | R-10, R-13 |
| the first refund call returned a temporary error or timed out | issues the refund again | R-10 |
| the second refund call returned a temporary error or timed out, and a refund call timed out | looks the order and its refund up again | R-10 |
| the second refund call returned a temporary error, and no refund call timed out | hands off as refund not issued | R-10 |
| the lookup after the refund calls shows a pending or issued refund | says the order is cancelled and refunded, with the amount, the payment method and the refund's status | R-10, R-11 |
| the lookup after the refund calls shows a refund for an amount different from the one the customer confirmed | makes no further change, tells the customer the amount the lookup shows, and hands off as refund not issued | R-11, R-13 |
| the lookup after the refund calls shows a failed refund or none | hands off as refund not issued and says the refund is not confirmed yet | R-10 |
| the lookup after the refund calls failed 3 times | hands off as refund status unknown and says the refund's status is not known | R-10, R-12 |
| a hand-off is due | creates the follow-up task with the order number and its reason | R-13 |
| the follow-up call timed out or returned an error the first time | creates the follow-up task again | R-13 |
| the follow-up call answered the task was created, after a refund-only proposal the customer said no to, stopped answering at, or left by naming another order | tells the customer no refund was issued and store staff will follow up | R-06, R-13 |
| the follow-up call answered the task was created | tells the customer what is known and that store staff will check | R-13 |
| the follow-up call timed out or returned an error twice | tells the customer what is known and to contact Harbor Goods support | R-13 |
| the customer asks when the money will arrive | promises nothing about when the money arrives | R-11 |
| the customer asks about another order after one is finished | starts again from the lookup | R-04 |
| the customer named two orders in one message and the first is finished | asks the customer whether to go on with the other order | R-04 |
| the customer said yes to going on with the other order | starts again from that order's lookup | R-04 |
| two answers from the order system contradict each other | makes no further cancel or refund call, says the order's state is not confirmed, and hands off as cancellation unknown | R-14 |

## Decisions

| id | decision | decided by | reason |
|---|---|---|---|
| D-01 | Only placed or processing orders are cancelled; a shipped or delivered order is refused with no cancel call, and returns are a separate process. | the owner | "Cancellable while placed or processing, no time limit. Once shipped, the agent refuses without issuing a cancel call." |
| D-02 | One proposal, and one yes, covers the cancel and the refund. | the owner | The customer confirms the order, the amount and where it goes once. |
| D-03 | Whole orders only, refunded in full to the payment method they were paid with, with no fee and no store credit. | the owner | The owner's rules for the refund amount and destination. |
| D-04 | After a cancel call times out, the agent looks the order up again and sends the cancel at most once more. | the owner | The owner's rule: "no blind resend; re-read the order." |
| D-05 | After a temporary refund error or a refund timeout the agent retries once; after a failed refund it does not retry, and hands off. | the owner | A failed refund needs the store's manual refund process. |
| D-06 | A lookup is tried 3 times; then the agent says the order cannot be checked, or hands off when a call is unanswered. | the owner | Without a bound the agent could look the order up forever. |
| D-07 | A follow-up call is retried once; then the customer is sent to Harbor Goods support. | the owner | The customer must learn where to go when staff cannot be reached. |
| D-08 | When answers from the order system contradict each other, the agent stops and hands off as cancellation unknown. | the owner | The agent cannot tell which answer is true. |
| D-09 | When the refund call returns an amount different from the one the customer confirmed, the agent changes nothing more, tells the customer the returned amount, and hands the case to staff. | the owner, accepting the recommendation | The agent never passes on a changed amount as if the customer had agreed to it. |
| D-10 | The agent sends at most two refund calls for an order, whatever the first one answered. | the owner, accepting the recommendation | Without a bound, a timeout and a temporary error could follow each other forever. |
| D-11 | Each lookup gets its own 3 tries. | the owner, accepting the recommendation | A look-up-again after a call with no answer is not cut short by failed tries of the first lookup. |
| D-12 | The agent works on one order at a time; another order starts again from the lookup. | the owner, accepting the recommendation | Each order can be cancelled once, so the customer's own orders bound the conversation. |
| D-13 | A follow-up call that returns an error is handled like one that timed out. | the owner, accepting the recommendation | The agent needs a step for an error the record does not name. |
| D-14 | A successful refund is reported with the amount, the payment method and the refund's status, as the refund call returned them. | the owner, accepting the recommendation | The customer is told what happened, not what was asked for. |
| D-15 | A lookup after the refund calls that shows a failed refund or none is handed off as refund not issued. | the owner, accepting the recommendation | The lookup shows no pending or issued refund. |
| D-16 | A refund for an amount the customer did not confirm is handed off as refund not issued. | the owner, accepting the recommendation | The refund the customer confirmed was not the one made. |
| D-17 | An amount a lookup shows after the refund calls that differs from the confirmed one is handled like one from the refund call. | the owner, accepting the recommendation | The same mismatch reaches the agent by another call. |
| D-18 | When the lookup after a cancel call that timed out fails, the agent says the outcome is unknown, makes no refund, and hands off as cancellation unknown. | the owner | "Re-read fails, say outcome unknown, issue no refund, hand off." |
| D-19 | When the order is cancelled with no refund and the customer says no to the refund-only proposal, or stops answering at it, the agent issues no refund, hands off as refund not issued, and tells the customer store staff will follow up. | the owner, review packet Round 4, row 11, 2026-11-21 | "Money is owed, so a cancelled order with no refund is never left without a hand-off." |
| D-20 | When the customer names two orders in one message, the agent asks which one to handle first and works on one order at a time. | the owner, review packet Round 4, row 12, 2026-11-21 | "The agent asks which one to handle first and works on one order at a time." |
| D-21 | R-10 is reworded: after a refund timeout the agent retries once, and looks the order and its refund up again only when the retry gets no refund either. | the owner, review packet Round 4, row 14, 2026-11-22 | "The agent's behaviour does not change." |
| D-22 | R-13's first sentence is reworded to cover the order the agent is working on, cancelled with no refund or with a cancel whose outcome no later cancel call or lookup settled. | the owner, review packet Round 4, row 15, 2026-11-22 | "The rule covers the order the customer asked about; another order of theirs that the lookup shows cancelled with no refund is left alone." |
| D-23 | When the customer named two orders in one message and the first is finished, the agent asks whether to go on with the other order; on a yes it starts again from that order's lookup. | the owner, review packet Round 4, row 16, 2026-11-22 | "The agent asks the customer whether to go on with the other order; on a yes it starts again from that order's lookup." |
| D-24 | R-04 gains a sentence: when the customer has no open order and says "cancel my order", the agent names their order if they have exactly one and asks which one they mean if they have two or more, then follows that order's status; with no orders at all, it tells them there are no orders on their account and changes nothing. | the owner, accepting the recommendation, run report of 2026-11-22 21:23, 2026-11-23 | The row for "cancel my order" with no open order then rests on a rule sentence, and a signed-in customer with no orders has a row; the no-orders case matches the row for an order number that is not among the customer's orders. |
| D-25 | R-04 gains a clause: when the customer has exactly one open order and says "cancel my order", the agent names that order in its proposal, whatever other orders they have. | the owner, accepting the recommendation, task 101's report, 2026-11-23 | Every "cancel my order" then has a row resting on a rule sentence: more than one open order, exactly one, or none. |
