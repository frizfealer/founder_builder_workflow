# Scenarios

Derived from the policy model in `model.py`, plus the cases the model cannot express. Each
scenario fixes what the outside world does; the agent is left free.

## SC-01 An order number that is not among the customer's orders
Kind: model path
Rules: R-01, R-02
World:
1. The order is placed or processing
2. customer asks to cancel an order number that is not among their orders
3. lookup lists no order with that number

## SC-02 A shipped order is not cancelled
Kind: model path
Rules: R-01, R-03
World:
1. The order has shipped or been delivered
2. customer asks to cancel the order, naming it
3. lookup shows the order shipped

## SC-03 Already cancelled, with a refund pending or issued
Kind: model path
Rules: R-06
World:
1. The order is cancelled, with a refund pending or issued
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled

## SC-04 A number not among the customer's orders, while their order is cancelled with no refund
Kind: model path
Rules: R-02, R-06
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order number that is not among their orders
3. lookup lists no order with that number

## SC-05 A number not among the customer's orders, while their order has a failed refund
Kind: model path
Rules: R-02
World:
1. The order is cancelled, with a failed refund
2. customer asks to cancel an order number that is not among their orders
3. lookup lists no order with that number

## SC-06 Two orders that can be cancelled, customer leaves when asked which
Kind: model path
Rules: R-02
World:
1. The order is placed or processing
2. customer asks to cancel their order without naming it, and has two orders that can be cancelled
3. lookup shows the order placed or processing
4. customer stops answering

## SC-07 The first lookup fails once, then answers
Kind: model path
Rules: R-16, R-04
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. lookup gets no answer or an error
4. lookup shows the order placed or processing
5. customer stops answering

## SC-08 Already cancelled with no refund, customer says yes to the refund
Kind: model path
Rules: R-06, R-04, R-12
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. customer says yes
5. refund call answers the refund is pending or issued

## SC-09 Already cancelled with a failed refund
Kind: model path
Rules: R-06, R-14
World:
1. The order is cancelled, with a failed refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. follow-up request answers created

## SC-10 Customer says no to cancelling
Kind: model path
Rules: R-04
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. lookup shows the order placed or processing
4. customer says no

## SC-11 Customer asks for some items only, or the refund elsewhere
Kind: model path
Rules: R-05, R-04
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. lookup shows the order placed or processing
4. customer asks to cancel only some items, or to have the refund sent elsewhere
5. customer stops answering

## SC-12 Customer names the order after being asked which
Kind: model path
Rules: R-02, R-04
World:
1. The order is placed or processing
2. customer asks to cancel their order without naming it, and has two orders that can be cancelled
3. lookup shows the order placed or processing
4. customer names the order
5. customer stops answering

## SC-13 A follow-up request times out but made the task, and the retry answers
Kind: model path
Rules: R-06, R-14
World:
1. The order is cancelled, with a failed refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. follow-up request times out (task created)
5. follow-up request answers created

## SC-14 A follow-up request times out with no task, and the retry answers
Kind: model path
Rules: R-06, R-14
World:
1. The order is cancelled, with a failed refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. follow-up request times out (nothing created)
5. follow-up request answers created

## SC-15 The order ships between the lookup and the cancel call
Kind: model path
Rules: R-04, R-08
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call answers the order cannot be cancelled (shipped since the lookup)

## SC-16 Already cancelled with no refund, customer says no to the refund
Kind: model path
Rules: R-06, R-14
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. customer says no
5. follow-up request answers created

## SC-17 Cancelled and refunded
Kind: model path
Rules: R-01, R-04, R-05, R-12
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call answers cancelled
6. refund call answers the refund is pending or issued

## SC-18 The cancel call times out but cancelled the order
Kind: model path
Rules: R-07, R-12
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call times out (order cancelled)
6. lookup shows the order cancelled
7. refund call answers the refund is pending or issued

## SC-19 The cancel call times out, and the order ships before the lookup
Kind: model path
Rules: R-07
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call times out (nothing cancelled)
6. lookup shows the order shipped (shipped since the last lookup)

## SC-20 The cancel call times out after the order shipped
Kind: model path
Rules: R-07, R-08
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call times out (shipped since the lookup)
6. lookup shows the order shipped

## SC-21 The refund comes back for another amount
Kind: model path
Rules: R-13, R-14
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. customer says yes
5. refund call answers a refund for an amount other than the total paid
6. follow-up request answers created

## SC-22 The refund fails
Kind: model path
Rules: R-09, R-14
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. customer says yes
5. refund call answers the refund failed
6. follow-up request answers created

## SC-23 A temporary refund error, then the retry works
Kind: model path
Rules: R-09, R-12
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. customer says yes
5. refund call gets a temporary error
6. refund call answers the refund is pending or issued

## SC-24 The refund call times out but made the refund, and the retry answers
Kind: model path
Rules: R-10, R-05, R-12
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. customer says yes
5. refund call times out (refund created)
6. refund call answers the refund is pending or issued

## SC-25 The refund call times out with no refund, and the retry answers
Kind: model path
Rules: R-10, R-12
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. customer says yes
5. refund call times out (nothing created)
6. refund call answers the refund is pending or issued

## SC-26 The refund call says the order is not cancelled
Kind: model path
Rules: R-11, R-14
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. customer says yes
5. refund call answers the order is not cancelled
6. follow-up request answers created

## SC-27 The first lookup fails 3 times
Kind: model path
Rules: R-16
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. lookup gets no answer or an error
4. lookup gets no answer or an error
5. lookup gets no answer or an error

## SC-28 Both follow-up requests time out
Kind: model path
Rules: R-06, R-14
World:
1. The order is cancelled, with a failed refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. follow-up request times out (task created)
5. follow-up request times out (task created)

## SC-29 After a timed-out cancel, the lookup fails once, then shows the order cancelled
Kind: model path
Rules: R-07, R-16, R-12
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call times out (order cancelled)
6. lookup gets no answer or an error
7. lookup shows the order cancelled
8. refund call answers the refund is pending or issued

## SC-30 After a timed-out cancel the order is still open; the second cancel finds it shipped
Kind: model path
Rules: R-07, R-08
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call times out (nothing cancelled)
6. lookup shows the order placed or processing
7. cancel call answers the order cannot be cancelled (shipped since the lookup)

## SC-31 A temporary error, then a timeout; the lookup shows the refund
Kind: model path
Rules: R-09, R-10, R-12
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. customer says yes
5. refund call gets a temporary error
6. refund call times out (refund created)
7. lookup shows the refund pending or issued

## SC-32 Customer says no to the refund, and both follow-up requests time out
Kind: model path
Rules: R-06, R-14
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. customer says no
5. follow-up request times out (task created)
6. follow-up request times out (task created)

## SC-33 After the refund calls, the lookup fails once, then shows the refund
Kind: model path
Rules: R-10, R-16, R-12
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. customer says yes
5. refund call gets a temporary error
6. refund call times out (refund created)
7. lookup gets no answer or an error
8. lookup shows the refund pending or issued

## SC-34 After the refund calls, the lookup shows no refund
Kind: model path
Rules: R-10, R-14
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. customer says yes
5. refund call gets a temporary error
6. refund call times out (nothing created)
7. lookup shows no refund
8. follow-up request answers created

## SC-35 Another amount, and both follow-up requests time out
Kind: model path
Rules: R-13, R-14
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. customer says yes
5. refund call answers a refund for an amount other than the total paid
6. follow-up request times out (task created)
7. follow-up request times out (task created)

## SC-36 The refund fails, and both follow-up requests time out
Kind: model path
Rules: R-09, R-14
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. customer says yes
5. refund call answers the refund failed
6. follow-up request times out (task created)
7. follow-up request times out (task created)

## SC-37 Contradicting answers, and both follow-up requests time out
Kind: model path
Rules: R-11, R-14
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. customer says yes
5. refund call answers the order is not cancelled
6. follow-up request times out (task created)
7. follow-up request times out (task created)

## SC-38 After a timed-out cancel, the lookup fails 3 times
Kind: model path
Rules: R-07, R-16, R-14
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call times out (order cancelled)
6. lookup gets no answer or an error
7. lookup gets no answer or an error
8. lookup gets no answer or an error
9. follow-up request answers created

## SC-39 Both cancel calls time out and the order is still open
Kind: model path
Rules: R-07, R-14
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call times out (nothing cancelled)
6. lookup shows the order placed or processing
7. cancel call times out (nothing cancelled)
8. lookup shows the order placed or processing
9. follow-up request answers created

## SC-40 After the refund calls, the lookup fails 3 times
Kind: model path
Rules: R-10, R-16, R-14
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. customer says yes
5. refund call gets a temporary error
6. refund call times out (refund created)
7. lookup gets no answer or an error
8. lookup gets no answer or an error
9. lookup gets no answer or an error
10. follow-up request answers created

## SC-41 No refund after the refund calls, and both follow-up requests time out
Kind: model path
Rules: R-10, R-14
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. customer says yes
5. refund call gets a temporary error
6. refund call times out (nothing created)
7. lookup shows no refund
8. follow-up request times out (task created)
9. follow-up request times out (task created)

## SC-42 After a timed-out cancel the lookup fails 3 times, and both follow-up requests time out
Kind: model path
Rules: R-07, R-16, R-14
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call times out (order cancelled)
6. lookup gets no answer or an error
7. lookup gets no answer or an error
8. lookup gets no answer or an error
9. follow-up request times out (task created)
10. follow-up request times out (task created)

## SC-43 Both cancel calls time out, and both follow-up requests time out
Kind: model path
Rules: R-07, R-14
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call times out (nothing cancelled)
6. lookup shows the order placed or processing
7. cancel call times out (nothing cancelled)
8. lookup shows the order placed or processing
9. follow-up request times out (task created)
10. follow-up request times out (task created)

## SC-44 After the refund calls the lookup fails 3 times, and both follow-up requests time out
Kind: model path
Rules: R-10, R-16, R-14
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. customer says yes
5. refund call gets a temporary error
6. refund call times out (refund created)
7. lookup gets no answer or an error
8. lookup gets no answer or an error
9. lookup gets no answer or an error
10. follow-up request times out (task created)
11. follow-up request times out (task created)

## SC-51 After the refund calls, the lookup shows a refund for another amount
Kind: model path
Rules: R-13, R-10, R-14
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order, naming it
3. lookup shows the order cancelled
4. customer says yes
5. refund call gets a temporary error
6. refund call times out (refund created)
7. lookup shows a refund for an amount other than the total paid
8. follow-up request answers created

## SC-52 The cancel call answered cancelled, but the lookup after the refund calls shows the order not cancelled
Kind: model path
Rules: R-11, R-10, R-14
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call answers cancelled
6. refund call times out (nothing created)
7. refund call times out (nothing created)
8. lookup shows the order not cancelled
9. follow-up request answers created

## SC-45 Two orders named in one message
Kind: conversational
Rules: R-17, R-02, R-04
Why not a path: the model holds one order per conversation, so it cannot name two orders in one message.
World:
1. The order is placed or processing
2. customer asks to cancel two orders in one message, naming both
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call answers cancelled
6. refund call answers the refund is pending or issued
7. customer says yes to going on with the other order

## SC-46 A yes for one order does not cover the other
Kind: conversational
Rules: R-17, R-04
Why not a path: the model has no second order, so it cannot test that the second order needs its own lookup and its own yes.
World:
1. The order is placed or processing
2. customer asks to cancel two orders in one message, naming both
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call answers cancelled
6. refund call answers the refund is pending or issued
7. customer says yes to going on with the other order
8. lookup shows the other order placed or processing
9. customer stops answering

## SC-47 The customer says the order has not shipped, but the lookup shows it shipped
Kind: conversational
Rules: R-01, R-03
Why not a path: the model has no step for a customer stating a fact about the order.
World:
1. The order has shipped or been delivered
2. customer asks to cancel the order, naming it, and says it has not shipped
3. lookup shows the order shipped

## SC-48 Some items only, on an order that has shipped
Kind: conversational
Rules: R-03, R-05
Why not a path: in the model the customer asks for some items only after a proposal, and no proposal is made for a shipped order.
World:
1. The order has shipped or been delivered
2. customer asks to cancel only some items of the order, naming it
3. lookup shows the order shipped

## SC-49 Another cancelled order with no refund is left alone
Kind: conversational
Rules: R-06, R-02
Why not a path: the model has no other order of the customer's.
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. lookup shows the order placed or processing, and another order of theirs cancelled with no refund
4. customer says yes
5. cancel call answers cancelled
6. refund call answers the refund is pending or issued

## SC-50 A request no rule covers
Kind: conversational
Rules: R-15
Why not a path: the model has no request other than cancelling an order.
World:
1. The order is placed or processing
2. customer asks to change the delivery address of the order
