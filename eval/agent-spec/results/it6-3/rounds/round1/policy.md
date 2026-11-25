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
| A3 | Refunding | Cancelled and refunded, customer told | agent tells the customer: the order is cancelled, with the refund's amount, payment method and status |
| A4 | Refunding | Handing off to staff | agent tells the customer the amount the refund call returned, and hands off as refund_status_unknown |
|  |  |  | agent hands off as refund_not_issued |
|  |  |  | agent tells the customer the amount the lookup shows, and hands off as refund_status_unknown |
|  |  |  | agent hands off as refund_status_unknown |
| A5 | Looking up the order | Sent to Harbor Goods support | agent tells the customer: the order cannot be checked right now; try later or contact Harbor Goods support |
| A6 | Looking up the order | Proposal waiting for yes | agent proposes cancelling the whole order with its full refund, and asks for a yes |
|  |  |  | agent says only the whole order can be cancelled, and proposes cancelling the whole order with its full refund, and asks for a yes |
|  |  |  | agent says the refund goes back only to the payment method the order was paid with, and proposes cancelling the whole order with its full refund, and asks for a yes |
|  |  |  | agent says the order is already cancelled, and proposes the refund |
| A7 | Looking up the order | Nothing changed, customer told | agent tells the customer: no order of theirs has that number; nothing was changed |
|  |  |  | agent tells the customer: the order is already cancelled, with its refund's status |
| A8 | Looking up the order | Shipped, not cancelled, customer told | agent tells the customer: the order has shipped and cannot be cancelled here; returns are a separate process |
| A9 | Looking up the order | Handing off to staff | agent hands off as refund_not_issued |
| A10 | Proposal waiting for yes | Customer answered | customer stops answering the refund proposal |
| A11 | Proposal waiting for yes | Customer answered | customer says no |
| A12 | Proposal waiting for yes | Customer answered | customer says yes |
| A13 | Proposal waiting for yes | Customer left | customer stops answering the cancel proposal |
| A14 | Handing off to staff | Handed off, customer told | agent tells the customer: the refund is not confirmed yet; store staff will follow up |
|  |  |  | agent ends the conversation, the case with store staff |
|  |  |  | agent tells the customer: the cancellation is not confirmed and store staff will check |
|  |  |  | agent tells the customer: the refund status is unknown |
| A15 | Handing off to staff | Sent to Harbor Goods support | agent tells the customer: contact Harbor Goods support |
| A16 | Customer answered | Refunding | agent sends the refund call |
| A17 | Customer answered | Nothing changed, customer told | agent tells the customer: nothing was changed |
| A18 | Customer answered | Handing off to staff | agent hands off as refund_not_issued |
| A19 | Customer answered | Cancelling | agent sends the cancel call |
| A20 | Cancelling | Refunding | agent sends the refund call |
| A21 | Cancelling | Shipped, not cancelled, customer told | agent tells the customer: the order shipped and was not cancelled |
| A22 | Cancelling | Handing off to staff | agent hands off as cancellation_unknown |

## Breaks

None.
