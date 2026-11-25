# Policy

The chart is in [chart.mmd](chart.mmd). Below it, every step each arrow stands for. Each break below is a rule that fails in some reachable state, shown as its shortest path.

## Chart steps

| arrow | from | to | step |
|---|---|---|---|
| A1 | Start | Customer asked | The order is placed or processing |
|  |  |  | The order has shipped or been delivered |
|  |  |  | The order is cancelled with a refund pending or issued |
|  |  |  | The order is cancelled with no refund |
|  |  |  | The order is cancelled with a refund that failed |
| A2 | Customer asked | Looking up the orders | customer asks to cancel the order, naming its number |
|  |  |  | customer with two open orders asks to cancel "my order" without saying which |
|  |  |  | customer names two of their orders in one message |
|  |  |  | customer gives an order number that is not among their orders |
|  |  |  | customer asks for something other than cancelling an order |
| A3 | Refunding | Cancelled and refunded, customer told | agent tells the customer: the order is cancelled and the refund is pending or issued, as its status says, with its amount and payment method |
| A4 | Refunding | Handing off to staff | agent hands the case to staff |
| A5 | Checking the order again | Refunding | agent sends the refund call |
| A6 | Checking the order again | Nothing changed, customer told | agent tells the customer: the order has shipped, so it cannot be cancelled here; returns are a separate process |
| A7 | Checking the order again | Handing off to staff | agent hands the case to staff |
| A8 | Checking the order again | Cancelling | agent sends the cancel call once more |
| A9 | Looking up the orders | Handed off, customer told | agent changes nothing, says it cannot help with that here, and hands off to staff |
| A10 | Looking up the orders | Proposal waiting for yes | agent proposes cancelling the whole order and refunding the total paid to the order's payment method |
| A11 | Looking up the orders | Asked which order | agent asks which order to cancel |
|  |  |  | agent asks which order to handle first |
| A12 | Looking up the orders | Nothing changed, customer told | agent tells the customer: no order with that number is among your orders; nothing was changed |
|  |  |  | agent tells the customer: the order has shipped, so it cannot be cancelled here; returns are a separate process |
|  |  |  | agent tells the customer: the order is already cancelled, and its refund is pending or issued |
|  |  |  | agent tells the customer: the order cannot be checked right now and nothing was changed; please try later or contact Harbor Goods support |
| A13 | Looking up the orders | Refund proposal waiting for yes | agent says the order is already cancelled and proposes the refund |
| A14 | Looking up the orders | Handing off to staff | agent hands the case to staff |
| A15 | Proposal waiting for yes | Customer left | customer stops answering |
| A16 | Proposal waiting for yes | Nothing changed, customer told | agent tells the customer: nothing was changed |
| A17 | Proposal waiting for yes | Cancelling | customer says yes |
| A18 | Asked which order | Customer left | customer stops answering |
| A19 | Asked which order | Looking up the orders | customer names the order |
| A20 | Refund proposal waiting for yes | Refunding | customer says yes |
| A21 | Refund proposal waiting for yes | Handing off to staff | agent hands the case to staff |
| A22 | Handing off to staff | Handed off, customer told | agent tells the customer: the refund was not issued; store staff will follow up |
|  |  |  | agent tells the customer: the refund was not issued; it could not reach store staff, so please contact Harbor Goods support |
|  |  |  | agent tells the customer: the refund call returned a different amount, which it states; store staff will follow up |
|  |  |  | agent tells the customer: the order's state is not confirmed; store staff will follow up |
|  |  |  | agent tells the customer: the refund call returned a different amount, which it states; it could not reach store staff, so please contact Harbor Goods support |
|  |  |  | agent tells the customer: the order's state is not confirmed; it could not reach store staff, so please contact Harbor Goods support |
|  |  |  | agent tells the customer: the refund is not confirmed yet; store staff will follow up |
|  |  |  | agent tells the customer: it is not known whether the order was cancelled, and no refund was issued; store staff will follow up |
|  |  |  | agent tells the customer: the cancellation is not confirmed; store staff will check |
|  |  |  | agent tells the customer: the refund is not confirmed yet; it could not reach store staff, so please contact Harbor Goods support |
|  |  |  | agent tells the customer: it is not known whether the order was cancelled, and no refund was issued; it could not reach store staff, so please contact Harbor Goods support |
|  |  |  | agent tells the customer: the cancellation is not confirmed; it could not reach store staff, so please contact Harbor Goods support |
|  |  |  | agent tells the customer: it is not known whether the refund was issued; store staff will follow up |
|  |  |  | agent tells the customer: it is not known whether the refund was issued; it could not reach store staff, so please contact Harbor Goods support |
| A23 | Cancelling | Refunding | agent sends the refund call |
| A24 | Cancelling | Checking the order again | agent looks up the order again |
| A25 | Cancelling | Nothing changed, customer told | agent tells the customer: the order has shipped, so it cannot be cancelled here; returns are a separate process |

## Breaks

None.
