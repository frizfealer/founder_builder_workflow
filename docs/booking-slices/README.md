# Booking slices: task 126 cut by to-tickets

Task 126 builds the café's booking system as part of the product and moves the café's scenario
tests onto it. These seven Proposed tickets cut it into slices, from the café spec at
`.claude/skills/agent-spec/examples/cafe/spec/` and the architecture notes at
`examples/cafe_reservation_agent/architecture-notes.md` (commit 0401dfb). Nothing is written
under `tasks/` and nothing is built.

## Ids

The highest task id on branch `re-create-from-scratch` was **127**, checked on 2026-11-27 at
09:57 EST with `git ls-tree --name-only re-create-from-scratch tasks/`. That is the local branch,
checked out in the `founder-builder-workflow` worktree at 16c35a6; `origin/re-create-from-scratch`
is older and stops at 071. The tickets are numbered from 128.

Rechecked on 2026-11-27 at 10:42 EST, before the commit: the branch had moved to f00c9d5 and
added tasks 135 and 136 (both Backlog, both manager tasks), so 128 to 134 are still free. The
same move brought the owner's rule of 2026-11-27 that spending under a cap the owner set goes in
cost, not in risk (task-fields.md). The risk levels follow it: 128 to 133 are Medium and 134 is
Low; the 5-dollar caps are in each cost.

## The slices

| id | slice | blocked by | gating scenarios | Claude API calls |
|---|---|---|---|---|
| 128 | Café spec: the booking system is part of the product, with its tables, sittings and start times | 122, 123, 124 | full run, reference agent, the new scenario included; drafts judge cases for the new scenario and stops for the owner's approval | up to 5 US dollars |
| 129 | Booking system tracer: hold, book and release on Postgres, with a scenario run against it | 128 | SC-08, SC-04, SC-10, SC-26, reference agent; SC-08 with the café agent, 3 runs | up to 5 US dollars |
| 130 | "Taken" from the café's own tables, and no two overlapping holds on one table | 129 | SC-07, SC-02, SC-23 | none |
| 131 | Holds lapse on the clock, and a call can be made to get no answer | 130 | SC-03, SC-05, SC-06, SC-09, SC-11, SC-12, SC-13, SC-14, SC-15, SC-16, SC-18, SC-20, SC-22, SC-24 | none |
| 132 | A time in between is refused, and the agent asks for one on the hour or half hour | 128, 129 | the new scenario of 128, café agent and AI judge | up to 5 US dollars |
| 133 | Every scenario runs against the real booking system, and the stand-in keeps no booking logic | 130, 131, 132 | full run, reference agent; SC-08, SC-04, SC-03, SC-05, SC-07 with the café agent | up to 5 US dollars |
| 134 | One command to talk with the agent against the real booking system | 129 | none; one transcript of a booking | up to 5 US dollars |

Slices 130 and 131 run their scenarios with the reference agent and no AI model. Together, 129,
130 and 131 cover every scenario that calls the booking system. The other seven (SC-01, SC-17,
SC-19, SC-21, SC-25, SC-27, SC-28) make no booking call, and slice 133 runs them with the full run.
Together the slices cover all 28 café scenarios, and 128 adds one more.
Every slice's notes carry a cap of 5 US dollars of Claude API calls.

## The owner's answers to F2, for the first version

- The café has a list of tables, each with its number of seats: two for 2, two for 4, one for 8.
  The list is data the café can change.
- A request gets the smallest free table that seats the party. If none is free, the answer is
  "taken".
- A booking keeps its table for one sitting, a setting of 90 minutes.
- Bookings start only on the hour or the half hour, on any day.
- When a visitor asks for a time in between, the agent says so and asks them to choose one. It
  holds nothing until they do.
- The booking tools refuse any other start time before calling the booking system.
- The store refuses two bookings for one table that overlap in time.
- Opening hours and combining tables are risk R6.

## The owner's answers to the quiz (to-tickets' step 4), 2026-11-27

The tracker note makes this step the owner's reading of the Proposed tickets.

1. **Granularity:** keep seven slices.
2. **128 waits for 122, 123 and 124.** They are In progress and change the café tests; 128
   regenerates the feature files they are gated on.
3. **131 waits for 130**, since both change the same booking module. 132 and 134 keep their
   dependencies.
4. **134 uses a throwaway Postgres**, as drafted. Its notes say a store that lasts is a later
   architecture decision, not part of this slice.
5. **Judge cases for the new scenario:** 128 drafts them, checks the AI judge on them, and stops
   for the owner's approval before they join the judge's measuring set. Its line (7) is the
   owner's, so the task does not merge until he approves. The judge check makes Claude API
   calls, so 128 carries the 5-dollar cap and needs the Claude API.
6. **The live agent in 129:** as first drafted, 129 ran only the reference agent, the scripted
   one. It now also runs SC-08 with the café agent and the AI judge, 3 runs against the real
   booking system, all 3 passing, under the 5-dollar cap.

## Lint output

Run on a temporary copy of `re-create-from-scratch` at f00c9d5, with the seven drafts copied
into its `tasks/`, using
`python3 .claude/skills/manage/scripts/tasks.py lint --root <copy>`:

```
136 task(s), 0 problem(s)
```
