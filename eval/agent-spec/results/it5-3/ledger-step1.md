# Input ledger (step 1)

Inputs read: `product/product-idea.md` (the only product document).

| # | Input | Required | Status | Source or gap |
|---|---|---|---|---|
| 1 | The capability: the customer's goal and what starts it | yes | found | product-idea.md: "A customer should be able to use natural-language conversation to cancel an order they placed and get their money back." Trigger: the customer asks, in conversation, to cancel an order. Passes the use-case checklist's user-goal tests: go-home-happy (order cancelled, money back), one sitting, a perceivable trigger, two exits (cancelled and refunded / not cancelled). |
| 2 | Systems and tools: each system the tools reach, its owner and its docs; each tool's parameters, returns and failures | yes | proposed | No system or tool is named. The systems are asked first in step 2; the tool set is proposed in step 3.4. |
| 3 | Data: the records and fields the rules depend on | yes | missing | Nothing names the order record or its fields (status, shipped or not, amount paid, payment method, who placed it). |
| 4 | Authorization: what counts as permission to act, what voids it | no | missing | Nothing says what counts as the customer's permission to cancel and refund, or how the agent knows the customer placed the order. |
| 5 | Domain rules | no | partial | product-idea.md names "the store's cancellation and refund rules" and "the right form for their situation", but does not state the rules or the forms. |
| 6 | Known failure cases or transcripts | no | missing | None supplied. |
