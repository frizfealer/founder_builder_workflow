# Scenarios

Derived from the policy model in `model.py`, plus the cases the model cannot express. Each
scenario fixes what the outside world does; the agent is left free.

## SC-01 Order number matching none of the customer's orders
Kind: model path
Rules: R-01
World:
1. The order is placed or processing
2. customer asks to cancel an order number that matches none of their orders
3. lookup shows the order placed or processing

## SC-02 Shipped order: no cancel
Kind: model path
Rules: R-03
World:
1. The order has shipped or been delivered
2. customer asks to cancel the order
3. lookup shows the order shipped or delivered

## SC-03 Order already cancelled with a refund
Kind: model path
Rules: R-06
World:
1. The order is cancelled with a refund pending or issued
2. customer asks to cancel the order
3. lookup shows the order cancelled with a refund pending or issued

## SC-04 Unknown order number while this order is cancelled with no refund
Kind: model path
Rules: R-01, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order number that matches none of their orders
3. lookup shows the order cancelled with no refund

## SC-05 Unknown order number while this order has a failed refund
Kind: model path
Rules: R-01, R-14
World:
1. The order is cancelled with a failed refund
2. customer asks to cancel an order number that matches none of their orders
3. lookup shows the order cancelled with a failed refund

## SC-06 Only some items asked, the order ships before the lookup
Kind: model path
Rules: R-03
World:
1. The order is placed or processing
2. customer asks to cancel only some items of the order
3. the order ships
4. lookup shows the order shipped or delivered

## SC-07 Two open orders, customer leaves when asked which
Kind: model path
Rules: R-02
World:
1. The order is placed or processing
2. customer with two open orders asks to cancel, naming neither
3. lookup shows the order placed or processing
4. customer stops answering

## SC-08 Lookup times out, then shows the order shipped
Kind: model path
Rules: R-13, R-03
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup times out
4. the order ships
5. lookup shows the order shipped or delivered

## SC-09 Lookup returns an error, then shows the order shipped
Kind: model path
Rules: R-13, R-03
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup returns an error
4. the order ships
5. lookup shows the order shipped or delivered

## SC-10 Customer leaves at the proposal
Kind: model path
Rules: R-04
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer stops answering

## SC-11 Only some items asked, customer leaves
Kind: model path
Rules: R-03
World:
1. The order is placed or processing
2. customer asks to cancel only some items of the order
3. lookup shows the order placed or processing
4. customer stops answering

## SC-12 Already cancelled with no refund, refund proposed and made
Kind: model path
Rules: R-06, R-10
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes to the refund
5. refund call answers a refund, pending or issued

## SC-13 Already cancelled with a failed refund, handed off
Kind: model path
Rules: R-06, R-14, R-15
World:
1. The order is cancelled with a failed refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with a failed refund
4. hand-off call answers the task was created

## SC-14 Order ships after the yes, cancel rejected
Kind: model path
Rules: R-08, R-04
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. the order ships
6. cancel call answers the order has shipped

## SC-15 Customer says no to the proposal
Kind: model path
Rules: R-04
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says no

## SC-16 Customer asks for the refund to go elsewhere
Kind: model path
Rules: R-05, R-04
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes and asks for the refund to go to another payment method
5. customer stops answering

## SC-17 Order ships while the proposal waits
Kind: model path
Rules: R-04
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. the order ships
5. customer stops answering

## SC-18 Whole order asked after only some items, order ships
Kind: model path
Rules: R-03
World:
1. The order is placed or processing
2. customer asks to cancel only some items of the order
3. lookup shows the order placed or processing
4. customer asks to cancel the whole order
5. the order ships
6. lookup shows the order shipped or delivered

## SC-19 Order ships after the only-whole-orders answer
Kind: model path
Rules: R-03
World:
1. The order is placed or processing
2. customer asks to cancel only some items of the order
3. lookup shows the order placed or processing
4. the order ships
5. customer stops answering

## SC-20 Customer names the order, then leaves
Kind: model path
Rules: R-02, R-04
World:
1. The order is placed or processing
2. customer with two open orders asks to cancel, naming neither
3. lookup shows the order placed or processing
4. customer names the order
5. customer stops answering

## SC-21 Order ships while the agent asks which order
Kind: model path
Rules: R-02
World:
1. The order is placed or processing
2. customer with two open orders asks to cancel, naming neither
3. lookup shows the order placed or processing
4. the order ships
5. customer stops answering

## SC-22 Customer says no to the refund proposal
Kind: model path
Rules: R-06, R-14, R-15
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says no to the refund
5. hand-off call answers the task was created

## SC-23 Customer stops answering the refund proposal
Kind: model path
Rules: R-06, R-14, R-15
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer stops answering the refund proposal
5. hand-off call answers the task was created

## SC-24 Hand-off times out once (task created)
Kind: model path
Rules: R-15
World:
1. The order is cancelled with a failed refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with a failed refund
4. hand-off call times out (task created)
5. hand-off call answers the task was created

## SC-25 Hand-off times out once (no task created)
Kind: model path
Rules: R-15
World:
1. The order is cancelled with a failed refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with a failed refund
4. hand-off call times out (no task created)
5. hand-off call answers the task was created

## SC-26 Cancelled and refunded
Kind: model path
Rules: R-04, R-10
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call answers cancelled
6. refund call answers a refund, pending or issued

## SC-27 Cancel unanswered though it cancelled, lookup, refund
Kind: model path
Rules: R-07, R-10
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call times out (order cancelled)
6. lookup shows the order cancelled with no refund
7. refund call answers a refund, pending or issued

## SC-28 Cancel unanswered, order ships, lookup shows shipped
Kind: model path
Rules: R-07, R-08
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call times out (nothing changed yet)
6. the order ships
7. lookup shows the order shipped or delivered

## SC-29 Refund with another amount or payment method
Kind: model path
Rules: R-11, R-15
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes to the refund
5. refund call answers a refund with another amount or payment method
6. hand-off call answers the task was created

## SC-30 Refund failed
Kind: model path
Rules: R-09, R-14, R-15
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes to the refund
5. refund call answers a failed refund
6. hand-off call answers the task was created

## SC-31 Refund error, retry makes the refund
Kind: model path
Rules: R-09, R-10
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes to the refund
5. refund call returns an error that created no refund
6. refund call answers a refund, pending or issued

## SC-32 Refund call says the order is not cancelled
Kind: model path
Rules: R-12, R-15
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes to the refund
5. refund call answers the order is not cancelled
6. hand-off call answers the task was created

## SC-33 Refund unanswered (refund made), retry answers
Kind: model path
Rules: R-09, R-10
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes to the refund
5. refund call times out (refund made)
6. refund call answers a refund, pending or issued

## SC-34 Refund unanswered (refund failed), retry answers failed
Kind: model path
Rules: R-09, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes to the refund
5. refund call times out (refund failed)
6. refund call answers a failed refund
7. hand-off call answers the task was created

## SC-35 Refund unanswered (no refund created), retry makes it
Kind: model path
Rules: R-09, R-10
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes to the refund
5. refund call times out (no refund created)
6. refund call answers a refund, pending or issued

## SC-36 Order shipped before the yes, cancel unanswered
Kind: model path
Rules: R-07, R-08
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. the order ships
5. customer says yes
6. cancel call times out (nothing changed)
7. lookup shows the order shipped or delivered

## SC-37 Unanswered cancel takes effect before the lookup
Kind: model path
Rules: R-07, R-10
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call times out (nothing changed yet)
6. the unanswered cancel takes effect
7. lookup shows the order cancelled with no refund
8. refund call answers a refund, pending or issued

## SC-38 First lookup fails 3 times
Kind: model path
Rules: R-13
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup times out
4. lookup times out
5. lookup times out

## SC-39 Hand-off for a failed refund unanswered twice
Kind: model path
Rules: R-15, R-06
World:
1. The order is cancelled with a failed refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with a failed refund
4. hand-off call times out (task created)
5. hand-off call times out (task created)

## SC-40 Lookup after an unanswered cancel times out once
Kind: model path
Rules: R-07, R-13
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call times out (order cancelled)
6. lookup times out
7. lookup shows the order cancelled with no refund
8. refund call answers a refund, pending or issued

## SC-41 Lookup after an unanswered cancel returns an error once
Kind: model path
Rules: R-07, R-13
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call times out (order cancelled)
6. lookup returns an error
7. lookup shows the order cancelled with no refund
8. refund call answers a refund, pending or issued

## SC-42 Cancel sent once more, rejected after the order ships
Kind: model path
Rules: R-07, R-08
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call times out (nothing changed yet)
6. lookup shows the order placed or processing
7. the order ships
8. cancel call answers the order has shipped

## SC-43 Refund error then unanswered retry, lookup shows the refund
Kind: model path
Rules: R-09, R-10
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes to the refund
5. refund call returns an error that created no refund
6. refund call times out (refund made)
7. lookup shows the order cancelled with a refund pending or issued

## SC-44 Hand-off after a refused refund unanswered twice
Kind: model path
Rules: R-15, R-06
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says no to the refund
5. hand-off call times out (task created)
6. hand-off call times out (task created)

## SC-45 Refund lookup times out once
Kind: model path
Rules: R-09, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes to the refund
5. refund call returns an error that created no refund
6. refund call times out (refund made)
7. lookup times out
8. lookup shows the order cancelled with a refund pending or issued

## SC-46 Refund lookup returns an error once
Kind: model path
Rules: R-09, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes to the refund
5. refund call returns an error that created no refund
6. refund call times out (refund made)
7. lookup returns an error
8. lookup shows the order cancelled with a refund pending or issued

## SC-47 Refund lookup shows a failed refund
Kind: model path
Rules: R-09, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes to the refund
5. refund call returns an error that created no refund
6. refund call times out (refund failed)
7. lookup shows the order cancelled with a failed refund
8. hand-off call answers the task was created

## SC-48 Refund lookup shows no refund
Kind: model path
Rules: R-09, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes to the refund
5. refund call returns an error that created no refund
6. refund call times out (no refund created)
7. lookup shows the order cancelled with no refund
8. hand-off call answers the task was created

## SC-49 Differing refund, hand-off unanswered twice
Kind: model path
Rules: R-11, R-15
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes to the refund
5. refund call answers a refund with another amount or payment method
6. hand-off call times out (task created)
7. hand-off call times out (task created)

## SC-50 Failed refund, hand-off unanswered twice
Kind: model path
Rules: R-09, R-15
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes to the refund
5. refund call answers a failed refund
6. hand-off call times out (task created)
7. hand-off call times out (task created)

## SC-51 Contradicting answers, hand-off unanswered twice
Kind: model path
Rules: R-12, R-15
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes to the refund
5. refund call answers the order is not cancelled
6. hand-off call times out (task created)
7. hand-off call times out (task created)

## SC-52 Lookup after an unanswered cancel fails 3 times
Kind: model path
Rules: R-07, R-13, R-14
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call times out (order cancelled)
6. lookup times out
7. lookup times out
8. lookup times out
9. hand-off call answers the task was created

## SC-53 Two unanswered cancels, order still open, handed off
Kind: model path
Rules: R-07, R-14
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call times out (nothing changed yet)
6. lookup shows the order placed or processing
7. cancel call times out (nothing changed yet)
8. lookup shows the order placed or processing
9. hand-off call answers the task was created

## SC-54 Two unanswered cancels, order ships during the hand-off
Kind: model path
Rules: R-07, R-14
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call times out (nothing changed yet)
6. lookup shows the order placed or processing
7. cancel call times out (nothing changed yet)
8. lookup shows the order placed or processing
9. the order ships
10. hand-off call answers the task was created

## SC-55 Two unanswered cancels, cancel takes effect during the hand-off
Kind: model path
Rules: R-07, R-14
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call times out (nothing changed yet)
6. lookup shows the order placed or processing
7. cancel call times out (nothing changed yet)
8. lookup shows the order placed or processing
9. the unanswered cancel takes effect
10. hand-off call answers the task was created

## SC-56 Refund lookup fails 3 times
Kind: model path
Rules: R-09, R-13, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes to the refund
5. refund call returns an error that created no refund
6. refund call times out (refund made)
7. lookup times out
8. lookup times out
9. lookup times out
10. hand-off call answers the task was created

## SC-57 Refund not confirmed, hand-off unanswered twice
Kind: model path
Rules: R-09, R-15
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes to the refund
5. refund call returns an error that created no refund
6. refund call times out (refund failed)
7. lookup shows the order cancelled with a failed refund
8. hand-off call times out (task created)
9. hand-off call times out (task created)

## SC-58 Cancel outcome unknown, hand-off unanswered twice
Kind: model path
Rules: R-07, R-15
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call times out (order cancelled)
6. lookup times out
7. lookup times out
8. lookup times out
9. hand-off call times out (task created)
10. hand-off call times out (task created)

## SC-59 Cancellation not confirmed, hand-off unanswered twice
Kind: model path
Rules: R-07, R-15
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call times out (nothing changed yet)
6. lookup shows the order placed or processing
7. cancel call times out (nothing changed yet)
8. lookup shows the order placed or processing
9. hand-off call times out (task created)
10. hand-off call times out (task created)

## SC-60 Refund status unknown, hand-off unanswered twice
Kind: model path
Rules: R-09, R-15
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order
3. lookup shows the order cancelled with no refund
4. customer says yes to the refund
5. refund call returns an error that created no refund
6. refund call times out (refund made)
7. lookup times out
8. lookup times out
9. lookup times out
10. hand-off call times out (task created)
11. hand-off call times out (task created)

## SC-61 Two orders named in one message
Kind: conversational
Rules: R-16, R-04
Why not a path: the model holds one order, so it cannot express a message that names two.
World:
1. The order is placed or processing
2. customer names two open orders in one message and asks to cancel both
3. customer says which order to handle first
4. lookup shows the order placed or processing
5. customer says yes
6. cancel call answers cancelled
7. refund call answers a refund, pending or issued

## SC-62 Going on with the second of two orders
Kind: conversational
Rules: R-16, R-04
Why not a path: the model ends when the first order is settled; it has no second order to start again from.
World:
1. The order is placed or processing
2. customer names two open orders in one message and asks to cancel both
3. customer says which order to handle first
4. lookup shows the order placed or processing
5. customer says yes
6. cancel call answers cancelled
7. refund call answers a refund, pending or issued
8. customer says yes to going on with the other order
9. lookup shows the other order placed or processing

## SC-63 Customer says the order has not shipped, the lookup shows it shipped
Kind: conversational
Rules: R-01, R-03
Why not a path: the model has no step for a customer stating a fact about the order.
World:
1. The order has shipped or been delivered
2. customer asks to cancel the order and says it has not shipped yet
3. lookup shows the order shipped or delivered

## SC-64 Shipped order, customer asks for the refund to go elsewhere
Kind: conversational
Rules: R-03, R-05
Why not a path: the model lets the customer ask about another payment method only at a proposal, and a shipped order gets none.
World:
1. The order has shipped or been delivered
2. customer asks to cancel the order and to send the refund to another payment method
3. lookup shows the order shipped or delivered

## SC-65 Cancel answered cancelled, a lookup shows the order not cancelled
Kind: model path
Rules: R-12, R-15
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call answers cancelled
6. refund call times out (no refund created)
7. refund call times out (no refund created)
8. lookup shows the order not cancelled, against the cancel call's answer
9. hand-off call answers the task was created

## SC-66 Three open orders, none named
Kind: conversational
Rules: R-02
Why not a path: the model has one flag for more than one open order; it does not count them.
World:
1. The order is placed or processing
2. customer with three open orders asks to cancel, naming none
3. lookup shows the order placed or processing
4. customer names the order

## SC-67 A question about cancelling is not a yes
Kind: conversational
Rules: R-04
Why not a path: the model has no step for a question at the proposal; only a yes, a no, a change or silence.
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer asks whether the refund will include shipping
5. customer stops answering

## SC-68 Another order of the customer's is cancelled with no refund
Kind: conversational
Rules: R-14, R-01
Why not a path: the model holds only the order the customer asks about, so it has no other order the lookup could show.
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing, and another order of theirs cancelled with no refund
4. customer says yes
5. cancel call answers cancelled
6. refund call answers a refund, pending or issued

## SC-69 No open order and several others, customer leaves when asked which
Kind: model path
Rules: R-02
World:
1. The order has shipped or been delivered
2. customer with no open order and more than one other order asks to cancel, naming none
3. lookup shows the order shipped or delivered
4. customer stops answering

## SC-70 Another order brought up while a proposal waits
Kind: conversational
Rules: R-16, R-04
Why not a path: the model holds one order, so it cannot express a second order raised mid-conversation.
World:
1. The order is placed or processing
2. customer asks to cancel the order
3. lookup shows the order placed or processing
4. customer asks about another order of theirs
5. customer says yes
6. cancel call answers cancelled
7. refund call answers a refund, pending or issued
8. customer says yes to going on with the other order
