# Policy

The chart is in [chart.mmd](chart.mmd). Below it, every step each arrow stands for. Each break below is a rule that fails in some reachable state, shown as its shortest path.

## Chart steps

| arrow | from | to | step |
|---|---|---|---|
| A1 | Start | Customer asked | The order is placed or processing |
|  |  |  | The order has shipped or been delivered |
|  |  |  | The order is cancelled with a refund pending or issued |
|  |  |  | The order is cancelled with a refund of another amount or payment method |
|  |  |  | The order is cancelled with no refund |
|  |  |  | The order is cancelled with a failed refund |
|  |  |  | The order number is none of the customer's orders |
| A2 | Customer asked | Looking up the order | customer asks to cancel an order and gives its number |
|  |  |  | customer with two open orders asks to cancel my order without a number |
| A3 | Customer asked | Nothing changed, customer told | agent tells the customer: it cannot help with that here; please contact Harbor Goods support |
| A4 | Customer asked | Asked which order | agent asks which order to handle first |
| A5 | Refunding | Cancelled and refunded, customer told | agent tells the customer: the order is cancelled and the refund, with its amount and payment method, is pending or issued; nothing is promised about when the money arrives |
| A6 | Refunding | Handing off to staff | agent hands off as cancellation_unknown |
|  |  |  | agent hands off as refund_not_issued |
|  |  |  | agent hands off as refund_status_unknown |
| A7 | Looking up the order | Nothing changed, customer told | agent tells the customer: it cannot cancel the order; returns are a separate process |
|  |  |  | agent tells the customer: the order is already cancelled, with its refund's status, amount and payment method |
|  |  |  | agent tells the customer: no order of yours has that number; nothing was changed |
|  |  |  | agent tells the customer: the order cannot be checked right now; please try later or contact Harbor Goods support |
| A8 | Looking up the order | Asked which order | agent asks which order to cancel |
| A9 | Looking up the order | Cancel proposal waiting for yes | agent proposes to cancel the order and refund the total paid, and asks for a yes |
| A10 | Looking up the order | Refund proposal waiting for yes | agent says the order is already cancelled and proposes the refund |
| A11 | Looking up the order | Handing off to staff | agent hands off as refund_not_issued |
| A12 | Asked which order | Looking up the order | customer names one order |
| A13 | Asked which order | Customer left | customer stops answering |
| A14 | Cancel proposal waiting for yes | Nothing changed, customer told | agent tells the customer: nothing was changed |
| A15 | Cancel proposal waiting for yes | Customer left | customer stops answering |
| A16 | Cancel proposal waiting for yes | Cancelling | agent cancels the order |
| A17 | Refund proposal waiting for yes | Refunding | agent issues the refund |
| A18 | Refund proposal waiting for yes | Handing off to staff | agent hands off as refund_not_issued |
| A19 | Handing off to staff | Handed to staff, customer told | agent tells the customer: the order is already cancelled and its refund was not issued; store staff will follow up |
|  |  |  | agent tells the customer: no refund was issued; store staff will follow up |
|  |  |  | agent tells the customer: the amount and payment method the order system returned for the refund; the order's state is not confirmed; store staff will follow up |
|  |  |  | agent tells the customer: the order is cancelled and the refund was not issued; store staff will follow up |
|  |  |  | agent tells the customer: the order's state is not confirmed; store staff will follow up |
|  |  |  | agent tells the customer: the refund is not confirmed yet; store staff will follow up |
|  |  |  | agent tells the customer: the outcome of the cancellation is unknown, and no refund was issued; store staff will follow up |
|  |  |  | agent tells the customer: the cancellation is not confirmed; store staff will check |
|  |  |  | agent tells the customer: the refund's status is unknown; store staff will follow up |
| A20 | Handing off to staff | Told to contact support | agent tells the customer: the order is already cancelled and its refund was not issued; please contact Harbor Goods support |
|  |  |  | agent tells the customer: no refund was issued; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the amount and payment method the order system returned for the refund; the order's state is not confirmed; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the order is cancelled and the refund was not issued; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the order's state is not confirmed; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the refund is not confirmed yet; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the outcome of the cancellation is unknown, and no refund was issued; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the cancellation is not confirmed; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the refund's status is unknown; please contact Harbor Goods support |
| A21 | Cancelling | Refunding | agent issues the refund |
| A22 | Cancelling | Nothing changed, customer told | agent tells the customer: the order shipped and was not cancelled; no refund was issued |
| A23 | Cancelling | Handing off to staff | agent hands off as cancellation_unknown |

## Breaks

None.
