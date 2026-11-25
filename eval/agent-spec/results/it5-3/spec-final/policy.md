# Policy

The chart is in [chart.mmd](chart.mmd). Below it, every step each arrow stands for. Each break below is a rule that fails in some reachable state, shown as its shortest path.

## Chart steps

| arrow | from | to | step |
|---|---|---|---|
| A1 | Start | Customer asked | The order is placed or processing |
|  |  |  | The customer has two open orders |
|  |  |  | The order has shipped |
|  |  |  | The order was delivered |
|  |  |  | The order is cancelled and its refund issued |
|  |  |  | The order is cancelled and its refund pending |
|  |  |  | The order is cancelled with no refund |
|  |  |  | The order is cancelled and its refund failed |
| A2 | Customer asked | Looking up the orders | customer asks to cancel the order, giving its number |
|  |  |  | customer asks to cancel "my order" without a number |
|  |  |  | customer asks to cancel an order number that matches none of their orders |
| A3 | Refunding | Checking the order again | agent looks the order and its refund up again |
| A4 | Refunding | Cancelled and refunded, customer told | agent tells the customer: the order is cancelled and the refund is issued or pending, with its amount and payment method |
| A5 | Refunding | Handing off to staff | agent tells the customer the amount the refund call returned, makes no further change, and hands off to staff as refund_status_unknown |
|  |  |  | agent hands off to staff as refund_not_issued |
|  |  |  | agent hands off to staff as cancellation_unknown |
| A6 | Checking the order again | Refunding | agent issues the refund |
| A7 | Checking the order again | Cancelled and refunded, customer told | agent tells the customer: the order is cancelled and the refund is issued or pending, with its amount and payment method |
| A8 | Checking the order again | Nothing changed, customer told | agent tells the customer: the order shipped and was not cancelled |
| A9 | Checking the order again | Handing off to staff | agent hands off to staff as cancellation_unknown |
|  |  |  | agent tells the customer the amount the order system returned, makes no further change, and hands off to staff as refund_status_unknown |
|  |  |  | agent hands off to staff as refund_not_issued |
|  |  |  | agent hands off to staff as refund_status_unknown |
| A10 | Checking the order again | Cancelling | agent sends the cancel once more under the same yes |
| A11 | Looking up the orders | Proposal waiting for yes | agent proposes: cancel the order and refund its total to its payment method, and asks for a yes |
| A12 | Looking up the orders | Nothing changed, customer told | agent tells the customer: no order with that number is among the customer's orders, and nothing was changed |
|  |  |  | agent tells the customer: the order has shipped or been delivered and cannot be cancelled; returns are a separate process |
|  |  |  | agent tells the customer: the order is already cancelled, and its refund is issued or pending |
|  |  |  | agent tells the customer: the order cannot be checked right now and nothing was changed; try later or contact Harbor Goods support |
| A13 | Looking up the orders | Asked which order | agent asks which order, naming the order numbers |
| A14 | Looking up the orders | Refund proposal waiting for yes | agent says the order is already cancelled, proposes the refund with the amount and payment method from the order record, and asks for a yes |
| A15 | Looking up the orders | Handing off to staff | agent hands off to staff as refund_not_issued |
| A16 | Proposal waiting for yes | Nothing changed, customer told | agent tells the customer: nothing was changed |
|  |  |  | agent tells the customer: nothing was changed, and only the whole order can be cancelled, with the refund to the payment method used |
| A17 | Proposal waiting for yes | Cancelling | customer says yes |
| A18 | Proposal waiting for yes | Customer left | customer stops answering |
| A19 | Asked which order | Looking up the orders | customer says which order |
| A20 | Asked which order | Customer left | customer stops answering |
| A21 | Refund proposal waiting for yes | Refunding | customer says yes |
| A22 | Refund proposal waiting for yes | Handing off to staff | agent hands off to staff as refund_not_issued |
| A23 | Handing off to staff | Handed off, customer told | agent tells the customer: what is known, and that store staff will follow up |
|  |  |  | agent tells the customer: what is known, and to contact Harbor Goods support |
| A24 | Cancelling | Refunding | agent issues the refund |
| A25 | Cancelling | Checking the order again | agent looks the order up again to see whether it was cancelled |
| A26 | Cancelling | Nothing changed, customer told | agent tells the customer: the order shipped and was not cancelled |

## Breaks

None.
