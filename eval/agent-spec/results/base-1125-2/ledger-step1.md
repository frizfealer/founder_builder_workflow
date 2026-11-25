# Input ledger (step 1)

Inputs read: `product-idea.md` (the only document passed).

| # | Input | Required | Status | Source or gap |
|---|---|---|---|---|
| 1 | The capability: the customer's goal and what starts it | yes | found | product-idea.md: "A customer should be able to use natural-language conversation to cancel an order they placed and get their money back." Trigger: the customer asks, in conversation, to cancel an order. Passes the user-goal tests: go-home-happy (the order is cancelled and the refund is under way), one sitting (one conversation), one trigger the agent can perceive (the request to cancel), two exits (cancelled and refunded / not cancelled). |
| 2 | Systems and tools: each system the tools reach, its owner and its docs; each tool's parameters, returns and failures | yes | proposed | The idea names no system, owner, docs or tool. Step 3.4 proposes the tool set; the systems question opens step 2. |
| 3 | Data: the records and fields the rules depend on | yes | missing | Nothing says which order fields decide whether an order can be cancelled (status, shipping, date placed), how the customer is identified, or what the refund amount is made of. |
| 4 | Authorization: what counts as permission to act, what voids it | no | missing | Nothing says how the agent knows the customer placed the order, or what counts as the customer's go-ahead to cancel. |
| 5 | Domain rules | no | missing | The idea refers to "the store's cancellation and refund rules" and "the right form for their situation" but gives neither. |
| 6 | Known failure cases or transcripts | no | missing | None supplied. |
