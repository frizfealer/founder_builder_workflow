# Subagent stats (it6-3)

The harness reported subagent_tokens, tool_uses and duration_ms in each task notification; it did not report input, output or cache-read tokens separately for any subagent.

| # | round or step | role | model | tokens_in | tokens_out | tokens_cache_read | subagent_tokens | tool_uses | duration_ms | notification |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | step 2, turn 1 | stand-in | opus | n/r | n/r | n/r | 44269 | 3 | 19783 | arrived |
| 2 | step 2, turn 2 | stand-in | opus | n/r | n/r | n/r | 57815 | 4 | 88194 | arrived |
| 3 | step 2, turn 3 | stand-in | opus | n/r | n/r | n/r | 48150 | 2 | 45210 | arrived |
| 4 | step 3.4, turn 1 (tool confirmation, break, decisions) | stand-in | opus | n/r | n/r | n/r | 40813 | 2 | 23279 | arrived |
| 5 | step 3.4, turn 2 | stand-in | opus | n/r | n/r | n/r | 50953 | 6 | 74028 | arrived |
| 6 | step 4 round 1 | finder (faithfulness) | opus | n/r | n/r | n/r | 86681 | 6 | 174819 | arrived |
| 7 | step 4 round 1 | verifier (adversarial) | opus | n/r | n/r | n/r | 95696 | 9 | 140558 | arrived |
| 8 | step 4.5, round 1 proposal turn | stand-in | opus | n/r | n/r | n/r | 58838 | 5 | 110365 | arrived |
