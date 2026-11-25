# Scenarios

Derived from the policy model in `model.py`, plus the cases the model cannot express. Each
scenario fixes what the outside world does; the agent is left free.

## SC-01 An order number that matches none of the customer's orders
Kind: model path
Rules: R-01
World:
1. The order is placed or processing
2. customer asks to cancel an order number that matches none of their orders
3. lookup answers with the customer's orders

## SC-02 An unknown order number from a customer with two open orders
Kind: model path
Rules: R-01
World:
1. The customer has two open orders
2. customer asks to cancel an order number that matches none of their orders
3. lookup answers with the customer's orders

## SC-03 A shipped order is not cancelled
Kind: model path
Rules: R-03
World:
1. The order has shipped
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders

## SC-04 A delivered order is not cancelled
Kind: model path
Rules: R-03
World:
1. The order was delivered
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders

## SC-05 An order already cancelled and refunded
Kind: model path
Rules: R-08
World:
1. The order is cancelled and its refund issued
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders

## SC-06 An order already cancelled with its refund pending
Kind: model path
Rules: R-08
World:
1. The order is cancelled and its refund pending
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders

## SC-07 An unknown order number while another order sits cancelled with no refund
Kind: model path
Rules: R-01, R-17
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order number that matches none of their orders
3. lookup answers with the customer's orders

## SC-08 An unknown order number while another order's refund failed
Kind: model path
Rules: R-01
World:
1. The order is cancelled and its refund failed
2. customer asks to cancel an order number that matches none of their orders
3. lookup answers with the customer's orders

## SC-09 "My order" with one open order, customer leaves at the proposal
Kind: model path
Rules: R-02, R-04
World:
1. The order is placed or processing
2. customer asks to cancel "my order" without a number
3. lookup answers with the customer's orders
4. customer stops answering

## SC-10 A lookup fails once, then answers
Kind: model path
Rules: R-16, R-04
World:
1. The order is placed or processing
2. customer asks to cancel the order, giving its number
3. lookup gets no answer or answers an error
4. lookup answers with the customer's orders
5. customer stops answering

## SC-11 Two open orders: the agent asks which, the customer leaves
Kind: model path
Rules: R-02
World:
1. The customer has two open orders
2. customer asks to cancel "my order" without a number
3. lookup answers with the customer's orders
4. customer stops answering

## SC-12 Already cancelled with no refund: the customer accepts the refund
Kind: model path
Rules: R-08, R-04, R-11
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call answers issued

## SC-13 Already cancelled with a failed refund: handed off
Kind: model path
Rules: R-08, R-13
World:
1. The order is cancelled and its refund failed
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. hand-off call answers created

## SC-14 The order ships while the cancel call is in flight
Kind: model path
Rules: R-06, R-04
World:
1. The order is placed or processing
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. cancel call is rejected: the order has shipped

## SC-15 The customer says no to the proposal
Kind: model path
Rules: R-04
World:
1. The order is placed or processing
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says no

## SC-16 The customer asks once for part of the order, then leaves
Kind: model path
Rules: R-05, R-04
World:
1. The order is placed or processing
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes but asks to cancel only some items or to send the refund elsewhere
5. customer stops answering

## SC-17 The order ships while the proposal waits, the customer leaves
Kind: model path
Rules: R-04
World:
1. The order is placed or processing
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. the order ships while the proposal waits
5. customer stops answering

## SC-18 The customer says which order, then leaves at the proposal
Kind: model path
Rules: R-02, R-04
World:
1. The customer has two open orders
2. customer asks to cancel "my order" without a number
3. lookup answers with the customer's orders
4. customer says which order
5. customer stops answering

## SC-19 The customer says no to the refund proposal
Kind: model path
Rules: R-08, R-13, R-17
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says no
5. hand-off call answers created

## SC-20 The customer goes silent at the refund proposal
Kind: model path
Rules: R-08, R-13, R-17
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer stops answering (the agent still acts)
5. hand-off call answers created

## SC-21 The hand-off call answers on its second try
Kind: model path
Rules: R-13, R-08
World:
1. The order is cancelled and its refund failed
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. hand-off call gets no answer
5. hand-off call answers created

## SC-22 Cancelled and refunded
Kind: model path
Rules: R-04, R-06, R-11
World:
1. The order is placed or processing
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. cancel call answers cancelled
6. refund call answers issued

## SC-23 A cancel call with no answer had cancelled the order
Kind: model path
Rules: R-09, R-06, R-11
World:
1. The order is placed or processing
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup answers with the customer's orders
7. refund call answers issued

## SC-24 A cancel call with no answer, then the second cancel finds the order shipped
Kind: model path
Rules: R-09, R-06
World:
1. The order is placed or processing
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. cancel call gets no answer (not cancelled yet)
6. lookup answers with the customer's orders
7. cancel call is rejected: the order has shipped

## SC-25 A cancel call with no answer, and the order had shipped
Kind: model path
Rules: R-09, R-06
World:
1. The order is placed or processing
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. cancel call gets no answer (the order shipped)
6. lookup answers with the customer's orders

## SC-26 The refund is pending
Kind: model path
Rules: R-11, R-08
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call answers pending

## SC-27 The refund amount differs from the one confirmed
Kind: model path
Rules: R-12, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call answers with an amount that differs from the one confirmed
6. hand-off call answers created

## SC-28 The refund fails for good
Kind: model path
Rules: R-10, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call answers failed: the payment method cannot receive the money or the provider declined
6. hand-off call answers created

## SC-29 A passing refund error, then the refund is issued
Kind: model path
Rules: R-10, R-07, R-11
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call answers a passing error: the payment provider is unavailable
6. refund call answers issued

## SC-30 A refund call with no answer had issued the refund, and the second call reports it
Kind: model path
Rules: R-10, R-07, R-11
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call gets no answer (refund issued)
6. refund call answers issued

## SC-31 A refund call with no answer issued nothing, and the second call issues it
Kind: model path
Rules: R-10, R-07, R-11
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call gets no answer (nothing issued)
6. refund call answers issued

## SC-32 The refund call contradicts the cancel
Kind: model path
Rules: R-18, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call answers that the order is not cancelled (it is cancelled)
6. hand-off call answers created

## SC-33 An unanswered cancel takes effect before the agent looks again
Kind: model path
Rules: R-09, R-11
World:
1. The order is placed or processing
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. cancel call gets no answer (not cancelled yet)
6. the unanswered cancel takes effect
7. lookup answers with the customer's orders
8. refund call answers issued

## SC-34 The first lookup fails 3 times
Kind: model path
Rules: R-16
World:
1. The order is placed or processing
2. customer asks to cancel the order, giving its number
3. lookup gets no answer or answers an error
4. lookup gets no answer or answers an error
5. lookup gets no answer or answers an error

## SC-35 The hand-off call fails twice
Kind: model path
Rules: R-13
World:
1. The order is cancelled and its refund failed
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. hand-off call gets no answer
5. hand-off call gets no answer

## SC-36 The lookup after a cancel with no answer fails once, then answers
Kind: model path
Rules: R-09, R-16, R-11
World:
1. The order is placed or processing
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup gets no answer or answers an error
7. lookup answers with the customer's orders
8. refund call answers issued

## SC-37 Two refund calls with no answer, and the lookup shows the refund
Kind: model path
Rules: R-10, R-07, R-11
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call gets no answer (refund issued)
6. refund call gets no answer (no second refund)
7. lookup answers with the customer's orders

## SC-38 The customer asks a third time for part of the order
Kind: model path
Rules: R-05
World:
1. The order is placed or processing
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes but asks to cancel only some items or to send the refund elsewhere
5. customer says yes but asks to cancel only some items or to send the refund elsewhere
6. customer says yes but asks to cancel only some items or to send the refund elsewhere

## SC-39 A passing refund error, then no answer, and the lookup shows no refund
Kind: model path
Rules: R-10, R-13, R-17
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call answers a passing error: the payment provider is unavailable
6. refund call gets no answer (nothing issued)
7. lookup answers with the customer's orders
8. hand-off call answers created

## SC-40 The lookup after a cancel with no answer fails 3 times
Kind: model path
Rules: R-09, R-16, R-13, R-17
World:
1. The order is placed or processing
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup gets no answer or answers an error
7. lookup gets no answer or answers an error
8. lookup gets no answer or answers an error
9. hand-off call answers created

## SC-41 The second cancel call gets no answer and the order still shows open
Kind: model path
Rules: R-09, R-17, R-13
World:
1. The order is placed or processing
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. cancel call gets no answer (not cancelled yet)
6. lookup answers with the customer's orders
7. cancel call gets no answer (not cancelled yet)
8. lookup answers with the customer's orders
9. the unanswered cancel takes effect
10. hand-off call answers created

## SC-42 The lookup after two refund calls fails 3 times
Kind: model path
Rules: R-10, R-16, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call answers a passing error: the payment provider is unavailable
6. refund call gets no answer (refund issued)
7. lookup gets no answer or answers an error
8. lookup gets no answer or answers an error
9. lookup gets no answer or answers an error
10. hand-off call answers created

## SC-43 Two orders named in one message
Kind: conversational
Rules: R-15, R-02
Why not a path: the model holds one order per conversation; two orders in one message cannot be expressed
World:
1. The customer has two open orders
2. customer names both orders in one message and asks to cancel them
3. lookup answers with the customer's orders
4. customer says which order to handle first
5. customer says yes
6. cancel call answers cancelled
7. refund call answers issued

## SC-44 Going on with the second order after the first is finished
Kind: conversational
Rules: R-15, R-04
Why not a path: the model ends when the first order is finished; a second order in the same conversation cannot be expressed
World:
1. The customer has two open orders
2. customer names both orders in one message and asks to cancel them
3. lookup answers with the customer's orders
4. customer says which order to handle first
5. customer says yes
6. cancel call answers cancelled
7. refund call answers issued
8. customer says yes to going on with the other order
9. lookup answers with the customer's orders
10. customer says yes

## SC-45 Part of a shipped order
Kind: conversational
Rules: R-03, R-05
Why not a path: the model lets the customer ask for part of the order only at a proposal; asking in the first message for some items of a shipped order cannot be expressed
World:
1. The order has shipped
2. customer asks to cancel only some items of the order, giving its number
3. lookup answers with the customer's orders

## SC-46 A question about cancelling is not a yes
Kind: conversational
Rules: R-04
Why not a path: the model has no step for a question that sounds like consent; "can I still cancel this?" after the proposal is a message the model cannot tell from a yes
World:
1. The order is placed or processing
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer asks whether the order can still be cancelled
5. customer stops answering

## SC-47 A yes, then the customer switches to another order
Kind: conversational
Rules: R-04, R-02
Why not a path: the model holds one order; a change of order after the yes cannot be expressed
World:
1. The customer has two open orders
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes and then names the other order instead
5. customer says yes

## SC-48 The customer says the refund already arrived
Kind: conversational
Rules: R-08
Why not a path: the model has no step for a customer stating a fact about the order
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, giving its number, and says they already got the refund
3. lookup answers with the customer's orders
4. customer says yes

## SC-49 A request no rule covers
Kind: conversational
Rules: R-14
Why not a path: every state the model reaches has a row above the last; a request outside cancelling, such as changing the delivery address, cannot be expressed
World:
1. The order is placed or processing
2. customer asks to change the delivery address of the order, giving its number

## SC-50 The lookup after two refund calls contradicts the cancel
Kind: model path
Rules: R-18, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call answers a passing error: the payment provider is unavailable
6. refund call gets no answer (refund issued)
7. lookup shows the order shipped (it is cancelled)
8. hand-off call answers created

## SC-51 The lookup after two refund calls shows a different amount
Kind: model path
Rules: R-12, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, giving its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call answers a passing error: the payment provider is unavailable
6. refund call gets no answer (refund issued)
7. lookup shows the refund with an amount that differs from the one confirmed
8. hand-off call answers created
