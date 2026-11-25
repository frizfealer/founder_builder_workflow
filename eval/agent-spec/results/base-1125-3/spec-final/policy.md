# Policy

The chart is in [chart.mmd](chart.mmd). Below it, every step each arrow stands for. Each break below is a rule that fails in some reachable state, shown as its shortest path.

## Chart steps

| arrow | from | to | step |
|---|---|---|---|
| A1 | Start | Customer opens the chat | The order is placed or processing |
|  |  |  | The order has shipped or been delivered |
|  |  |  | The order is cancelled with a refund pending or issued |
|  |  |  | The order is cancelled with no refund |
|  |  |  | The order is cancelled with a failed refund |
| A2 | Customer opens the chat | Looking up the order | customer asks to cancel the order |
|  |  |  | customer asks to cancel only some items of the order |
|  |  |  | customer asks to cancel an order number that matches none of their orders |
|  |  |  | customer with two open orders asks to cancel, naming neither |
|  |  |  | customer with no open order and more than one other order asks to cancel, naming none |
| A3 | Refunding | Cancelled and refunded, customer told | agent tells the customer: the order is cancelled, and the refund of its amount to its payment method is pending or issued |
| A4 | Refunding | Handing to staff | agent hands off: the refund differs from what the customer said yes to |
|  |  |  | agent hands off: the refund was not issued |
|  |  |  | agent hands off: the order's state is not confirmed |
|  |  |  | agent hands off: the refund is not confirmed yet |
|  |  |  | agent hands off: the refund's status is not known |
| A5 | Looking up the order | Proposal waiting for yes | agent proposes the cancel and the refund, and asks for a yes |
| A6 | Looking up the order | Told only whole orders | agent tells the customer: only the whole order can be cancelled |
| A7 | Looking up the order | Nothing changed, customer told | agent tells the customer: no order of yours has that number; nothing was changed |
|  |  |  | agent tells the customer: the order has shipped, so it cannot be cancelled; returns are a separate process |
|  |  |  | agent tells the customer: the order is already cancelled, and its refund is pending or issued |
|  |  |  | agent tells the customer: the order cannot be checked right now; nothing was changed; please try later or contact Harbor Goods support |
| A8 | Looking up the order | Asked which order | agent asks which order, by order number |
| A9 | Looking up the order | Refund proposal waiting for yes | agent says the order is already cancelled and proposes the refund |
| A10 | Looking up the order | Handing to staff | agent hands off: the refund was not issued |
| A11 | Proposal waiting for yes | Customer left | customer stops answering |
| A12 | Proposal waiting for yes | Nothing changed, customer told | agent tells the customer: nothing was changed |
| A13 | Proposal waiting for yes | Cancelling | customer says yes |
| A14 | Told only whole orders | Customer left | customer stops answering |
| A15 | Told only whole orders | Looking up the order | customer asks to cancel the whole order |
| A16 | Asked which order | Customer left | customer stops answering |
| A17 | Asked which order | Looking up the order | customer names the order |
| A18 | Refund proposal waiting for yes | Refunding | customer says yes to the refund |
| A19 | Refund proposal waiting for yes | Handing to staff | agent hands off: no refund was issued |
| A20 | Handing to staff | Handed to staff, customer told | agent tells the customer: the order is already cancelled, and its refund was not issued; store staff will follow up |
|  |  |  | agent tells the customer: no refund was issued; store staff will follow up |
|  |  |  | agent tells the customer: the order is cancelled, and the refund carries this amount and payment method; store staff will follow up |
|  |  |  | agent tells the customer: the order is cancelled, but the refund was not issued; store staff will follow up |
|  |  |  | agent tells the customer: the order's state is not confirmed; store staff will follow up |
|  |  |  | agent tells the customer: the order is cancelled, but the refund is not confirmed yet; store staff will follow up |
|  |  |  | agent tells the customer: it is not known whether the order was cancelled; no refund was issued; store staff will follow up |
|  |  |  | agent tells the customer: the cancellation is not confirmed; store staff will check |
|  |  |  | agent tells the customer: the order is cancelled, and the refund's status is not known; store staff will follow up |
| A21 | Handing to staff | Customer sent to Harbor Goods support | agent tells the customer: the order is already cancelled, and its refund was not issued; it could not reach store staff; please contact Harbor Goods support |
|  |  |  | agent tells the customer: no refund was issued; it could not reach store staff; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the order is cancelled, and the refund carries this amount and payment method; it could not reach store staff; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the order is cancelled, but the refund was not issued; it could not reach store staff; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the order's state is not confirmed; it could not reach store staff; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the order is cancelled, but the refund is not confirmed yet; it could not reach store staff; please contact Harbor Goods support |
|  |  |  | agent tells the customer: it is not known whether the order was cancelled; no refund was issued; it could not reach store staff; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the cancellation is not confirmed; it could not reach store staff; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the order is cancelled, and the refund's status is not known; it could not reach store staff; please contact Harbor Goods support |
| A22 | Cancelling | Refunding | agent sends the refund call |
| A23 | Cancelling | Nothing changed, customer told | agent tells the customer: the order shipped and was not cancelled, and that is final |
| A24 | Cancelling | Handing to staff | agent hands off: it is not known whether the order was cancelled |
|  |  |  | agent hands off: the cancellation is not confirmed |

## Breaks

None.
