# Policy

The chart is in [chart.mmd](chart.mmd). Below it, every step each arrow stands for. Each break below is a rule that fails in some reachable state, shown as its shortest path.

## Chart steps

| arrow | from | to | step |
|---|---|---|---|
| A1 | Start | Customer asked | The order is placed or processing, and is the customer's only open order |
|  |  |  | The order is placed or processing, and the customer has a second open order |
|  |  |  | The order has shipped or been delivered |
|  |  |  | The order is cancelled, with its refund pending or issued |
|  |  |  | The order is cancelled, with no refund |
|  |  |  | The order is cancelled, with a failed refund |
|  |  |  | The order number matches none of the customer's orders |
| A2 | Customer asked | Looking up the order | customer asks to cancel the order by its number |
|  |  |  | customer asks to cancel their order without naming it |
| A3 | Refunding | Cancelled and refunded, customer told | agent tells the customer: the order is cancelled, and the refund of the amount and payment method returned is pending or issued |
| A4 | Refunding | Handing off to staff | agent hands off: refund_status_unknown, the refund differs from the proposal |
|  |  |  | agent hands off: refund_not_issued |
|  |  |  | agent hands off: refund_status_unknown |
| A5 | Looking up the order | Refunding | agent issues the refund |
| A6 | Looking up the order | Proposal waiting for a yes | agent proposes to cancel the order and refund its total to its payment method |
|  |  |  | agent says only the whole order can be cancelled, to the payment method used, and proposes again |
| A7 | Looking up the order | Asked which order | agent asks which order, naming each open order by its number |
| A8 | Looking up the order | Nothing cancelled, customer told | agent tells the customer: the order has shipped and cannot be cancelled; returns are a separate process |
|  |  |  | agent tells the customer: the order is already cancelled and its refund is pending or issued; nothing was changed |
|  |  |  | agent tells the customer: that order number matches none of your orders; nothing was changed |
|  |  |  | agent tells the customer: nothing was changed |
|  |  |  | agent tells the customer: the order cannot be checked right now; please try later or contact Harbor Goods support |
| A9 | Looking up the order | Refund proposal waiting for a yes | agent says the order is already cancelled and proposes the refund |
| A10 | Looking up the order | Handing off to staff | agent hands off: refund_not_issued |
| A11 | Looking up the order | Cancelling | agent cancels the order |
| A12 | Proposal waiting for a yes | Looking up the order | customer says yes |
|  |  |  | customer says no |
| A13 | Proposal waiting for a yes | Looking up the order | customer says yes and asks to cancel only some items or to refund elsewhere |
| A14 | Proposal waiting for a yes | Customer left | customer stops answering |
| A15 | Asked which order | Looking up the order | customer names the order |
| A16 | Asked which order | Customer left | customer stops answering |
| A17 | Refund proposal waiting for a yes | Looking up the order | customer says yes |
|  |  |  | customer says no |
|  |  |  | customer stops answering |
| A18 | Handing off to staff | Handed off, customer told | agent tells the customer: the order is already cancelled and its refund was not issued; store staff will follow up |
|  |  |  | agent tells the customer: no refund was issued; store staff will follow up |
|  |  |  | agent tells the customer: the order is cancelled; the refund was made with the amount and payment method the refund call returned; store staff will follow up |
|  |  |  | agent tells the customer: the order is cancelled, but the refund was not issued; store staff will follow up |
|  |  |  | agent tells the customer: the order is cancelled, but the refund is not confirmed yet; store staff will follow up |
|  |  |  | agent tells the customer: the outcome of the cancellation is unknown; no refund was issued; store staff will follow up |
|  |  |  | agent tells the customer: the cancellation is not confirmed, and store staff will check; store staff will follow up |
|  |  |  | agent tells the customer: the order is cancelled, but the refund's status is unknown; store staff will follow up |
| A19 | Handing off to staff | Customer sent to support | agent tells the customer: the order is already cancelled and its refund was not issued; please contact Harbor Goods support |
|  |  |  | agent tells the customer: no refund was issued; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the order is cancelled; the refund was made with the amount and payment method the refund call returned; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the order is cancelled, but the refund was not issued; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the order is cancelled, but the refund is not confirmed yet; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the outcome of the cancellation is unknown; no refund was issued; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the cancellation is not confirmed, and store staff will check; please contact Harbor Goods support |
|  |  |  | agent tells the customer: the order is cancelled, but the refund's status is unknown; please contact Harbor Goods support |
| A20 | Cancelling | Refunding | agent issues the refund |
| A21 | Cancelling | Nothing cancelled, customer told | agent tells the customer: the order shipped and was not cancelled; no refund was issued |
|  |  |  | agent tells the customer: the order has shipped; no refund was issued |
| A22 | Cancelling | Handing off to staff | agent hands off: cancellation_unknown |

## Breaks

### R-13: told the customer the order was not cancelled after a cancel call with no answer that no later cancel call answered

1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. agent looks the order up
4. lookup answers: the order is placed or processing
5. agent proposes to cancel the order and refund its total to its payment method
6. customer says yes
7. agent cancels the order
8. cancel call gets no answer (nothing changed)
9. agent looks the order up
10. lookup answers: the order is placed or processing
11. agent cancels the order once more
12. the order ships
13. cancel call gets no answer (nothing changed)
14. agent looks the order up
15. lookup answers: the order has shipped or been delivered
16. agent tells the customer: the order shipped and was not cancelled; no refund was issued
