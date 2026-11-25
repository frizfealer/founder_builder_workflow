# Harbor Goods order-support agent

The agent lets a signed-in Harbor Goods customer cancel an order they placed and get their money
back, in conversation, without knowing the store's cancellation and refund rules. It may cancel a
whole order that is placed or processing, issue that order's refund to the payment method the
customer paid with, and hand a case to store staff as a follow-up task. It changes nothing else.

Read in this order:

1. [Claims](claims.md): what the spec relies on about the order system, the payment provider and the staff task queue, and about Harbor Goods.
2. [Rules](rules.md): the rules, what the agent does in each situation, and the decisions behind them.
3. [Policy](policy.md): the chart, and each rule break as its shortest path.
