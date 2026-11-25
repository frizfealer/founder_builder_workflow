# Input ledger, step 1 (trial it6-2)

Inputs read: `product/product-idea.md` (the only document passed).

| # | Input | Required | Status | Source or gap |
|---|---|---|---|---|
| 1 | The capability: the customer's goal and what starts it | yes | partial | product-idea.md: "A customer should be able to use natural-language conversation to cancel an order they placed and get their money back." Trigger (customer asks to cancel an order) and goal (order cancelled, money back) are named. Gap: which orders can be cancelled (status, time window), and whether the refund is part of the same sitting or follows later. |
| 2 | Systems and tools: each system the tools reach, its owner and its docs; each tool's parameters, returns and failures | yes | proposed | No system or tool is named. Gap: the systems behind orders, cancellation and refunds, their owners and docs. Step 3.4 proposes the tool set. |
| 3 | Data: the records and fields the rules depend on | yes | missing | Nothing supplied. Gap: the order record (id, owner, status, items, amount paid, payment method) and the refund record. |
| 4 | Authorization: what counts as permission to act, what voids it | no | missing | Nothing supplied. Gap: how the agent knows the customer placed the order, and what counts as the customer's yes to cancel. |
| 5 | Domain rules | no | missing | product-idea.md says the store has "cancellation and refund rules" and different "forms" per situation, but states none. Gap: the rules themselves. |
| 6 | Known failure cases or transcripts | no | missing | Nothing supplied. |

Row 1 against the user-goal tests of the use-case checklist: go-home-happy holds (the order is cancelled and the money is on its way back); one sitting holds (one customer, one conversation, one order); one trigger the agent can perceive (the customer asks to cancel an order); two exits (cancelled with refund started, or not cancelled with the reason told).
