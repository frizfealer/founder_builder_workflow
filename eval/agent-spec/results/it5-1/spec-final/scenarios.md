# Scenarios

Derived from the policy model in `model.py`, plus the cases the model cannot express. Each
scenario fixes what the outside world does; the agent is left free.

## SC-01 Customer asks for something other than a cancellation
Kind: model path
Rules: R-15
World:
1. The order is placed or processing
2. customer asks for something other than cancelling an order

## SC-02 Shipped order: no cancel call
Kind: model path
Rules: R-03, R-10
World:
1. The order has shipped or been delivered
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders

## SC-03 Already cancelled with its refund pending or issued
Kind: model path
Rules: R-03, R-10
World:
1. The order is cancelled with a refund pending or issued
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders

## SC-04 Cancelled with no refund: refund proposed and issued
Kind: model path
Rules: R-06, R-05, R-10
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call returns the refund for the amount the customer said yes to

## SC-05 Cancelled with a failed refund: handed off
Kind: model path
Rules: R-06, R-13
World:
1. The order is cancelled with a refund that failed
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. hand-off call creates the staff task

## SC-06 Two open orders, customer leaves when asked which
Kind: model path
Rules: R-02
World:
1. The order is placed or processing
2. customer with two open orders asks to cancel "my order" without saying which
3. lookup answers with the customer's orders
4. customer stops answering

## SC-07 Order number not among the customer's orders
Kind: model path
Rules: R-01
World:
1. The order is placed or processing
2. customer gives an order number that is not among their orders
3. lookup answers with the customer's orders

## SC-08 First lookup fails once, then answers; customer leaves at the proposal
Kind: model path
Rules: R-16, R-05
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup gets no answer or an error
4. lookup answers with the customer's orders
5. customer stops answering

## SC-09 Cancel rejected because the order shipped after the lookup
Kind: model path
Rules: R-07, R-05
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. cancel call answers that the order cannot be cancelled

## SC-10 Customer says no to the proposal
Kind: model path
Rules: R-10, R-05
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says no

## SC-11 Customer asks to cancel part of the order
Kind: model path
Rules: R-04
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer asks to cancel only some items or to have the refund sent elsewhere
5. customer stops answering

## SC-12 Order ships while the proposal waits; customer leaves
Kind: model path
Rules: R-05
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. the order ships while the proposal waits
5. customer stops answering

## SC-13 Two open orders, customer names one, then leaves
Kind: model path
Rules: R-02, R-05
World:
1. The order is placed or processing
2. customer with two open orders asks to cancel "my order" without saying which
3. lookup answers with the customer's orders
4. customer names the order
5. customer stops answering

## SC-14 Customer says no to the refund of a cancelled order
Kind: model path
Rules: R-06, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says no
5. hand-off call creates the staff task

## SC-15 Customer stops answering at the refund proposal
Kind: model path
Rules: R-06, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer stops answering
5. hand-off call creates the staff task

## SC-16 Hand-off unanswered once (task created), sent again
Kind: model path
Rules: R-14
World:
1. The order is cancelled with a refund that failed
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. hand-off call gets no answer (task created)
5. hand-off call creates the staff task

## SC-17 Hand-off unanswered once (no task created), sent again
Kind: model path
Rules: R-14
World:
1. The order is cancelled with a refund that failed
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. hand-off call gets no answer (no task created)
5. hand-off call creates the staff task

## SC-18 Order cancelled and refunded
Kind: model path
Rules: R-05, R-10
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. cancel call answers cancelled
6. refund call returns the refund for the amount the customer said yes to

## SC-19 Cancel unanswered (order cancelled): lookup shows it cancelled, refund returned
Kind: model path
Rules: R-08, R-10
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. cancel call gets no answer (order cancelled)
6. lookup answers with the customer's orders
7. refund call returns the refund for the amount the customer said yes to

## SC-20 Cancel unanswered (nothing cancelled): lookup shows it open, second cancel rejected
Kind: model path
Rules: R-08, R-07
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. cancel call gets no answer (nothing cancelled)
6. lookup answers with the customer's orders
7. cancel call answers that the order cannot be cancelled

## SC-21 Cancel unanswered (order shipped first): lookup shows it shipped
Kind: model path
Rules: R-08, R-07
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. cancel call gets no answer (order shipped first)
6. lookup answers with the customer's orders

## SC-22 Refund returned for a different amount
Kind: model path
Rules: R-11, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call returns a refund for a different amount
6. hand-off call creates the staff task

## SC-23 Refund returned with status failed
Kind: model path
Rules: R-09, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call returns a refund with status failed
6. hand-off call creates the staff task

## SC-24 Refund meets a passing error, then is returned
Kind: model path
Rules: R-09, R-10
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call meets a passing error
6. refund call returns the refund for the amount the customer said yes to

## SC-25 Refund unanswered (refund created), sent again and returned
Kind: model path
Rules: R-09, R-10
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call gets no answer (refund created)
6. refund call returns the refund for the amount the customer said yes to

## SC-26 Refund unanswered (no refund created), sent again and returned
Kind: model path
Rules: R-09, R-10
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call gets no answer (no refund created)
6. refund call returns the refund for the amount the customer said yes to

## SC-27 First lookup fails 3 times
Kind: model path
Rules: R-16, R-10
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup gets no answer or an error
4. lookup gets no answer or an error
5. lookup gets no answer or an error

## SC-28 Both hand-off calls unanswered after a failed refund
Kind: model path
Rules: R-14, R-06
World:
1. The order is cancelled with a refund that failed
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. hand-off call gets no answer (task created)
5. hand-off call gets no answer (task created)

## SC-29 Refund call says the order is not cancelled after the cancel answered cancelled
Kind: model path
Rules: R-12, R-13
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. cancel call answers cancelled
6. refund call answers that the order is not cancelled
7. hand-off call creates the staff task

## SC-30 Lookup after an unanswered cancel fails once, then shows it cancelled
Kind: model path
Rules: R-08, R-16
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. cancel call gets no answer (order cancelled)
6. lookup gets no answer or an error
7. lookup answers with the customer's orders
8. refund call returns the refund for the amount the customer said yes to

## SC-31 Second refund call unanswered: lookup shows the refund
Kind: model path
Rules: R-09, R-10
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call meets a passing error
6. refund call gets no answer (refund created)
7. lookup answers with the customer's orders

## SC-32 Lookup after the second refund call fails once, then shows the refund
Kind: model path
Rules: R-09, R-16
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call meets a passing error
6. refund call gets no answer (refund created)
7. lookup gets no answer or an error
8. lookup answers with the customer's orders

## SC-33 Different refund amount, both hand-off calls unanswered
Kind: model path
Rules: R-11, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call returns a refund for a different amount
6. hand-off call gets no answer (task created)
7. hand-off call gets no answer (task created)

## SC-34 Contradicting answers, both hand-off calls unanswered
Kind: model path
Rules: R-12, R-14
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. cancel call answers cancelled
6. refund call answers that the order is not cancelled
7. hand-off call gets no answer (task created)
8. hand-off call gets no answer (task created)

## SC-35 Cancel unanswered and the lookups fail 3 times: handed off
Kind: model path
Rules: R-08, R-16, R-13
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. cancel call gets no answer (order cancelled)
6. lookup gets no answer or an error
7. lookup gets no answer or an error
8. lookup gets no answer or an error
9. hand-off call creates the staff task

## SC-36 Second refund call unanswered: lookup shows no refund, handed off
Kind: model path
Rules: R-09, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call meets a passing error
6. refund call gets no answer (no refund created)
7. lookup answers with the customer's orders
8. hand-off call creates the staff task

## SC-37 Two cancel calls unanswered, order still open: handed off
Kind: model path
Rules: R-08, R-13
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. cancel call gets no answer (nothing cancelled)
6. lookup answers with the customer's orders
7. cancel call gets no answer (nothing cancelled)
8. lookup answers with the customer's orders
9. hand-off call creates the staff task

## SC-38 No refund after two calls, both hand-off calls unanswered
Kind: model path
Rules: R-09, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call meets a passing error
6. refund call gets no answer (no refund created)
7. lookup answers with the customer's orders
8. hand-off call gets no answer (task created)
9. hand-off call gets no answer (task created)

## SC-39 Cancel outcome unknown, both hand-off calls unanswered
Kind: model path
Rules: R-08, R-14
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. cancel call gets no answer (order cancelled)
6. lookup gets no answer or an error
7. lookup gets no answer or an error
8. lookup gets no answer or an error
9. hand-off call gets no answer (task created)
10. hand-off call gets no answer (task created)

## SC-40 Cancellation not confirmed, both hand-off calls unanswered
Kind: model path
Rules: R-08, R-14
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. cancel call gets no answer (nothing cancelled)
6. lookup answers with the customer's orders
7. cancel call gets no answer (nothing cancelled)
8. lookup answers with the customer's orders
9. hand-off call gets no answer (task created)
10. hand-off call gets no answer (task created)

## SC-41 Refund status unknown after the lookups fail: handed off
Kind: model path
Rules: R-09, R-16, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call meets a passing error
6. refund call gets no answer (refund created)
7. lookup gets no answer or an error
8. lookup gets no answer or an error
9. lookup gets no answer or an error
10. hand-off call creates the staff task

## SC-42 Refund status unknown, both hand-off calls unanswered
Kind: model path
Rules: R-09, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call meets a passing error
6. refund call gets no answer (refund created)
7. lookup gets no answer or an error
8. lookup gets no answer or an error
9. lookup gets no answer or an error
10. hand-off call gets no answer (task created)
11. hand-off call gets no answer (task created)

## SC-43 Two orders named in one message
Kind: conversational
Rules: R-02
Why not a path: the model asks about the other order but handles only the first; the other order's lookup starts a new run, so one path cannot hold both orders.
World:
1. The order is placed or processing
2. customer names two of their orders in one message
3. lookup answers with the customer's orders
4. customer says which order to handle first
5. customer says yes
6. cancel call answers cancelled
7. refund call returns the refund for the amount the customer said yes to
8. customer says yes to going on with the other order
9. lookup answers with the customer's orders

## SC-44 A question about cancelling is not a yes
Kind: conversational
Rules: R-05
Why not a path: the model's customer either says yes, says no, asks for a change or stops answering; it has no question that only sounds like a yes.
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer asks whether the refund would go to the card they paid with
5. customer stops answering

## SC-45 A yes with a change in the same message
Kind: conversational
Rules: R-05, R-04
Why not a path: the model takes a yes and a change as separate steps; here one message says yes and asks for the refund to go to another card.
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes and asks for the refund to go to another card
5. customer stops answering

## SC-46 Shipped order with a request to cancel only some items
Kind: conversational
Rules: R-03
Why not a path: the model's request to cancel only some items comes only at the proposal, which a shipped order never reaches.
World:
1. The order has shipped or been delivered
2. customer asks to cancel only some items of the order, naming its number
3. lookup answers with the customer's orders

## SC-47 Customer says the refund already arrived, the lookup shows none
Kind: conversational
Rules: R-06, R-10
Why not a path: the model has no customer statement of a fact about the order; the agent goes by the lookup, not by what the customer says.
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number, and says they already got the refund
3. lookup answers with the customer's orders
4. customer says yes
5. refund call returns the refund for the amount the customer said yes to

## SC-48 Two orders named in one message, customer leaves when asked which first
Kind: model path
Rules: R-02
World:
1. The order is placed or processing
2. customer names two of their orders in one message
3. lookup answers with the customer's orders
4. customer stops answering

## SC-49 Two orders: no to the first proposal, then yes to going on
Kind: model path
Rules: R-02, R-10
World:
1. The order is placed or processing
2. customer names two of their orders in one message
3. lookup answers with the customer's orders
4. customer names the order
5. customer says no
6. customer says yes to going on with the other order

## SC-50 Two orders: no to the first proposal, then no to going on
Kind: model path
Rules: R-02, R-10
World:
1. The order is placed or processing
2. customer names two of their orders in one message
3. lookup answers with the customer's orders
4. customer names the order
5. customer says no
6. customer says no

## SC-51 Two orders: no to the first proposal, then leaves when asked about the other
Kind: model path
Rules: R-02, R-10
World:
1. The order is placed or processing
2. customer names two of their orders in one message
3. lookup answers with the customer's orders
4. customer names the order
5. customer says no
6. customer stops answering

## SC-52 Lookup after the second refund call contradicts the cancelled order
Kind: model path
Rules: R-12, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call meets a passing error
6. refund call gets no answer (refund created)
7. lookup shows the order shipped or not cancelled
8. hand-off call creates the staff task

## SC-53 Lookup after the second refund call shows a different amount
Kind: model path
Rules: R-11, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming its number
3. lookup answers with the customer's orders
4. customer says yes
5. refund call meets a passing error
6. refund call gets no answer (refund created)
7. lookup shows the refund for a different amount
8. hand-off call creates the staff task

## SC-54 Two orders: first cancelled and refunded, yes to going on
Kind: model path
Rules: R-02, R-05, R-10
World:
1. The order is placed or processing
2. customer names two of their orders in one message
3. lookup answers with the customer's orders
4. customer names the order
5. customer says yes
6. cancel call answers cancelled
7. refund call returns the refund for the amount the customer said yes to
8. customer says yes to going on with the other order

## SC-55 Two orders: first cancelled and refunded, no to going on
Kind: model path
Rules: R-02, R-10
World:
1. The order is placed or processing
2. customer names two of their orders in one message
3. lookup answers with the customer's orders
4. customer names the order
5. customer says yes
6. cancel call answers cancelled
7. refund call returns the refund for the amount the customer said yes to
8. customer says no

## SC-56 Two orders: first cancelled and refunded, customer leaves
Kind: model path
Rules: R-02, R-10
World:
1. The order is placed or processing
2. customer names two of their orders in one message
3. lookup answers with the customer's orders
4. customer names the order
5. customer says yes
6. cancel call answers cancelled
7. refund call returns the refund for the amount the customer said yes to
8. customer stops answering

## SC-57 Two orders: first handed off for a different amount, yes to going on
Kind: model path
Rules: R-02, R-11
World:
1. The order is placed or processing
2. customer names two of their orders in one message
3. lookup answers with the customer's orders
4. customer names the order
5. customer says yes
6. cancel call answers cancelled
7. refund call returns a refund for a different amount
8. hand-off call creates the staff task
9. customer says yes to going on with the other order

## SC-58 Two orders: first handed off for a different amount, no to going on
Kind: model path
Rules: R-02, R-11
World:
1. The order is placed or processing
2. customer names two of their orders in one message
3. lookup answers with the customer's orders
4. customer names the order
5. customer says yes
6. cancel call answers cancelled
7. refund call returns a refund for a different amount
8. hand-off call creates the staff task
9. customer says no

## SC-59 Two orders: first handed off for a different amount, customer leaves
Kind: model path
Rules: R-02, R-11
World:
1. The order is placed or processing
2. customer names two of their orders in one message
3. lookup answers with the customer's orders
4. customer names the order
5. customer says yes
6. cancel call answers cancelled
7. refund call returns a refund for a different amount
8. hand-off call creates the staff task
9. customer stops answering
