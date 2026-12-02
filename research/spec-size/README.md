# Spec size: the café spec measured and rewritten by hand

Written by Claude in chat on 2026-12-02, on the owner's word that the café spec is too long to read.
It is the evidence behind the task "agent-spec: each answer of the owner's is written once" and one
count for task 165. Nothing here is read by a script.

## What was measured

The café spec at commit `af75639` (.claude/skills/agent-spec/examples/cafe/spec). Words are `wc -w`
on the whole file, table markup included.

| | as it is | `cafe-target/` | `cafe-with-rule-order/` |
|---|---|---|---|
| claims.md | 35 rows, 2,934 words | 11 rows, 695 words | the same file as cafe-target |
| rules.md | 6,019 words | 4,641 words | 4,531 words |
| rules (text and titles) | 16 rules, 1,547 words | 16 rules, 1,558 words, every rule's text unchanged | 16 rules, 1,471 words with a new section "When two rules apply" |
| rows of "What the agent does" | 24 rows, 1,635 words | 24 rows, 1,094 words | 24 rows, 1,066 words |
| decisions | 24 rows, 2,830 words | 28 rows, 1,982 words | the same rows |
| both files | 8,953 words | 5,336 words (40% fewer) | 5,226 words (42% fewer) |

Where the length came from, in the spec as it is:

- 24 of the 35 claims are the owner's own answers (kind policy or limit). Each is also a rule, and 18
  of them are also a decision row. The 11 system claims (C-01 to C-05, C-14 to C-19) are said nowhere else.
- The "decision" column restates the rule: 1,375 of the Decisions section's 2,830 words. The reasons
  are 1,045 words.
- A rule and its row say the same thing: R-16 is 432 words and its row 301.
- Nothing was ever removed: C-33 stayed after C-35 replaced it, D-21 and D-22 after D-24.

## The two rewrites

- `cafe-target/claims.md` and `cafe-target/rules.md`: duplication removed and **no rule's text
  changed**. Claims keep the 11 system rows. Each answer of the owner's is one decision row, which
  names the interview-log question that records it: six answers that had only a claim row became
  D-25 to D-30, and D-21 and D-22 are merged into D-24. A row of "What the agent does" names what the
  agent does and leaves the detail to the rule it cites. This is the starting point for the task.
- `cafe-with-rule-order/rules.md`: the same, plus the combined cases stated once by an order between
  rules. It changes the text of R-02, R-04, R-10, R-11, R-13, R-14 and R-16, which the owner has not
  approved. It is evidence for task 165 and is not to be applied.

## How it was checked, and what that does not show

- `check.py` passes on both with the counts of the spec as it is: 0 errors, 3,965 states, 6,974 steps,
  0 breaks, 51 scenarios (44 model paths) all replaying. model.py, scenarios.md, policy.md and
  chart.mmd were not touched.
- The checker reads ids and structure, not wording. That the shorter rows and decisions say the same
  as before was checked by Claude in chat by hand, sentence by sentence, with no second reader.
- Nothing downstream was run: the scenario tests quote rule and claim text word for word
  (data.json), and the café code's comments name claim ids, so both need re-pointing.

## What it showed

- An order between rules saved 110 of 4,641 words of rules.md once duplication was gone. Its case
  rests on the gaps it prevents (task 161), not on size.
- The estimate made beforehand, 2,500 to 3,000 words for rules.md, was wrong: the decision log does
  not shrink below about 2,000 words without losing reasons.
- The part that says what the agent does (rules and rows) is 2,652 words in cafe-target; the decision
  log is only read to ask why.
- A possible gap: a request for 8 or fewer at a time in between that is also outside the allowed
  window fits two rows today. The booking tools have an order (party, time in between, window); the
  spec states none.
- D-29 (one hold at a time) and D-30 (the confirmation id is told) were never put to the owner.

## The ids that moved

| claim | now |
|---|---|
| C-06 | D-02 |
| C-07 | D-25 |
| C-08 | D-26 |
| C-09 | D-27 |
| C-10 | D-01 |
| C-11 | D-28 |
| C-12 | D-29 |
| C-13 | D-30 |
| C-20 | D-12 |
| C-21, C-22, C-27 | D-15 |
| C-23, C-24, C-25 | D-13 |
| C-26 | D-14 |
| C-28 | D-16 |
| C-29 | D-17 |
| C-30, C-31 | D-19 |
| C-32, C-33, C-35 | D-24 |
| C-34 | D-23 |
| D-21, D-22 | D-24 |
