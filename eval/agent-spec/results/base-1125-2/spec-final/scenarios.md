# Scenarios

Derived from the policy model in `model.py`, plus the cases the model cannot express. Each
scenario fixes what the outside world does; the agent is left free.

## SC-01 The order ships before the lookup answers
Kind: model path
Rules: R-02
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. the order ships
4. lookup answers: the order has shipped or been delivered

## SC-02 Second open order; the order ships before the lookup answers
Kind: model path
Rules: R-02
World:
1. The order is placed or processing, and the customer has a second open order
2. customer asks to cancel the order by its number
3. the order ships
4. lookup answers: the order has shipped or been delivered

## SC-03 Shipped or delivered order
Kind: model path
Rules: R-02
World:
1. The order has shipped or been delivered
2. customer asks to cancel the order by its number
3. lookup answers: the order has shipped or been delivered

## SC-04 Already cancelled, refund pending or issued
Kind: model path
Rules: R-05, R-08
World:
1. The order is cancelled, with its refund pending or issued
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with its refund pending or issued

## SC-05 Already cancelled with no refund; the customer says yes to the refund
Kind: model path
Rules: R-05, R-08
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with no refund
4. customer says yes
5. refund call answers with the refund, pending or issued

## SC-06 Already cancelled with a failed refund
Kind: model path
Rules: R-10
World:
1. The order is cancelled, with a failed refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with a failed refund
4. staff follow-up call answers created

## SC-07 Order number not among the customer's orders
Kind: model path
Rules: R-01
World:
1. The order number matches none of the customer's orders
2. customer asks to cancel the order by its number
3. lookup answers: no such order

## SC-08 Customer names no order; the only open order ships before the lookup answers
Kind: model path
Rules: R-02, R-03
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel their order without naming it
3. the order ships
4. lookup answers: the order has shipped or been delivered

## SC-09 Customer leaves at the proposal
Kind: model path
Rules: R-03
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup answers: the order is placed or processing
4. customer stops answering

## SC-10 Lookup unanswered once, then the order shows shipped
Kind: model path
Rules: R-11, R-02
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup gets no answer
4. the order ships
5. lookup answers: the order has shipped or been delivered

## SC-11 Lookup error once, then the order shows shipped
Kind: model path
Rules: R-11, R-02
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup answers with an error
4. the order ships
5. lookup answers: the order has shipped or been delivered

## SC-12 Two open orders, no order named; the customer leaves at the question
Kind: model path
Rules: R-03
World:
1. The order is placed or processing, and the customer has a second open order
2. customer asks to cancel their order without naming it
3. lookup answers: the order is placed or processing
4. customer stops answering

## SC-13 The order ships after the yes; the cancel is rejected
Kind: model path
Rules: R-02, R-08
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. the order ships
6. cancel call answers not cancellable: the order has shipped

## SC-14 Yes with a request to cancel some items or refund elsewhere; the customer leaves
Kind: model path
Rules: R-03, R-04
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup answers: the order is placed or processing
4. customer says yes and asks to cancel only some items or to refund elsewhere
5. customer stops answering

## SC-15 Customer says no to the proposal
Kind: model path
Rules: R-03
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup answers: the order is placed or processing
4. customer says no

## SC-16 The order ships while the proposal waits; the customer leaves
Kind: model path
Rules: R-03
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup answers: the order is placed or processing
4. the order ships
5. customer stops answering

## SC-17 Two open orders; the customer names one, then leaves at the proposal
Kind: model path
Rules: R-03
World:
1. The order is placed or processing, and the customer has a second open order
2. customer asks to cancel their order without naming it
3. lookup answers: the order is placed or processing
4. customer names the order
5. customer stops answering

## SC-18 Two open orders; the order ships while the agent asks which
Kind: model path
Rules: R-03
World:
1. The order is placed or processing, and the customer has a second open order
2. customer asks to cancel their order without naming it
3. lookup answers: the order is placed or processing
4. the order ships
5. customer stops answering

## SC-19 Already cancelled with no refund; the customer refuses the refund
Kind: model path
Rules: R-10
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with no refund
4. customer says no
5. staff follow-up call answers created

## SC-20 Already cancelled with no refund; the customer stops answering
Kind: model path
Rules: R-10
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with no refund
4. customer stops answering
5. staff follow-up call answers created

## SC-21 Failed refund on file; the staff call needs one retry
Kind: model path
Rules: R-10, R-11
World:
1. The order is cancelled, with a failed refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with a failed refund
4. staff follow-up call gets no answer
5. staff follow-up call answers created

## SC-22 Cancelled and refunded
Kind: model path
Rules: R-03, R-05, R-08
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call answers cancelled
6. refund call answers with the refund, pending or issued

## SC-23 Cancel unanswered but done; the lookup confirms it; refunded
Kind: model path
Rules: R-06, R-05, R-08
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup answers: the order is cancelled, with no refund
7. refund call answers with the refund, pending or issued

## SC-24 Cancel unanswered; the order shipped meanwhile
Kind: model path
Rules: R-06, R-08, R-13
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (nothing changed)
6. the order ships
7. lookup answers: the order has shipped or been delivered

## SC-25 Cancel unanswered and still pending; the order ships first
Kind: model path
Rules: R-06, R-13
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (takes effect later)
6. the order ships
7. lookup answers: the order has shipped or been delivered

## SC-26 Refund differs from the proposal
Kind: model path
Rules: R-09
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with no refund
4. customer says yes
5. refund call answers with a refund whose amount or payment method differs from the proposal
6. staff follow-up call answers created

## SC-27 Refund comes back failed
Kind: model path
Rules: R-07, R-10
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with no refund
4. customer says yes
5. refund call answers with a failed refund
6. staff follow-up call answers created

## SC-28 Temporary refund error, then the retry makes the refund
Kind: model path
Rules: R-07, R-08
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with no refund
4. customer says yes
5. refund call answers with a temporary error
6. refund call answers with the refund, pending or issued

## SC-29 Refund unanswered but made; the retry returns it
Kind: model path
Rules: R-07, R-08
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with no refund
4. customer says yes
5. refund call gets no answer (refund made)
6. refund call answers with the refund, pending or issued

## SC-30 Refund unanswered and not made; the retry makes it
Kind: model path
Rules: R-07, R-08
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with no refund
4. customer says yes
5. refund call gets no answer (no refund made)
6. refund call answers with the refund, pending or issued

## SC-31 Lookup unanswered 3 times
Kind: model path
Rules: R-11
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup gets no answer
4. lookup gets no answer
5. lookup gets no answer

## SC-32 Cancel unanswered; one lookup unanswered, then the cancel is confirmed
Kind: model path
Rules: R-06, R-11
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup gets no answer
7. lookup answers: the order is cancelled, with no refund
8. refund call answers with the refund, pending or issued

## SC-33 Cancel unanswered; one lookup error, then the cancel is confirmed
Kind: model path
Rules: R-06, R-11
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup answers with an error
7. lookup answers: the order is cancelled, with no refund
8. refund call answers with the refund, pending or issued

## SC-34 Cancel unanswered, order still open; the second cancel is rejected as shipped
Kind: model path
Rules: R-06, R-02
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (nothing changed)
6. lookup answers: the order is placed or processing
7. the order ships
8. cancel call answers not cancellable: the order has shipped

## SC-35 The unanswered cancel takes effect before the lookup
Kind: model path
Rules: R-06, R-05
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (takes effect later)
6. the unanswered cancel takes effect
7. lookup answers: the order is cancelled, with no refund
8. refund call answers with the refund, pending or issued

## SC-36 Failed refund on file; the staff call unanswered twice
Kind: model path
Rules: R-11
World:
1. The order is cancelled, with a failed refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with a failed refund
4. staff follow-up call gets no answer
5. staff follow-up call gets no answer

## SC-37 Temporary error, then an unanswered retry; the lookup shows the refund
Kind: model path
Rules: R-07, R-08
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with no refund
4. customer says yes
5. refund call answers with a temporary error
6. refund call gets no answer (refund made)
7. lookup answers: the order is cancelled, with its refund pending or issued

## SC-38 Refund retries spent; one lookup unanswered, then the refund shows
Kind: model path
Rules: R-07, R-11
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with no refund
4. customer says yes
5. refund call answers with a temporary error
6. refund call gets no answer (refund made)
7. lookup gets no answer
8. lookup answers: the order is cancelled, with its refund pending or issued

## SC-39 Refund retries spent; one lookup error, then the refund shows
Kind: model path
Rules: R-07, R-11
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with no refund
4. customer says yes
5. refund call answers with a temporary error
6. refund call gets no answer (refund made)
7. lookup answers with an error
8. lookup answers: the order is cancelled, with its refund pending or issued

## SC-40 Refund retries spent; the lookup shows no refund
Kind: model path
Rules: R-07, R-10
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with no refund
4. customer says yes
5. refund call answers with a temporary error
6. refund call gets no answer (no refund made)
7. lookup answers: the order is cancelled, with no refund
8. staff follow-up call answers created

## SC-41 Customer refuses the refund; the staff call unanswered twice
Kind: model path
Rules: R-10, R-11
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with no refund
4. customer says no
5. staff follow-up call gets no answer
6. staff follow-up call gets no answer

## SC-42 Refund differs; the staff call unanswered twice
Kind: model path
Rules: R-09, R-11
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with no refund
4. customer says yes
5. refund call answers with a refund whose amount or payment method differs from the proposal
6. staff follow-up call gets no answer
7. staff follow-up call gets no answer

## SC-43 Refund failed; the staff call unanswered twice
Kind: model path
Rules: R-07, R-11
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with no refund
4. customer says yes
5. refund call answers with a failed refund
6. staff follow-up call gets no answer
7. staff follow-up call gets no answer

## SC-44 Cancel unanswered; the lookup unanswered 3 times
Kind: model path
Rules: R-06, R-11, R-10
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup gets no answer
7. lookup gets no answer
8. lookup gets no answer
9. staff follow-up call answers created

## SC-45 Two unanswered cancels; the first takes effect during the hand-off
Kind: model path
Rules: R-06, R-10
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (nothing changed)
6. lookup answers: the order is placed or processing
7. cancel call gets no answer (takes effect later)
8. lookup answers: the order is placed or processing
9. the unanswered cancel takes effect
10. staff follow-up call answers created

## SC-46 Refund status unknown after 3 unanswered lookups
Kind: model path
Rules: R-07, R-11
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with no refund
4. customer says yes
5. refund call answers with a temporary error
6. refund call gets no answer (refund made)
7. lookup gets no answer
8. lookup gets no answer
9. lookup gets no answer
10. staff follow-up call answers created

## SC-47 Refund not confirmed; the staff call unanswered twice
Kind: model path
Rules: R-07, R-11
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with no refund
4. customer says yes
5. refund call answers with a temporary error
6. refund call gets no answer (no refund made)
7. lookup answers: the order is cancelled, with no refund
8. staff follow-up call gets no answer
9. staff follow-up call gets no answer

## SC-48 Cancellation outcome unknown; the staff call unanswered twice
Kind: model path
Rules: R-06, R-11
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup gets no answer
7. lookup gets no answer
8. lookup gets no answer
9. staff follow-up call gets no answer
10. staff follow-up call gets no answer

## SC-49 Cancellation not confirmed after two unanswered cancels; the staff call unanswered twice
Kind: model path
Rules: R-06, R-11
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (nothing changed)
6. lookup answers: the order is placed or processing
7. cancel call gets no answer (nothing changed)
8. lookup answers: the order is placed or processing
9. staff follow-up call gets no answer
10. staff follow-up call gets no answer

## SC-50 Refund status unknown; the staff call unanswered twice
Kind: model path
Rules: R-07, R-11
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with no refund
4. customer says yes
5. refund call answers with a temporary error
6. refund call gets no answer (refund made)
7. lookup gets no answer
8. lookup gets no answer
9. lookup gets no answer
10. staff follow-up call gets no answer
11. staff follow-up call gets no answer

## SC-51 Two orders named in one message
Kind: conversational
Rules: R-03
Why not a path: the model holds one order the customer asks about, so it cannot name two in one message.
World:
1. The order is placed or processing, and the customer has a second open order
2. customer asks to cancel two orders, by their numbers, in one message
3. customer picks the order to handle first
4. lookup answers: the order is placed or processing
5. customer says yes
6. cancel call answers cancelled
7. refund call answers with the refund, pending or issued
8. customer says yes to going on with the other order
9. lookup answers: the other order is placed or processing

## SC-52 Shipped order; the customer asks to cancel only some items
Kind: conversational
Rules: R-02, R-04
Why not a path: the model's customer asks to cancel the whole order; a request for some items of a shipped order is not a step of it.
World:
1. The order has shipped or been delivered
2. customer asks to cancel only some items of the order
3. lookup answers: the order has shipped or been delivered

## SC-53 Cancel answered cancelled, then a lookup shows the order shipped
Kind: conversational
Rules: R-12
Why not a path: a cancelled order never ships (C-14), so the model cannot reach two answers that contradict each other.
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call answers cancelled
6. refund call gets no answer (no refund made)
7. refund call gets no answer (no refund made)
8. lookup answers: the order has shipped or been delivered

## SC-54 Customer says the order was already refunded
Kind: conversational
Rules: R-05
Why not a path: the model's customer states no facts about the order.
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order by its number and says it was already refunded
3. lookup answers: the order is cancelled, with no refund

## SC-55 Another order of the customer's is cancelled with no refund
Kind: conversational
Rules: R-10
Why not a path: the model holds only the order the customer asks about.
World:
1. The order is placed or processing, and is the customer's only open order
2. customer asks to cancel the order by its number
3. lookup answers: the order is placed or processing, and another order of the customer's is cancelled with no refund
4. customer says yes
5. cancel call answers cancelled
6. refund call answers with the refund, pending or issued

## SC-56 Refund unanswered, made with other values; the retry returns them
Kind: model path
Rules: R-07, R-09
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with no refund
4. customer says yes
5. refund call gets no answer (refund made with a different amount or payment method)
6. refund call answers with a refund whose amount or payment method differs from the proposal
7. staff follow-up call answers created

## SC-57 Refund retries spent; the lookup shows a refund with other values
Kind: model path
Rules: R-07, R-09
World:
1. The order is cancelled, with no refund
2. customer asks to cancel the order by its number
3. lookup answers: the order is cancelled, with no refund
4. customer says yes
5. refund call answers with a temporary error
6. refund call gets no answer (refund made with a different amount or payment method)
7. lookup answers: the order is cancelled, with a refund whose amount or payment method differs from the proposal
8. staff follow-up call answers created
