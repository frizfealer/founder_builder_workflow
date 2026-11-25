# Subagent stats

The harness reports only subagent_tokens (a total), tool_uses and duration_ms in each task notification; no input/output/cache-read split was reported.

| # | round / step | role | model | tokens_in | tokens_out | tokens_cache_read | subagent_tokens | tool_uses | duration_ms | notification |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0 / step 2 | stand-in turn 1 | opus | n/r | n/r | n/r | 43980 | 3 | 26573 | arrived |
| 2 | 0 / step 2 | stand-in turn 2 | opus | n/r | n/r | n/r | 51048 | 3 | 70821 | arrived |
| 3 | 0 / step 2 | stand-in turn 3 | opus | n/r | n/r | n/r | 43958 | 2 | 18879 | arrived |
| 4 | 0 / step 3.4 | stand-in turn 4 (decision turn 1) | opus | n/r | n/r | n/r | 60245 | 4 | 108425 | arrived |
| 5 | 0 / step 3.4 | stand-in turn 5 (decision turn 2) | opus | n/r | n/r | n/r | 44977 | 2 | 26524 | arrived |
| 6 | 1 / step 4.3 | finder: faithfulness | opus | n/r | n/r | n/r | 82286 | 5 | 194614 | arrived |
| 7 | 1 / step 4.4 | verifier: adversarial | opus | n/r | n/r | n/r | 99803 | 9 | 155492 | arrived |
| 8 | 1 / step 4.5 | stand-in turn 6 (rule-change proposals) | opus | n/r | n/r | n/r | 50539 | 4 | 72163 | arrived |
