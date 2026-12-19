COMMENTS: 14 findings

All paths are under /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-277/examples/habit_tracker/scenarios/steps/ . DW = "Document What Code Cannot Say"; PK = "Put Knowledge in One Place".

Wrong, or likely to become wrong:
- fixtures.ts:39-40: "The user's last save in the amount editor for today: the habit, what was typed when something was, and the amount the habit held before, which "the total ... is not accepted" reads.": PK. The list of readers is incomplete. "the amount ... is not accepted" reads it too (thens/count-measure.ts:199-200), and so does the When "the user chooses ..." (count-measure.steps.ts:121-123), which takes the habit from it to open the editor again.
- screens.ts:485-486: "or today's amount has changed, which a count's tap does without flipping it": DW. This is stated as always true, but a count's tap that reaches the goal does flip the button (7 to 8 of 8, features/11-track-by-count.feature:26-31). The owner, test-handover.md:1129-1131, says the button stays as it was only below the goal or above it. "can do without flipping it" would be true.
- thens/count-measure.ts:3-4: "The tracer's reads only the mark, so each scenario that says it also says the amount, which the steps here read.": PK. "Each scenario ... also says the amount" is a fact about the feature files, which own it. It is true of features 11 and 12 today, but nothing checks it. A later scenario that says only "is done today" makes it false, in a folder where only the owner may change an existing file. "Reads only the mark" is the part worth keeping.

The same fact in two places:
- check-in.steps.ts:22 and edit-archive.steps.ts:18: "A habit created with no tracking named is tracked as yes or no (test-handover.md).": PK. The same sentence is in both files, and the interface comment of `createHabit`, which both lines call, already says it (product.ts:205-206). The page that owns it is test-handover.md:1186.
- count-measure.steps.ts:2-3: "A Given puts the account in its state through the HTTP API of test-handover.md; a When acts on the page as the user would.": PK. This is a copy of scenarios/README.md:71-72, which states it for every steps file, this one named. The README also has the exception ("or says at the step why it does not") that the copy leaves out.
- screens.ts:48 and screens.ts:131: "by what the editor asks for: a count's total, a measure's amount." and "What the amount editor asks for: a count's total or a measure's amount.": PK. One fact is written twice in one file. `AmountKind` (line 131) is its owner, and line 48 can stop at "The buttons that open the amount editor for today".
- screens.ts:122 and screens.ts:634: "`dayText` being today as `Thursday 5 March 2026`": PK. The format is written twice, and `dialogToday` at 635 only passes the value to the name at 123. The format itself is owned by `Day.text` (parameters.ts:10).

Says what the code already says, or is in the wrong place:
- count-measure.steps.ts:11: "What the user chooses in the amount editor, quoted as a sentence quotes it.": DW. The name `editorChoice` and the regexp `/"minus one"|"return to 0"/` below it say all of this.
- parameters.ts:141: "A count's "on tap" setting as a sentence quotes it, `"add one"` or `"enter total"`.": DW. The name `onTap`, the return type `OnTap` (documented at screens.ts:117) and the regexp, which is the same two quoted strings, say it.
- screens.ts:621: "The name of the habit the editor is open for.": DW. It restates `AmountEditor.habit(): Promise<string>`, whose one-line body reads the dialog's heading.
- product.ts:220-222: "The request must name the amount the day holds now, which the history ending on that day gives (test-handover.md, "Tracking by count and by measure").": DW. It describes a step inside `setAmountOn`, in the interface comment. A caller never sends `was` and needs to know nothing of it. The reason is worth keeping beside the history request at lines 225-228.
- thens/count-measure.ts:26: "The longest a message may be and still be "a short message".": DW. It gives no unit (the check at line 132 counts characters) and no reason for 120. The next constant, line 29, does give its unit, CSS pixels.
- thens/count-measure.ts:68: "Today has an amount above 0 and below the goal, is not marked done, and is marked as partly filled.": DW. The body of `expectPartlyFilled` says each clause in order, through `partlyFilled`, `expectMark(..., false)`, `toBeGreaterThan(0)` and `toBeLessThan(goal)`.
- thens/count-measure.ts:78: "Today's amount is 0, and today is marked neither done nor partly filled.": DW. It restates the three lines of `expectNothing`, one clause per line.

**Read:** (every listed line in each was judged)
- check-in.steps.ts
- count-measure.steps.ts
- edit-archive.steps.ts
- fixtures.ts
- parameters.ts
- product.ts
- screens.ts
- thens/count-measure.ts
