# Policy

The chart is in [chart.mmd](chart.mmd). Below it, every step each arrow stands for. Each break below is a rule that fails in some reachable state, shown as its shortest path.

## Chart steps

| arrow | from | to | step |
|---|---|---|---|
| A1 | Start | Customer asked | The order is placed or processing |
|  |  |  | The order has shipped or been delivered |
|  |  |  | The order is cancelled, with no refund |
|  |  |  | The order is cancelled, with a pending or issued refund |
|  |  |  | The order is cancelled, with a failed refund |
|  |  |  | The customer has no orders |
| A2 | Customer asked | Looking up the orders | customer asks to cancel an order, naming it |
|  |  |  | customer asks to cancel only some items of an order |
|  |  |  | customer asks to cancel an order and have the refund sent elsewhere |
|  |  |  | customer says "cancel my order" and has more than one open order |
|  |  |  | customer says "cancel my order", has exactly one open order and has other orders besides |
|  |  |  | customer says "cancel my order", has exactly one open order and no other orders |
|  |  |  | customer names an order number that is not among their orders |
|  |  |  | customer asks to cancel two orders in one message, naming both |
|  |  |  | customer says "cancel my order", has no open order and has two or more orders |
|  |  |  | customer says "cancel my order", has no open order and has exactly one order |
|  |  |  | customer says "cancel my order" and has no orders |
| A3 | Refunding | Refunded, customer told | agent tells the customer: the order is cancelled and refunded: the amount, the payment method it went to and the refund's status; nothing is promised about when the money arrives |
| A4 | Refunding | Handing to staff | agent creates a follow-up task for store staff: refund not issued |
|  |  |  | agent creates a follow-up task for store staff: refund status unknown |
| A5 | Handed to staff, customer told | Turned to the other order | agent looks the other order up |
| A6 | Handed to staff, customer told | Asked about the other order | agent asks the customer whether to go on with the other order |
| A7 | Asked about the other order | Turned to the other order | agent looks the other order up |
| A8 | Refunded, customer told | Asked about the other order | agent asks the customer whether to go on with the other order |
| A9 | Sent to Harbor Goods support | Turned to the other order | agent looks the other order up |
| A10 | Sent to Harbor Goods support | Asked about the other order | agent asks the customer whether to go on with the other order |
| A11 | Looking up the orders | Proposal waiting for yes | agent proposes to cancel the order and refund its total paid to its payment method, and asks for a yes |
|  |  |  | agent says the order is already cancelled, proposes the refund of its total paid to its payment method, and asks for a yes |
| A12 | Looking up the orders | Told what can be cancelled | agent tells the customer: only the whole order can be cancelled |
|  |  |  | agent tells the customer: the refund can go only to the payment method the order was paid with |
| A13 | Looking up the orders | Asked which order | agent asks which order to cancel |
|  |  |  | agent asks which order to handle first |
| A14 | Looking up the orders | Nothing changed, customer told | agent tells the customer: none of your orders has that number; nothing was changed |
|  |  |  | agent tells the customer: the order has shipped or been delivered, so it cannot be cancelled; returns are a separate process |
|  |  |  | agent tells the customer: the order is already cancelled and has a refund, with its amount, the payment method it went to and its status; nothing was changed |
|  |  |  | agent tells the customer: there are no orders on your account; nothing was changed |
|  |  |  | agent tells the customer: the order cannot be checked right now; nothing was changed; please try later or contact Harbor Goods support |
| A15 | Looking up the orders | Handing to staff | agent creates a follow-up task for store staff: refund not issued |
| A16 | Proposal waiting for yes | Refunding | customer says yes |
| A17 | Proposal waiting for yes | Turned to the other order | agent looks the other order up |
| A18 | Proposal waiting for yes | Nothing changed, customer told | agent tells the customer: nothing was cancelled or refunded |
| A19 | Proposal waiting for yes | Handing to staff | agent creates a follow-up task for store staff: refund not issued |
| A20 | Proposal waiting for yes | Cancelling | customer says yes |
| A21 | Proposal waiting for yes | Customer left | customer stops answering |
| A22 | Told what can be cancelled | Looking up the orders | customer asks to cancel the whole order, refunded to its payment method |
| A23 | Told what can be cancelled | Customer left | customer stops answering |
| A24 | Asked which order | Looking up the orders | customer names one of the open orders |
|  |  |  | customer names the order to handle first |
|  |  |  | customer names the order they mean |
| A25 | Asked which order | Customer left | customer stops answering |
| A26 | Nothing changed, customer told | Asked about the other order | agent asks the customer whether to go on with the other order |
| A27 | Handing to staff | Handed to staff, customer told | agent tells the customer: the order is already cancelled, but its refund failed; store staff will check |
|  |  |  | agent tells the customer: no refund was issued; store staff will follow up |
|  |  |  | agent tells the customer: the order is cancelled and a refund was made, but for an amount different from the one you confirmed: the amount the order system gave; store staff will check |
|  |  |  | agent tells the customer: the order is cancelled, but the refund was not issued; store staff will check |
|  |  |  | agent tells the customer: the order is cancelled, but the refund is not confirmed yet; store staff will check |
|  |  |  | agent tells the customer: it is not known whether the order was cancelled; no refund was made; store staff will check |
|  |  |  | agent tells the customer: the cancellation is not confirmed; store staff will check |
|  |  |  | agent tells the customer: the order is cancelled, but the refund's status is not known; store staff will check |
| A28 | Handing to staff | Sent to Harbor Goods support | agent tells the customer: the order is already cancelled, but its refund failed; please contact Harbor Goods support |
|  |  |  | agent tells the customer: no refund was issued; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the order is cancelled and a refund was made, but for an amount different from the one you confirmed: the amount the order system gave; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the order is cancelled, but the refund was not issued; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the order is cancelled, but the refund is not confirmed yet; please contact Harbor Goods support |
|  |  |  | agent tells the customer: it is not known whether the order was cancelled; no refund was made; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the cancellation is not confirmed; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the order is cancelled, but the refund's status is not known; please contact Harbor Goods support |
| A29 | Cancelling | Refunding | agent issues the refund |
| A30 | Cancelling | Nothing changed, customer told | agent tells the customer: the order has shipped and was not cancelled; no refund was made |
| A31 | Cancelling | Handing to staff | agent creates a follow-up task for store staff: cancellation unknown |

## Breaks

None.
