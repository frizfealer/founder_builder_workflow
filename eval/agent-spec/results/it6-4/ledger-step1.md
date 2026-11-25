# Input ledger (step 1)

Inputs read: `product/product-idea.md` (the only document passed; no code paths).

| # | Input | Required | Status | Source or gap |
|---|---|---|---|---|
| 1 | The capability: the customer's goal and what starts it | yes | partial | product-idea.md: "A customer should be able to use natural-language conversation to cancel an order they placed and get their money back." Trigger: the customer asks, in the conversation, to cancel an order they placed. Gap: which orders can be cancelled (status, time since placing) and what "get their money back" means (full or partial, to which payment method). Passes the go-home-happy and one-sitting tests: the order is cancelled and the refund issued in one conversation. |
| 2 | Systems and tools: each system the tools reach, its owner and its docs; each tool's parameters, returns and failures | yes | proposed | No system or tool is named. Gap: the order system and the payment/refund system, their owners and docs. Step 3.4 proposes the tool set. |
| 3 | Data: the records and fields the rules depend on | yes | missing | No record or field is described. Gap: the order record (id, owner, status, amount paid, payment) and how the agent knows the customer placed the order. |
| 4 | Authorization: what counts as permission to act, what voids it | no | missing | Nothing supplied. |
| 5 | Domain rules | no | partial | product-idea.md names "the store's cancellation and refund rules" and "the right form for their situation" but does not state them. Gap: the rules themselves. |
| 6 | Known failure cases or transcripts | no | missing | Nothing supplied. |
