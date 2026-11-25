# Input ledger, step 1 (shown to the user; a turn with no question)

Inputs read: `product/product-idea.md` (the only document passed). No code paths.

| # | Input | Required | Status | Source or gap |
|---|---|---|---|---|
| 1 | The capability: the customer's goal and what starts it | yes | found | product-idea.md: "A customer should be able to use natural-language conversation to cancel an order they placed and get their money back." Trigger: the customer asks, in conversation, to cancel an order they placed. Goal: the order is cancelled and the money is returned. Passes the go-home-happy and one-sitting tests; one trigger (the request to cancel), two exits (cancelled and refunded, or not). |
| 2 | Systems and tools: each system the tools reach, its owner and its docs; each tool's parameters, returns and failures | yes | proposed | The inputs name no system and no tool, only "an online store". Step 3.4 proposes the tool set for the owner to confirm; the systems question opens step 2. |
| 3 | Data: the records and fields the rules depend on | yes | missing | Nothing says what an order record holds: its status (placed, shipped, ...), who placed it, how it was paid, the amount, or what refunded means. |
| 4 | Authorization: what counts as permission to act, what voids it | no | missing | Nothing says how the agent knows the customer placed the order, or what counts as the customer's yes to cancel. |
| 5 | Domain rules | no | partial | product-idea.md says the store has "cancellation and refund rules" and forms "for their situation", but states none of them: which orders can be cancelled, how much is refunded, when. |
| 6 | Known failure cases or transcripts | no | missing | None supplied. |
