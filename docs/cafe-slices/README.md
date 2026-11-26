# Café slices: result of task 93

## Result: pass

Task 93's step (d) sets the pass line: every task file to-tickets writes passes `tasks.py lint`
after hand edits to field names at most, and the first slice is one end-to-end path that
scenarios of the café's BDD tests can gate.

- Every slice file passes `tasks.py lint`, with no hand edit (output below).
- The first slice, 119, is one end-to-end path: a visitor asks for a table, the agent holds it
  through the booking tools, proposes it, books it on a yes and gives the confirmation id. Café
  scenarios SC-08, SC-04, SC-03, SC-05 and SC-07 gate it.

## Hand edits

None. Every field came from the tracker note's mapping, so nothing had to be renamed or rewritten.

## What did not fit

Nothing. to-tickets' step 4, where it asks the owner about the breakdown, became the owner's
reading of the Proposed tickets, as the tracker note says. The owner answered on 2026-11-26, and
the slices were cut again to match the owner's answers:

- The prefactor slice was merged into the tracer, which makes only the harness changes its own
  gating scenarios need.
- The withdraw-and-change slice and the failed-change slice were merged.
- The button channel waits on R3, and no slice builds it.
- Every slice's notes cap its Claude API calls at 5 US dollars. A slice that would go past the
  cap stops, and the task parks with what it spent.
- In later answers the same day, the owner asked for a check of the AI message judge in the
  tracer. Before the judge's verdicts gate anything, it is run on every recorded judge case in
  the harness's case files (75 cases over 13 questions today). It must agree with the recorded
  answers on at least 9 in 10 overall. The builder's report gives the agreement per question
  and lists each disagreement. A gating run that asks the judge a question with no recorded case
  does not count, and the report says so. Later slices rely on this check unless the judge's
  prompt or model changes.

## Where the tracker note is

`docs/agents/issue-tracker.md`, where `/setup-matt-pocock-skills` records the tracker and
to-tickets reads it.

## The slices

| id | slice | blocked by | gating scenarios |
|---|---|---|---|
| 119 | Tracer: hold the table asked for, propose it, book it on a yes | none | SC-08, SC-04, SC-03, SC-05, SC-07 |
| 120 | A party of more than 8 is never held | 119 | SC-01, SC-02, SC-06, SC-21, SC-27 |
| 121 | An unanswered booking call is reported as unknown and never sent again | 119 | SC-12, SC-13 |
| 122 | Hold again once after an expired hold, then give up | 119 | SC-11, SC-16, SC-18 |
| 123 | Withdrawing or changing releases the hold first, and a failed change books nothing | 119 | SC-10, SC-09, SC-14, SC-15, SC-22, SC-23, SC-24 |
| 124 | Questions about free tables, existing reservations and other topics | 119 | SC-19, SC-25, SC-20, SC-26, SC-17, SC-28 |

Together they cover all 28 café scenarios.

## Lint output

Run on a temporary copy of the repo at HEAD, with the six drafts copied into its `tasks/`:

```
$ python3 .claude/skills/manage/scripts/tasks.py lint --root <copy>
123 task(s), 0 problem(s)
```

Run again by task 93's builder on 2026-11-26, after the branch was brought up to the working
branch, whose `tasks/` by then held 119 to 126 (the drafts replace 119 to 124 in the copy).
`python3 docs/cafe-slices/check_done_means.py` makes the copy and runs it:

```
$ python3 .claude/skills/manage/scripts/tasks.py lint --root build/cafe-slices-copy
126 task(s), 0 problem(s)
```
