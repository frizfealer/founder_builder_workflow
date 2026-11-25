# Input ledger, step 1 (it5-2)

Inputs read: `product/product-idea.md` (the only product document).

| # | Input | Required | Status | Source or gap |
|---|---|---|---|---|
| 1 | The capability: the customer's goal and what starts it | yes | partial | product-idea.md: "A customer should be able to use natural-language conversation to cancel an order they placed and get their money back." Trigger: the customer asks, in conversation, to cancel an order. Gap: which orders can be cancelled, and what "get their money back" means (full refund, to what, when). Go-home-happy and one-sitting tests pass: the customer leaves with the order cancelled and the refund started, in one conversation. |
| 2 | Systems and tools: each system the tools reach, its owner and its docs; each tool's parameters, returns and failures | yes | proposed | No systems or tools named. Gap: which systems hold orders and payments, who owns them, where their docs are. Tools to be proposed in step 3.4. |
| 3 | Data: the records and fields the rules depend on | yes | missing | Nothing supplied. Gap: the order record (status, items, amount paid, payment method, who placed it) and the refund record. |
| 4 | Authorization: what counts as permission to act, what voids it | no | missing | Nothing supplied. Gap: how the agent knows the customer placed the order, and what counts as the customer's go-ahead to cancel and refund. |
| 5 | Domain rules | no | missing | product-idea.md says the store has "cancellation and refund rules" the customer should not need to know, but does not state them. Gap: the rules themselves (which order states can be cancelled, refund amount, fees, time windows). |
| 6 | Known failure cases or transcripts | no | missing | Nothing supplied. |
