# Subagent stats

The harness's task notifications report subagent_tokens, tool_uses and duration_ms only; no input / output / cache-read split was reported, so those columns are blank.

| # | round / step | role | model | tokens_in | tokens_out | tokens_cache_read | tool_uses | duration_ms | subagent_tokens | notification |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | round 0 / step 2 | stand-in, turn 1 | opus | | | | 2 | 17273 | 43995 | arrived |
| 2 | round 0 / step 2 | stand-in, turn 2 | opus | | | | 3 | 91841 | 57134 | arrived |
| 3 | round 0 / step 2 | stand-in, turn 3 | opus | | | | 5 | 89312 | 59189 | arrived |
| 4 | round 0 / step 3.4 | stand-in, turn 4 (decision turn) | opus | | | | 4 | 121208 | 64370 | arrived |
| 5 | round 0 / step 3.4 | stand-in, turn 5 (decision turn 2) | opus | | | | 2 | 58900 | 48191 | arrived |
| 6 | round 1 / step 4.3 | finder: faithfulness | opus | | | | 13 | 290738 | 101201 | arrived |
| 7 | round 1 / step 4.4 | verifier: adversarial | opus | | | | 12 | 194542 | 115487 | arrived |
| 8 | round 1 / step 4.5 | stand-in, turn 6 (rule changes) | opus | | | | 4 | 98537 | 56472 | arrived |
