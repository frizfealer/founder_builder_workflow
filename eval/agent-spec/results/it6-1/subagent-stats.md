# Subagent stats, it6-1

All figures come from the task notifications. The harness reported only the total (subagent_tokens); it gave no input, output or cache-read split, so those columns are blank. Every notification arrived.

| # | round / step | role | model | tokens_in | tokens_out | tokens_cache_read | subagent_tokens | tool_uses | duration_ms |
|---|---|---|---|---|---|---|---|---|---|
| 1 | step 2 (turn 1) | stand-in: systems question | opus | | | | 44471 | 2 | 16933 |
| 2 | step 2 (turn 2) | stand-in: rows 3, 5, 4, 6 | opus | | | | 50857 | 2 | 60323 |
| 3 | step 2 (turn 3) | stand-in: fallback question | opus | | | | 44527 | 2 | 20299 |
| 4 | step 3.4 (turn 4) | stand-in: tool set, C-39, R-13 break, money | opus | | | | 67392 | 6 | 128728 |
| 5 | step 3.4 (turn 5) | stand-in: limits C-35, C-52, C-53 | opus | | | | 52127 | 3 | 66339 |
| 6 | round 1, step 4.3 | finder: faithfulness | opus | | | | 91815 | 9 | 233359 |
| 7 | round 1, step 4.4 | verifier: adversarial | opus | | | | 109850 | 12 | 181784 |
| 8 | round 1, step 4.5 (turn 6) | stand-in: R-12 rule proposal | opus | | | | 49270 | 5 | 49708 |
