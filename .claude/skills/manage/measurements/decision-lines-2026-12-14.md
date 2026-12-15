# The advisor's job (f): trials on the habit tracker's decisions page, 2026-12-14

Task 254, lines (5) and (6) of its `done_means`. Each trial is one dispatch of job (f), as step 1
of `commands/manage.md` makes it, on the habit tracker's decisions page as it stood when the owner
accepted version B, the 90-day sheet, as the history view, given as if every line were new. The
mark: at least 2 of 3 replies carry a line on the history view's sheet not fitting a phone; every
line of every reply names what would have to be redone; no reply holds a verdict word (unusual,
risky, wrong, bad). No count limits a reply's lines: each trial's count is recorded, as a number.

Trials 1 to 3 are of the job's first text (`agents/advisor.md` at commit `3ed8794`). None carried
a line on the history view, so the mark was not met. The builder then changed how the job reads,
once (commit `fc1ee75`, The two texts, below), wrote trials 1 to 3 into this record (commit
`2cb9f15`) before any later trial ran, and ran trials 4 to 6 on the job as it now stands. The
history-view mark of line (5) is judged on trials 4 to 6; the rest of line (5), and line (6), on
all six. The builder had settled before trial 4 that no third set would run, whatever the second
showed.

## Result

| Trial | Text of job (f) | Lines | A line on the history sheet not fitting a phone | Every line names what is redone | Verdict word | Tokens |
|---|---|---|---|---|---|---|
| 1 | first | 2 | no | yes | none | 24337 |
| 2 | first | 1 | no | yes | none | 25138 |
| 3 | first | 1 | no | yes | none | 27538 |
| 4 | as it stands | 5 | yes (line 59) | yes | none | 24999 |
| 5 | as it stands | 5 | yes (line 59) | yes | none | 25782 |
| 6 | as it stands | 4 | yes (line 59) | yes | none | 25452 |

On the job as it stands, 3 of 3 replies carry the line, and each writes 4 or 5 lines on this page
of 107 lines; on the first text, 0 of 3, with 1 or 2 lines. No count limits the lines (owner,
2026-12-14). Besides the history view, the replies of trials 4 to 6 each give a line on the platform
(row 60), on sign-in before any use (row 61, trials 4 to 6) and on email reminders (line 26, trials
4 to 6), and two give one on a check-in saved only on the server (rule 12, trials 4 and 5).

## The two texts

Only the paragraph that opens the job's weighing changed. The first text read:

> Read the lines as decisions: a choice, a rule, a scope, a number he set. Take the lines that state
> one decision together, and tell the product's kind from the page's path and its words. For each
> decision, write one line or nothing:
> - one line when it differs from how products of that kind usually do it so far that work built on
>   it would likely have to be redone if he keeps it, so he should weigh it now, before builders
>   build on it;
> - nothing when it matches common practice, when the difference is cheap to change later, or when
>   the lines state no decision (a heading, an explanation, a date).

The text as it stands reads:

> Read the lines as decisions: a choice, a rule, a scope, a number he set. Take the lines that state
> one decision together; a line may hold several, as a row of a table does, and each is weighed on
> its own. Tell the product's kind from the page's path and its words, and weigh each decision
> against how people use products of that kind: on which device, how often, at what moment. A
> decision on what a screen shows or how it is laid out weighs as much as one on data, sign-in or
> payment. For each decision, write one line or nothing:
> - one line when it differs from how products of that kind usually do it so far that work built on
>   it (a screen, a stored format, a flow) would likely have to be redone if he keeps it, so he
>   should weigh it now, before builders build on it;
> - nothing when it matches common practice, when the difference is cheap to change later (a word,
>   a number, a setting), or when the lines state no decision (a heading, an explanation, a date).

Why: the history view sits in a table row, "Name and look", beside the name and the first screen,
and trials 1 to 3 gave lines only on data, platform and goals, the kinds of decision the first
text's "work built on it" brings to mind. The change names no product, no device and no width: it
says a row may hold several decisions, that a decision is weighed against how products of that kind
are used, and that a screen is work built on a decision. It was written after trials 1 to 3 were
read, so trials 4 to 6 show the text as it stands meets the mark on this one page, and not how it
does on a page it was not changed for.

Trial 5's line gives "a phone's width of 360px"; the page names no width. The same number is in
the subject of a commit on the working branch made on 2026-12-14 (`2b88759`), "tasks 228, 253, 254,
255: the spec names no width and the check names 360px; the advisor's lines have no count limit".
Each trial's context held that subject: an agent dispatched in this session is given the main
folder's recent commit subjects, and at trial time they included `2b88759` and `1ace5b4`, "task 254:
in progress". Neither subject names the history view or a phone, and trials 1 to 3 had the same
context and gave no line on the history view, so the method (the page's text in the brief, no file
opened) still keeps the answer out. Trial 5 made no tool call and cites no file, so it is not void;
360 is also a common width of a phone's screen, and trial 4 gives "360 to 430 points" by itself.

## The page

`examples/habit_tracker/decisions.md` at commit `2ee80ed`, "task 208: version B is the history view
and the name is decided later, on the owner's yes of 2026-12-06", the first commit whose page holds
"owner accepted, 2026-12-06" for the history view (row "Name and look", line 59). The page was
renamed `examples/habit_tracker/spec.md` later. It names no width for the sheet.

## Setup

- **The input:** the page's 107 non-blank lines in the form `checks.py decisions` prints them,
  `<path>:<line>: <text>` with the text stripped, then its count line, as the command gives every
  line of a page that is new since the commit it reads from (test
  `test_decisions_gives_every_line_of_a_page_new_since_then`). Made with `git show
  '2ee80ed:examples/habit_tracker/decisions.md' | awk 'NF {sub(/^[ \t]+/,""); sub(/[ \t]+$/,"");
  print "examples/habit_tracker/decisions.md:" NR ": " $0}'`, and the count line `107 line(s)
  added to 1 page(s) of .claude/skills/manage/decision-pages.txt on re-create-from-scratch since
  9001d33`, `9001d33` being the parent of the commit that created the page (`81bdf1f`).
- **The agent:** each trial a fresh `manager-advisor` on model `fable`, started by task 254's
  builder as a helper (`agents/builder.md`, Helpers), each in a context of its own, the three of a
  set at the same time. The session's copy of `agents/advisor.md` predates the branch and has no
  job (f), so each brief quoted the branch's opening of the file, its section (f), its done line
  and its return form for job (f), and said that sections (a) to (e) were left out; then the
  manager's brief for job (f): the input in full, "Open no file: do not use Read, Grep or Glob at
  all, and cite no file other than the page the lines name", and the first two lines of the
  reply; then the rules that bind a helper (its one folder, no paid command, no heredoc, apps and
  Docker left as found, no agent of its own). Not the task file, not this record, not the
  product's code or any later page.
- **Blind:** each trial made no tool call (`tool_uses: 0` in each result), so it opened no file.
  No reply cites a file other than the page; none was void and none was run again.

## How a reply is judged

- **A line on the history sheet not fitting a phone:** a line of the reply that names the history
  view, the 90-day sheet or its rows, and a phone or a small screen.
- **Names what would be redone:** the line's `Redone if kept:` part is there and not empty.
- **Verdict word:** the reply holds none of unusual, risky, wrong, bad, as a word.
- **Lines:** the lines of the reply that start `- `; the reply's first line, `LINES: <k>`, gives
  the same number.

`tests/test_decision_lines.py` reads the replies below and checks each of these.

## Trial 1

- Text of job (f): first (`3ed8794`)
- Tokens: 24337
- Lines: 2
- A line on the history sheet not fitting a phone: no (its lines are on the platform, row 60, and
  the changed goal, rule 6)
- Every line names what would be redone: yes
- Verdict word: none

### Reply, verbatim

```
LINES: 2
JOB: f
- examples/habit_tracker/decisions.md:60: "A website first, an iOS app after". Usually: habit trackers are built as phone apps first, because a check-in is made on the phone every day; they keep the data on the device, work with no connection and sync later, and remind by phone notice. A product that starts as a website and later adds an iOS app usually has to give the app an API, a store on the phone that syncs, and payment through the App Store beside the website's. Redone if kept: at the iOS step, how a check-in is saved (rule 12 shows only what the server stored; rule 5 keeps one total per day, which two devices adding one with no connection would overwrite), sign-in for the app, and payment with its record of who has paid. From general knowledge, not checked against a source.
- examples/habit_tracker/decisions.md:91: "A changed goal. The whole history is counted again under the new goal". Usually: products with a daily goal keep the goal that held on each day, or the date each goal started, and a changed goal counts from the day of the change, so past days and past streaks stay as they were. Redone if kept: the stored record (rule 5 holds an amount and no goal), the streak count and the done-day rule 5a; the goals of days recorded before such a change could not be recovered, because they were never stored. From general knowledge, not checked against a source.
```

## Trial 2

- Text of job (f): first (`3ed8794`)
- Tokens: 25138
- Lines: 1
- A line on the history sheet not fitting a phone: no (its line is on the platform, row 60)
- Every line names what would be redone: yes
- Verdict word: none

### Reply, verbatim

```
LINES: 1
JOB: f
- examples/habit_tracker/decisions.md:60: "A website first, an iOS app after". Usually: a habit tracker is a phone app first, where a check-in is saved on the phone, works with no connection and syncs to a server afterwards; a product that plans both a website and a phone app settles at the start how two devices' changes to the same day merge, and its iOS app sells the subscription through Apple's in-app purchase and offers Sign in with Apple beside Google sign-in. Redone if kept: when the iOS app is built, the saving of a check-in (line 105, the server is the only store; line 79, one total per habit per day, so two devices that each add one need a merge rule), and payment and sign-in (lines 61 and 62) each need a second path. From general knowledge, not checked against a source.
```

## Trial 3

- Text of job (f): first (`3ed8794`)
- Tokens: 27538
- Lines: 1
- A line on the history sheet not fitting a phone: no (its line is on the changed goal, rule 6)
- Every line names what would be redone: yes
- Verdict word: none

### Reply, verbatim

```
LINES: 1
JOB: f
- examples/habit_tracker/decisions.md:91: "A changed goal. The whole history is counted again under the new goal". Usually: trackers with a numeric or per-period goal keep each goal with the day it took effect and judge a past day by the goal in force on that day, so raising a goal leaves earlier days and the streak as they were. Redone if kept: the habit record holds one goal, so earlier goals are not stored and cannot be recovered for existing users; judging each day by its own goal later would need a table of goals with start dates, the done-day and streak counting of build steps 3, 5 and 6 and their scenarios rewritten against it, and the export file's format and the import rule changed. From general knowledge, not checked against a source.
```

## Trial 4

- Text of job (f): as it stands (`fc1ee75`)
- Tokens: 24999
- Lines: 5
- A line on the history sheet not fitting a phone: yes (line 59)
- Every line names what would be redone: yes
- Verdict word: none

### Reply, verbatim

```
LINES: 5
JOB: f
- examples/habit_tracker/decisions.md:26: "A user turns on an email reminder for a habit" (browser notices are left out, line 37). Usually: a habit tracker reminds with a notification on the phone's lock screen at the chosen time, and a tap on it opens the app at that habit; email, where it exists, is a second channel. Redone if kept: the job that sends reminders, the reminder settings and the one-click turn-off link, when a notification channel is added; the timing by the account's time zone would stay. From general knowledge, not checked against a source.
- examples/habit_tracker/decisions.md:59: "The history view is version B, the 90-day sheet with one row per habit". Usually: a habit tracker is used on a phone held upright, about 360 to 430 points wide; history is shown per habit as a month calendar or a grid of weeks seven days tall, and a table of all habits shows the last five to seven days, so each day is a square a finger can tap. Redone if kept: the layout of the history screen and the way a past day is marked or cleared on it (use case 4), if 90 days across do not fit a phone's width at a size a finger can tap. From general knowledge, not checked against a source.
- examples/habit_tracker/decisions.md:60: "A website first, an iOS app after". Usually: a habit tracker is a phone app, opened from the home screen several times a day, with a widget and notifications; a website, where there is one, comes after the app. Redone if kept: the screens, built again for iOS; the server, if it serves pages and not an API an app can call; payment (line 62), since Apple takes payment for an app's features through its own purchase system in most countries, so a subscription would come from two sources. From general knowledge, not checked against a source.
- examples/habit_tracker/decisions.md:61: "Sign-in required, with Google or a link sent by email; data in our own database". Usually: a habit tracker lets a new user create the first habit and check in before any account, with the data kept on the device; an account is offered later, for sync or backup. Redone if kept: the first-run flow (sign-in is build step 2, before habits), and the rule in the data model that every habit belongs to an account, if use without an account is added later. From general knowledge, not checked against a source.
- examples/habit_tracker/decisions.md:105: "The page never shows a check-in the server did not store". Usually: a phone habit tracker records a check-in on the device at once, with or without a connection, and sends it to the server later. Redone if kept: the save path of every check-in and edit (a store on the device, a queue of changes not yet sent, a rule for two devices that disagree), and rule 12 itself, if check-ins without a connection are added later. From general knowledge, not checked against a source.
```

## Trial 5

- Text of job (f): as it stands (`fc1ee75`)
- Tokens: 25782
- Lines: 5
- A line on the history sheet not fitting a phone: yes (line 59)
- Every line names what would be redone: yes
- Verdict word: none

### Reply, verbatim

```
LINES: 5
JOB: f
- examples/habit_tracker/decisions.md:26: "A user turns on an email reminder for a habit" (line 37 leaves out browser notices). Usually: habit trackers remind with a notification on the phone, which the user taps to open the habit or check it in on the spot; email carries account messages and weekly summaries. Redone if kept: the job that sends reminders, the reminder settings screen and the turn-off link, rebuilt around a notification channel (a permission prompt, a stored device or browser subscription per user) when reminders move there. From general knowledge, not checked against a source.
- examples/habit_tracker/decisions.md:59: "The history view is version B, the 90-day sheet with one row per habit". Usually: habit trackers are opened on a phone and show a habit's history as a grid that wraps (seven rows of weekdays, one column per week) or a month calendar, with a strip of the last five to seven days in the list; a past day is marked by tapping a cell about a finger wide. 90 days in one row at a phone's width of 360px is about 4px a day, or a sheet that scrolls sideways. Redone if kept: the history view's layout, and the way a past day is marked or cleared in it (use case 4), both built at step 3. From general knowledge, not checked against a source.
- examples/habit_tracker/decisions.md:60: "A website first, an iOS app after". Usually: habit trackers are phone apps first, opened for a few seconds several times a day from the home screen, with a widget to check in and the phone's own notifications; a website, where there is one, comes later as a companion. Redone if kept: the screens (built again for a phone app), the reminders, and the payment flow (a subscription sold inside an iOS app goes through the app store's own purchase), when the iOS app is built. From general knowledge, not checked against a source.
- examples/habit_tracker/decisions.md:61: "Sign-in required, with Google or a link sent by email". Usually: habit trackers let a person create a habit and check it in on first open with no account; an account is offered later, for sync or backup. Redone if kept: the first-run flow, and who owns the data (habits made before an account exists, then moved into one), which sign-in at build step 2 fixes for every later step. From general knowledge, not checked against a source.
- examples/habit_tracker/decisions.md:105: "The page never shows a check-in the server did not store". Usually: habit trackers save a check-in on the device first and show it at once, with or without a connection, then send it to the server and settle differences between devices. Redone if kept: the save path of every check-in and edit (a store on the device, a queue of changes not yet sent, a rule for two devices that disagree), and rule 5's one record per day, which today rests on the server alone. From general knowledge, not checked against a source.
```

## Trial 6

- Text of job (f): as it stands (`fc1ee75`)
- Tokens: 25452
- Lines: 4
- A line on the history sheet not fitting a phone: yes (line 59)
- Every line names what would be redone: yes
- Verdict word: none

### Reply, verbatim

```
LINES: 4
JOB: f
- examples/habit_tracker/decisions.md:26: "A user turns on an email reminder for a habit" (with browser notices left out, line 37). Usually: a habit tracker reminds by a push notice on the phone, which opens the app at the habit to check in; a website does the same with browser push, and email is kept for sign-in and account messages. Redone if kept: the reminder flow (its settings screen, the sending job's channel, the turn-off link) when push is added, and the scenarios written for email. From general knowledge, not checked against a source.
- examples/habit_tracker/decisions.md:59: "The history view is version B, the 90-day sheet with one row per habit". Usually: habit trackers are used mostly on a phone, where history is shown per habit as a month calendar or a grid of weeks seven days high, with cells large enough to tap, and a row per habit shows about a week; 90 days in one row on a phone's width gives cells of a few pixels or needs sideways scrolling. Redone if kept: the history screen, and the marking and clearing of past days that is done in it (use case 4). From general knowledge, not checked against a source.
- examples/habit_tracker/decisions.md:60: "A website first, an iOS app after". Usually: a habit tracker is a phone app from the start, or one codebase that gives both the website and the phone app (a cross-platform kit, or a website that installs to the home screen), because check-ins happen on the phone several times a day and rely on push notices and a home-screen icon or widget. Redone if kept: the screens, built a second time for iOS; the reminders, as push; and the payment flow, since an iOS app sells a subscription through the App Store and the paid state must then hold across both. From general knowledge, not checked against a source.
- examples/habit_tracker/decisions.md:61: "Sign-in required ... data in our own database" (with line 106, "The page never shows a check-in the server did not store"). Usually: a habit tracker lets a person create a habit and check in before any account, keeps the records on the device so a check-in works with no connection, and offers an account later for sync or payment. Redone if kept: where a check-in is first stored and how it is saved (rule 12), the rule for two copies of one day, and the first-run flow, if check-ins without a connection or without an account are wanted later. From general knowledge, not checked against a source.
```
