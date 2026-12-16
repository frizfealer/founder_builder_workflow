COMMENTS: 18 findings

All paths are under /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-261/examples/habit_tracker/web/. "Document" stands for the section "Document What Code Cannot Say"; "One Place" stands for "Put Knowledge in One Place".

Wrong, or says less than the code does:
- migrations/1797465600000_habit-creation.sql:4-5: "A habit's age (rule 7) is read from creation_order": Document. Nothing reads it today. In the product code only `createHabit` touches the column (lib/habits.ts:331-333), and ../test-handover.md:807-809 says rule 7 is not built. The reason for having the column (the clock can stand still or move back) is worth keeping.
- app/api/habits/[habitId]/restore/route.ts:6 and app/api/habits/route.ts:11-12: "402, ... when the account has as many active habits as the free version allows (rule 8)": One Place. The owner, lib/habits.ts:19-20, says "FREE_ACTIVE_HABITS active habits or more", and the code tests `>=` (line 315). An account with five active habits also gets 402, which these lines leave out.
- lib/full-version.ts:1-2: "The server holds the limit (lib/habits.ts) and the page shows the prices (app/full-version.tsx).": One Place. This is a list of callers kept by hand, and it is already incomplete. The limit is also used by app/full-version.tsx:14, app/choose-habits.tsx:56-74 and app/api/habits/one-habit.ts:37. The next sentence (imports nothing of the server's) is a real constraint.
- lib/habits.ts:413: "`refused` names it.": Document (an interface comment says what a caller must know). `refused` is not the category's name. It is the whole message, `no such category: <name>` (line 291), which the routes send as the error text.
- tests/full-version.test.ts:1-2: "rendered as the browser gets them once they are open": Document. The test at lines 29-31 renders the offer closed, and the one at 33-35 is about the settings, which the header does not mention.

The same fact in two places:
- app/api/habits/[habitId]/archive/route.ts:4-5: "Archiving an archived habit changes nothing.": One Place. Same sentence as lib/habits.ts:438, which the comment already points to with "as archiveHabit says".
- app/api/habits/[habitId]/restore/route.ts:5: "Restoring a habit that is not archived changes nothing.": One Place. Same fact as lib/habits.ts:447, already pointed to with "as restoreHabit says".
- app/api/habits/active/route.ts:7-8: "409, changing nothing, when the two lists do not name every active habit, or name one the account does not have": One Place. Copies the rule at lib/habits.ts:482-484, which line 6 already points to. app/api/habits/order/route.ts:7 does it without a copy: "when reorderHabits refuses the ids".
- app/full-version.tsx:27-28: "a sheet that opens when the server refused one more active habit because of the free limit (rule 8a)", and app/page.tsx:23-24: "When the server refuses a new habit because of the free limit, the offer to pay opens in place of the habit's form (rule 8a).": One Place. When the offer opens is decided by the pages, and app/archived/page.tsx:15-16 states it too. The component only knows `open`.
- app/choose-habits.tsx:9-10: "The list in which a user who restores a habit past the free limit and does not pay chooses which habits stay active (rule 8).", and app/archived/page.tsx:16-17: "once the user closes it without paying, the list in which they choose which habits stay active (rules 8 and 8a)": One Place. The flow belongs to the archived page, which runs it, and to spec.md rule 8. The component's next sentence, why none is chosen at first, is a good reason.
- app/page.tsx:22-23: "and the link "Settings" the settings (app/settings/page.tsx)", and app/settings/page.tsx:9-10: "a page of its own that the link "Settings" on the main screen opens and the link "Today" leaves": One Place, and Document. Both repeat spec.md "Build step 4", point 1, and the code says it in `<Link href="/settings">Settings</Link>` (page.tsx:218) and `<Link href="/">Today</Link>` (settings/page.tsx:30).
- app/settings/page.tsx:10-11: "It holds the "full version" row with the two prices (rule 8a). The time zone and "Sign out" are at the foot of the main screen.": Document, and One Place. The first sentence is what lines 33-36 show. The second is about another page and copies spec.md:184-185, so it goes stale when the main screen changes.
- app/page.tsx:26-27: "it opens on "All" each time, and it does not narrow the history view (spec.md, "Build step 3, slice 5", points 2 and 4).": One Place. Copies the two spec points it cites (spec.md:172 and 175). The second is about the history view, not this page's code.
- lib/full-version.ts:8: "The only two prices of the full version, in US dollars; there is no lifetime price.": One Place, and Document. Copies spec.md section (b), row "Price", and line 206, which the file's header already cites. The constant shows two prices, and its field `dollars` gives the unit.
- lib/habits.ts:321: "The habit's moment and place in the order of creation are stored with it, for its age (rule 7).", and migrations/1797465600000_habit-creation.sql:3-4: "when each habit was created, by the product's clock, and its place in the order its account's habits were created in": One Place. The migration owns what the two columns mean, and the INSERT at lines 331-335 shows that they are stored.

Says what the code already says:
- app/full-version.tsx:9: "What the full version gives and its prices.": Document. Repeats the name `FullVersion` and the file comment three lines above. Deleting it loses nothing.
- app/archived/page.tsx:90: "Sends the choice of active habits.": Document. Repeats `saveChoice(choice: ActiveChoice)` and the PUT in its body. The second sentence, on what it answers, is worth keeping.
- tests/free-limit.test.ts:70: "Makes every habit of the user active, as on an account from before the limit existed.": Document. The name `asBeforeTheLimit` and its one-line UPDATE say it, and the file header (lines 3-4) gives the reason.

**Read:** I judged every listed line in these 20 files:
- app/api/habits/[habitId]/archive/route.ts
- app/api/habits/[habitId]/restore/route.ts
- app/api/habits/active/route.ts
- app/api/habits/one-habit.ts
- app/api/habits/route.ts
- app/archived/page.tsx
- app/choose-habits.tsx
- app/client.ts
- app/full-version.tsx
- app/look.css
- app/page.tsx
- app/settings/page.tsx
- lib/full-version.ts
- lib/habits.ts
- migrations/1797465600000_habit-creation.sql
- tests/free-limit.test.ts
- tests/full-version.test.ts
- tests/habit-list.test.ts
- tests/habits.test.ts
- tests/migration.test.ts

No findings in one-habit.ts, client.ts, look.css, habit-list.test.ts, habits.test.ts or migration.test.ts. To find the owner of each fact I also read parts of spec.md and test-handover.md, and README.md, tasks/261.json, app/new-habit.tsx and two earlier migrations.
