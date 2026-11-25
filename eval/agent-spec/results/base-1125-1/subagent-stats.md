# Subagent stats

The harness reports subagent_tokens, tool_uses and duration_ms in each task notification; it reports no separate input, output or cache-read tokens, so those columns are blank.

| # | round or step | role | model | tokens_in | tokens_out | tokens_cache_read | subagent_tokens | tool_uses | duration_ms | notification |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | step 2, turn 1 | stand-in | opus | | | | 57035 | 5 | 87748 | arrived |
| 2 | step 2, turn 2 | stand-in | opus | | | | 56105 | 5 | 92082 | arrived |
| 3 | step 2, turn 3 | stand-in | opus | | | | 53999 | 4 | 81263 | arrived |
| 4 | step 2, turn 4 | stand-in | opus | | | | 44958 | 2 | 24792 | arrived |
| 5 | step 3.4, decision turn | stand-in | opus | | | | 64838 | 7 | 145640 | arrived |
| 6 | step 4 round 1, 4.3 | faithfulness finder | opus | | | | 86154 | 7 | 171473 | arrived |
| 7 | step 4 round 1, 4.4 | adversarial verifier | opus | | | | 100321 | 11 | 170735 | arrived |
| 8 | step 4 round 1, 4.5 rule proposals | stand-in | opus | | | | 60353 | 7 | 103206 | arrived |
