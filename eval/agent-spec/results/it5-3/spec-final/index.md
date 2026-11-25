# Harbor Goods order-support agent

The agent lets a signed-in Harbor Goods customer cancel an order they placed, in conversation, and get their money back, without knowing the store's cancellation and refund rules. It may cancel a whole order that is placed or processing, issue the order's one refund, and create a follow-up task for store staff. It changes nothing else: no part of an order, no shipped order, no other customer's order.

Read in this order:

1. [Claims](claims.md): what the spec relies on about the order system, the payment provider, the staff task queue and Harbor Goods.
2. [Rules](rules.md): the rules, what the agent does in each situation, and the decisions behind them.
3. [Policy](policy.md): the chart, and each rule break as its shortest path.
