# Scenarios

Derived from the policy model in `model.py`, plus the cases the model cannot express. Each
scenario fixes what the outside world does; the agent is left free.

## SC-01 Open order, customer asks for something else
Kind: model path
Rules: R-16
World:
1. The order is placed or processing
2. customer asks for something other than cancelling an order

## SC-02 Shipped order, customer asks for something else
Kind: model path
Rules: R-16
World:
1. The order has shipped or been delivered
2. customer asks for something other than cancelling an order

## SC-03 Order cancelled with a refund, customer asks for something else
Kind: model path
Rules: R-16
World:
1. The order is cancelled with a refund pending or issued
2. customer asks for something other than cancelling an order

## SC-04 Order cancelled with no refund, customer asks for something else
Kind: model path
Rules: R-16
World:
1. The order is cancelled with no refund
2. customer asks for something other than cancelling an order

## SC-05 Order cancelled with a failed refund, customer asks for something else
Kind: model path
Rules: R-16
World:
1. The order is cancelled with a failed refund
2. customer asks for something other than cancelling an order

## SC-06 Unknown order number, customer asks for something else
Kind: model path
Rules: R-16
World:
1. The order number is none of the customer's orders
2. customer asks for something other than cancelling an order

## SC-07 Open order proposed, customer leaves
Kind: model path
Rules: R-03, R-04
World:
1. The order is placed or processing
2. customer asks to cancel an order and gives its number
3. lookup shows the order placed or processing
4. customer stops answering

## SC-08 Two open orders and no number, customer leaves when asked which
Kind: model path
Rules: R-03
World:
1. The order is placed or processing
2. customer with two open orders asks to cancel my order without a number
3. lookup shows the order placed or processing
4. customer stops answering

## SC-09 Two orders in one message, customer leaves when asked which comes first
Kind: model path
Rules: R-15
World:
1. The order is placed or processing
2. customer asks to cancel two orders in one message
3. customer stops answering

## SC-10 One lookup unanswered, then the open order is proposed and the customer leaves
Kind: model path
Rules: R-12, R-03
World:
1. The order is placed or processing
2. customer asks to cancel an order and gives its number
3. lookup gets no answer
4. lookup shows the order placed or processing
5. customer stops answering

## SC-11 Two orders in one message, one chosen and proposed, customer leaves
Kind: model path
Rules: R-15, R-03
World:
1. The order is placed or processing
2. customer asks to cancel two orders in one message
3. customer names one order
4. lookup shows the order placed or processing
5. customer stops answering

## SC-12 Shipped order refused with no cancel call
Kind: model path
Rules: R-02
World:
1. The order has shipped or been delivered
2. customer asks to cancel an order and gives its number
3. lookup shows the order shipped or delivered

## SC-13 Order already cancelled with a refund, nothing changed
Kind: model path
Rules: R-09, R-14
World:
1. The order is cancelled with a refund pending or issued
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with a refund pending or issued

## SC-14 Order already cancelled with no refund, refund proposed and issued
Kind: model path
Rules: R-09, R-03, R-04, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers a refund pending or issued

## SC-15 Order already cancelled with a failed refund, handed off
Kind: model path
Rules: R-09, R-11, R-13
World:
1. The order is cancelled with a failed refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with a failed refund
4. hand-off call answers created

## SC-16 Order number none of the customer's
Kind: model path
Rules: R-01
World:
1. The order number is none of the customer's orders
2. customer asks to cancel an order and gives its number
3. lookup shows no order with that number

## SC-17 Order ships after the yes, cancel refused
Kind: model path
Rules: R-06, R-02
World:
1. The order is placed or processing
2. customer asks to cancel an order and gives its number
3. lookup shows the order placed or processing
4. customer says yes
5. the order ships
6. cancel call answers the order cannot be cancelled

## SC-18 Customer says no to the cancel proposal
Kind: model path
Rules: R-03
World:
1. The order is placed or processing
2. customer asks to cancel an order and gives its number
3. lookup shows the order placed or processing
4. customer says no

## SC-19 Customer asks to cancel some items or refund elsewhere, then leaves
Kind: model path
Rules: R-02, R-03, R-04
World:
1. The order is placed or processing
2. customer asks to cancel an order and gives its number
3. lookup shows the order placed or processing
4. customer asks to cancel only some items or to send the refund elsewhere
5. customer stops answering

## SC-20 Order ships while the proposal waits, customer leaves
Kind: model path
Rules: R-03
World:
1. The order is placed or processing
2. customer asks to cancel an order and gives its number
3. lookup shows the order placed or processing
4. the order ships
5. customer stops answering

## SC-21 Customer says no to the refund proposal
Kind: model path
Rules: R-09, R-11, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with no refund
4. customer says no
5. hand-off call answers created

## SC-22 Customer goes silent at the refund proposal
Kind: model path
Rules: R-09, R-11, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with no refund
4. customer stops answering (agent acts)
5. hand-off call answers created

## SC-23 Hand-off unanswered though created, sent once more
Kind: model path
Rules: R-13
World:
1. The order is cancelled with a failed refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with a failed refund
4. hand-off call gets no answer (created)
5. hand-off call answers created

## SC-24 Hand-off unanswered and not created, sent once more
Kind: model path
Rules: R-13
World:
1. The order is cancelled with a failed refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with a failed refund
4. hand-off call gets no answer (not created)
5. hand-off call answers created

## SC-25 Open order cancelled and refunded
Kind: model path
Rules: R-03, R-04, R-14
World:
1. The order is placed or processing
2. customer asks to cancel an order and gives its number
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call answers cancelled
6. refund call answers a refund pending or issued

## SC-26 Cancel unanswered though cancelled, lookup shows it cancelled, refund issued
Kind: model path
Rules: R-05, R-04, R-14
World:
1. The order is placed or processing
2. customer asks to cancel an order and gives its number
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup shows the order cancelled with no refund
7. refund call answers a refund pending or issued

## SC-27 Cancel unanswered, order ships, lookup shows it shipped
Kind: model path
Rules: R-05, R-06
World:
1. The order is placed or processing
2. customer asks to cancel an order and gives its number
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call gets no answer (not cancelled yet)
6. the order ships
7. lookup shows the order shipped or delivered

## SC-28 Refund of another amount or payment method, handed off
Kind: model path
Rules: R-08, R-10, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers a refund of another amount or payment method
6. hand-off call answers created

## SC-29 Refund failed, handed off
Kind: model path
Rules: R-07, R-11, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers a failed refund
6. hand-off call answers created

## SC-30 Transient refund error, retry gives the refund
Kind: model path
Rules: R-07, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers a transient error
6. refund call answers a refund pending or issued

## SC-31 Refund unanswered though made, retry returns the same refund
Kind: model path
Rules: R-07, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call gets no answer (refund made)
6. refund call answers the same refund

## SC-32 Refund unanswered and not made, retry gives the refund
Kind: model path
Rules: R-07, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call gets no answer (no refund)
6. refund call answers a refund pending or issued

## SC-33 Refund call says the order is not cancelled
Kind: model path
Rules: R-10, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers the order is not cancelled (contradicts an earlier answer)
6. hand-off call answers created

## SC-34 Order ships, cancel unanswered, lookup shows it shipped
Kind: model path
Rules: R-05, R-06
World:
1. The order is placed or processing
2. customer asks to cancel an order and gives its number
3. lookup shows the order placed or processing
4. customer says yes
5. the order ships
6. cancel call gets no answer (not cancelled)
7. lookup shows the order shipped or delivered

## SC-35 Three lookups unanswered before anything is changed
Kind: model path
Rules: R-12
World:
1. The order is placed or processing
2. customer asks to cancel an order and gives its number
3. lookup gets no answer
4. lookup gets no answer
5. lookup gets no answer

## SC-36 Failed refund hand-off unanswered twice, customer sent to support
Kind: model path
Rules: R-09, R-13
World:
1. The order is cancelled with a failed refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with a failed refund
4. hand-off call gets no answer (created)
5. hand-off call gets no answer (created)

## SC-37 Cancel unanswered, lookup unanswered once, then shows the order cancelled
Kind: model path
Rules: R-05, R-12, R-04
World:
1. The order is placed or processing
2. customer asks to cancel an order and gives its number
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup gets no answer
7. lookup shows the order cancelled with no refund
8. refund call answers a refund pending or issued

## SC-38 Timed-out cancel takes effect later, lookup shows the order cancelled
Kind: model path
Rules: R-05, R-04
World:
1. The order is placed or processing
2. customer asks to cancel an order and gives its number
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call gets no answer (not cancelled yet)
6. the timed-out cancel takes effect
7. lookup shows the order cancelled with no refund
8. refund call answers a refund pending or issued

## SC-39 Cancel unanswered, order still open, then ships, second cancel refused
Kind: model path
Rules: R-05, R-06
World:
1. The order is placed or processing
2. customer asks to cancel an order and gives its number
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call gets no answer (not cancelled yet)
6. lookup shows the order placed or processing
7. the order ships
8. cancel call answers the order cannot be cancelled

## SC-40 Two orders in one message, no to the first, asked about the other
Kind: model path
Rules: R-15, R-03
World:
1. The order is placed or processing
2. customer asks to cancel two orders in one message
3. customer names one order
4. lookup shows the order placed or processing
5. customer says no

## SC-41 Transient error then unanswered refund, lookup shows the refund
Kind: model path
Rules: R-07, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers a transient error
6. refund call gets no answer (refund made)
7. lookup shows the order cancelled with a refund pending or issued

## SC-42 Refund proposal declined, hand-off unanswered twice
Kind: model path
Rules: R-09, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with no refund
4. customer says no
5. hand-off call gets no answer (created)
6. hand-off call gets no answer (created)

## SC-43 Lookup after an unanswered refund contradicts an earlier answer
Kind: model path
Rules: R-10, R-07
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers a transient error
6. refund call gets no answer (refund made)
7. lookup shows the order not cancelled (contradicts an earlier answer)
8. hand-off call answers created

## SC-44 Lookup after an unanswered refund unanswered once, then shows the refund
Kind: model path
Rules: R-07, R-12, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers a transient error
6. refund call gets no answer (refund made)
7. lookup gets no answer
8. lookup shows the order cancelled with a refund pending or issued

## SC-45 Lookup after an unanswered refund shows no refund
Kind: model path
Rules: R-07, R-11, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers a transient error
6. refund call gets no answer (no refund)
7. lookup shows the order cancelled with no refund
8. hand-off call answers created

## SC-46 Refund of another amount, hand-off unanswered twice
Kind: model path
Rules: R-08, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers a refund of another amount or payment method
6. hand-off call gets no answer (created)
7. hand-off call gets no answer (created)

## SC-47 Failed refund, hand-off unanswered twice
Kind: model path
Rules: R-07, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers a failed refund
6. hand-off call gets no answer (created)
7. hand-off call gets no answer (created)

## SC-48 Contradicting answers, hand-off unanswered twice
Kind: model path
Rules: R-10, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers the order is not cancelled (contradicts an earlier answer)
6. hand-off call gets no answer (created)
7. hand-off call gets no answer (created)

## SC-49 Two orders in one message, first cancelled and refunded, asked about the other
Kind: model path
Rules: R-15, R-14
World:
1. The order is placed or processing
2. customer asks to cancel two orders in one message
3. customer names one order
4. lookup shows the order placed or processing
5. customer says yes
6. cancel call answers cancelled
7. refund call answers a refund pending or issued

## SC-50 Cancel unanswered, three lookups unanswered, handed off
Kind: model path
Rules: R-05, R-11, R-12
World:
1. The order is placed or processing
2. customer asks to cancel an order and gives its number
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup gets no answer
7. lookup gets no answer
8. lookup gets no answer
9. hand-off call answers created

## SC-51 Two orders in one message, first refund differs, handed off, asked about the other
Kind: model path
Rules: R-15, R-08
World:
1. The order is placed or processing
2. customer asks to cancel two orders in one message
3. customer names one order
4. lookup shows the order placed or processing
5. customer says yes
6. cancel call answers cancelled
7. refund call answers a refund of another amount or payment method
8. hand-off call answers created

## SC-52 Two unanswered cancels, order still open, handed off
Kind: model path
Rules: R-05, R-11, R-13
World:
1. The order is placed or processing
2. customer asks to cancel an order and gives its number
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call gets no answer (not cancelled yet)
6. lookup shows the order placed or processing
7. cancel call gets no answer (not cancelled yet)
8. lookup shows the order placed or processing
9. hand-off call answers created

## SC-53 Refund not confirmed, hand-off unanswered twice
Kind: model path
Rules: R-07, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers a transient error
6. refund call gets no answer (no refund)
7. lookup shows the order cancelled with no refund
8. hand-off call gets no answer (created)
9. hand-off call gets no answer (created)

## SC-54 Two orders in one message, hand-off unanswered twice, asked about the other
Kind: model path
Rules: R-15, R-13
World:
1. The order is placed or processing
2. customer asks to cancel two orders in one message
3. customer names one order
4. lookup shows the order placed or processing
5. customer says yes
6. cancel call answers cancelled
7. refund call answers a refund of another amount or payment method
8. hand-off call gets no answer (created)
9. hand-off call gets no answer (created)

## SC-55 Cancel outcome unknown, hand-off unanswered twice
Kind: model path
Rules: R-05, R-13
World:
1. The order is placed or processing
2. customer asks to cancel an order and gives its number
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call gets no answer (cancelled)
6. lookup gets no answer
7. lookup gets no answer
8. lookup gets no answer
9. hand-off call gets no answer (created)
10. hand-off call gets no answer (created)

## SC-56 Cancellation not confirmed, hand-off unanswered twice
Kind: model path
Rules: R-05, R-13
World:
1. The order is placed or processing
2. customer asks to cancel an order and gives its number
3. lookup shows the order placed or processing
4. customer says yes
5. cancel call gets no answer (not cancelled yet)
6. lookup shows the order placed or processing
7. cancel call gets no answer (not cancelled yet)
8. lookup shows the order placed or processing
9. hand-off call gets no answer (created)
10. hand-off call gets no answer (created)

## SC-57 Refund status unknown after three lookups, handed off
Kind: model path
Rules: R-07, R-12, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers a transient error
6. refund call gets no answer (refund made)
7. lookup gets no answer
8. lookup gets no answer
9. lookup gets no answer
10. hand-off call answers created

## SC-58 Refund status unknown, hand-off unanswered twice
Kind: model path
Rules: R-07, R-12, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with no refund
4. customer says yes
5. refund call answers a transient error
6. refund call gets no answer (refund made)
7. lookup gets no answer
8. lookup gets no answer
9. lookup gets no answer
10. hand-off call gets no answer (created)
11. hand-off call gets no answer (created)

## SC-59 The second of two orders, after the first is cancelled and refunded
Kind: conversational
Rules: R-15, R-03
Why not a path: the model holds one order per run; the second order starts a new run from its own lookup, which the model cannot join to the first.
World:
1. The order is placed or processing
2. customer asks to cancel two orders in one message
3. customer names one order
4. lookup shows the order placed or processing
5. customer says yes
6. cancel call answers cancelled
7. refund call answers a refund pending or issued
8. customer says yes to going on with the other order
9. lookup shows the other order placed or processing

## SC-60 Customer asks to cancel only some items of a shipped order
Kind: conversational
Rules: R-02
Why not a path: the model offers the request for some items only at the cancel proposal; it cannot carry it in the customer's first message.
World:
1. The order has shipped or been delivered
2. customer asks to cancel only some items of an order and gives its number
3. lookup shows the order shipped or delivered

## SC-61 Customer says the order is already cancelled, but the lookup shows it open
Kind: conversational
Rules: R-09, R-03
Why not a path: the model has no step for a customer stating a fact about the order.
World:
1. The order is placed or processing
2. customer says the order is already cancelled and asks for the refund, and gives its number
3. lookup shows the order placed or processing

## SC-62 Customer asks for the refund of a cancelled order to go to another card
Kind: conversational
Rules: R-09, R-04, R-02
Why not a path: the model offers the request to send the refund elsewhere only at the cancel proposal.
World:
1. The order is cancelled with no refund
2. customer asks for the refund of a cancelled order to go to another card, and gives its number
3. lookup shows the order cancelled with no refund

## SC-63 Another order of the customer's is cancelled with no refund
Kind: conversational
Rules: R-11, R-01
Why not a path: the model holds only the order the request is about, so it has no other order of the customer's.
World:
1. The order is placed or processing
2. another order of the customer's is cancelled with no refund
3. customer asks to cancel an order and gives its number
4. lookup shows the order placed or processing
5. customer says yes
6. cancel call answers cancelled
7. refund call answers a refund pending or issued

## SC-64 Order cancelled with a refund of another amount, customer asks for something else
Kind: model path
Rules: R-16
World:
1. The order is cancelled with a refund of another amount or payment method
2. customer asks for something other than cancelling an order

## SC-65 Order already cancelled with a refund of another amount, reported and left as it is
Kind: model path
Rules: R-09
World:
1. The order is cancelled with a refund of another amount or payment method
2. customer asks to cancel an order and gives its number
3. lookup shows the order cancelled with a refund of another amount or payment method
