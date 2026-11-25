# Policy

The chart is in [chart.mmd](chart.mmd). Below it, every step each arrow stands for. Each break below is a rule that fails in some reachable state, shown as its shortest path.

## Chart steps

| arrow | from | to | step |
|---|---|---|---|
| A1 | Start | Customer asked | The order is placed or processing |
|  |  |  | The order has shipped or been delivered |
|  |  |  | The order is cancelled with no refund |
|  |  |  | The order is cancelled with a refund pending or issued |
|  |  |  | The order is cancelled with a failed refund |
| A2 | Customer asked | Looking up the order | customer asks to cancel the order |
|  |  |  | customer asks to cancel only some items of the order |
|  |  |  | customer asks to cancel the order and have the refund sent elsewhere |
|  |  |  | customer names an order number that is not among their orders |
| A3 | Looking up the order | Sent to Harbor Goods support | agent tells the customer: the order cannot be checked right now; try later or contact Harbor Goods support |
| A4 | Looking up the order | Proposal waiting for yes | agent proposes cancelling the whole order with its full refund, and asks for a yes |
|  |  |  | agent says only the whole order can be cancelled, and proposes cancelling the whole order with its full refund, and asks for a yes |
|  |  |  | agent says the refund goes back only to the payment method the order was paid with, and proposes cancelling the whole order with its full refund, and asks for a yes |
|  |  |  | agent says the order is already cancelled, and proposes the refund |
| A5 | Looking up the order | Nothing changed, customer told | agent tells the customer: no order of theirs has that number; nothing was changed |
|  |  |  | agent tells the customer: the order is already cancelled, with its refund's status |
|  |  |  | agent tells the customer: nothing was changed |
| A6 | Looking up the order | Shipped, not cancelled, customer told | agent tells the customer: the order has shipped and cannot be cancelled here; returns are a separate process |
| A7 | Looking up the order | Handing off to staff | agent hands off as refund_not_issued |
| A8 | Looking up the order | Cancelling | agent sends the cancel call |
| A9 | Looking up the order | Refunding | agent sends the refund call |
| A10 | Proposal waiting for yes | Looking up the order | customer stops answering |
| A11 | Proposal waiting for yes | Looking up the order | customer says no |
| A12 | Proposal waiting for yes | Looking up the order | customer says yes |
| A13 | Proposal waiting for yes | Customer left | customer stops answering |
| A14 | Handing off to staff | Handed off, customer told | agent tells the customer: the refund is not confirmed yet; store staff will follow up |
|  |  |  | agent tells the customer: the refund amount needs a check; store staff will follow up |
|  |  |  | agent tells the customer: the cancellation is not confirmed; store staff will follow up |
|  |  |  | agent tells the customer: the refund status is unknown; store staff will follow up |
| A15 | Handing off to staff | Sent to Harbor Goods support | agent tells the customer: the refund is not confirmed yet; contact Harbor Goods support |
|  |  |  | agent tells the customer: the refund amount needs a check; contact Harbor Goods support |
|  |  |  | agent tells the customer: the cancellation is not confirmed; contact Harbor Goods support |
|  |  |  | agent tells the customer: the refund status is unknown; contact Harbor Goods support |
| A16 | Cancelling | Shipped, not cancelled, customer told | agent tells the customer: the order shipped and was not cancelled |
| A17 | Cancelling | Handing off to staff | agent hands off as cancellation_unknown |
| A18 | Cancelling | Refunding | agent sends the refund call |
| A19 | Refunding | Cancelled and refunded, customer told | agent tells the customer: the order is cancelled, with the refund's amount, payment method and status |
| A20 | Refunding | Handing off to staff | agent tells the customer the amount the refund call returned, and hands the case to staff |
|  |  |  | agent hands off as refund_not_issued |
|  |  |  | agent hands off as refund_status_unknown |

## Breaks

None.
