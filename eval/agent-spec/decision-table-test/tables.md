# Decision tables

## T-1 The customer asked to cancel: which of their orders do they mean

| condition | values |
|---|---|
| order numbers named | none, one, several |
| named order is theirs | yes, no |
| open orders they have | none, one, several |

| spec row | order numbers named | named order is theirs | open orders they have | the agent |
|---|---|---|---|---|
| the customer named an order number that is not among their orders | one | no | any | says none of their orders has that number; changes nothing |
| the customer said "cancel my order" and has more than one open order | none | any | several | asks which order to cancel |
| the customer said "cancel my order" and has no open order | none | any | none | asks which order they mean, then follows the row for that order's status |
| the customer names two orders in one message | several | any | any | says it works on one order at a time, asks which to cancel first, and goes on with that one |

Order numbers named: none means the customer said "cancel my order" without a number; one means a single order number; several means two or more orders in one message. Named order is theirs: whether the order number given is among the customer's orders, as the first lookup shows them; it is any when no number, or more than one, was named. Open orders they have: how many of the customer's orders are placed or processing. No spec row covers one order named that is theirs (that case goes on to T-2), or "cancel my order" with exactly one open order.

## T-2 The order the customer means is known: what the agent does with it

| condition | values |
|---|---|
| order status | open, shipped or delivered, cancelled |
| refund on the order | none, pending or issued, failed |
| the customer asked | the whole order, only some items, refund elsewhere |

| spec row | order status | refund on the order | the customer asked | the agent |
|---|---|---|---|---|
| the lookup shows the order shipped or delivered | shipped or delivered | any | any | says it cannot be cancelled and that returns are a separate process; changes nothing |
| the lookup shows the order cancelled, with a pending or issued refund | cancelled | pending or issued | any | says it is already cancelled and has a refund, with its amount, the payment method it went to and its status; changes nothing |
| the lookup shows the order cancelled, with no refund | cancelled | none | any | says it is already cancelled, proposes the refund of its total paid to its payment method, and asks for a yes |
| the lookup shows the order cancelled, with a failed refund | cancelled | failed | any | hands off as refund not issued |
| the order is open and the customer asked to cancel only some items | open | any | only some items | says only the whole order can be cancelled |
| the order is open and the customer asked for the refund to go elsewhere | open | any | refund elsewhere | says the refund can go only to the payment method the order was paid with |
| the order is open and the customer asked to cancel the whole order | open | any | the whole order | proposes to cancel it and refund its total paid to its payment method, and asks for a yes |

Order status and refund on the order are what the first lookup shows for the one order the customer means (after T-1, or at once when they named one order that is theirs). Open means placed or processing. The customer asked: the whole order, only some of its items, or the whole order with the refund sent somewhere other than its payment method. The customer asked is any for a shipped, delivered or cancelled order because R-05 puts the order's status first. Refund on the order is any where the spec row does not mention a refund.

## T-3 A proposal is waiting and the customer's reply changes it

| condition | values |
|---|---|
| the customer said yes | yes, no |
| what the reply changes | nothing, the order, something else |

| spec row | the customer said yes | what the reply changes | the agent |
|---|---|---|---|
| the customer said yes and changed the proposal | yes | the order | states the changed proposal and asks for a yes |
| the customer said yes and changed the proposal | yes | something else | states the changed proposal and asks for a yes |
| while the proposal waits, the customer names another open order without saying yes | no | the order | states the proposal for the order now named and asks for a yes |

The customer said yes: whether the reply holds a yes to the proposal. What the reply changes: nothing; the order, meaning the reply names another open order; or something else in the proposal. The spec row for a yes with a changed proposal does not say what changed, so it has one table row for each kind of change. A plain yes (nothing changed) and a no are spec rows that do not turn on which order is meant, so they are not here.

## T-4 One order is finished and the customer asks about an order

| condition | values |
|---|---|
| the order asked about | the finished one, another order |

| spec row | the order asked about | the agent |
|---|---|---|
| the customer asks about another order after one is finished | another order | starts again from the lookup |

The order asked about: the order the customer asks about once the agent has finished with one order in the conversation. No spec row covers the customer asking again about the finished order.
