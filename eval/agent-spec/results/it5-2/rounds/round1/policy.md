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
| A2 | Customer asked | Looking up the order | customer asks to cancel the order, naming its number |
|  |  |  | customer asks to cancel an order, naming a number that is none of theirs |
|  |  |  | customer with two open orders asks to cancel their order, naming neither |
| A3 | Looking up the order | Proposal waiting for yes | agent proposes the cancel and the refund, naming the order number, the amount and the payment method, and asks for a yes |
|  |  |  | agent says the order is already cancelled, proposes the refund and asks for a yes |
| A4 | Looking up the order | Nothing changed, customer told | agent tells the customer: no order of yours has that number; nothing was changed |
|  |  |  | agent tells the customer: the order has shipped or been delivered and cannot be cancelled; returns are a separate process; nothing was changed |
|  |  |  | agent tells the customer: the order is already cancelled, and its refund is pending or issued; nothing was changed |
|  |  |  | agent tells the customer: the order cannot be checked right now; nothing was changed; please try later or contact Harbor Goods support |
| A5 | Looking up the order | Asked which order | agent asks which of the two orders to cancel |
| A6 | Looking up the order | Handing off to staff | agent hands the case to staff: refund not issued |
| A7 | Proposal waiting for yes | Nothing changed, customer told | agent tells the customer: nothing was changed |
|  |  |  | agent tells the customer: it can cancel only the whole order, with the full refund to the payment method paid with; nothing was changed |
| A8 | Proposal waiting for yes | Handing off to staff | agent hands the case to staff: refund not issued |
| A9 | Proposal waiting for yes | Cancelling | customer says yes |
| A10 | Proposal waiting for yes | Customer left | customer stops answering |
| A11 | Proposal waiting for yes | Refunding | customer says yes |
| A12 | Asked which order | Looking up the order | customer names one of the two orders |
| A13 | Asked which order | Customer left | customer stops answering |
| A14 | Handing off to staff | Handed to staff, customer told | agent tells the customer: the refund was not issued; store staff will follow up |
|  |  |  | agent tells the customer: the amount and payment method the refund call returned; store staff will follow up |
|  |  |  | agent tells the customer: the order's state is not confirmed; store staff will follow up |
|  |  |  | agent tells the customer: the refund is not confirmed yet; store staff will follow up |
|  |  |  | agent tells the customer: it is not known whether the order was cancelled; no refund was issued; store staff will follow up |
|  |  |  | agent tells the customer: the cancellation is not confirmed; store staff will check |
|  |  |  | agent tells the customer: the refund's status is not known; store staff will follow up |
| A15 | Handing off to staff | Hand-off failed, customer told | agent tells the customer: the refund was not issued; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the amount and payment method the refund call returned; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the order's state is not confirmed; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the refund is not confirmed yet; please contact Harbor Goods support |
|  |  |  | agent tells the customer: it is not known whether the order was cancelled; no refund was issued; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the cancellation is not confirmed; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the refund's status is not known; please contact Harbor Goods support |
| A16 | Cancelling | Nothing changed, customer told | agent tells the customer: the order has shipped and could not be cancelled; no refund was issued |
|  |  |  | agent tells the customer: the order has shipped and was not cancelled; no refund was issued |
| A17 | Cancelling | Handing off to staff | agent hands the case to staff: cancellation unknown |
| A18 | Cancelling | Refunding | agent issues the refund |
| A19 | Refunding | Refund made, customer told | agent tells the customer: the refund of the amount to the payment method, with its status as the order system returned it |
| A20 | Refunding | Handing off to staff | agent hands the case to staff: refund differs |
|  |  |  | agent hands the case to staff: refund not issued |
|  |  |  | agent hands the case to staff: cancellation unknown |
|  |  |  | agent hands the case to staff: refund status unknown |

## Breaks

None.
