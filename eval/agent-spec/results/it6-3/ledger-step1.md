# Input ledger (step 1)

Inputs read: `product/product-idea.md` (the only document passed).

| # | Input | Required | Status | Source or gap |
|---|---|---|---|---|
| 1 | The capability: the customer's goal and what starts it | yes | found | product-idea.md: "A customer should be able to use natural-language conversation to cancel an order they placed and get their money back." Trigger: the customer asks, in conversation, to cancel an order they placed. Passes the user-goal tests: one goal (cancel and be refunded), one sitting, the customer can stop satisfied once the order is cancelled and the refund is started; exits are cancelled-and-refunded or not cancelled. |
| 2 | Systems and tools: each system the tools reach, its owner and its docs; each tool's parameters, returns and failures | yes | proposed | No system or tool is named. Step 3.4 proposes the tool set; the systems, owners and docs are asked first in step 2. |
| 3 | Data: the records and fields the rules depend on | yes | missing | Nothing on the order record: how the customer's order is identified, which fields (status, amount paid, payment method) the rules read. |
| 4 | Authorization: what counts as permission to act, what voids it | no | missing | Nothing on who may cancel an order or what counts as the customer's go-ahead. |
| 5 | Domain rules | no | partial | product-idea.md names "the store's cancellation and refund rules" and "the right form for their situation" but gives none of them. |
| 6 | Known failure cases or transcripts | no | missing | None supplied. |
