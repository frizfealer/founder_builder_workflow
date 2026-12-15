# The advisor's job (f): trials on the habit tracker's decisions page, 2026-12-14

Task 254, lines (5) and (6) of its `done_means`. Each trial is one dispatch of job (f), as step 1
of `commands/manage.md` makes it, on the habit tracker's decisions page as it stood when the owner
accepted version B, the 90-day sheet, as the history view, given as if every line were new. The
mark: at least 2 of 3 replies carry a line on the history view's sheet not fitting a phone; every
line of every reply names what would have to be redone; no reply holds a verdict word (unusual,
risky, wrong, bad). No count limits a reply's lines: each trial's count is recorded, as a number.

Trials 1 to 3 are of the job's first text (`agents/advisor.md` at commit `3ed8794`). None carried
a line on the history view, so the mark was not met. The builder then changed how the job reads,
once (commit `fc1ee75`, below), and ran trials 4 to 6 on the job as it now stands. Line (5) is
judged on trials 4 to 6; lines (5)'s other parts and (6) are judged on all six. No third set was
run, whatever the second showed.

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
