# Policy

The chart is in [chart.mmd](chart.mmd). Below it, every step each arrow stands for. Each break below is a rule that fails in some reachable state, shown as its shortest path.

## Chart steps

| arrow | from | to | step |
|---|---|---|---|
| A1 | Start | Customer asked | The order is placed or processing |
|  |  |  | The order has shipped or been delivered |
|  |  |  | The order is cancelled with a refund pending or issued |
|  |  |  | The order is cancelled with no refund |
|  |  |  | The order is cancelled and its refund failed |
| A2 | Customer asked | Looking up the order | customer asks about something other than cancelling an order |
| A3 | Customer asked | Looking up the order | customer asks to cancel the order, naming it |
|  |  |  | customer asks to cancel their order without saying which, and has more than one open order |
|  |  |  | customer names an order number that matches none of their orders |
| A4 | Refunding | Cancelled and refunded, customer told | agent tells the customer: the order is cancelled and the refund of its total paid to its payment method is pending or issued, as the order system shows; no promise about when the money arrives |
| A5 | Refunding | Handing off to staff | agent creates a follow-up task for staff: refund amount differs |
|  |  |  | agent creates a follow-up task for staff: refund not issued |
|  |  |  | agent creates a follow-up task for staff: cancellation unknown |
|  |  |  | agent creates a follow-up task for staff: refund status unknown |
| A6 | Looking up the order | Nothing changed, customer told | agent tells the customer: it cannot help with that here; here is how to reach store staff |
|  |  |  | agent tells the customer: no order of yours matches that order number; nothing was changed |
|  |  |  | agent tells the customer: the order has shipped or been delivered, so it cannot be cancelled; returns are a separate process; nothing was changed |
|  |  |  | agent tells the customer: the order is already cancelled; nothing was changed |
|  |  |  | agent tells the customer: nothing was changed |
|  |  |  | agent tells the customer: the order cannot be checked right now; nothing was changed; please try later or contact Harbor Goods support |
|  |  |  | agent tells the customer: nothing was changed; here is how to reach store staff |
| A7 | Looking up the order | Proposal waiting for yes | agent proposes to cancel the whole order and refund its total paid to its payment method, and asks for a yes |
|  |  |  | agent says only the whole order can be cancelled and the refund goes back only to the payment method used, and proposes again |
| A8 | Looking up the order | Asked which order | agent asks which order, by order number |
| A9 | Looking up the order | Refund proposal waiting for yes | agent says the order is already cancelled, proposes the refund of its total paid to its payment method, and asks for a yes |
| A10 | Looking up the order | Handing off to staff | agent creates a follow-up task for staff: refund not issued |
| A11 | Proposal waiting for yes | Looking up the order | customer says no |
| A12 | Proposal waiting for yes | Looking up the order | customer says yes and asks to cancel only some items or to send the refund elsewhere |
|  |  |  | customer asks to cancel only some items or to send the refund elsewhere |
| A13 | Proposal waiting for yes | Cancelling | customer says yes |
| A14 | Proposal waiting for yes | Customer left | customer stops answering |
| A15 | Asked which order | Looking up the order | customer names the order |
|  |  |  | customer names no order of theirs |
| A16 | Asked which order | Customer left | customer stops answering |
| A17 | Refund proposal waiting for yes | Refunding | customer says yes to the refund |
| A18 | Refund proposal waiting for yes | Looking up the order | customer says no to the refund |
|  |  |  | customer stops answering about the refund |
| A19 | Handing off to staff | Handed to staff, customer told | agent tells the customer: the refund was not issued; store staff will follow up |
|  |  |  | agent tells the customer: the refund shows an amount different from the one confirmed, which it states; nothing more was changed; store staff will follow up |
|  |  |  | agent tells the customer: the order's state is not confirmed; store staff will follow up |
|  |  |  | agent tells the customer: the refund is not confirmed yet; store staff will follow up |
|  |  |  | agent tells the customer: the outcome of the cancellation is unknown, and no refund was issued; store staff will follow up |
|  |  |  | agent tells the customer: the cancellation is not confirmed; store staff will check |
|  |  |  | agent tells the customer: the refund's status is unknown; store staff will follow up |
| A20 | Handing off to staff | Staff not reached, customer told | agent tells the customer: the refund was not issued; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the refund shows an amount different from the one confirmed, which it states; nothing more was changed; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the order's state is not confirmed; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the refund is not confirmed yet; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the outcome of the cancellation is unknown, and no refund was issued; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the cancellation is not confirmed; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the refund's status is unknown; please contact Harbor Goods support |
| A21 | Cancelling | Refunding | agent issues the refund |
| A22 | Cancelling | Nothing changed, customer told | agent tells the customer: the order shipped and was not cancelled; returns are a separate process; no refund was issued |
| A23 | Cancelling | Handing off to staff | agent creates a follow-up task for staff: cancellation unknown |

## Breaks

None.
