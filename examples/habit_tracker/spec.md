# Habit tracker: spec

This page is the habit tracker's spec: builders read it for what the product must do (task 208;
named the decisions page until task 231). Each line names who decided it. "Owner
accepted" means the owner said yes in chat to a recommendation by Claude. What the reference
app does is described in `reference-flows.md`.

## Vision

Owner accepted, 2026-12-10.

1. For a person building daily habits: mark each habit done in one tap and see the streak.
2. A website with sign-in, so the history is on every device. An iOS app follows.
3. Free for three active habits. More costs 3 US dollars a month or 20 a year. Export is always
   free.

## (a) Version 1

Use cases that are in (owner, 2026-12-06):

1. A user creates a habit with a name, a colour and an icon. A habit just created comes first
   in the list of today's habits. A name is required and has up to 50 characters; two habits
   may have the same name (owner, 2026-12-08).
2. A user checks a habit in for today, and undoes it.
3. A user sees today's habits in a list, and each habit's history day by day. A user with no
   active habit is invited to create one (owner, 2026-12-08).
4. A user marks or clears a past day.
5. A user sees a habit's current and best streak.
6. A user edits, archives and restores a habit, and drags habits into the order they want.
   Archiving hides a habit and keeps its history (reordering: owner, 2026-12-06). An archived
   habit is shown in the list of archived habits only: it is not in the list of today's habits
   and not in the history view (owner, 2026-12-08). An archived habit can be deleted (rule 14).
7. A visitor signs in, and a user pays for the full version on the website. The free version
   allows three active habits (owner accepted, 2026-12-06; the number is a guess to revise once
   real users arrive).
8. A user sets how often a habit is due: every day, chosen days of the week (any of the seven),
   a number per week, or a number per month. The streak counts the periods in which the goal was
   met (owner, 2026-12-06). For chosen days of the week each chosen day is a period: the streak
   counts chosen days done in a row, and a chosen day not done breaks it. A new habit is due
   every day unless the user chooses otherwise (owner, 2026-12-08).
9. A user downloads their history as a file and loads such a file back. Import reads our own
   export file only; for any other file the user sees a short message that it is not a habit
   tracker export (owner, 2026-12-08). Both are free (owner, 2026-12-06). The downloaded file holds archived
   habits too (owner, 2026-12-08).
10. A user turns on an email reminder for a habit. Reminders are off until turned on
    (owner, 2026-12-06).
11. A user tracks a habit by count: a daily goal such as 8, reached by adding one at a time or by
    entering the total (owner, 2026-12-06).
12. A user tracks a habit by measure: an amount with a unit the user names, against a daily goal
    (owner, 2026-12-06).

13. A user puts a habit in one or several categories, from a ready-made list or ones they create,
    as the reference app does (owner, 2026-12-06). The ready-made list uses plain words of the
    same kind with our own icons. It has twelve categories: fitness, art, study, health, social,
    finances, work, nutrition, other, morning, day and evening. Choosing a category in the list
    of today's habits shows only the habits in it. Renaming and deleting a category the user
    created are left out of version 1 (owner, 2026-12-08).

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

Order changed (owner, 2026-12-14): step 6 is built before step 5, so the steps are built in the
order 4, 6, 5, 7, 8. The steps keep their numbers, because other pages name them. Step 4 is built
with the payment provider in test mode, so it takes money from no one, and no stranger is invited
at step 4.

Deleting an account, rule 9, is put off (owner, 2026-12-16): it is not built with step 4, and is
built before a stranger is invited.

### Build step 3, slice 1: creating habits and the main screen

Owner, 2026-12-12, in answer to task 234's six questions.

1. A new account starts with no habit and is invited to create one (use case 3). The owner's
   live habit "Read" and its check-ins stay.
2. A habit's colour is one of six: green, blue, teal, yellow, red, purple. Its icon is one of
   twelve plain line icons of our own, or an emoji the user chooses.
3. The main screen is built as `prototype/version-a.png` shows it, the look the owner chose:
   today's date, how many habits are done today, and one row per habit with the round check
   button in its colour, its icon, its name and 13 bars, one per week of the last 13. The run
   of days under the name comes with the streaks (use case 5).
4. Whatever version A does not show is as in the reference app: a done habit is shown by its
   filled button, with no "Done today" line and no list of the last 7 days to see. The texts
   the earlier scenarios read stay on the page for screen readers only.
5. A button "New habit" opens a form with the name, a choice of colour and of icon, and a
   button "Create". The same form edits a habit later (use case 6).
6. On a local test run only, a new account still gets "Read" until the step code of this slice
   (task 235) creates it itself. The task that builds the history view (task 237) then removes
   that setting.
7. The week bars say which weeks they are (owner, 2026-12-12, after he saw slice 1 live: "the
   date is not obvious"): under each row's 13 bars, the date of the first week's Monday at the
   left and "this week" at the right. Built with the streaks (task 240).

### Build step 3, slice 2: the history view and past days

Owner, 2026-12-12, in answer to task 237's five questions. Points 1, 3 and 4 follow this page,
the prototype and the reference app, so they were not put to him (the gap rule, section (e));
he said yes to points 2 and 5.

1. In the history view, a tap on a day in a habit's row marks it done, and a second tap clears
   it, as a tap does for today (rule 5b).
2. A link "History" on the main screen opens the history view as a page of its own, and a link
   "Today" leads back.
3. The history view is built as `prototype/version-b.png` shows it: habits down the side and
   the 90 days across, a stroke for a done day and a dot for a day not done, today shaded, a
   bar above each day for how many habits were done that day, and each habit's share of days
   done on the right. Rule 13 rules out a statistics screen, not these marks.
4. A day before a habit was created shows as a day not done and can be marked (rule 4), as in
   the reference app.
5. Buttons "Earlier 90 days" and "Later 90 days" step the view. The earliest page reaches one
   year before today and shows no older day.
6. The history view shows its dates across the top (owner, 2026-12-12: "could we add date on
   the x-axis?"): each month's name where the month starts, the day of the month above each
   Monday, and today's column marked "Today". Each day's mark also gives its full date, such as
   "Saturday 5 December 2026", when the pointer rests on it and to a screen reader.

### Build step 3, slice 3: streaks

Owner, 2026-12-13, in answer to task 240's three questions. Points 1 and 2 follow this page and
the prototype, so they were not put to him (the gap rule, section (e)); he said yes to point 3.

1. Each habit's current and best streak show on the line under its name on the main screen, in
   version A's words, such as "4 days in a row, best run 5", and nowhere else in version 1
   (rule 13).
2. A current streak of 0 reads "Not kept yesterday, best run 3", as version A does, where 3
   stands for the habit's best streak. The number 0 is on the page for screen readers.
3. A done day counts in the streak whatever day the habit was created, as in the reference app
   (rule 4 lets such a day be marked).

### Build step 3, slice 4: editing, archiving, deleting and ordering

Owner, 2026-12-13, in answer to task 242's five questions. He said yes to points 1 and 3, where
this page and the reference app are silent; points 2, 4 and 5 follow them, so they were not put
to him (the gap rule, section (e)).

1. An "Edit" control on each row of the main screen opens the habit form, which has a button
   "Archive". A link "Archived habits" beside "History" opens a page that lists the archived
   habits, each with "Restore" and "Delete". The reference app's screen per habit and its
   settings page are not built now; they are a matter for the look round after step 3. The
   settings page is now built at step 4 (owner, 2026-12-15; "Build step 4" below, point 1).
2. Restoring asks for a confirmation, as the reference app does. Deleting asks for one too and
   says it cannot be undone (rule 14).
3. A restored habit comes back in the place it had in the list.
4. Habits are put in order by dragging a row by a handle on the main screen, saved at once. The
   handle also takes the arrow keys.
5. An archived habit cannot be checked in or edited until it is restored.

### Build step 3, slice 5: categories

Owner, 2026-12-13, in answer to task 244's four questions. Points 1, 2 and 4 follow this page
and the reference app, so they were not put to him (the gap rule, section (e)); he said yes to
point 3.

1. A habit's categories are chosen in the form that creates and edits a habit: any number of
   the twelve ready-made ones and the user's own. The same form creates a category.
2. A row above the list of today's habits has "All" and one choice per category in use, each
   with its icon. Choosing one shows only its habits. The list opens on "All" each time.
3. A category's name is required and has up to 30 characters. A name the user already has, or
   one of the twelve, in any case, picks that category instead of making a second.
4. Choosing a category does not narrow the history view.

### Build step 4: payment and the free limit

Owner, 2026-12-15, in answer to the questions of tasks 261 (point 1), 263 (point 2) and 266
(points 3 and 4). He said yes to all four.

1. A page "Settings" of its own is built now, opened by a link "Settings" beside "History" and
   "Archived habits". It holds the "full version" row with the two prices (rule 8a), then "Manage
   payment" (point 4) and "Delete account" (rule 9), each with the slice that builds it. The time
   zone and "Sign out" stay at the foot of the main screen.
2. The payment page is Stripe's own: the user goes to Stripe, pays and comes back, so no card
   number reaches our page or our server.
3. A payment counts as lapsed (rule 7) when Stripe has stopped trying the card, not at the first
   failed charge. Until then the user keeps the full version.
4. A paying user cancels, or changes their card, through a button "Manage payment" in Settings,
   which opens Stripe's own page for it. A cancellation takes effect at the end of the period
   already paid (rule 7).

### Build step 6: tracking by count and by measure

Owner, 2026-12-19, in answer to the questions asked before tasks 276 and 277 were set Ready. He
said yes to each.

1. In the history view, a tap on a past day of a count or measure habit opens the amount editor
   for that day.
2. A count habit's daily goal is a whole number from 1.
3. A measure habit's daily goal is a number above 0 with up to two decimal places.
4. A measure habit's unit is required and has up to 20 characters.

## (b) Differences on purpose from the reference app

All rows: owner accepted, 2026-12-06.

| Point | The reference app | Ours |
|---|---|---|
| Name and look | Its own, a grid of tiles | Our own name, decided later; builders use the working name "habit tracker" until the sign-in step (owner accepted, 2026-12-06). At the sign-in step the working name stays, also on Google's sign-in screen, while Google's sign-in client is in testing (owner, 2026-12-10). The first screen is version A of task 211's prototype, the list of today's habits (owner, 2026-12-06). The history view is version B, the 90-day sheet with one row per habit, built at step 3; version C is left out for now (owner accepted, 2026-12-06) |
| Platform | A phone app | A website first, an iOS app after. Every screen of the website fits the width of the screen it is shown on, from a small phone to a desktop: the page does not scroll sideways, and every control is big enough to tap (owner, 2026-12-14) |
| Account | No account; data stays on the phone, backed up to the user's iCloud | Sign-in required, with Google or a link sent by email; data in our own database. A link sent by email signs in once, and stops working 15 minutes after it was sent (owner, 2026-12-08). A sign-in lasts 30 days from the user's last visit, and the user can sign out. The same email address through Google and through a link is one account (owner, 2026-12-10) |
| Payment | Through the app store | On the website, through a payment provider |
| Price | Monthly, yearly and lifetime | Monthly and yearly only: 3 US dollars a month and 20 a year (owner accepted, 2026-12-06). These are the only two prices at launch; there is no dearer one (owner, 2026-12-08) |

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
   When today is 29 February, the oldest day is 28 February of the year before. The history view
   opens on the 90 days ending today and steps back 90 days at a time, to one year before today,
   so every day that can be changed can be reached there; older days are not shown
   (owner, 2026-12-08).
   - **4a. A day that is not due.** For a habit due on chosen days of the week, a check-in on
     another day is allowed and shown, and neither extends nor breaks the streak. On such a day
     the habit stays in its place in the list of today's habits, dimmed and marked as not due
     today (owner, 2026-12-08).
5. **What is stored.** One record per habit per day, holding an amount. A yes-or-no habit stores 1.
   Two open tabs cannot create two records for one day. When one tab has marked a yes-or-no
   habit done and a second tab still shows it not done, a tap in the second tab keeps it done
   and the second tab then shows it done: a tab that is behind never undoes a check-in
   (owner, 2026-12-08).
   - **5a. A done day.** A day counts as done when its amount reaches the habit's daily goal.
     Streaks and goals use that. A day below its goal shows as partly filled.
   - **5b. A tap.** Yes or no: a tap marks the day done and a second tap undoes it. Count: the
     habit has an "on tap" setting, chosen when the habit is created and changeable later; "add
     one" adds one to today's total, "enter total" opens the editor to type the total. Measure: a
     tap opens the editor for the amount. The editor is always reachable, so an amount can be
     lowered. With "add one", a tap after the daily goal is reached still adds one (9 of a goal
     of 8); the amount above the goal is kept and the day stays done. The editor accepts 0, and
     has a "minus one" and a "return to 0" control. A day at 0 is cleared: it shows as not done.
     A count's total is a whole number, 0 or more (owner, 2026-12-08).
   - **5c. The tracking mode** is fixed when the habit is created.
   - **5d. A measure** accepts a positive number with up to two decimals. The unit is free text
     and nothing is converted. It also accepts 0, which clears the day (rule 5b). An amount that
     is not accepted brings a short message, beside where it was typed, saying what is accepted
     (owner, 2026-12-08).
6. **A changed goal.** The whole history is counted again under the new goal, so the streak
   number can jump. This holds for every such change: a new daily goal of a count or a measure,
   a new number per week or per month, other chosen days of the week, and a change from one
   kind of how often a habit is due to another (owner, 2026-12-08).
7. **A lapsed payment.** Nothing is deleted, and everything stays readable and can be exported.
   The three oldest active habits keep working. The others become read-only until the user pays or
   archives some. Decided by the owner on 2026-12-08:
   - The user is back on the free version. A cancelled subscription is treated the same way,
     from the end of the period already paid, not at once.
   - A user with more than three active habits sees a warning the next time they open the habit
     tracker. It offers to pay, or to choose which three habits keep working. The others are
     read-only.
   - Until the user has chosen, the three oldest active habits keep working. A habit's age is
     the day it was created; archiving and restoring a habit does not change it.
   - When the user archives one of the three working habits, the oldest read-only habit starts
     to work, with no further step from the user.
8. **The free limit** counts active habits only. Archived habits do not count. Restoring an
   archived habit and importing a file count as adding: when either would give a free user more
   than three active habits, the offer to pay appears. If the user does not pay, a list lets
   them choose which three habits stay active; the others stay archived, or arrive archived
   from the file, so nothing is lost (owner, 2026-12-08).
   - **8a. The offer to pay** (owner accepted, 2026-12-07). The reference app shows none, so
     this is ours. It appears when a free user tries to add a fourth active habit, as a sheet
     with the monthly and the yearly price and a button to the payment page. The prices are
     shown in one other place only, a "full version" row in settings.
9. **Deleting an account** removes its habits, check-ins, reminders and email address at once,
   with no undo, and cancels any subscription. It asks for a confirmation first
   (owner, 2026-12-08). The payment provider keeps its own records.
   Database backups hold the data until they expire; the architecture pass sets that time.
   Deleting an account is built in a later slice than sign-in (owner, 2026-12-10).
10. **A reminder email** is sent at the user's chosen time in the account's time zone, and only
    if that habit is not yet done that day. Every email has a link that turns the reminder off in
    one click. A habit has one reminder, so at most one email a day; its time is chosen in whole
    hours; reminders are free (owner, 2026-12-07, answering finding F1 of the architecture pass).
    Only an active habit gets a reminder, and only on a day it is due: none is sent for an
    archived habit, for a habit that is read-only (rule 7), or on a day that is not due. A habit
    due a number per week or per month gets one on each day it is not done, until that period's
    goal is met (owner, 2026-12-08).
11. **An import** adds habits and check-ins and removes none. Where a day is in both the file and
    the account, the larger amount is kept. Importing the same file twice creates no duplicate.
    Every habit gets a hidden id when it is created, unique across all accounts, and the export
    file carries it. A habit in the file and a habit in the account are the same habit when
    their ids match, also when the user has renamed it since. A file from another account is
    accepted: its habits are added once, and loading it again adds nothing. The reference app
    takes any of its own files too, but replaces what is on the device; ours merges
    (owner, 2026-12-08).
12. **A save that fails.** The tile returns to its earlier state with a short message. The page
    never shows a check-in the server did not store. The message says that the check-in was
    not saved and asks the user to try again; it goes away by itself (owner, 2026-12-08).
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
A task puts a product question to the owner only where `reference-flows.md` is silent too, or
where section (b) differs on purpose; otherwise it copies the reference app and says so (owner,
2026-12-12).
Where that is silent too, it takes the most cautious behaviour, one that loses no user data and
takes no payment, and names the gap in its report. This is the product's rule, not the manager's:
task 198 measured a rule of this kind on the café and it missed its bar.
