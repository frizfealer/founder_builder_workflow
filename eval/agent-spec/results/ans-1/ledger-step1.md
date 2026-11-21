# Input ledger, step 1

Inputs read: `product/product-idea.md` (the only document passed).

| # | Input | Required | Status | Source or gap |
|---|---|---|---|---|
| 1 | The capability: the customer's goal and what starts it | yes | found | product-idea.md: "A customer should be able to use natural-language conversation to cancel an order they placed and get their money back." Trigger: the customer asks, in conversation, to cancel an order. Exits: the order is cancelled and refunded (success), or it is not (failure). Passes go-home-happy and one-sitting. |
| 2 | Systems and tools: each system the tools reach, its owner and its docs; each tool's parameters, returns and failures | yes | proposed | No system, owner, docs or tool is named. The systems go to the owner first; the tool set is proposed in step 3.4. |
| 3 | Data: the records and fields the rules depend on | yes | missing | No record is described: which fields of an order (status, items, amount paid, payment method, who placed it) the rules depend on. |
| 4 | Authorization: what counts as permission to act, what voids it | no | missing | Nothing says how the customer is identified as the one who placed the order, or what counts as their go-ahead to cancel and refund. |
| 5 | Domain rules | no | partial | product-idea.md says the store has "cancellation and refund rules" and forms "for their situation", but states none of them. |
| 6 | Known failure cases or transcripts | no | missing | None supplied. |

Row 1 against the use-case checklist: one user goal (cancel and be refunded), one trigger the agent perceives (the customer asks to cancel an order), two exits (cancelled and refunded; not cancelled). It passes the go-home-happy and one-sitting tests.
