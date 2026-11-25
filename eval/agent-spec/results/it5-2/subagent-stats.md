# Subagent stats (it5-2)

Token split (input / output / cache-read) is not reported by the harness for Agent-tool subagents; only subagent_tokens, tool_uses and duration_ms from each task notification.

| # | step / round | role | model | subagent_tokens | tool_uses | duration_ms | notification |
|---|---|---|---|---|---|---|---|
| 1 | step 2 | stand-in turn 1 | opus | 44423 | 3 | 20552 | arrived |
| 2 | step 2 | stand-in turn 2 | opus | 50571 | 3 | 70615 | arrived |
| 3 | step 2 | stand-in turn 3 | opus | 48606 | 2 | 51439 | arrived |
| 4 | step 3.4 | stand-in turn 4 (tool confirmation and decision turn) | opus | 60919 | 6 | 103776 | arrived |
| 5 | round 1, 4.3 | finder: faithfulness | opus | 82716 | 6 | 181426 | arrived |
| 6 | round 1, 4.4 | verifier: adversarial | opus | 100244 | 12 | 174972 | arrived |
| 7 | step 4.5 (round 1) | stand-in turn 5 (rule-change proposals R-10, R-09) | opus | 47641 | 3 | 52479 | arrived |
