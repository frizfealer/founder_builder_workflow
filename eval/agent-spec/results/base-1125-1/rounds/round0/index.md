# Harbor Goods order-support agent

The agent lets a signed-in customer of Harbor Goods, an online store, cancel an order they placed and get their money back, in conversation, without knowing the store's cancellation and refund rules or finding the right form. It may cancel a placed or processing order, issue the refund for a cancelled order, and create a follow-up task for store staff. It changes no other order.

Read in this order:

1. [Claims](claims.md): what the spec relies on about the store's order system, the payment provider and the staff task queue, and about Harbor Goods.
2. [Rules](rules.md): the rules, what the agent does in each situation, and the decisions behind them.
3. [Policy](policy.md): the chart, and each rule break as its shortest path.
