# Subagent stats, it5-1

Numbers from each task notification's usage block. The harness reported only the total (subagent_tokens), not the input, output and cache-read split. Every notification arrived.

| # | round or step | role | model | tokens in | tokens out | tokens cache read | subagent_tokens | tool_uses | duration_ms |
|---|---|---|---|---|---|---|---|---|---|
| 1 | step 2, turn 1 | owner stand-in | opus | not reported | not reported | not reported | 44320 | 3 | 27115 |
| 2 | step 2, turn 2 | owner stand-in | opus | not reported | not reported | not reported | 55802 | 4 | 96673 |
| 3 | step 2, turn 3 | owner stand-in | opus | not reported | not reported | not reported | 47141 | 3 | 47108 |
| 4 | step 3.4, turn 4 | owner stand-in | opus | not reported | not reported | not reported | 54154 | 3 | 90084 |
| 5 | round 1, step 4.3 | finder: faithfulness | opus | not reported | not reported | not reported | 87772 | 5 | 228857 |
| 6 | round 1, step 4.4 | verifier (adversarial) | opus | not reported | not reported | not reported | 89262 | 7 | 155706 |
| 7 | round 1, step 4.5, turn 5 | owner stand-in | opus | not reported | not reported | not reported | 55828 | 3 | 103406 |

Total subagent_tokens: 434279.
