# Subagent stats

The harness reported only the total (subagent_tokens) in each task notification; no input / output / cache-read split was reported, so those columns are blank.

| # | round / step | role | model | tokens_in | tokens_out | tokens_cache_read | tool_uses | duration_ms | subagent_tokens | notification |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | step 2 | owner stand-in, turn 1 | opus | | | | 2 | 14940 | 43849 | arrived |
| 2 | step 2 | owner stand-in, turn 2 | opus | | | | 4 | 116114 | 60064 | arrived |
| 3 | step 2 | owner stand-in, turn 3 | opus | | | | 4 | 95259 | 59411 | arrived |
| 4 | step 3.4 | owner stand-in, turn 4 (decision turn) | opus | | | | 7 | 113293 | 63943 | arrived |
| 5 | round 1 (step 4.3) | finder: faithfulness | opus | | | | 5 | 267232 | 93926 | arrived |
| 6 | round 1 (step 4.4) | verifier: adversarial | opus | | | | 11 | 180383 | 111217 | arrived |
| 7 | step 4.5 | owner stand-in, turn 5 (rule changes from findings) | opus | | | | 5 | 80654 | 55508 | arrived |
