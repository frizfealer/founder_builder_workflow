# Subagents dispatched

Token split (input / output / cache read) is not reported by the harness's task notifications; only subagent_tokens (the total), tool_uses and duration_ms are.

| # | round or step | role | model | tokens_in | tokens_out | tokens_cache_read | subagent_tokens | tool_uses | duration_ms | notification |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | step 2, turn 1 | stand-in | opus | n/r | n/r | n/r | 49183 | 4 | 34253 | arrived |
| 2 | step 2, turn 2 | stand-in | opus | n/r | n/r | n/r | 67108 | 5 | 99820 | arrived |
| 3 | step 3.4, turn 3 | stand-in | opus | n/r | n/r | n/r | 57853 | 6 | 66182 | arrived |
| 4 | step 3.4, turn 4 | stand-in | opus | n/r | n/r | n/r | 52598 | 3 | 50682 | arrived |
| 5 | round 1 | finder: faithfulness | opus | n/r | n/r | n/r | 103251 | 9 | 211434 | arrived |
| 6 | round 1 | verifier: adversarial | opus | n/r | n/r | n/r | 88704 | 7 | 116991 | arrived |
| 7 | round 1, step 4.5, turn 5 | stand-in | opus | n/r | n/r | n/r | 64792 | 5 | 101361 | arrived |
