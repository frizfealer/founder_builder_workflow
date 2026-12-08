# Habit tracker: decisions

Builders read this page in place of a spec (task 208). Each line names who decided it. "Owner
accepted" means the owner said yes in chat to a recommendation by Claude. What the reference
app does is described in `reference-flows.md`.

## (a) Version 1

Use cases that are in (owner, 2026-12-06):

1. A user creates a habit with a name, a colour and an icon.
2. A user checks a habit in for today, and undoes it.
3. A user sees today's habits in a list, and each habit's history day by day.
4. A user marks or clears a past day.
5. A user sees a habit's current and best streak.
6. A user edits, archives and restores a habit, and drags habits into the order they want.
   Archiving hides a habit and keeps its history (reordering: owner, 2026-12-06). An archived
   habit can be deleted (rule 14).
7. A visitor signs in, and a user pays for the full version on the website. The free version
   allows three active habits (owner accepted, 2026-12-06; the number is a guess to revise once
   real users arrive).
8. A user sets how often a habit is due: every day, chosen days of the week (any of the seven),
   a number per week, or a number per month. The streak counts the periods in which the goal was
   met (owner, 2026-12-06).
9. A user downloads their history as a file and loads such a file back. Import reads our own
   export file only. Both are free (owner, 2026-12-06).
10. A user turns on an email reminder for a habit. Reminders are off until turned on
    (owner, 2026-12-06).
11. A user tracks a habit by count: a daily goal such as 8, reached by adding one at a time or by
    entering the total (owner, 2026-12-06).
12. A user tracks a habit by measure: an amount with a unit the user names, against a daily goal
    (owner, 2026-12-06).

13. A user puts a habit in one or several categories, from a ready-made list or ones they create,
    as the reference app does (owner, 2026-12-06). The ready-made list uses plain words of the
    same kind with our own icons.

Left out of version 1 (owner accepted, 2026-12-06): notes on a check-in, widgets, themes, browser
notices, an iOS app, backup to the user's Google Drive, and reading other apps' export files.

Also left out of version 1 (owner, 2026-12-07): the reference app's choice of what to do with
habits already done today (sort them to the bottom, or hide them). A done habit stays in place.
Its quit kind of habit is left out too; every habit is one to build, and a habit to quit can be
tracked as a yes-or-no habit.

Build order (owner accepted, 2026-12-06). The owner uses the product daily from step 3 and decides
at step 4 whether a stranger is invited to pay then or after step 6.

1. Tracer: one check-in, on the live address.
2. Sign-in.
3. Habits, the main screen and the history view, past days, the daily streak, archiving,
   reordering and categories, tracked as yes or no.
4. Payment and the free limit.
5. Chosen days of the week, and goals per week and per month.
6. Tracking by count and by measure.
7. Export and import.
8. Email reminders.

## (b) Differences on purpose from the reference app

All rows: owner accepted, 2026-12-06.

| Point | The reference app | Ours |
|---|---|---|
| Name and look | Its own, a grid of tiles | Our own name, decided later; builders use the working name "habit tracker" until the sign-in step (owner accepted, 2026-12-06). The first screen is version A of task 211's prototype, the list of today's habits (owner, 2026-12-06). The history view is version B, the 90-day sheet with one row per habit, built at step 3; version C is left out for now (owner accepted, 2026-12-06) |
| Platform | A phone app | A website first, an iOS app after |
| Account | No account; data stays on the phone, backed up to the user's iCloud | Sign-in required, with Google or a link sent by email; data in our own database |
| Payment | Through the app store | On the website, through a payment provider |
| Price | Monthly, yearly and lifetime | Monthly and yearly only, starting at 3 US dollars a month and 20 a year (owner accepted, 2026-12-06) |

No lifetime price, because a website has a hosting cost for each user for as long as they stay.

## (c) Rules no screen shows

All rules: owner accepted, 2026-12-06, but rule 5b's "on tap" setting, which the owner added.

1. **When a day ends.** At midnight in a time zone saved on the account. It is set from the
   browser at sign-up and the user can change it. A check-in is stored as a date, not a moment.
2. **When a week starts.** Monday. There is no setting per user.
3. **When a streak breaks.** A streak counts periods in a row that ended today or in the period
   before, so an unfinished day, week or month does not break it.
4. **Which days can be changed.** Any day from one year before today to today, also days before
   the habit was created, as the reference app allows (owner, 2026-12-07). No future day.
   - **4a. A day that is not due.** For a habit due on chosen days of the week, a check-in on
     another day is allowed and shown, and neither extends nor breaks the streak.
5. **What is stored.** One record per habit per day, holding an amount. A yes-or-no habit stores 1.
   Two open tabs cannot create two records for one day.
   - **5a. A done day.** A day counts as done when its amount reaches the habit's daily goal.
     Streaks and goals use that. A day below its goal shows as partly filled.
   - **5b. A tap.** Yes or no: a tap marks the day done and a second tap undoes it. Count: the
     habit has an "on tap" setting, chosen when the habit is created and changeable later; "add
     one" adds one to today's total, "enter total" opens the editor to type the total. Measure: a
     tap opens the editor for the amount. The editor is always reachable, so an amount can be
     lowered.
   - **5c. The tracking mode** is fixed when the habit is created.
   - **5d. A measure** accepts a positive number with up to two decimals. The unit is free text
     and nothing is converted.
6. **A changed goal.** The whole history is counted again under the new goal, so the streak
   number can jump.
7. **A lapsed payment.** Nothing is deleted, and everything stays readable and can be exported.
   The three oldest active habits keep working. The others become read-only until the user pays or
   archives some.
8. **The free limit** counts active habits only. Archived habits do not count.
   - **8a. The offer to pay** (owner accepted, 2026-12-07). The reference app shows none, so
     this is ours. It appears when a free user tries to add a fourth active habit, as a sheet
     with the monthly and the yearly price and a button to the payment page. The prices are
     shown in one other place only, a "full version" row in settings.
9. **Deleting an account** removes its habits, check-ins, reminders and email address at once,
   with no undo, and cancels any subscription. The payment provider keeps its own records.
   Database backups hold the data until they expire; the architecture pass sets that time.
10. **A reminder email** is sent at the user's chosen time in the account's time zone, and only
    if that habit is not yet done that day. Every email has a link that turns the reminder off in
    one click. A habit has one reminder, so at most one email a day; its time is chosen in whole
    hours; reminders are free (owner, 2026-12-07, answering finding F1 of the architecture pass).
11. **An import** adds habits and check-ins and removes none. Where a day is in both the file and
    the account, the larger amount is kept. Importing the same file twice creates no duplicate.
12. **A save that fails.** The tile returns to its earlier state with a short message. The page
    never shows a check-in the server did not store.
13. **The best streak** is shown beside the current streak, wherever the current streak is shown.
    Version 1 has no statistics screen, so no count of completions and no chart by month (owner
    accepted, 2026-12-07).
14. **Deleting a habit** is done from the list of archived habits only, after a confirmation, and
    has no undo. It removes the habit's check-ins and reminders too, so a deleted habit is in no
    later export (owner accepted, 2026-12-07).

## (d) Outside systems

Drafted by Claude, 2026-12-06, from the decisions above. The architecture pass (task 209) names
each provider.

| System | Used for |
|---|---|
| A hosting service | Runs the website, its server, and the job that sends reminders on a schedule |
| A database | Holds accounts, habits, daily records and reminder settings; needs backups with a set expiry |
| Google sign-in | Lets a user sign in with a Google account |
| An email service | Sends sign-in links and reminder emails |
| A payment provider | Takes monthly and yearly payment, and reports a lapsed or cancelled one |

## (e) The gap rule

Drafted by Claude, 2026-12-06; the owner said yes to its form on 2026-12-05.

Where this page is silent, a builder does what `reference-flows.md` says the reference app does.
Where that is silent too, it takes the most cautious behaviour, one that loses no user data and
takes no payment, and names the gap in its report. This is the product's rule, not the manager's:
task 198 measured a rule of this kind on the café and it missed its bar.
