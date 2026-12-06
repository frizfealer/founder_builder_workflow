# Habit tracker: what the reference app does

The reference app is HabitKit. This page describes its screens and flows in our own words. No
screenshot, icon or text of the app is kept in this repo; the owner's screenshots stay on his Mac
(owner, 2026-12-05). Sources so far: the app's public App Store page, read on 2026-12-06, and three
screenshots of the habit form the owner showed in chat on 2026-12-06.

## Described

**The dashboard.** Every habit is shown as a grid of small tiles, one tile per day. A filled tile
is a day the habit was done. The store page also names a compact layout and a month layout.

**The habit form.** Seen in the owner's screenshots. It has these parts:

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

**Streaks.** The app shows a current streak and a best streak, counted against the habit's
repeat goal.

**Archive.** A habit can be archived to take it off the dashboard, and restored later.

**Export and import.** A user can export a backup and import it. Both are free.

**Account and data.** No account and no sign-up. Data stays on the phone and the app works
offline. Since late 2026 it also backs up to the user's iCloud once a day.

**Payment.** Free with a paid version sold monthly, yearly or once for life, through the app
store.

## Not looked at yet

The owner captures these, for use cases 1 to 6 of `decisions.md` first:

- Checking in from the dashboard, and undoing it, for each tracking mode.
- Marking or clearing a past day.
- Where the streaks are shown, and what a missed day looks like.
- Editing a habit, and the archive list.
- What categories do on the dashboard, once a habit has one.
- What the free version limits, and where the offer to pay appears.
- The first screen a new user sees, with no habit yet.
- Notes on a day, statistics, themes and widgets, which version 1 leaves out.
