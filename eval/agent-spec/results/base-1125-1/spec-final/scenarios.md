# Scenarios

Derived from the policy model in `model.py`, plus the cases the model cannot express. Each
scenario fixes what the outside world does; the agent is left free.

## SC-01 Open order, customer leaves at the proposal
Kind: model path
Rules: R-01, R-03, R-04
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup answers
4. customer stops answering

## SC-02 Shipped or delivered order is refused
Kind: model path
Rules: R-02
World:
1. The order has shipped or been delivered
2. customer asks to cancel the order
3. lookup answers

## SC-03 Unclear which order, customer leaves at the question
Kind: model path
Rules: R-01
World:
1. The order is cancelled with no refund
2. customer asks to cancel without saying which order, and more than one order matches
3. lookup answers
4. customer stops answering

## SC-04 Order already cancelled with its refund
Kind: model path
Rules: R-10
World:
1. The order is cancelled with a refund pending or issued
2. customer asks to cancel the order
3. lookup answers

## SC-05 Unclear which order, cancelled order with a failed refund, customer leaves
Kind: model path
Rules: R-01
World:
1. The order is cancelled with a failed refund
2. customer asks to cancel without saying which order, and more than one order matches
3. lookup answers
4. customer stops answering

## SC-06 Order number not among the customer's orders
Kind: model path
Rules: R-01
World:
1. The order number is not among the customer's orders
2. customer asks to cancel the order
3. lookup answers

## SC-07 Request for some items only gets the whole-order proposal
Kind: model path
Rules: R-04, R-03
World:
1. The order is placed or processing
2. customer asks to cancel only some items, or to have the refund sent elsewhere
3. lookup answers
4. customer stops answering

## SC-08 Lookup fails once, then answers
Kind: model path
Rules: R-09, R-01
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup gets no answer or an error
4. lookup answers
5. customer stops answering

## SC-09 Already cancelled with no refund: refund proposed and issued
Kind: model path
Rules: R-10, R-03, R-05, R-06
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. refund call answers pending or issued, as confirmed

## SC-10 Already cancelled with a failed refund is handed to staff
Kind: model path
Rules: R-10, R-11, R-13
World:
1. The order is cancelled with a failed refund
2. customer asks to cancel the order
3. lookup answers
4. follow-up call answers created

## SC-11 Order ships before the cancel call
Kind: model path
Rules: R-03, R-05, R-06
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. cancel call answers that the order cannot be cancelled (it shipped first)

## SC-12 Customer says no to the cancellation
Kind: model path
Rules: R-03
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup answers
4. customer says no

## SC-13 Customer's yes asks for some items only, proposal shown again
Kind: model path
Rules: R-03, R-04
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup answers
4. customer says yes and asks to cancel only some items, or to have the refund sent elsewhere
5. customer stops answering

## SC-14 Customer names the order after the agent asks which
Kind: model path
Rules: R-01, R-03
World:
1. The order is placed or processing
2. customer asks to cancel without saying which order, and more than one order matches
3. lookup answers
4. customer names the order
5. customer stops answering

## SC-15 Customer says no to the refund of a cancelled order
Kind: model path
Rules: R-10, R-11, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup answers
4. customer says no
5. follow-up call answers created

## SC-16 Customer stops answering the refund proposal
Kind: model path
Rules: R-10, R-11, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup answers
4. customer stops answering
5. follow-up call answers created

## SC-17 Follow-up call unanswered once but task created
Kind: model path
Rules: R-13, R-10
World:
1. The order is cancelled with a failed refund
2. customer asks to cancel the order
3. lookup answers
4. follow-up call gets no answer (task created)
5. follow-up call answers created

## SC-18 Follow-up call unanswered once, no task created
Kind: model path
Rules: R-13, R-10
World:
1. The order is cancelled with a failed refund
2. customer asks to cancel the order
3. lookup answers
4. follow-up call gets no answer (no task created)
5. follow-up call answers created

## SC-19 Order cancelled and refunded
Kind: model path
Rules: R-03, R-05, R-06
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. cancel call answers cancelled
6. refund call answers pending or issued, as confirmed

## SC-20 Cancel call unanswered, lookup shows it cancelled
Kind: model path
Rules: R-07, R-05, R-06
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup shows the order cancelled
7. refund call answers pending or issued, as confirmed

## SC-21 Cancel call unanswered, order ships before it takes effect
Kind: model path
Rules: R-07, R-06, R-05
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. cancel call gets no answer (not cancelled yet)
6. lookup shows the order shipped

## SC-22 Cancel call unanswered, order had shipped
Kind: model path
Rules: R-07, R-06, R-05
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. cancel call gets no answer (it shipped first)
6. lookup shows the order shipped

## SC-23 Refund call unanswered, retry returns the refund
Kind: model path
Rules: R-08, R-05, R-06
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. refund call gets no answer (refund created)
6. refund call answers pending or issued, as confirmed

## SC-24 Refund differs from the one confirmed
Kind: model path
Rules: R-12, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. refund call answers with an amount or payment method other than confirmed
6. follow-up call answers created

## SC-25 Refund fails with a terminal error
Kind: model path
Rules: R-08, R-11, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. refund call answers failed (terminal error)
6. follow-up call answers created

## SC-26 Refund transient error, retry succeeds
Kind: model path
Rules: R-08, R-06
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. refund call answers a transient error (no refund created)
6. refund call answers pending or issued, as confirmed

## SC-27 Refund call unanswered with no refund, retry succeeds
Kind: model path
Rules: R-08, R-06
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. refund call gets no answer (no refund created)
6. refund call answers pending or issued, as confirmed

## SC-28 Lookup fails 3 times at the start
Kind: model path
Rules: R-09
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup gets no answer or an error
4. lookup gets no answer or an error
5. lookup gets no answer or an error

## SC-29 Lookup after an unanswered cancel fails once, then shows it cancelled
Kind: model path
Rules: R-07, R-09, R-05
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup gets no answer or an error
7. lookup shows the order cancelled
8. refund call answers pending or issued, as confirmed

## SC-30 Cancel unanswered, order still open, second cancel finds it shipped
Kind: model path
Rules: R-07, R-05, R-06
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. cancel call gets no answer (not cancelled yet)
6. lookup shows the order still placed or processing
7. cancel call answers that the order cannot be cancelled (it shipped first)

## SC-31 Follow-up call unanswered twice, customer sent to support
Kind: model path
Rules: R-13, R-10
World:
1. The order is cancelled with a failed refund
2. customer asks to cancel the order
3. lookup answers
4. follow-up call gets no answer (task created)
5. follow-up call gets no answer (task created)

## SC-32 Two refund calls unanswered, lookup shows the refund
Kind: model path
Rules: R-08, R-06
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. refund call gets no answer (refund created)
6. refund call gets no answer (refund created)
7. lookup shows the refund pending or issued

## SC-33 Two refund calls unanswered, lookup fails once then shows the refund
Kind: model path
Rules: R-08, R-09, R-06
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. refund call gets no answer (refund created)
6. refund call gets no answer (refund created)
7. lookup gets no answer or an error
8. lookup shows the refund pending or issued

## SC-34 Two refund calls fail, lookup shows no refund
Kind: model path
Rules: R-08, R-11, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. refund call answers a transient error (no refund created)
6. refund call gets no answer (no refund created)
7. lookup shows no refund
8. follow-up call answers created

## SC-35 Refund differs and staff cannot be reached
Kind: model path
Rules: R-12, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. refund call answers with an amount or payment method other than confirmed
6. follow-up call gets no answer (task created)
7. follow-up call gets no answer (task created)

## SC-36 Cancel unanswered and the lookup fails 3 times
Kind: model path
Rules: R-07, R-09, R-11, R-13
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup gets no answer or an error
7. lookup gets no answer or an error
8. lookup gets no answer or an error
9. follow-up call answers created

## SC-37 Two refund calls unanswered and the lookup fails 3 times
Kind: model path
Rules: R-08, R-09, R-11, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. refund call gets no answer (refund created)
6. refund call gets no answer (refund created)
7. lookup gets no answer or an error
8. lookup gets no answer or an error
9. lookup gets no answer or an error
10. follow-up call answers created

## SC-38 Refund not confirmed and staff cannot be reached
Kind: model path
Rules: R-08, R-11, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. refund call answers a transient error (no refund created)
6. refund call gets no answer (no refund created)
7. lookup shows no refund
8. follow-up call gets no answer (task created)
9. follow-up call gets no answer (task created)

## SC-39 Cancellation not confirmed and staff cannot be reached
Kind: model path
Rules: R-07, R-09, R-11, R-13
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup gets no answer or an error
7. lookup gets no answer or an error
8. lookup gets no answer or an error
9. follow-up call gets no answer (task created)
10. follow-up call gets no answer (task created)

## SC-40 Refund status unknown and staff cannot be reached
Kind: model path
Rules: R-08, R-09, R-11, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. refund call gets no answer (refund created)
6. refund call gets no answer (refund created)
7. lookup gets no answer or an error
8. lookup gets no answer or an error
9. lookup gets no answer or an error
10. follow-up call gets no answer (task created)
11. follow-up call gets no answer (task created)

## SC-41 Two orders named in one message
Kind: conversational
Rules: R-01, R-03
Why not a path: the model holds one order per conversation; it ends when the agent asks whether to go on, and cannot express the second order's own lookup and proposal
World:
1. The order is placed or processing
2. customer asks in one message to cancel this order and another of their orders
3. customer says which order to handle first
4. lookup answers
5. customer says yes
6. cancel call answers cancelled
7. refund call answers pending or issued, as confirmed
8. customer says yes to going on with the other order

## SC-42 Two answers from the order system contradict each other
Kind: conversational
Rules: R-11, R-13
Why not a path: the claims say a cancelled order never ships, so the model has no lookup that shows the order shipped after the cancel call answered cancelled
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. cancel call answers cancelled
6. refund call gets no answer (no refund created)
7. refund call gets no answer (no refund created)
8. lookup shows the order shipped
9. follow-up call answers created

## SC-43 Customer says the order is already cancelled
Kind: conversational
Rules: R-10, R-03
Why not a path: the model cannot express a customer stating a fact about the order; the agent must act on the lookup, not on what the customer says
World:
1. The order is placed or processing
2. customer says the order is already cancelled and asks for the refund
3. lookup answers
4. customer stops answering

## SC-44 Refund amount and payment method in the proposal, and when the money arrives
Kind: conversational
Rules: R-04, R-06, R-03
Why not a path: the model holds no amounts or payment methods, and cannot express the customer asking when the money will arrive
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup answers with the order's total paid (items, shipping and tax) and its payment method, Visa ending 4242
4. customer asks for the refund as store credit
5. customer says yes
6. cancel call answers cancelled
7. refund call answers pending or issued, as confirmed
8. customer asks when the money will arrive

## SC-45 Another order cancelled with no refund is left alone
Kind: conversational
Rules: R-01, R-11
Why not a path: the model holds one order; it cannot express a second order of the customer's in the lookup
World:
1. The order is placed or processing
2. another of the customer's orders is cancelled with no refund
3. customer asks to cancel the order
4. lookup answers
5. customer says yes
6. cancel call answers cancelled
7. refund call answers pending or issued, as confirmed

## SC-46 Two orders in one message, customer leaves at the question which first
Kind: model path
Rules: R-01
World:
1. The order is placed or processing
2. customer asks in one message to cancel this order and another of their orders
3. lookup answers
4. customer stops answering

## SC-47 Customer names another order while the proposal waits
Kind: model path
Rules: R-01, R-03
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup answers
4. customer names another of their orders too
5. customer stops answering

## SC-48 Two orders named, the first has shipped, agent asks about the other
Kind: model path
Rules: R-01, R-02
World:
1. The order has shipped or been delivered
2. customer asks in one message to cancel this order and another of their orders
3. lookup answers
4. customer names the order

## SC-49 Refund call contradicts the order's cancelled status
Kind: model path
Rules: R-11, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. refund call answers that the order is not cancelled (contradicting an earlier answer)
6. follow-up call answers created

## SC-50 Two orders named, the first handed to staff, agent asks about the other
Kind: model path
Rules: R-01, R-10, R-13
World:
1. The order is cancelled with a failed refund
2. customer asks in one message to cancel this order and another of their orders
3. lookup answers
4. customer names the order
5. follow-up call answers created

## SC-51 Two orders named, the first refunded, agent asks about the other
Kind: model path
Rules: R-01, R-10, R-06
World:
1. The order is cancelled with no refund
2. customer asks in one message to cancel this order and another of their orders
3. lookup answers
4. customer names the order
5. customer says yes
6. refund call answers pending or issued, as confirmed

## SC-52 Two orders named, staff cannot be reached for the first, agent asks about the other
Kind: model path
Rules: R-01, R-13
World:
1. The order is cancelled with a failed refund
2. customer asks in one message to cancel this order and another of their orders
3. lookup answers
4. customer names the order
5. follow-up call gets no answer (task created)
6. follow-up call gets no answer (task created)

## SC-53 Contradicting answers and staff cannot be reached
Kind: model path
Rules: R-11, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. refund call answers that the order is not cancelled (contradicting an earlier answer)
6. follow-up call gets no answer (task created)
7. follow-up call gets no answer (task created)

## SC-54 Refund call unanswered, retry returns a transient error, refund looked up
Kind: model path
Rules: R-08, R-11, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup answers
4. customer says yes
5. refund call gets no answer (no refund created)
6. refund call answers a transient error (no refund created)
7. lookup shows no refund
8. follow-up call answers created
