# Harbor Goods order-support agent

The agent lets a signed-in Harbor Goods customer cancel an order they placed and get their money back, in conversation, without knowing the store's cancellation and refund rules. It may cancel an order that has not shipped, issue the refund for it in the order system, and create a follow-up task for store staff when it cannot finish. It changes no other order and moves no money itself.

Read in this order:

1. [Claims](claims.md): what the spec relies on about Harbor Goods' order system, its staff task queue and its payment provider, and about Harbor Goods.
2. [Rules](rules.md): the rules, what the agent does in each situation, and the decisions behind them.
3. [Policy](policy.md): the chart, and each rule break as its shortest path.
