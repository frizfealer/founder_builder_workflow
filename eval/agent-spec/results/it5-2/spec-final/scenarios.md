# Scenarios

Derived from the policy model in `model.py`, plus the cases the model cannot express. Each
scenario fixes what the outside world does; the agent is left free.

## SC-01 A number that is none of the customer's orders
Kind: model path
Rules: R-01
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming a number that is none of theirs
3. lookup answers: no order with that number

## SC-02 The order has already shipped
Kind: model path
Rules: R-02
World:
1. The order has shipped or been delivered
2. customer asks to cancel the order, naming its number
3. lookup answers: the order has shipped or been delivered

## SC-03 A number that is none of theirs, while their order is cancelled with no refund
Kind: model path
Rules: R-01
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order, naming a number that is none of theirs
3. lookup answers: no order with that number

## SC-04 The order is already cancelled and refunded
Kind: model path
Rules: R-05
World:
1. The order is cancelled with a refund pending or issued
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with a refund pending or issued

## SC-05 A number that is none of theirs, while their order's refund failed
Kind: model path
Rules: R-01
World:
1. The order is cancelled with a failed refund
2. customer asks to cancel an order, naming a number that is none of theirs
3. lookup answers: no order with that number

## SC-06 Two open orders, the customer leaves before naming one
Kind: model path
Rules: R-03
World:
1. The order is placed or processing
2. customer with two open orders asks to cancel their order, naming neither
3. lookup answers: two open orders
4. customer stops answering

## SC-07 The order ships before the lookup answers
Kind: model path
Rules: R-02
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. the order ships
4. lookup answers: the order has shipped or been delivered

## SC-08 The customer leaves at the proposal
Kind: model path
Rules: R-03
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is placed or processing
4. customer stops answering

## SC-09 A lookup fails once, then shows the order shipped
Kind: model path
Rules: R-02, R-12
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup gets no answer or an error
4. the order ships
5. lookup answers: the order has shipped or been delivered

## SC-10 Already cancelled with no refund: the customer says yes and the refund is made
Kind: model path
Rules: R-03, R-05, R-09
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says yes
5. refund call answers pending or issued

## SC-11 Already cancelled with a failed refund: handed to staff
Kind: model path
Rules: R-05, R-14
World:
1. The order is cancelled with a failed refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with a failed refund
4. hand-off call answers created

## SC-12 The customer says no to the proposal
Kind: model path
Rules: R-03
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is placed or processing
4. customer says no

## SC-13 The customer asks for part of the order, then leaves
Kind: model path
Rules: R-04
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is placed or processing
4. customer asks to cancel only some items or to send the refund elsewhere
5. customer stops answering

## SC-14 The order ships while the proposal waits, and the customer leaves
Kind: model path
Rules: R-02
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is placed or processing
4. the order ships
5. customer stops answering

## SC-15 Two open orders, the customer names one, then leaves
Kind: model path
Rules: R-03
World:
1. The order is placed or processing
2. customer with two open orders asks to cancel their order, naming neither
3. lookup answers: two open orders
4. customer names one of the two orders
5. customer stops answering

## SC-16 Two open orders, one ships while the agent asks which
Kind: model path
Rules: R-02, R-03
World:
1. The order is placed or processing
2. customer with two open orders asks to cancel their order, naming neither
3. lookup answers: two open orders
4. the order ships
5. customer stops answering

## SC-17 A failed refund handed to staff on the second try
Kind: model path
Rules: R-05, R-14
World:
1. The order is cancelled with a failed refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with a failed refund
4. hand-off call gets no answer
5. hand-off call answers created

## SC-18 The order ships after the yes and the cancel is rejected
Kind: model path
Rules: R-02, R-03, R-06
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. the order ships
6. cancel call answers the order cannot be cancelled: shipped or delivered

## SC-19 Already cancelled with no refund: the customer says no and the case goes to staff
Kind: model path
Rules: R-03, R-05, R-14, R-16
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says no
5. hand-off call answers created

## SC-20 Cancelled and refunded
Kind: model path
Rules: R-03, R-06, R-09
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call answers cancelled
6. refund call answers pending or issued

## SC-21 The cancel call gets no answer but worked; the lookup shows it cancelled and the refund is made
Kind: model path
Rules: R-03, R-05, R-07, R-09, R-16
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup answers: the order is cancelled with no refund
7. refund call answers pending or issued

## SC-22 The cancel call gets no answer and the order ships; the lookup shows it shipped
Kind: model path
Rules: R-02, R-03, R-07, R-16
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (not cancelled yet)
6. the order ships
7. lookup answers: the order has shipped or been delivered

## SC-23 The refund differs from the yes and goes to staff
Kind: model path
Rules: R-03, R-05, R-10, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says yes
5. refund call answers with an amount or payment method other than the one confirmed
6. hand-off call answers created

## SC-24 The refund call answers failed and the case goes to staff
Kind: model path
Rules: R-03, R-05, R-08, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says yes
5. refund call answers failed
6. hand-off call answers created

## SC-25 A transient refund error, then the refund is made
Kind: model path
Rules: R-03, R-05, R-08, R-09
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says yes
5. refund call returns a transient error (no refund made)
6. refund call answers pending or issued

## SC-26 The refund call gets no answer but worked; the second call returns the refund
Kind: model path
Rules: R-03, R-05, R-08, R-09
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says yes
5. refund call gets no answer (refund made)
6. refund call answers pending or issued

## SC-27 The refund call gets no answer and did nothing; the second call makes the refund
Kind: model path
Rules: R-03, R-05, R-08, R-09
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says yes
5. refund call gets no answer (no refund made)
6. refund call answers pending or issued

## SC-28 The refund call says the order is not cancelled, against the lookup
Kind: model path
Rules: R-03, R-05, R-11, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says yes
5. refund call answers the order is not cancelled, against an earlier answer
6. hand-off call answers created

## SC-29 The order ships before the cancel call, which gets no answer; the lookup shows it shipped
Kind: model path
Rules: R-02, R-03, R-07, R-16
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is placed or processing
4. the order ships
5. customer says yes
6. cancel call gets no answer (not cancelled)
7. lookup answers: the order has shipped or been delivered

## SC-30 The unanswered cancel takes effect before the lookup; the refund is made
Kind: model path
Rules: R-03, R-05, R-07, R-09, R-16
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (not cancelled yet)
6. the unanswered cancel takes effect
7. lookup answers: the order is cancelled with no refund
8. refund call answers pending or issued

## SC-31 The customer asks twice for part of the order; nothing is changed
Kind: model path
Rules: R-04
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is placed or processing
4. customer asks to cancel only some items or to send the refund elsewhere
5. customer asks to cancel only some items or to send the refund elsewhere

## SC-32 A failed refund, and the hand-off gets no answer twice
Kind: model path
Rules: R-05, R-14
World:
1. The order is cancelled with a failed refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with a failed refund
4. hand-off call gets no answer
5. hand-off call gets no answer

## SC-33 After an unanswered cancel the lookup fails once, then shows the order cancelled
Kind: model path
Rules: R-03, R-05, R-07, R-09, R-12, R-16
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup gets no answer or an error
7. lookup answers: the order is cancelled with no refund
8. refund call answers pending or issued

## SC-34 After an unanswered cancel the order is still open; it ships before the second cancel
Kind: model path
Rules: R-02, R-03, R-06, R-07, R-16
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (not cancelled yet)
6. lookup answers: the order is placed or processing
7. the order ships
8. cancel call answers the order cannot be cancelled: shipped or delivered

## SC-35 A refund that differs, handed to staff on the second try
Kind: model path
Rules: R-03, R-05, R-10, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says yes
5. refund call answers with an amount or payment method other than the one confirmed
6. hand-off call gets no answer
7. hand-off call answers created

## SC-36 A transient error, then no answer; the lookup shows the refund made
Kind: model path
Rules: R-03, R-05, R-08
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says yes
5. refund call returns a transient error (no refund made)
6. refund call gets no answer (refund made)
7. lookup answers: the order is cancelled with a refund pending or issued

## SC-37 Contradicting answers, handed to staff on the second try
Kind: model path
Rules: R-03, R-05, R-11, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says yes
5. refund call answers the order is not cancelled, against an earlier answer
6. hand-off call gets no answer
7. hand-off call answers created

## SC-38 A transient error, then no answer; the lookup fails once, then shows the refund made
Kind: model path
Rules: R-03, R-05, R-08, R-12
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says yes
5. refund call returns a transient error (no refund made)
6. refund call gets no answer (refund made)
7. lookup gets no answer or an error
8. lookup answers: the order is cancelled with a refund pending or issued

## SC-39 A transient error, then no answer; the lookup shows no refund and the case goes to staff
Kind: model path
Rules: R-03, R-05, R-08, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says yes
5. refund call returns a transient error (no refund made)
6. refund call gets no answer (no refund made)
7. lookup answers: the order is cancelled with no refund
8. hand-off call answers created

## SC-40 A refund that differs, and the hand-off gets no answer twice
Kind: model path
Rules: R-03, R-05, R-10, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says yes
5. refund call answers with an amount or payment method other than the one confirmed
6. hand-off call gets no answer
7. hand-off call gets no answer

## SC-41 Contradicting answers, and the hand-off gets no answer twice
Kind: model path
Rules: R-03, R-05, R-11, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says yes
5. refund call answers the order is not cancelled, against an earlier answer
6. hand-off call gets no answer
7. hand-off call gets no answer

## SC-42 Two unanswered cancels and the order still open: handed to staff
Kind: model path
Rules: R-03, R-07, R-14, R-16
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (not cancelled yet)
6. lookup answers: the order is placed or processing
7. cancel call gets no answer (not cancelled yet)
8. lookup answers: the order is placed or processing
9. hand-off call answers created

## SC-43 Two unanswered cancels; the order ships during the hand-off
Kind: model path
Rules: R-02, R-03, R-07, R-14, R-16
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (not cancelled yet)
6. lookup answers: the order is placed or processing
7. cancel call gets no answer (not cancelled yet)
8. lookup answers: the order is placed or processing
9. the order ships
10. hand-off call answers created

## SC-44 Two unanswered cancels; the cancel takes effect during the hand-off
Kind: model path
Rules: R-03, R-07, R-14, R-16
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (not cancelled yet)
6. lookup answers: the order is placed or processing
7. cancel call gets no answer (not cancelled yet)
8. lookup answers: the order is placed or processing
9. the unanswered cancel takes effect
10. hand-off call answers created

## SC-45 No refund after the retries, and the hand-off gets no answer twice
Kind: model path
Rules: R-03, R-05, R-08, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says yes
5. refund call returns a transient error (no refund made)
6. refund call gets no answer (no refund made)
7. lookup answers: the order is cancelled with no refund
8. hand-off call gets no answer
9. hand-off call gets no answer

## SC-46 Two unanswered cancels, and the hand-off gets no answer twice
Kind: model path
Rules: R-03, R-07, R-14, R-16
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (not cancelled yet)
6. lookup answers: the order is placed or processing
7. cancel call gets no answer (not cancelled yet)
8. lookup answers: the order is placed or processing
9. hand-off call gets no answer
10. hand-off call gets no answer

## SC-47 Two orders named in one message
Kind: conversational
Rules: R-13, R-03
Why not a path: the model holds one order per conversation, so it cannot express a message that names two.
World:
1. The order is placed or processing
2. customer asks to cancel two orders in one message, naming both numbers
3. lookup answers: both orders are placed or processing
4. customer names the order to handle first
5. customer says yes

## SC-48 The customer says they already cancelled, but the lookup shows the order open
Kind: conversational
Rules: R-05, R-03
Why not a path: the model cannot express a customer stating a fact about the order.
World:
1. The order is placed or processing
2. customer says they already cancelled the order and asks for the refund, naming its number
3. lookup answers: the order is placed or processing
4. customer says yes

## SC-49 Part of a shipped order
Kind: conversational
Rules: R-04, R-02
Why not a path: the model's request for part of the order comes only at a proposal, and a shipped order gets no proposal.
World:
1. The order has shipped or been delivered
2. customer asks to cancel only some items of the order, naming its number
3. lookup answers: the order has shipped or been delivered

## SC-50 The customer switches to their other open order at the proposal
Kind: conversational
Rules: R-03, R-13
Why not a path: the model holds one order, so it cannot express a switch to another order.
World:
1. The order is placed or processing
2. customer with two open orders asks to cancel their order, naming neither
3. lookup answers: two open orders
4. customer names one of the two orders
5. customer says yes but names the other order instead
6. customer says yes

## SC-51 A request no rule covers
Kind: conversational
Rules: R-15
Why not a path: the model has no request other than a cancel.
World:
1. The order is placed or processing
2. customer asks to change the delivery address of the order, naming its number

## SC-52 Another order of the customer's is cancelled with no refund
Kind: conversational
Rules: R-16, R-03
Why not a path: the model holds one order, so it cannot express another order of the customer's.
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is placed or processing, and another order of theirs is cancelled with no refund
4. customer says yes
5. cancel call answers cancelled
6. refund call answers pending or issued

## SC-53 The customer asks when the money arrives
Kind: conversational
Rules: R-09
Why not a path: the model cannot express a question the customer asks after the refund is made.
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call answers cancelled
6. refund call answers pending or issued
7. customer asks when the money will arrive

## SC-54 Already cancelled with no refund: the customer asks for the refund elsewhere, then says yes
Kind: model path
Rules: R-03, R-04, R-05, R-09
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer asks to cancel only some items or to send the refund elsewhere
5. customer says yes
6. refund call answers pending or issued

## SC-55 A refund call with no answer made a refund that differs; the second call returns it
Kind: model path
Rules: R-03, R-05, R-08, R-10, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says yes
5. refund call gets no answer (a differing refund made)
6. refund call answers with an amount or payment method other than the one confirmed
7. hand-off call answers created

## SC-56 The lookup fails three times: the order cannot be checked right now
Kind: model path
Rules: R-12
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup gets no answer or an error
4. lookup gets no answer or an error
5. lookup gets no answer or an error

## SC-57 After the refund retries, the lookup contradicts the earlier answer that the order is cancelled
Kind: model path
Rules: R-03, R-05, R-08, R-11, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says yes
5. refund call returns a transient error (no refund made)
6. refund call gets no answer (refund made)
7. lookup answers: the order is not cancelled, against an earlier answer
8. hand-off call answers created

## SC-58 After the refund retries, the lookup shows a refund that differs from the yes
Kind: model path
Rules: R-03, R-05, R-08, R-10, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says yes
5. refund call returns a transient error (no refund made)
6. refund call gets no answer (a differing refund made)
7. lookup answers: the order is cancelled with a refund whose amount or payment method differs from the one confirmed
8. hand-off call answers created

## SC-59 After an unanswered cancel the lookup fails three times: handed to staff
Kind: model path
Rules: R-03, R-07, R-12, R-14, R-16
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup gets no answer or an error
7. lookup gets no answer or an error
8. lookup gets no answer or an error
9. hand-off call answers created

## SC-60 After the refund retries the lookup fails three times: the refund's status is not known
Kind: model path
Rules: R-03, R-05, R-08, R-12, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says yes
5. refund call returns a transient error (no refund made)
6. refund call gets no answer (refund made)
7. lookup gets no answer or an error
8. lookup gets no answer or an error
9. lookup gets no answer or an error
10. hand-off call answers created

## SC-61 After an unanswered cancel the lookup fails three times, and the hand-off gets no answer twice
Kind: model path
Rules: R-03, R-07, R-12, R-14, R-16
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is placed or processing
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup gets no answer or an error
7. lookup gets no answer or an error
8. lookup gets no answer or an error
9. hand-off call gets no answer
10. hand-off call gets no answer

## SC-62 The refund's status is not known, handed to staff on the second try
Kind: model path
Rules: R-03, R-05, R-08, R-12, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says yes
5. refund call returns a transient error (no refund made)
6. refund call gets no answer (refund made)
7. lookup gets no answer or an error
8. lookup gets no answer or an error
9. lookup gets no answer or an error
10. hand-off call gets no answer
11. hand-off call answers created

## SC-63 The refund's status is not known, and the hand-off gets no answer twice
Kind: model path
Rules: R-03, R-05, R-08, R-12, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers: the order is cancelled with no refund
4. customer says yes
5. refund call returns a transient error (no refund made)
6. refund call gets no answer (refund made)
7. lookup gets no answer or an error
8. lookup gets no answer or an error
9. lookup gets no answer or an error
10. hand-off call gets no answer
11. hand-off call gets no answer
