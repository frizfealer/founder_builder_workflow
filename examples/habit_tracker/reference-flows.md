# Habit tracker: what the reference app does

This page describes the reference app's screens and flows in our own words. No screenshot,
icon, name or text of the app is kept in this repo; the owner's screenshots stay on his Mac
(owner, 2026-12-05). Sources so far: the app's public App Store page, read on 2026-12-06, three
screenshots of the habit form the owner showed in chat on 2026-12-06, and thirteen screenshots of
the app's Mac version he sent on 2026-12-07 (checking in, in each tracking mode).

## Described

**The dashboard.** Every habit is shown as a grid of small tiles, one tile per day. A filled tile
is a day the habit was done. The store page also names a compact layout and a month layout.

**The dashboard's parts.** Seen in the owner's screenshots of 2026-12-07. From the top: a row
with a settings button on the left and, on the right, a sort or filter button, a statistics
button and an add button. Under it a row with a list button and one chip per category in use
(two in the screenshots). Then the habits. At the bottom, a switch between three views.

- Grid view, the default. One card per habit: its icon, its name, a check-in button on the right,
  and under them a grid of day tiles. Each column is a week and each row a weekday, Monday at the
  top; the last column is the current week, so today's tile is the last filled place in it. Each
  habit has its own colour, used for its icon, button and tiles. A habit just created appears at
  the top of the list.
- Recent-days view. One table for all habits, headed by the number of habits. One row per habit
  and one column for each of the last five days, with the weekday and the day of the month above
  it and today in bold. A control at the top left names the span, five days, and the dates covered are
  shown at the top right. A done day is a filled cell.
- Month view. A month chooser at the top, then one small card per habit: its icon, its name
  (cut short when long) and that month's days as a grid with weeks starting on Monday.

**Checking in, yes or no.** Seen in the owner's screenshots of 2026-12-07. The habit's button
shows a check mark in outline. One tap fills the button with the habit's colour and fills
today's tile. A second tap undoes both. The same day shows as filled in the other two views.

**Checking in, count and measure.** Seen in the owner's screenshots of 2026-12-07, for a measure
habit with a goal of 2 litres a day and a count habit with a goal of 100 a day. The button shows
a plus sign inside a ring, and the ring fills in proportion to the day's progress towards the
goal. Today's tile takes a pale shade of the habit's colour once there is some progress, and
darker shades as progress grows. When the goal is reached the button becomes the same filled
check mark as a yes or no habit, and the tile takes the full colour. The habit form shows the
shades beside the daily goal, three for the goal of 2 and six for the goal of 100; how the
number of shades follows from the goal is not seen.

**The amount editor.** Seen in three more screenshots (owner, 2026-12-07), for the measure
habit after its goal was reached. It is a sheet over the dashboard with, from the top: the
habit's icon and name, the day being edited, marked as today, with its date and a close button; the
day's amount with its unit, between a minus and a plus button; a bar showing progress towards
the goal, with the goal and a percentage under it; four shortcuts, add 1, add 5, set to the
goal and reset to 0; and at the bottom a small button with an edit icon, whose use is not seen,
beside a save button that repeats the amount to be saved. Nothing changes until save. This is
also how an entry is lowered or undone: the screenshots show the amount taken from 3 to 2 (67%)
and to 0 (0%). Not seen: the same editor for a count habit, and whether an amount above the
goal is kept.

**The dashboard with no habit.** Seen in two more screenshots (owner, 2026-12-07), taken with
every habit archived. The top row keeps the settings, statistics and add buttons; the sort or
filter button, the row of category chips and the switch between views are gone. In the middle
of the screen: a plus icon, a heading saying no habit was found, a line inviting the user to
create one, a wide button to get started, and under it a link to restore a backup. After a
habit is restored the full dashboard is back, with a short message at the bottom confirming
the restore. Not seen: the introduction shown when the app is first opened.

**Categories on the dashboard.** Seen in two more screenshots (owner, 2026-12-07). The row
under the top buttons has one chip per category in use, each with the category's icon and
name. With no chip chosen the dashboard shows every habit, three in the screenshot. Clicking a
chip highlights it and the dashboard shows only the habits in that category, one in the
screenshot. A habit's card does not show its categories; they show as icons on the habit's own
screen. Not seen: choosing two chips at once, and how the filter is cleared.

**Habits done today.** Seen in three more screenshots (owner, 2026-12-07). The button left of
the category chips opens into a bar with three choices for the habits already done today,
each an icon, with the name of the chosen one beside them: show them in place, the default;
sort them to the bottom of the list; or hide them. With hide chosen, a line under the bar says
that habits of the quit kind stay visible, and the one done habit of three is gone from the
list. Closed, the button shows the icon of the chosen mode. The top row's sort or filter
button is highlighted while a mode other than the default is chosen; what that button itself
opens is not seen.

**The habit's own screen.** Seen in three more screenshots (owner, 2026-12-07). It opens from
the habit on the dashboard; the tap that opens it is not seen. From the top: a back button,
and on the right an edit button and a settings button; the habit's icon, name and description
(a placeholder when empty); the same grid of tiles as on the dashboard, wider, with month
names above the columns and weekday names beside the rows; a row of chips, the current streak
with a flame icon and a number of days, the repeat goal and the icon of each of the habit's
categories; and a calendar of the current month, Monday first. In the calendar a done day has
a filled background and a dot under its number, today has an outline, and days after today
are dimmed.

**A past day.** Seen in the same screenshots. Between two of them the fourth of the month, three
days before today, went from not done to done in the calendar; the tile grid gained that day
and the streak chip went from 3 days to 4. So a past day is marked in the calendar on the
habit's own screen. Days before the habit was created can be marked: the owner created his
habits on the day of the screenshots and filled the whole week before. A measure habit's past
days show in the pale shade of a part-reached goal. Not seen: clearing a past day, the editor
for a past day of a count or measure habit, and whether the recent-days view also accepts taps
on past days.

**The statistics sheet.** Seen in three more screenshots (owner, 2026-12-07). It opens from
the statistics button in the dashboard's top row. From the top: one icon button per habit and
a done button; a year chooser with arrows; a tile grid for that year in a colour of its own,
not a habit's; two number cards, completions (8) and completion rate (47); a line chart of
completions per month; and two more cards, current streak (8) and best streak (8). This is the
only place the best streak is seen. Not seen: whether the numbers are for all habits together
or for the habit chosen with the icon buttons, and what the completion rate is a share of.
In the dashboard screenshot of this set the row with the list button and the category chips is
absent; why is not seen.

**A missed day.** Seen in the same screenshots. It has no mark of its own: a day not done looks
like any empty tile, on the dashboard and in the calendar, whether it lies inside the habit's
history or before its first done day.

**The habit form.** The same form creates and edits a habit. Its first choice, seen on
2026-12-07, is the kind of habit: one to build, where each done day is marked, or one to quit;
what the quit kind changes is not seen. The daily goal has a number field with a minus and a
plus button, and a line saying that reaching the amount completes the day. Its other parts,
seen in the owner's screenshots of 2026-12-06:

- Repeat: how often the habit is due. The default is every day; the store page names goals such
  as three a week or twenty a month.
- Tracking, one of three modes. Yes or no: the day is checked off, done or not done. Count: a
  daily goal, reached in steps; a setting says whether a tap adds one or asks for the total, and
  when the goal is reached a tap opens an editor. Measure: an amount with a unit the user types,
  against a daily goal.
- Reminder: a time of day. The store page says the paid version allows up to three per habit.
- Categories: none by default. Seen in a fourth screenshot (owner, 2026-12-06): a habit takes
  one or several; twelve are ready-made, nine by topic (fitness, art, study, health, social,
  finances, work, nutrition, other) and three by time of day (morning, day, evening); the user
  can create their own.

**Streaks.** The store page says the app shows a current streak and a best streak, counted
against the habit's repeat goal. Seen (owner, 2026-12-07): the current streak, as a chip on the
habit's own screen, counting done days in a row up to today. No streak is shown on the dashboard
cards. The best streak is shown on the statistics sheet, beside the current streak.

**Settings.** Seen in six more screenshots (owner, 2026-12-07). The settings button on the
dashboard opens a sheet. Its main group lists: general, overview, daily check-in reminders,
theme, language, archived habits, backup and restore (with a mark showing it is on) and
reorder habits. A help group under it can show the first-run introduction and the news of the
latest version again. Above the main group is a row advertising another product of the same
maker.

**Archive.** A habit can be archived to take it off the dashboard, and restored later. Seen in
the same screenshots: the list of archived habits is a page of the settings sheet. Each row
has the habit's icon, its name and a restore button. A note under the list says a restored
habit comes back with all its history, and that swiping a row to the left deletes the habit.
Restore asks for confirmation first, with a restore and a cancel button; after it the habit
leaves the list and a short message at the bottom confirms it. With nothing archived the page
shows an archive icon and a line saying a habit must be archived first. Not seen: the control
that archives a habit, and what deleting asks before it deletes.

**Export and import.** A user can export a backup and import it. Both are free.

**Account and data.** No account and no sign-up. Data stays on the phone and the app works
offline. Since late 2026 it also backs up to the user's iCloud once a day.

**Payment.** The store page reads: free with a paid version sold monthly, yearly or once for
life, through the app store. The owner found otherwise on the Mac version (2026-12-07): there
is no free version, and he had to pay, at least 2 US dollars, before he could use it. So the
reference shows no free limit and no offer to pay inside the app; ours is designed in
`decisions.md`.

## Not looked at yet

The owner's seven captures are all in (2026-12-07). What they left unseen:

- The amount editor for a count habit, and whether an amount above the goal is kept.
- Clearing a past day, and the editor for a past day of a count or measure habit.
- The control that archives a habit, and deleting one from the archive list.
- What the quit kind of habit changes.
- What the top row's sort or filter button opens.
- The introduction shown when the app is first opened.
- Notes on a day, themes and widgets, which version 1 leaves out.
