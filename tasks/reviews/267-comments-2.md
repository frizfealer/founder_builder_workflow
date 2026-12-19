COMMENTS: 4 findings

- examples/habit_tracker/scenarios/steps/fixtures.ts:30-31: "The habits a Given made active, by their names, which "the user still has three active habits", "the user can check in all five habits" and "nothing is deleted" read.": the list of readers is incomplete. `activeHabits` is also read by "the user sees a warning that offers to pay, or to choose which three habits keep working" (thens/lapsed-payment.ts:126), "the fourth habit is not added" (thens/payment.ts:153) and "the user can add a fourth active habit" (thens/payment.ts:214). Someone changing the field from this list would miss three steps. Either say what the field holds without listing readers, or list them all. ("Put Knowledge in One Place": a hand-kept copy of the call sites that has already drifted.)
- examples/habit_tracker/scenarios/steps/lapsed-payment.steps.ts:34: "Paid as long before `until` as a sign-in lasts, so the scenario can name any day between the two.": the first half is wrong. The code goes back `CLOCK_MAY_MOVE_ON_DAYS`, which is 28 days. A sign-in lasts 30 days (test-handover.md:131 and 947; spec.md:205), and the constant's own comment (product.ts:32-36) says two days are kept as margin. The reason in the second half is good; the first half should say "as the clock may move on between two visits" or name the constant. ("Put Knowledge in One Place": it contradicts the owner of the fact.)
- examples/habit_tracker/scenarios/steps/product.ts:103 and examples/habit_tracker/scenarios/steps/product.ts:110: "on a fresh start it refuses them" and "as on a fresh start": the same fact is written twice, seven lines apart, and its owner is test-handover.md:818 ("On a fresh start the stand-in accepts no payment"). Line 103 is where a caller needs it; "as on a fresh start" on line 110 can go. Small. ("Put Knowledge in One Place")
- examples/habit_tracker/scenarios/steps/screens.ts:58: "The text in the row of a habit that is read-only.": it restates `historyNames.readOnly: todayNames.readOnly`. The object's own comment says these are the history view's names and cites the handover, and line 40 describes the text. Deleting it loses a reader nothing. Small. ("Document What Code Cannot Say")

**Read:** every sentence of all 75 listed lines was judged, in these files under `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-267/`:
- examples/habit_tracker/scenarios/steps/fixtures.ts
- examples/habit_tracker/scenarios/steps/free-limit.steps.ts
- examples/habit_tracker/scenarios/steps/lapsed-payment.steps.ts
- examples/habit_tracker/scenarios/steps/product.ts
- examples/habit_tracker/scenarios/steps/screens.ts
- examples/habit_tracker/scenarios/steps/thens/lapsed-payment.ts

I checked the sentences against the pages and code they rely on: test-handover.md (the free limit, paying, and lapsed and cancelled payments), spec.md (rule 7 and "Build step 4"), AD-2 in architecture-notes.md, scenarios/README.md, features/07-sign-in-payment-free-limit.feature, steps/tracker.ts, steps/payment.steps.ts, and thens/categories.ts (its top), thens/free-limit.ts and thens/payment.ts.
