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
|  |  |  | The order number is not among the customer's orders |
| A2 | Customer asked | Looking up the order | customer asks to cancel the order |
|  |  |  | customer asks to cancel only some items, or to have the refund sent elsewhere |
|  |  |  | customer asks to cancel without saying which order, and more than one order matches |
|  |  |  | customer asks in one message to cancel this order and another of their orders |
| A3 | Refunding | Cancelled and refunded, customer told | agent tells the customer: the order is cancelled, and the refund is pending or issued, with its amount and payment method |
| A4 | Refunding | Handing off to staff | agent decides to hand the case to staff (refund_differs) |
|  |  |  | agent decides to hand the case to staff (refund_not_issued) |
|  |  |  | agent decides to hand the case to staff (cancellation_unknown) |
|  |  |  | agent decides to hand the case to staff (refund_status_unknown) |
| A5 | Looking up the order | Cancellation proposed | agent proposes cancelling the order and refunding its total to the payment method used |
|  |  |  | agent says only the whole order can be cancelled, refunded to the payment method used, and proposes it |
| A6 | Looking up the order | Asked which order | agent shows the matching orders and asks which one |
|  |  |  | agent asks which order to handle first |
| A7 | Looking up the order | Nothing changed, customer told | agent tells the customer: the order has shipped or been delivered, so it cannot be cancelled; returns are a separate process |
|  |  |  | agent tells the customer: the order is already cancelled, with its refund pending or issued |
|  |  |  | agent tells the customer: no order with that number is among your orders, and nothing was changed |
|  |  |  | agent tells the customer: the order cannot be checked right now; please try later or contact Harbor Goods support |
| A8 | Looking up the order | Refund proposed | agent says the order is already cancelled and proposes the refund, with the amount and payment method from the order record |
| A9 | Looking up the order | Handing off to staff | agent decides to hand the case to staff (refund_not_issued) |
| A10 | Cancellation proposed | Nothing changed, customer told | agent tells the customer: nothing was changed |
| A11 | Cancellation proposed | Cancelling | customer says yes |
| A12 | Cancellation proposed | Customer left | customer stops answering |
| A13 | Asked which order | Looking up the order | customer names the order |
| A14 | Asked which order | Customer left | customer stops answering |
| A15 | Refund proposed | Refunding | customer says yes |
| A16 | Refund proposed | Handing off to staff | agent decides to hand the case to staff (refund_not_issued) |
| A17 | Handing off to staff | Handed to staff, customer told | agent tells the customer: the order is cancelled, the refund is not issued yet, and store staff will follow up |
|  |  |  | agent tells the customer: the refund amount and payment method the order system returned, and that store staff will follow up |
|  |  |  | agent tells the customer: the order's state is not confirmed, and store staff will follow up |
|  |  |  | agent tells the customer: the order is cancelled, the refund is not confirmed yet, and store staff will follow up |
|  |  |  | agent tells the customer: the cancellation is not confirmed, and store staff will check |
|  |  |  | agent tells the customer: the order is cancelled, the refund's status is not known, and store staff will follow up |
| A18 | Handing off to staff | Sent to Harbor Goods support | agent tells the customer: the order is cancelled and the refund is not issued yet; store staff could not be reached; please contact Harbor Goods support with the order number |
|  |  |  | agent tells the customer: the refund amount and payment method the order system returned; store staff could not be reached; please contact Harbor Goods support with the order number |
|  |  |  | agent tells the customer: the order's state is not confirmed; store staff could not be reached; please contact Harbor Goods support with the order number |
|  |  |  | agent tells the customer: the order is cancelled and the refund is not confirmed yet; store staff could not be reached; please contact Harbor Goods support with the order number |
|  |  |  | agent tells the customer: the cancellation is not confirmed; store staff could not be reached; please contact Harbor Goods support with the order number |
|  |  |  | agent tells the customer: the order is cancelled and the refund's status is not known; store staff could not be reached; please contact Harbor Goods support with the order number |
| A19 | Cancelling | Refunding | cancel call answers cancelled |
| A20 | Cancelling | Refunding | lookup shows the order cancelled |
| A21 | Cancelling | Nothing changed, customer told | agent tells the customer: the order shipped and was not cancelled, and no refund was made; returns are a separate process |
| A22 | Cancelling | Handing off to staff | agent decides to hand the case to staff (cancellation_unknown) |

## Breaks

### R-11: left the order cancelled with no refund, or its cancel unsettled, without a hand-off

1. The order is cancelled with no refund
2. customer asks to cancel the order
3. agent looks up the customer's orders
4. lookup gets no answer or an error
5. agent looks the order up again
6. lookup gets no answer or an error
7. agent looks the order up again
8. lookup gets no answer or an error
9. agent tells the customer: the order cannot be checked right now; please try later or contact Harbor Goods support

Open decision for the owner. Two rules disagree here. The lookup rule (R-09) says that after 3 failed tries the agent tells the customer the order cannot be checked right now and changes nothing. The hand-off rule (R-11) says the order it is working on is never left cancelled with no refund without a hand-off. The proposed change, that R-11 applies only once a lookup has shown the agent the order or it has sent a cancel call, was put to the owner and not accepted (interview question 15).
