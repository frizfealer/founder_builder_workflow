COMMENTS: 4 findings
- examples/habit_tracker/scenarios/steps/screens.ts:227: "The line of the habit's current and best streak, under its name in its list item.": This repeats the doc of `todayNames.streakLine` at screens.ts:22-25 ("The line under a habit's name ... current streak ... best"). The rest is in the method name and its one-line body (`this.habitItem(habit).getByText(todayNames.streakLine)`). Delete it and a reader loses nothing. Fails "Document What Code Cannot Say" (and "Put Knowledge in One Place", because it states the same fact twice).
- examples/habit_tracker/scenarios/steps/screens.ts:273: "Clicks the link "Today" and waits for the main screen.": This retells the two-line body of `openToday` step by step (click the link `historyNames.today`, then expect `TodayScreen.shown`). Delete it and a reader of the name and body loses nothing. Fails "Document What Code Cannot Say".
- examples/habit_tracker/scenarios/steps/thens/streaks.ts:18: "The habit's streak line is shown, and the number of the streak `which` in it is `value`.": This restates the name `expectShownStreak`, its parameters and its two expects. Fails "Document What Code Cannot Say" (a docstring that restates the name and signature).
- examples/habit_tracker/scenarios/steps/thens/streaks.ts:1-2: "...(features/05-streaks.feature and the streak scenario of features/04-past-days.feature)...": This is not precise enough to be true. features/04-past-days.feature has three scenarios about the streak: line 24, "A marked past day counts in the streak", plus lines 68 and 77, the not-due days, which use the same step text "the current streak of "Run" is 2" and are not built in this slice. The matching header at streaks.steps.ts:2 says it correctly: "the scenario of features/04-past-days.feature that the slice built". Fails "Document What Code Cannot Say": a reader can't tell which scenario is meant.

I judged these lines and found nothing wrong:
- parameters.ts:24-27: the meaning of `DayList`, which its regexp and transformer match.
- screens.ts:22-25: true to test-handover.md:424-432, which it cites.
- streaks.steps.ts:1-4: true, and in the same form as the headers of habits.steps.ts and history.steps.ts.
- streaks.steps.ts:13: "both included" is something the signature doesn't say.
- streaks.steps.ts:25: explains why the step ignores "due every day", and cites test-handover.md:399.
- streaks.steps.ts:43-44: gives the reason for using `lookAfresh` in a Given, which is to keep the user's tab untouched. Its middle clause partly overlaps tracker.ts:94, but the sentence carries a reason, so no finding.
- thens/streaks.ts:2-3: "main screen only" matches spec.md:132-134 and test-handover.md:420.
- thens/streaks.ts:10: explains what `undefined` means.
- thens/streaks.ts:34: how "beside it" is read, which matches spec.md rule 13 and test-handover.md:421-422.
- tracker.ts:39-42: the navigation side effects of `mainScreen`, which match tracker.ts:43-47.

**Read:**
/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-241/examples/habit_tracker/scenarios/steps/parameters.ts
/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-241/examples/habit_tracker/scenarios/steps/screens.ts
/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-241/examples/habit_tracker/scenarios/steps/streaks.steps.ts
/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-241/examples/habit_tracker/scenarios/steps/thens/streaks.ts
/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-241/examples/habit_tracker/scenarios/steps/tracker.ts
