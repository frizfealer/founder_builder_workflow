# Input ledger, step 1

Inputs read: `product/product-idea.md` (the only product document).

| # | Input | Required | Status | Source or gap |
|---|---|---|---|---|
| 1 | The capability: the customer's goal and what starts it | yes | partial | product-idea.md: "A customer should be able to use natural-language conversation to cancel an order they placed and get their money back." Trigger: the customer asks, in conversation, to cancel an order. Gap: what counts as done (order cancelled and refund issued, or refund only started), whether part of an order can be cancelled, and which orders the request may be about. Go-home-happy and one-sitting tests pass if success is "order cancelled, refund issued"; the money reaching the customer's bank later is a system claim, not a step. |
| 2 | Systems and tools: each system the tools reach, its owner and its docs; each tool's parameters, returns and failures | yes | proposed | No system or tool is named. Step 2 asks which systems the tools reach; step 3.4 proposes the tool set. |
| 3 | Data: the records and fields the rules depend on | yes | missing | Nothing supplied: no order record, status, payment or refund fields. |
| 4 | Authorization: what counts as permission to act, what voids it | no | missing | Nothing supplied: how the agent knows the person owns the order, and what counts as their yes to cancel and refund. |
| 5 | Domain rules | no | partial | product-idea.md names "the store's cancellation and refund rules" and "the right form for their situation" but states none of them. |
| 6 | Known failure cases or transcripts | no | missing | None supplied. |
