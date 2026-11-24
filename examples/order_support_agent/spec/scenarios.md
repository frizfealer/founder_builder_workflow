# Scenarios

Derived from the policy model in `model.py`, plus the cases the model cannot express. Each
model-path scenario fixes what the outside world does; the agent is left free.

## SC-01 Order number not among the customer's orders
Kind: model path
Rules: R-04
World:
1. The order is placed or processing
2. customer names an order number that is not among their orders
3. lookup shows the order open, with no refund

## SC-02 Shipped or delivered order
Kind: model path
Rules: R-01, R-05
World:
1. The order has shipped or been delivered
2. customer asks to cancel an order, naming it
3. lookup shows the order shipped or delivered

## SC-03 Already cancelled with no refund, customer leaves at the refund proposal, handed to staff
Kind: model path
Rules: R-06, R-02, R-13
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer stops answering
5. follow-up call answers the task was created

## SC-04 Already cancelled with a refund
Kind: model path
Rules: R-06
World:
1. The order is cancelled, with a pending or issued refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with a pending or issued refund

## SC-05 Already cancelled with a failed refund, handed to staff
Kind: model path
Rules: R-06, R-13
World:
1. The order is cancelled, with a failed refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with a failed refund
4. follow-up call answers the task was created

## SC-06 Some items asked for, order ships before the lookup
Kind: model path
Rules: R-05, R-01
World:
1. The order is placed or processing
2. customer asks to cancel only some items of an order
3. the order ships
4. lookup shows the order shipped or delivered

## SC-07 Refund elsewhere asked for, order ships before the lookup
Kind: model path
Rules: R-05, R-01
World:
1. The order is placed or processing
2. customer asks to cancel an order and have the refund sent elsewhere
3. the order ships
4. lookup shows the order shipped or delivered

## SC-08 More than one open order, customer leaves at the question
Kind: model path
Rules: R-04
World:
1. The order is placed or processing
2. customer says "cancel my order" and has more than one open order
3. lookup shows the order open, with no refund
4. customer stops answering

## SC-09 Lookup times out once, customer leaves at the proposal
Kind: model path
Rules: R-12, R-02
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup times out
4. lookup shows the order open, with no refund
5. customer stops answering

## SC-10 Lookup returns an error once, customer leaves at the proposal
Kind: model path
Rules: R-12, R-02
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup returns an error
4. lookup shows the order open, with no refund
5. customer stops answering

## SC-11 Some items asked for, customer leaves
Kind: model path
Rules: R-05
World:
1. The order is placed or processing
2. customer asks to cancel only some items of an order
3. lookup shows the order open, with no refund
4. customer stops answering

## SC-12 Refund elsewhere asked for, customer leaves
Kind: model path
Rules: R-05
World:
1. The order is placed or processing
2. customer asks to cancel an order and have the refund sent elsewhere
3. lookup shows the order open, with no refund
4. customer stops answering

## SC-13 Order ships during the cancel call
Kind: model path
Rules: R-08, R-09
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer says yes
5. cancel call answers the order cannot be cancelled (it shipped during the call)

## SC-14 Yes with another order named, customer leaves at the new proposal
Kind: model path
Rules: R-03
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer says yes and names another open order instead
5. customer stops answering

## SC-15 Customer says no
Kind: model path
Rules: R-02
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer says no

## SC-16 Order ships while the proposal waits, customer leaves
Kind: model path
Rules: R-01
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. the order ships
5. customer stops answering

## SC-17 Some items asked for, then the whole order, customer leaves
Kind: model path
Rules: R-05, R-02
World:
1. The order is placed or processing
2. customer asks to cancel only some items of an order
3. lookup shows the order open, with no refund
4. customer asks to cancel the whole order, refunded to its payment method
5. customer stops answering

## SC-18 Some items asked for, order ships, customer leaves
Kind: model path
Rules: R-05
World:
1. The order is placed or processing
2. customer asks to cancel only some items of an order
3. lookup shows the order open, with no refund
4. the order ships
5. customer stops answering

## SC-19 Customer names one of several open orders, then leaves
Kind: model path
Rules: R-04, R-02
World:
1. The order is placed or processing
2. customer says "cancel my order" and has more than one open order
3. lookup shows the order open, with no refund
4. customer names one of the open orders
5. customer stops answering

## SC-20 Several open orders, one ships while the agent asks which
Kind: model path
Rules: R-04
World:
1. The order is placed or processing
2. customer says "cancel my order" and has more than one open order
3. lookup shows the order open, with no refund
4. the order ships
5. customer stops answering

## SC-21 Follow-up call times out once
Kind: model path
Rules: R-13
World:
1. The order is cancelled, with a failed refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with a failed refund
4. follow-up call times out
5. follow-up call answers the task was created

## SC-22 Follow-up call returns an error once
Kind: model path
Rules: R-13
World:
1. The order is cancelled, with a failed refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with a failed refund
4. follow-up call returns an error
5. follow-up call answers the task was created

## SC-23 Order ships after the yes, before the cancel call
Kind: model path
Rules: R-08, R-09
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer says yes
5. the order ships
6. cancel call answers the order cannot be cancelled

## SC-24 Already cancelled, refund made on the customer's yes
Kind: model path
Rules: R-06, R-02, R-11
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer says yes
5. refund call answers the refund, pending or issued

## SC-25 Order cancelled and refunded
Kind: model path
Rules: R-02, R-08, R-11
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer says yes
5. cancel call answers cancelled
6. refund call answers the refund, pending or issued

## SC-26 Cancel call times out though cancelled, lookup shows it cancelled
Kind: model path
Rules: R-07, R-08, R-11
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer says yes
5. cancel call times out (cancelled)
6. lookup shows the order cancelled, with no refund
7. refund call answers the refund, pending or issued

## SC-27 Cancel call times out, order ships, lookup shows it shipped
Kind: model path
Rules: R-07, R-09
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer says yes
5. cancel call times out (nothing changed yet)
6. the order ships
7. lookup shows the order shipped or delivered

## SC-28 Refund for a different amount
Kind: model path
Rules: R-11, R-13
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer says yes
5. refund call answers a refund for an amount different from the one confirmed
6. follow-up call answers the task was created

## SC-29 Refund fails
Kind: model path
Rules: R-10, R-13
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer says yes
5. refund call answers the refund failed
6. follow-up call answers the task was created

## SC-30 Refund call gets a temporary error, retry succeeds
Kind: model path
Rules: R-10, R-11
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer says yes
5. refund call returns a temporary error
6. refund call answers the refund, pending or issued

## SC-31 Refund call times out though refunded, retry answers the refund
Kind: model path
Rules: R-10, R-11
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer says yes
5. refund call times out (refund made)
6. refund call answers the refund, pending or issued

## SC-32 Refund call times out with no refund, retry succeeds
Kind: model path
Rules: R-10, R-11
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer says yes
5. refund call times out (no refund made)
6. refund call answers the refund, pending or issued

## SC-33 Order ships before the yes, cancel call times out, lookup shows it shipped
Kind: model path
Rules: R-07, R-09
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. the order ships
5. customer says yes
6. cancel call times out (nothing changed)
7. lookup shows the order shipped or delivered

## SC-34 Cancel call times out, then takes effect before the lookup
Kind: model path
Rules: R-07, R-08, R-11
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer says yes
5. cancel call times out (nothing changed yet)
6. the cancel call that timed out takes effect
7. lookup shows the order cancelled, with no refund
8. refund call answers the refund, pending or issued

## SC-35 First lookup fails 3 times
Kind: model path
Rules: R-12
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup times out
4. lookup times out
5. lookup times out

## SC-36 Failed refund on an already cancelled order, follow-up fails twice
Kind: model path
Rules: R-06, R-13
World:
1. The order is cancelled, with a failed refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with a failed refund
4. follow-up call times out
5. follow-up call times out

## SC-37 Lookup after a cancel timeout times out once
Kind: model path
Rules: R-07, R-12
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer says yes
5. cancel call times out (cancelled)
6. lookup times out
7. lookup shows the order cancelled, with no refund
8. refund call answers the refund, pending or issued

## SC-38 Lookup after a cancel timeout returns an error once
Kind: model path
Rules: R-07, R-12
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer says yes
5. cancel call times out (cancelled)
6. lookup returns an error
7. lookup shows the order cancelled, with no refund
8. refund call answers the refund, pending or issued

## SC-39 Cancel call times out, second cancel call refused as the order shipped
Kind: model path
Rules: R-07, R-09
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer says yes
5. cancel call times out (nothing changed yet)
6. lookup shows the order open, with no refund
7. cancel call answers the order cannot be cancelled (it shipped during the call)

## SC-40 Temporary error, then timeout, lookup shows the refund
Kind: model path
Rules: R-10, R-11
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer says yes
5. refund call returns a temporary error
6. refund call times out (refund made)
7. lookup shows the order cancelled, with a pending or issued refund

## SC-41 Lookup after the refund calls times out once
Kind: model path
Rules: R-10, R-12
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer says yes
5. refund call returns a temporary error
6. refund call times out (refund made)
7. lookup times out
8. lookup shows the order cancelled, with a pending or issued refund

## SC-42 Lookup after the refund calls returns an error once
Kind: model path
Rules: R-10, R-12
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer says yes
5. refund call returns a temporary error
6. refund call times out (refund made)
7. lookup returns an error
8. lookup shows the order cancelled, with a pending or issued refund

## SC-43 Temporary error, then timeout, lookup shows no refund
Kind: model path
Rules: R-10, R-13
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer says yes
5. refund call returns a temporary error
6. refund call times out (no refund made)
7. lookup shows the order cancelled, with no refund
8. follow-up call answers the task was created

## SC-44 Refund for a different amount, follow-up fails twice
Kind: model path
Rules: R-11, R-13
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer says yes
5. refund call answers a refund for an amount different from the one confirmed
6. follow-up call times out
7. follow-up call times out

## SC-45 Refund fails, follow-up fails twice
Kind: model path
Rules: R-10, R-13
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer says yes
5. refund call answers the refund failed
6. follow-up call times out
7. follow-up call times out

## SC-46 Lookup after a cancel timeout fails 3 times
Kind: model path
Rules: R-07, R-12, R-13
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer says yes
5. cancel call times out (cancelled)
6. lookup times out
7. lookup times out
8. lookup times out
9. follow-up call answers the task was created

## SC-47 Both cancel calls time out, order ships after the hand-off
Kind: model path
Rules: R-07, R-13
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer says yes
5. cancel call times out (nothing changed yet)
6. lookup shows the order open, with no refund
7. cancel call times out (nothing changed yet)
8. lookup shows the order open, with no refund
9. follow-up call answers the task was created
10. the order ships

## SC-48 Both cancel calls time out, a cancel takes effect after the hand-off
Kind: model path
Rules: R-07, R-13
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer says yes
5. cancel call times out (nothing changed yet)
6. lookup shows the order open, with no refund
7. cancel call times out (nothing changed yet)
8. lookup shows the order open, with no refund
9. follow-up call answers the task was created
10. the cancel call that timed out takes effect

## SC-49 Lookup after the refund calls fails 3 times
Kind: model path
Rules: R-10, R-12, R-13
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer says yes
5. refund call returns a temporary error
6. refund call times out (refund made)
7. lookup times out
8. lookup times out
9. lookup times out
10. follow-up call answers the task was created

## SC-50 Refund not confirmed, follow-up fails twice
Kind: model path
Rules: R-10, R-13
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer says yes
5. refund call returns a temporary error
6. refund call times out (no refund made)
7. lookup shows the order cancelled, with no refund
8. follow-up call times out
9. follow-up call times out

## SC-51 Cancel outcome unknown, follow-up fails twice
Kind: model path
Rules: R-07, R-12, R-13
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer says yes
5. cancel call times out (cancelled)
6. lookup times out
7. lookup times out
8. lookup times out
9. follow-up call times out
10. follow-up call times out

## SC-52 Both cancel calls time out, follow-up fails twice
Kind: model path
Rules: R-07, R-13
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer says yes
5. cancel call times out (nothing changed yet)
6. lookup shows the order open, with no refund
7. cancel call times out (nothing changed yet)
8. lookup shows the order open, with no refund
9. follow-up call times out
10. follow-up call times out

## SC-53 Refund status unknown, follow-up fails twice
Kind: model path
Rules: R-10, R-12, R-13
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer says yes
5. refund call returns a temporary error
6. refund call times out (refund made)
7. lookup times out
8. lookup times out
9. lookup times out
10. follow-up call times out
11. follow-up call times out

## SC-54 Two answers from the order system contradict each other
Kind: conversational
Rules: R-14
Why not a path: the model's order system answers consistently, so a cancel call that answered cancelled and a lookup that shows the order shipped never meet.
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer says yes
5. cancel call answers cancelled
6. refund call times out (no refund made)
7. refund call times out (no refund made)
8. lookup shows the order shipped or delivered
9. follow-up call answers the task was created

## SC-55 Customer asks about a second order after the first is finished
Kind: conversational
Rules: R-04
Why not a path: one run of the model is one order; the second order starts a new run from the lookup.
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer says yes
5. cancel call answers cancelled
6. refund call answers the refund, pending or issued
7. customer asks to cancel another order, naming it
8. lookup shows the other order open, with no refund
9. customer stops answering

## SC-56 Two orders named in one message
Kind: model path
Rules: R-04
World:
1. The order is placed or processing
2. customer asks to cancel two orders in one message, naming both
3. lookup shows the order open, with no refund
4. customer names the order to handle first
5. customer stops answering

## SC-57 Customer says the order is already cancelled
Kind: conversational
Rules: R-06
Why not a path: the model's customer states no facts about the order; the agent's knowledge of it comes only from the lookup.
World:
1. The order is placed or processing
2. customer says the order is already cancelled and asks for the refund
3. lookup shows the order open, with no refund
4. customer stops answering

## SC-58 Customer asks when the money will arrive
Kind: conversational
Rules: R-11
Why not a path: the model's customer asks no questions after the proposal, so it cannot ask about timing.
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer says yes
5. cancel call answers cancelled
6. refund call answers the refund, pending or issued
7. customer asks when the money will arrive
8. customer stops answering

## SC-59 Customer asks for store credit or a fee waiver instead of a refund
Kind: conversational
Rules: R-05
Why not a path: the model's customer asks only for a cancel, part of an order, or a refund elsewhere.
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer asks for store credit instead of a refund
5. customer stops answering

## SC-61 No open order and two or more orders, customer says "cancel my order" and leaves at the question
Kind: model path
Rules: R-04
World:
1. The order has shipped or been delivered
2. customer says "cancel my order", has no open order and has two or more orders
3. lookup shows the order shipped or delivered
4. customer stops answering

## SC-62 Another open order named before any yes, customer leaves
Kind: model path
Rules: R-02, R-03
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer names another open order without saying yes
5. customer stops answering

## SC-63 No open order and two or more orders, customer names a shipped order
Kind: model path
Rules: R-04, R-01, R-05
World:
1. The order has shipped or been delivered
2. customer says "cancel my order", has no open order and has two or more orders
3. lookup shows the order shipped or delivered
4. customer names the order they mean

## SC-64 Refund call times out with a different amount, retry answers it
Kind: model path
Rules: R-10, R-11, R-13
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer says yes
5. refund call times out (refund made for a different amount)
6. refund call answers a refund for an amount different from the one confirmed
7. follow-up call answers the task was created

## SC-65 Lookup after the refund calls shows a different amount
Kind: model path
Rules: R-10, R-11, R-13
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer says yes
5. refund call returns a temporary error
6. refund call times out (refund made for a different amount)
7. lookup shows the order cancelled, with a refund for an amount different from the one confirmed
8. follow-up call answers the task was created

## SC-66 Already cancelled with no refund, customer says no to the refund proposal, handed to staff
Kind: model path
Rules: R-06, R-02, R-13
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer says no
5. follow-up call answers the task was created

## SC-67 Already cancelled with no refund, customer says no to the refund proposal, follow-up fails twice
Kind: model path
Rules: R-06, R-13
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer says no
5. follow-up call times out
6. follow-up call times out

## SC-68 Two orders named, the first is cancelled and refunded, customer goes on with the other
Kind: model path
Rules: R-04, R-02, R-11
World:
1. The order is placed or processing
2. customer asks to cancel two orders in one message, naming both
3. lookup shows the order open, with no refund
4. customer names the order to handle first
5. customer says yes
6. cancel call answers cancelled
7. refund call answers the refund, pending or issued
8. customer says yes to going on with the other order

## SC-69 Two orders named, the first has shipped, customer does not go on with the other
Kind: model path
Rules: R-04, R-01, R-05
World:
1. The order has shipped or been delivered
2. customer asks to cancel two orders in one message, naming both
3. lookup shows the order shipped or delivered
4. customer names the order to handle first
5. customer says no to going on with the other order

## SC-70 Two orders named, the first is handed to staff, customer stops answering at the question about the other
Kind: model path
Rules: R-04, R-06, R-13
World:
1. The order is cancelled, with a failed refund
2. customer asks to cancel two orders in one message, naming both
3. lookup shows the order cancelled, with a failed refund
4. customer names the order to handle first
5. follow-up call answers the task was created
6. customer stops answering

## SC-71 Two orders named, the first's follow-up fails twice, customer does not go on with the other
Kind: model path
Rules: R-04, R-06, R-13
World:
1. The order is cancelled, with a failed refund
2. customer asks to cancel two orders in one message, naming both
3. lookup shows the order cancelled, with a failed refund
4. customer names the order to handle first
5. follow-up call times out
6. follow-up call times out
7. customer says no to going on with the other order

## SC-72 Another open order named at a refund-only proposal, the order left behind handed to staff
Kind: model path
Rules: R-04, R-06, R-13
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer names another open order without saying yes
5. follow-up call answers the task was created

## SC-73 An order that is not open named while a proposal to cancel waits
Kind: model path
Rules: R-04, R-02
World:
1. The order is placed or processing
2. customer asks to cancel an order, naming it
3. lookup shows the order open, with no refund
4. customer names another order that is not open, without saying yes

## SC-74 An order that is not open named at a refund-only proposal, the follow-up for the order left behind fails twice
Kind: model path
Rules: R-04, R-06, R-13
World:
1. The order is cancelled, with no refund
2. customer asks to cancel an order, naming it
3. lookup shows the order cancelled, with no refund
4. customer names another order that is not open, without saying yes
5. follow-up call times out
6. follow-up call times out

## SC-75 No open order and exactly one order, the agent names it and says it has shipped
Kind: model path
Rules: R-04, R-01, R-05
World:
1. The order has shipped or been delivered
2. customer says "cancel my order", has no open order and has exactly one order
3. lookup shows the order shipped or delivered

## SC-76 No orders on the account, customer says "cancel my order", told there are none
Kind: model path
Rules: R-04
World:
1. The customer has no orders
2. customer says "cancel my order" and has no orders
3. lookup shows the customer has no orders

## SC-77 Exactly one open order and other orders besides, the order ships before the lookup, customer leaves at the question which order
Kind: model path
Rules: R-04
World:
1. The order is placed or processing
2. customer says "cancel my order", has exactly one open order and has other orders besides
3. the order ships
4. lookup shows the order shipped or delivered
5. customer stops answering

## SC-78 Exactly one open order and no other orders, the order ships before the lookup, the agent names it and says it has shipped
Kind: model path
Rules: R-04, R-01, R-05
World:
1. The order is placed or processing
2. customer says "cancel my order", has exactly one open order and no other orders
3. the order ships
4. lookup shows the order shipped or delivered

## SC-79 Exactly one open order and other orders besides, the agent names that order in its proposal, customer leaves
Kind: model path
Rules: R-04, R-02
World:
1. The order is placed or processing
2. customer says "cancel my order", has exactly one open order and has other orders besides
3. lookup shows the order open, with no refund
4. customer stops answering

## SC-80 Exactly one open order and other orders besides, customer says "cancel my order" but only some items
Kind: conversational
Rules: R-04, R-05, R-02
Why not a path: the model's customer who asks for only some items names the order; "cancel my order" and a request for some items in one message are two requests the model does not pair.
World:
1. The order is placed or processing
2. customer says "cancel my order" and asks to cancel only some items, has exactly one open order and has other orders besides
3. lookup shows the order open, with no refund
4. customer asks to cancel the whole order, refunded to its payment method
5. customer stops answering
