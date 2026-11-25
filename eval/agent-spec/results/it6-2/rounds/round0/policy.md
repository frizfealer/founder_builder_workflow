# Policy

The chart is in [chart.mmd](chart.mmd). Below it, every step each arrow stands for. Each break below is a rule that fails in some reachable state, shown as its shortest path.

## Chart steps

| arrow | from | to | step |
|---|---|---|---|
| A1 | Start | Customer asked | The order is placed or processing |
|  |  |  | The order has shipped or been delivered |
|  |  |  | The order is cancelled, with a refund pending or issued |
|  |  |  | The order is cancelled, with no refund |
|  |  |  | The order is cancelled, with a failed refund |
| A2 | Customer asked | Looking up the orders | customer asks to cancel the order, naming it |
|  |  |  | customer asks to cancel an order number that is not among their orders |
|  |  |  | customer asks to cancel their order without naming it, and has two orders that can be cancelled |
| A3 | Looking up the orders | Proposal waiting for yes | agent proposes cancelling the whole order and refunding the total paid to the payment method used, and asks for a yes |
|  |  |  | agent says the order is already cancelled and proposes the refund of the total paid to the payment method used |
| A4 | Looking up the orders | Nothing changed, customer told | agent tells the customer: no order with that number is among your orders, and nothing was changed |
|  |  |  | agent tells the customer: the order has shipped or been delivered, so it cannot be cancelled; returns are a separate process |
|  |  |  | agent tells the customer: the order is already cancelled and its refund is pending or issued; nothing was changed |
|  |  |  | agent tells the customer: the order cannot be checked right now and nothing was changed; please try later or contact Harbor Goods support |
| A5 | Looking up the orders | Asked which order | agent asks which order to cancel, naming the order numbers |
| A6 | Looking up the orders | Handing to store staff | agent asks store staff to follow up (refund not issued) |
| A7 | Proposal waiting for yes | Nothing changed, customer told | agent tells the customer: nothing was changed |
| A8 | Proposal waiting for yes | Handing to store staff | agent asks store staff to follow up (refund not issued) |
| A9 | Proposal waiting for yes | Customer left | customer stops answering |
| A10 | Proposal waiting for yes | Cancelling | agent cancels the order |
| A11 | Proposal waiting for yes | Refunding | agent issues the refund |
| A12 | Asked which order | Looking up the orders | customer names the order |
| A13 | Asked which order | Customer left | customer stops answering |
| A14 | Handing to store staff | Handed to store staff, customer told | agent tells the customer: the order is already cancelled; the refund was not issued; store staff will follow up |
|  |  |  | agent tells the customer: no refund was issued; store staff will follow up |
|  |  |  | agent tells the customer: the order is already cancelled; the refund was not issued; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the amount of the refund the order system returned; store staff will follow up |
|  |  |  | agent tells the customer: the refund was not issued; store staff will follow up |
|  |  |  | agent tells the customer: the order's state is not confirmed; store staff will follow up |
|  |  |  | agent tells the customer: no refund was issued; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the amount of the refund the order system returned; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the refund was not issued; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the order's state is not confirmed; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the refund is not confirmed yet; store staff will follow up |
|  |  |  | agent tells the customer: the outcome of the cancellation is unknown, and no refund was issued; store staff will follow up |
|  |  |  | agent tells the customer: the cancellation is not confirmed, and store staff will check |
|  |  |  | agent tells the customer: the refund is not confirmed yet; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the outcome of the cancellation is unknown, and no refund was issued; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the cancellation is not confirmed, and store staff will check; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the refund's status is unknown; store staff will follow up |
|  |  |  | agent tells the customer: the refund's status is unknown; please contact Harbor Goods support |
| A15 | Cancelling | Nothing changed, customer told | agent tells the customer: the order shipped and was not cancelled, and no refund was issued |
| A16 | Cancelling | Handing to store staff | agent asks store staff to follow up (cancellation unknown) |
| A17 | Cancelling | Refunding | agent issues the refund |
| A18 | Refunding | Cancelled and refunded, customer told | agent tells the customer: the order is cancelled, and the refund of the total paid to the payment method used is pending or issued, with its amount; nothing is promised about when the money arrives |
| A19 | Refunding | Handing to store staff | agent asks store staff to follow up (refund not issued) |
|  |  |  | agent asks store staff to follow up (cancellation unknown) |
|  |  |  | agent asks store staff to follow up (refund status unknown) |

## Breaks

None.
