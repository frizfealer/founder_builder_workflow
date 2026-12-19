COMMENTS: 5 findings

Paths are relative to `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-267`.

- examples/habit_tracker/scenarios/steps/fixtures.ts:30-31: "The habits a Given made active, by their names, which "the user still has three active habits", "the user can check in all five habits" and "nothing is deleted" read.": the list of readers is incomplete. "the user sees a warning that offers to pay, or to choose which three habits keep working" reads `activeHabits` too (`steps/thens/lapsed-payment.ts:112`, called from line 163). Someone changing the field from this list would miss that Then. Fails "Document What Code Cannot Say" (the cross-module dependency is stated wrongly).
- examples/habit_tracker/scenarios/steps/lapsed-payment.steps.ts:34: "Paid as long before `until` as a sign-in lasts, so the scenario can name any day between the two.": this is wrong against its owner. A sign-in lasts 30 days (`test-handover.md:131`). The code subtracts `CLOCK_MAY_MOVE_ON_DAYS`, which is 28, the 30 days less a two-day margin (`steps/product.ts:32-37`). The reason should be that the clock may move on at most that many days between two visits, which the constant already documents. Fails "Put Knowledge in One Place".
- examples/habit_tracker/scenarios/steps/product.ts:103 and examples/habit_tracker/scenarios/steps/product.ts:110: "on a fresh start it refuses them" and "as on a fresh start": the stand-in's starting state is written in two neighbouring comments, and its owner is `test-handover.md:818` ("On a fresh start the stand-in accepts no payment"). If that default changes, both comments go stale. Keep it in one of them at most; without the phrase, line 110 loses nothing a caller of `refusePayments` needs. Fails "Put Knowledge in One Place".
- examples/habit_tracker/scenarios/steps/thens/lapsed-payment.ts:2-3: "Each check builds its locators here from the names in screens.ts, for the reasons the top of categories.ts gives.": this is not true of each check. `expectNothingDeleted` (line 98) builds no locator here. It calls `TodayChecks.expectDoneOn` of `steps/thens/tracer-checks.ts:18`, which builds its own. The sentence should name that exception, as the top of `categories.ts` (lines 3-5) does for its one screen method. Fails "Document What Code Cannot Say" (the comment contradicts the code).
- examples/habit_tracker/scenarios/steps/thens/lapsed-payment.ts:34: "A habit already done today is first tapped to undo that.": this narrates a step inside the function that line 48 already says (`if (... === 'true') await tapToShow(false)`). A reader of the body loses nothing without it. The sentences around it, what counts as "can check in" and the state each habit is left in, are worth keeping. Fails "Document What Code Cannot Say" (not the steps it takes inside).

**Read:** I judged every listed line of these six files, all under `examples/habit_tracker/scenarios/steps/`:
- `fixtures.ts`
- `free-limit.steps.ts`
- `lapsed-payment.steps.ts`
- `product.ts`
- `screens.ts`
- `thens/lapsed-payment.ts`

I checked the sentences against `test-handover.md`, `spec.md` (rule 7 and "Build step 4"), `architecture-notes.md` (AD-2), `features/07-sign-in-payment-free-limit.feature`, `scenarios/README.md`, `steps/tracker.ts` and `steps/thens/tracer-checks.ts`. I read only parts of the first three and of `tracker.ts`.
