# Subagent stats, it6-4

Token split (input / output / cache read) was not reported by the harness for any subagent; only subagent_tokens, tool_uses and duration_ms from each task notification. Every notification arrived.

| # | round | step | role | model | tokens_in | tokens_out | tokens_cache_read | subagent_tokens | tool_uses | duration_ms |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0 | 2 | stand-in turn 1 | opus | n/a | n/a | n/a | 44405 | 3 | 22582 |
| 2 | 0 | 2 | stand-in turn 2 | opus | n/a | n/a | n/a | 50989 | 3 | 70175 |
| 3 | 0 | 2 | stand-in turn 3 | opus | n/a | n/a | n/a | 51996 | 5 | 75993 |
| 4 | 0 | 2 | stand-in turn 4 | opus | n/a | n/a | n/a | 50734 | 3 | 67953 |
| 5 | 0 | 3.4 | stand-in turn 5 (decision turn 1: tool set, C-58) | opus | n/a | n/a | n/a | 49250 | 3 | 57645 |
| 6 | 0 | 3.4 | stand-in turn 6 (decision turn 2: C-58) | opus | n/a | n/a | n/a | 44755 | 3 | 26967 |
| 7 | 1 | 4.3 | finder: faithfulness | opus | n/a | n/a | n/a | 95077 | 7 | 228508 |
| 8 | 1 | 4.4 | verifier: adversarial | opus | n/a | n/a | n/a | 99794 | 16 | 198908 |
| 9 | 1 | 4.5 | stand-in turn 7 (rule-change proposals) | opus | n/a | n/a | n/a | 52119 | 4 | 85992 |
| total | | | | | | | | 539119 | 47 | 834723 |
