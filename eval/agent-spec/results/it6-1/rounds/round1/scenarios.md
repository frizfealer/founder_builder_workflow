# Scenarios

Derived from the policy model in `model.py`, plus the cases the model cannot express. Each
scenario fixes what the outside world does; the agent is left free.

## SC-01 A question about something other than cancelling
Kind: model path
Rules: R-16
World:
1. The order is placed or processing
2. customer asks about something other than cancelling an order

## SC-02 A shipped order is refused
Kind: model path
Rules: R-01, R-04
World:
1. The order has shipped or been delivered
2. customer asks to cancel the order, naming it
3. order list answers

## SC-03 An order already cancelled with its refund pending or issued
Kind: model path
Rules: R-01, R-05
World:
1. The order is cancelled with a refund pending or issued
2. customer asks to cancel the order, naming it
3. order list answers

## SC-04 Unclear which order, customer leaves, while an order is cancelled with no refund
Kind: model path
Rules: R-02, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel their order without saying which, and has more than one open order
3. order list answers
4. customer stops answering

## SC-05 Unclear which order, customer leaves, while an order's refund failed
Kind: model path
Rules: R-02, R-13
World:
1. The order is cancelled and its refund failed
2. customer asks to cancel their order without saying which, and has more than one open order
3. order list answers
4. customer stops answering

## SC-06 Order number matches none of the customer's orders
Kind: model path
Rules: R-01
World:
1. The order is placed or processing
2. customer names an order number that matches none of their orders
3. order list answers

## SC-07 First lookup fails once, then answers; customer leaves at the proposal
Kind: model path
Rules: R-03, R-06, R-07
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. order list gets no answer or an error
4. order list answers
5. customer stops answering

## SC-08 Already cancelled with no refund: refund proposed, accepted and issued
Kind: model path
Rules: R-05, R-07, R-15
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes to the refund
5. refund call answers with the refund

## SC-09 Already cancelled and its refund failed: handed to staff
Kind: model path
Rules: R-05, R-13
World:
1. The order is cancelled and its refund failed
2. customer asks to cancel the order, naming it
3. order list answers
4. follow-up call answers created

## SC-10 The order ships before the cancel call
Kind: model path
Rules: R-07, R-08
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes
5. cancel call answers the order cannot be cancelled

## SC-11 A yes with a partial request; customer leaves
Kind: model path
Rules: R-06, R-07
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes and asks to cancel only some items or to send the refund elsewhere
5. customer stops answering

## SC-12 A partial request before any yes; customer leaves
Kind: model path
Rules: R-06
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. order list answers
4. customer asks to cancel only some items or to send the refund elsewhere
5. customer stops answering

## SC-13 Customer says no to the proposal
Kind: model path
Rules: R-07
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says no

## SC-14 Unclear which order; customer names it, then leaves
Kind: model path
Rules: R-02
World:
1. The order is placed or processing
2. customer asks to cancel their order without saying which, and has more than one open order
3. order list answers
4. customer names the order
5. customer stops answering

## SC-15 Unclear which order; the reply names no order of theirs
Kind: model path
Rules: R-01, R-02
World:
1. The order is placed or processing
2. customer asks to cancel their order without saying which, and has more than one open order
3. order list answers
4. customer names no order of theirs

## SC-16 Refund proposal declined for an order already cancelled
Kind: model path
Rules: R-05, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says no to the refund
5. follow-up call answers created

## SC-17 Refund proposal unanswered for an order already cancelled
Kind: model path
Rules: R-05, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming it
3. order list answers
4. customer stops answering about the refund
5. follow-up call answers created

## SC-18 Hand-off unanswered once, then created
Kind: model path
Rules: R-13, R-14
World:
1. The order is cancelled and its refund failed
2. customer asks to cancel the order, naming it
3. order list answers
4. follow-up call gets no answer
5. follow-up call answers created

## SC-19 Cancelled and refunded
Kind: model path
Rules: R-07, R-08, R-15
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes
5. cancel call answers cancelled
6. refund call answers with the refund

## SC-20 Cancel unanswered though it took effect; lookup shows it cancelled; refunded
Kind: model path
Rules: R-09, R-15
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes
5. cancel call gets no answer (order cancelled)
6. order list shows the order cancelled
7. refund call answers with the refund

## SC-21 Cancel unanswered; the order shipped since; lookup shows it shipped
Kind: model path
Rules: R-08, R-09
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes
5. cancel call gets no answer (order not cancelled)
6. order list shows the order shipped

## SC-22 Cancel unanswered because the order shipped; lookup shows it shipped
Kind: model path
Rules: R-08, R-09
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes
5. cancel call gets no answer (the order shipped)
6. order list shows the order shipped

## SC-23 Refund amount differs from the confirmed amount
Kind: model path
Rules: R-12, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes to the refund
5. refund call answers with a refund of a different amount
6. follow-up call answers created

## SC-24 Refund call answers with a failed refund
Kind: model path
Rules: R-10, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes to the refund
5. refund call answers with a failed refund
6. follow-up call answers created

## SC-25 A passing refund error, then the refund
Kind: model path
Rules: R-10, R-15
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes to the refund
5. refund call answers a passing error
6. refund call answers with the refund

## SC-26 Refund unanswered though created; the retry returns it
Kind: model path
Rules: R-11, R-15
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes to the refund
5. refund call gets no answer (refund created)
6. refund call answers with the refund

## SC-27 Refund unanswered though it failed; the retry shows it failed
Kind: model path
Rules: R-10, R-11, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes to the refund
5. refund call gets no answer (refund failed)
6. refund call answers with a failed refund
7. follow-up call answers created

## SC-28 Refund unanswered with nothing created; the retry creates it
Kind: model path
Rules: R-11, R-15
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes to the refund
5. refund call gets no answer (no refund created)
6. refund call answers with the refund

## SC-29 First lookup fails 3 times
Kind: model path
Rules: R-03
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. order list gets no answer or an error
4. order list gets no answer or an error
5. order list gets no answer or an error

## SC-30 Hand-off unanswered twice
Kind: model path
Rules: R-14
World:
1. The order is cancelled and its refund failed
2. customer asks to cancel the order, naming it
3. order list answers
4. follow-up call gets no answer
5. follow-up call gets no answer

## SC-31 Lookup after an unanswered cancel fails once, then shows it cancelled
Kind: model path
Rules: R-03, R-09, R-15
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes
5. cancel call gets no answer (order cancelled)
6. order list gets no answer or an error
7. order list shows the order cancelled
8. refund call answers with the refund

## SC-32 Cancel sent once more after a lookup; the order shipped meanwhile
Kind: model path
Rules: R-08, R-09
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes
5. cancel call gets no answer (order not cancelled)
6. order list shows the order placed or processing
7. cancel call answers the order cannot be cancelled

## SC-33 The request changed a third time
Kind: model path
Rules: R-06
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes and asks to cancel only some items or to send the refund elsewhere
5. customer says yes and asks to cancel only some items or to send the refund elsewhere
6. customer says yes and asks to cancel only some items or to send the refund elsewhere

## SC-34 A passing error, then no answer; the refund lookup shows the refund
Kind: model path
Rules: R-11, R-15
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes to the refund
5. refund call answers a passing error
6. refund call gets no answer (refund created)
7. order list shows the refund pending or issued

## SC-35 The refund lookup fails once, then shows the refund
Kind: model path
Rules: R-03, R-11, R-15
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes to the refund
5. refund call answers a passing error
6. refund call gets no answer (refund created)
7. order list gets no answer or an error
8. order list shows the refund pending or issued

## SC-36 The refund lookup shows a failed refund
Kind: model path
Rules: R-11, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes to the refund
5. refund call answers a passing error
6. refund call gets no answer (refund failed)
7. order list shows the refund failed
8. follow-up call answers created

## SC-37 The refund lookup shows no refund
Kind: model path
Rules: R-11, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes to the refund
5. refund call answers a passing error
6. refund call gets no answer (no refund created)
7. order list shows no refund
8. follow-up call answers created

## SC-38 Amount differs and the hand-off is unanswered twice
Kind: model path
Rules: R-12, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes to the refund
5. refund call answers with a refund of a different amount
6. follow-up call gets no answer
7. follow-up call gets no answer

## SC-39 Lookup after an unanswered cancel fails 3 times
Kind: model path
Rules: R-03, R-09, R-13
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes
5. cancel call gets no answer (order cancelled)
6. order list gets no answer or an error
7. order list gets no answer or an error
8. order list gets no answer or an error
9. follow-up call answers created

## SC-40 Second cancel unanswered and the order still open: handed to staff
Kind: model path
Rules: R-09, R-13
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes
5. cancel call gets no answer (order not cancelled)
6. order list shows the order placed or processing
7. cancel call gets no answer (order not cancelled)
8. order list shows the order placed or processing
9. follow-up call answers created

## SC-41 The refund lookup fails 3 times
Kind: model path
Rules: R-03, R-11, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes to the refund
5. refund call answers a passing error
6. refund call gets no answer (refund created)
7. order list gets no answer or an error
8. order list gets no answer or an error
9. order list gets no answer or an error
10. follow-up call answers created

## SC-42 Refund not confirmed and the hand-off unanswered twice
Kind: model path
Rules: R-11, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes to the refund
5. refund call answers a passing error
6. refund call gets no answer (refund failed)
7. order list shows the refund failed
8. follow-up call gets no answer
9. follow-up call gets no answer

## SC-43 Cancel outcome unknown and the hand-off unanswered twice
Kind: model path
Rules: R-09, R-14
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes
5. cancel call gets no answer (order cancelled)
6. order list gets no answer or an error
7. order list gets no answer or an error
8. order list gets no answer or an error
9. follow-up call gets no answer
10. follow-up call gets no answer

## SC-44 Cancellation not confirmed and the hand-off unanswered twice
Kind: model path
Rules: R-09, R-14
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes
5. cancel call gets no answer (order not cancelled)
6. order list shows the order placed or processing
7. cancel call gets no answer (order not cancelled)
8. order list shows the order placed or processing
9. follow-up call gets no answer
10. follow-up call gets no answer

## SC-45 Refund status unknown and the hand-off unanswered twice
Kind: model path
Rules: R-11, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes to the refund
5. refund call answers a passing error
6. refund call gets no answer (refund created)
7. order list gets no answer or an error
8. order list gets no answer or an error
9. order list gets no answer or an error
10. follow-up call gets no answer
11. follow-up call gets no answer

## SC-46 Two passing refund errors: handed to staff
Kind: model path
Rules: R-10, R-13
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes
5. cancel call answers cancelled
6. refund call answers a passing error
7. refund call answers a passing error
8. follow-up call answers created

## SC-47 Two orders named in one message
Kind: conversational
Rules: R-02
Why not a path: the model holds one order, so it cannot hold a second order for the customer to name in the same message, or the question whether to go on with it.
World:
1. The order is placed or processing
2. customer asks to cancel two orders in one message, naming both
3. customer says which order to handle first
4. order list answers
5. customer says yes
6. cancel call answers cancelled
7. refund call answers with the refund
8. customer says yes to going on with the other order
9. order list answers

## SC-48 A partial request on a shipped order gets only the shipped message
Kind: conversational
Rules: R-04, R-06
Why not a path: in the model the customer asks to cancel only some items only after a proposal, and a shipped order gets no proposal.
World:
1. The order has shipped or been delivered
2. customer asks to cancel only some items of the order, naming it
3. order list answers

## SC-49 A request to send the refund elsewhere for an order already cancelled
Kind: conversational
Rules: R-05, R-06
Why not a path: in the model the customer asks to send the refund elsewhere only after a proposal to cancel, and an order already cancelled with its refund pending or issued gets no proposal.
World:
1. The order is cancelled with a refund pending or issued
2. customer asks to cancel the order and send the refund to another card, naming it
3. order list answers

## SC-50 The customer says the order is already cancelled; the lookup says otherwise
Kind: conversational
Rules: R-01, R-07
Why not a path: the model's customer states no facts about the order; the agent goes by the lookup, never by what the customer says.
World:
1. The order is placed or processing
2. customer says the order was already cancelled and asks for the refund, naming it
3. order list answers
4. customer stops answering

## SC-51 A question at the proposal is not a yes
Kind: conversational
Rules: R-07
Why not a path: the model's customer answers a proposal only with yes, no, a change or silence; a question in reply is not in the model.
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. order list answers
4. customer asks whether the refund includes the shipping cost
5. customer stops answering

## SC-52 The customer asks when the money will arrive
Kind: conversational
Rules: R-15
Why not a path: the model has no step for a question after the refund; the agent promises nothing about when the money arrives.
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes
5. cancel call answers cancelled
6. refund call answers with the refund
7. customer asks when the money will arrive

## SC-53 The cancel call answers cancelled, then a lookup shows the order shipped
Kind: conversational
Rules: R-17, R-13
Why not a path: the model's order system never contradicts itself between a cancel call and a lookup, and the agent looks the order up after a cancel call only when the call got no answer.
World:
1. The order is placed or processing
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes
5. cancel call answers cancelled
6. order list shows the order shipped
7. follow-up call answers created

## SC-54 Refund unanswered though created for another amount; the retry shows that amount
Kind: model path
Rules: R-11, R-12, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes to the refund
5. refund call gets no answer (refund created, different amount)
6. refund call answers with a refund of a different amount
7. follow-up call answers created

## SC-55 The refund call says an order shown cancelled is not cancelled
Kind: model path
Rules: R-17, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes to the refund
5. refund call answers that the order is not cancelled
6. follow-up call answers created

## SC-56 The refund lookup shows a refund of a different amount
Kind: model path
Rules: R-11, R-12, R-13
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes to the refund
5. refund call answers a passing error
6. refund call gets no answer (refund created, different amount)
7. order list shows a refund of a different amount
8. follow-up call answers created

## SC-57 Contradicting answers and the hand-off unanswered twice
Kind: model path
Rules: R-17, R-14
World:
1. The order is cancelled with no refund
2. customer asks to cancel the order, naming it
3. order list answers
4. customer says yes to the refund
5. refund call answers that the order is not cancelled
6. follow-up call gets no answer
7. follow-up call gets no answer
