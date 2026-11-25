# Input ledger (step 1)

Inputs read: `product/product-idea.md` (the only document passed).

| # | Input | Required | Status | Source or gap |
|---|---|---|---|---|
| 1 | The capability: the customer's goal and what starts it | yes | partial | product-idea.md: "A customer should be able to use natural-language conversation to cancel an order they placed and get their money back." Trigger: the customer asks the agent to cancel an order. Gap: which orders may be cancelled, and what "get their money back" means (full or partial refund, to what, when). |
| 2 | Systems and tools: each system the tools reach, its owner and its docs; each tool's parameters, returns and failures | yes | missing | No system or tool is named. Gap: the store's order system and payment/refund system, their owners and docs; tools may be proposed in step 3.4. |
| 3 | Data: the records and fields the rules depend on | yes | missing | Gap: the order record (status, items, amount paid, payment method, ship state) and how the customer is identified. |
| 4 | Authorization: what counts as permission to act, what voids it | no | missing | Gap: how the agent knows the customer placed the order, and what counts as the customer's yes to cancel. |
| 5 | Domain rules | no | missing | product-idea.md mentions "the store's cancellation and refund rules" but does not state them. |
| 6 | Known failure cases or transcripts | no | missing | None supplied. |

Use-case checklist, row 1: go-home-happy passes (order cancelled and money back); one sitting passes (one customer, one conversation); trigger is perceivable (the customer asks to cancel an order); exits are success (cancelled and refunded) and failure (not cancelled, told why or handed on).
