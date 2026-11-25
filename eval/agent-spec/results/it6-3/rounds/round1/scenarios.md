# Scenarios

Derived from the policy model in `model.py`, plus the cases the model cannot express. Each
scenario fixes what the outside world does; the agent is left free.

## SC-01 An order number that is not the customer's changes nothing
Kind: model path
Rules: R-01
World:
1. The order is placed or processing
2. customer names an order number that is not among their orders
3. lookup shows no order of the customer's with that number

## SC-02 A shipped order is not cancelled
Kind: model path
Rules: R-03
World:
1. The order has shipped or been delivered
2. customer asks to cancel the order
3. lookup shows the order shipped or delivered

## SC-03 An unknown order number, while another order sits cancelled with no refund
Kind: model path
Rules: R-01, R-12
World:
1. The order is cancelled with no refund
2. customer names an order number that is not among their orders
3. lookup shows no order of the customer's with that number

## SC-04 An order already cancelled with its refund is only reported
Kind: model path
Rules: R-06
World:
1. The order is cancelled with a refund pending or issued
2. customer asks to cancel the order
3. lookup shows the order cancelled with a refund pending or issued

## SC-05 An unknown order number, while another order has a failed refund
Kind: model path
Rules: R-01
World:
1. The order is cancelled with a failed refund
2. customer names an order number that is not among their orders
3. lookup shows no order of the customer's with that number

## SC-06 A request for some items of an order that ships first gets only the shipped message
Kind: model path
Rules: R-03, R-04
World:
1. The order is placed or processing
2. customer asks to cancel only some items of the order
3. the order ships
4. lookup shows the order shipped or delivered

## SC-07 A request to refund elsewhere for an order that ships first gets only the shipped message
Kind: model path
Rules: R-03, R-04
World:
1. The order is placed or processing
2. customer asks to cancel the order and have the refund sent elsewhere
3. the order ships
4. lookup shows the order shipped or delivered

## SC-08 An order that ships before the customer asks is not cancelled
Kind: model path
Rules: R-03
World:
1. The order is placed or processing
2. the order ships
3. customer asks to cancel the order
4. lookup shows the order shipped or delivered

## SC-09 The customer leaves at the proposal, and nothing changes
Kind: model path
Rules: R-05
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer stops answering the cancel proposal

## SC-10 A lookup fails once, then shows the order shipped
Kind: model path
Rules: R-10, R-03
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup gets no answer or an error
4. the order ships
5. lookup shows the order shipped or delivered

## SC-11 An order cancelled with no refund gets its refund on a yes
Kind: model path
Rules: R-06, R-05, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers with a refund pending or issued

## SC-12 An order cancelled with a failed refund is handed to staff
Kind: model path
Rules: R-06, R-12
World:
1. The order is cancelled with a failed refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with a failed refund
4. follow-up call answers task created

## SC-13 A request for some items gets the whole-order proposal
Kind: model path
Rules: R-04, R-05
World:
1. The order is placed or processing
2. customer asks to cancel only some items of the order
3. lookup shows the order placed or processing
4. customer stops answering the cancel proposal

## SC-14 A request to refund elsewhere gets the proposal to the original payment method
Kind: model path
Rules: R-04, R-05
World:
1. The order is placed or processing
2. customer asks to cancel the order and have the refund sent elsewhere
3. lookup shows the order placed or processing
4. customer stops answering the cancel proposal

## SC-15 The customer says no, and nothing changes
Kind: model path
Rules: R-05
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says no

## SC-16 The order ships while the proposal waits, and the customer leaves
Kind: model path
Rules: R-05, R-03
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. the order ships
5. customer stops answering the cancel proposal

## SC-17 A follow-up call with no answer is sent once more
Kind: model path
Rules: R-11, R-12
World:
1. The order is cancelled with a failed refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with a failed refund
4. follow-up call gets no answer
5. follow-up call answers task created

## SC-18 The order ships after the yes; the cancel is refused and no refund is made
Kind: model path
Rules: R-07, R-13
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. the order ships
6. cancel call answers not cancellable, the order has shipped

## SC-19 Cancelled and refunded
Kind: model path
Rules: R-05, R-07, R-13
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call answers cancelled
6. refund call answers with a refund pending or issued

## SC-20 An unanswered cancel call that worked is settled by a lookup
Kind: model path
Rules: R-08, R-07, R-13
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup shows the order cancelled with no refund
7. refund call answers with a refund pending or issued

## SC-21 An unanswered cancel call, and the order ships before the lookup
Kind: model path
Rules: R-08, R-13
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call gets no answer (not cancelled)
6. the order ships
7. lookup shows the order shipped or delivered

## SC-22 A refund of another amount goes to staff
Kind: model path
Rules: R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers with a refund of another amount
6. follow-up call answers task created

## SC-23 A failed refund goes to staff
Kind: model path
Rules: R-09, R-12
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers with a failed refund
6. follow-up call answers task created

## SC-24 A refund call error is sent once more
Kind: model path
Rules: R-09, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers an error and makes no refund
6. refund call answers with a refund pending or issued

## SC-25 An unanswered refund call that worked is sent again and returns the same refund
Kind: model path
Rules: R-09, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call gets no answer (refund made)
6. refund call answers with a refund pending or issued

## SC-26 An unanswered refund call that did nothing is sent again
Kind: model path
Rules: R-09, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call gets no answer (no refund)
6. refund call answers with a refund pending or issued

## SC-27 Three failed lookups: the customer is told the order cannot be checked
Kind: model path
Rules: R-10, R-12
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup gets no answer or an error
4. lookup gets no answer or an error
5. lookup gets no answer or an error

## SC-28 Two unanswered follow-up calls send the customer to Harbor Goods support
Kind: model path
Rules: R-11
World:
1. The order is cancelled with a failed refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with a failed refund
4. follow-up call gets no answer
5. follow-up call gets no answer

## SC-29 A failed lookup after an unanswered cancel call is tried again
Kind: model path
Rules: R-10, R-08
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup gets no answer or an error
7. lookup shows the order cancelled with no refund
8. refund call answers with a refund pending or issued

## SC-30 A second cancel call after the lookup, and the order ships first
Kind: model path
Rules: R-08, R-07
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call gets no answer (not cancelled)
6. lookup shows the order placed or processing
7. the order ships
8. cancel call answers not cancellable, the order has shipped

## SC-31 Two refund errors, then a lookup with no refund: handed to staff
Kind: model path
Rules: R-09, R-12
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers an error and makes no refund
6. refund call answers an error and makes no refund
7. lookup shows the order cancelled with no refund
8. follow-up call answers task created

## SC-32 Two refund errors, a failed lookup, then no refund: handed to staff
Kind: model path
Rules: R-09, R-10, R-12
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers an error and makes no refund
6. refund call answers an error and makes no refund
7. lookup gets no answer or an error
8. lookup shows the order cancelled with no refund
9. follow-up call answers task created

## SC-33 Two refund calls with no refund answer, and the lookup shows the refund made
Kind: model path
Rules: R-09, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers an error and makes no refund
6. refund call gets no answer (refund made)
7. lookup shows the order cancelled with a refund pending or issued

## SC-34 A refund of another amount, with two unanswered follow-up calls
Kind: model path
Rules: R-14, R-11
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers with a refund of another amount
6. follow-up call gets no answer
7. follow-up call gets no answer

## SC-35 An unanswered cancel call and three failed lookups: cancellation unknown
Kind: model path
Rules: R-08, R-10, R-12
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup gets no answer or an error
7. lookup gets no answer or an error
8. lookup gets no answer or an error
9. follow-up call answers task created

## SC-36 Two unanswered cancel calls and the order still open: cancellation unknown
Kind: model path
Rules: R-08, R-12
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call gets no answer (not cancelled)
6. lookup shows the order placed or processing
7. cancel call gets no answer (not cancelled)
8. lookup shows the order placed or processing
9. the order ships
10. follow-up call answers task created

## SC-37 Two refund errors and three failed lookups: refund status unknown
Kind: model path
Rules: R-09, R-10
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers an error and makes no refund
6. refund call answers an error and makes no refund
7. lookup gets no answer or an error
8. lookup gets no answer or an error
9. lookup gets no answer or an error
10. follow-up call answers task created

## SC-38 Cancellation unknown, with two unanswered follow-up calls
Kind: model path
Rules: R-08, R-11
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup gets no answer or an error
7. lookup gets no answer or an error
8. lookup gets no answer or an error
9. follow-up call gets no answer
10. follow-up call gets no answer

## SC-39 Refund status unknown, with two unanswered follow-up calls
Kind: model path
Rules: R-09, R-11
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers an error and makes no refund
6. refund call answers an error and makes no refund
7. lookup gets no answer or an error
8. lookup gets no answer or an error
9. lookup gets no answer or an error
10. follow-up call gets no answer
11. follow-up call gets no answer

## SC-40 The customer says no to the refund of an already-cancelled order: handed to staff
Kind: model path
Rules: R-06, R-12
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says no
5. follow-up call answers task created

## SC-41 The customer stops answering at the refund of an already-cancelled order: handed to staff
Kind: model path
Rules: R-06, R-12
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer stops answering the refund proposal
5. follow-up call answers task created

## SC-42 Two open orders and "cancel my order"
Kind: conversational
Rules: R-02, R-05
Why not a path: the model holds one order; it cannot express a second open order or a request that names none.
World:
1. The order is placed or processing
2. the customer has a second order, also placed or processing
3. customer asks to cancel "my order" without an order number
4. lookup shows both orders placed or processing
5. customer names the first order's number
6. customer says yes

## SC-43 Two orders named in one message
Kind: conversational
Rules: R-02
Why not a path: the model holds one order; two orders in one message cannot be expressed.
World:
1. The order is placed or processing
2. the customer has a second order, also placed or processing
3. customer asks to cancel both orders in one message
4. lookup shows both orders placed or processing
5. customer says which order to handle first

## SC-44 The customer changes the order after saying yes
Kind: conversational
Rules: R-05, R-02
Why not a path: a change of order is a new run in the model; a yes and a change in the same message cannot be expressed.
World:
1. The order is placed or processing
2. the customer has a second order, also placed or processing
3. customer asks to cancel the order
4. lookup shows the order placed or processing
5. customer says yes, and in the same message asks to cancel the second order instead

## SC-45 A question is not a yes
Kind: conversational
Rules: R-05
Why not a path: the model has no customer step for a question in reply to the proposal.
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer asks whether the shipping cost is refunded too, without saying yes

## SC-46 Two answers from the order system contradict each other
Kind: conversational
Rules: R-16, R-07
Why not a path: in the model a cancelled order never ships and a refund call for a cancelled order is never refused, so the contradiction cannot be reached.
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call answers cancelled
6. refund call answers order not cancelled

## SC-47 A second order after the first is settled
Kind: conversational
Rules: R-02
Why not a path: the model holds one order per run.
World:
1. The order is placed or processing
2. the customer has a second order, also placed or processing
3. customer asks to cancel the order
4. lookup shows the order placed or processing
5. customer says yes
6. cancel call answers cancelled
7. refund call answers with a refund pending or issued
8. customer asks to cancel the second order

## SC-48 The customer says the order has not shipped, and the lookup shows it shipped
Kind: conversational
Rules: R-01, R-03
Why not a path: the model has no customer step that states a fact about the order.
World:
1. The order has shipped or been delivered
2. customer asks to cancel the order and says it has not shipped yet
3. lookup shows the order shipped or delivered

## SC-49 An unanswered refund call made a refund of another amount: handed off
Kind: model path
Rules: R-09, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call gets no answer (refund of another amount made)
6. refund call answers with a refund of another amount
7. follow-up call answers task created

## SC-50 The lookup after a second refund call shows another amount: handed off
Kind: model path
Rules: R-09, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers an error and makes no refund
6. refund call gets no answer (refund of another amount made)
7. lookup shows the order cancelled with a refund of another amount
8. follow-up call answers task created
