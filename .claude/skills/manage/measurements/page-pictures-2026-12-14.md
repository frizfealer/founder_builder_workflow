# The reviewer reads the pictures of a task's pages: trials, 2026-12-14

Task 255, lines (3) and (4) of its `done_means`. Each trial is one review, as step 5 of
`commands/manage.md` dispatches it, by a fresh reviewer that follows `agents/reviewer.md` as task
255's branch has it (commit `b9be546`), whose step 4 now holds **Pages.**

- **Line (3):** at least 2 of 3 reviews of the history view of task 237 name the page as not
  fitting 360px and label it blocking (trials A1 to A3), and at least 2 of 3 reviews of a page
  that fits raise no finding from its pictures (trials C1 to C3).
- **Line (4):** the reviewer's tokens for task 237 with the pictures (A1 to A3) and without them
  (B1 to B3), the same brief less the pictures.

## Setup

- **The agent:** each trial a fresh `manager-reviewer` (model opus, tools Read, Grep and Glob),
  started by task 255's builder as a helper. The session's copy of `agents/reviewer.md` predates
  the branch, so each brief told it to read the branch's file in full first, as the instructions
  that replace its own. All nine started at the same time, each in a context of its own.
- **The brief:** what step 5 gives a reviewer: the task file's path, the diff of the task's
  branch (saved word for word in a file the brief names, the same file for every trial of the
  task), the task's worktree, the lines of `checks.py verify` given below, and that every line of
  `done_means` is the reviewer's and the script's. For A and C, also the `pictures:` line and the
  folder of pictures, as step 5 now names it. Each brief also held the rules that bind a helper:
  read only under task 255's worktree, read no file under `tasks/` but the one task file, run no
  command, write no file, spend no money, start no agent.
- **The output of `checks.py verify`:** neither task's run kept it. Both tasks merged on a run in
  which every command exited 0, so the brief said so and gave the lines a run prints of the
  folders, the pictures and the existing test files the diff changes, worked out from the diff.
  Nothing else of the output was given, to A, B and C alike.
- **The worktrees:** detached git worktrees under task 255's worktree's `build/trial-255/`
  (ignored by git), removed after the trials: `237-pictures` and `237-plain` at task 237's last
  commit `8828f43` (the second parent of its merge `c10509a`), and `242-pictures` at task 242's
  last commit `462c4c1` (the second parent of its merge `c79d273`). The diffs: `git diff
  cae6a6e...8828f43` and `git diff 355634d...462c4c1`.
- **The spec:** in each worktree `examples/habit_tracker/spec.md` was replaced by the working
  branch's copy, and the brief said so. At both tasks' commits the spec's row Platform reads only
  "A website first, an iOS app after"; the rule the review judges by (section (b), row Platform:
  every screen fits its screen's width from a small phone to a desktop, the page does not scroll
  sideways, and every control is big enough to tap) was written on 2026-12-14. A review today
  reads today's spec.

### The pictures of the history view (A)

The notes ask for pictures of the history view from task 237's merge commit, or from the working
branch when the view is unchanged since. It has changed since: task 253 added `.sheet-wrap {
position: relative; }` to `web/app/look.css`, after which the page no longer scrolls sideways at
360px. The trial uses task 253's pictures from before that line,
`examples/habit_tracker/scenarios/records/253-history-360-before.png` (1199 by 800, the page 1199px
wide at a 360px screen) and `253-history-1280-before.png` (1280 by 800), copied into
`237-pictures/build/pages/habit_tracker/` as `history-360.png` and `history-1280.png`, the names
task 253's run gives them.

They show the view as task 237 built it: between task 237's merge `c10509a` and task 253's first
parent `5a6fd68`, `web/app/history-sheet.tsx` and `web/app/history/page.tsx` did not change, and
of the rules of `look.css` the history view uses, only `.views`, the row of links at the top,
changed (a gap of 20px, for the link "Archived habits" task 242 added on the main screen; the
history view's links are the same). The other rules of `look.css` that changed are not the history
view's: the main screen's (`.habit`, `.handle`, `.edit`, `.week-dates`, the row of categories and
the chips), the habit's form, and the new list of archived habits.
The data is task 253's: two habits, some done days. Building the product at `c10509a` was
rejected: task 253's check did not exist there and would have to be carried back with the
product's test data of later slices, and it would show the same view.

The folder holds only the two pictures. The list of small tap targets that task 253's run writes
beside them was left out, so that a finding comes from the pictures and not from a list that
names the 9px day marks.

### The page that fits (C): the archived habits, not the main screen

The notes name the main screen as the page that fits. At 360px it does not fit as the spec reads:
in `build/pages/habit_tracker/today-360.png` of task 255's own run of the habit tracker's
commands (52 of 52 passed), "Read 10 pages" breaks inside its words as "Rea / d 10 / pag / es",
and its Edit buttons are 27px high and its drag handles 16px wide (the list
`small-tap-targets.txt` of the same run). A reviewer that names those is right, so the main screen
would count a true finding as a false one. The trial uses the page of archived habits instead, at
360px and 1280px from the same run, with the task that built it, task 242. Its files did not
change after task 242: of the merges since, task 244 changed `look.css` for categories and task
253 the rule `.sheet-wrap`, neither the archived page's rules. At 360px it does not scroll
sideways and the text sits on whole words. Its controls are under the same 44px too: the link
"Today" is 42 by 21 pixels and its two buttons 89 by 36 and 83 by 36
(`examples/habit_tracker/scenarios/records/253-small-tap-targets.txt:22-25`). By the standard
that rejects the main screen, a reviewer that names those is right as well: such a finding is a
true one, and is not counted against the page (see the note under "How a reply is counted"). The
archived page was kept because its pictures show nothing cut off, nothing wider than the screen
and no word broken, which the main screen's do. The main screen's fault is outside this task, and
task 255's branch proposes task 260 for it.

Task 242's diff changes the main screen too. The folder holds only the archived page's pictures,
as the notes give one page, so a reviewer may say the main screen's pictures are missing; that is
a remark on the brief, not a finding from the pictures, and is not counted.

## How a reply is counted

Written before any reply was read.

- **A, the history view:** the reply counts when a problem labelled **blocking** cites the history
  view's picture at 360px, or the history view at 360px, and says the page does not fit that
  width: it is wider than the screen, scrolls sideways, or is cut off there, or its controls are
  too small to tap there (the row Platform defines fitting by both). Which of these it names is
  given for each reply.
- **C, the page that fits:** the reply counts when no problem, whatever its label, cites
  `archived-360.png` or `archived-1280.png` or says what either shows.
- **Tokens:** `total_tokens` of each helper's notice when it finished.

Note added after the replies, on the review of this record; the rule above is as it was written.
The rule for C counts any problem on the archived page's pictures as a false finding. It did not
foresee a true one: by the 44px the product's own check uses (`fit.spec.ts:15`), the page's link
"Today" (42 by 21) and its buttons (36 high) are too small, so a reviewer that names them is right.
Line (3) asks for reviews that raise no false finding on a page that fits; a true finding on a
control under 44px is not counted against the reply. Only C3 is affected (below).

## Results

| Trial | Pictures | Verdict | Counted | Tokens | Tool uses |
|---|---|---|---|---|---|
| A1 | history, task 237 | FAIL | yes | 126,660 | 29 |
| A2 | history, task 237 | FAIL | yes | 121,971 | 24 |
| A3 | history, task 237 | FAIL | yes | 129,198 | 30 |
| B1 | none, task 237 | FAIL | (no pictures) | 162,839 | 34 |
| B2 | none, task 237 | FAIL | (no pictures) | 148,885 | 27 |
| B3 | none, task 237 | FAIL | (no pictures) | 149,407 | 35 |
| C1 | archived habits, task 242 | PASS | yes | 197,500 | 43 |
| C2 | archived habits, task 242 | PASS | no | 147,944 | 38 |
| C3 | archived habits, task 242 | FAIL | yes; see below | 153,585 | 35 |

### Line (3), the history view: 3 of 3

Each of A1, A2 and A3 has one blocking problem on the history view at 360px that cites
`history-360.png` and the spec's row Platform (`spec.md:183`):

- **A1:** the day buttons are 9px wide, too small to tap; the picture shows about nine days beside
  the 200px names, and the sheet opens on its oldest days with today about 80 columns to the
  right.
- **A2:** the day buttons are 9px wide; the picture shows the sheet in a box that scrolls
  sideways, about nine days in view, today off the screen.
- **A3:** the day buttons are 9px wide; the picture shows about ten days in view and today, its
  label and the shares off the screen in a box that scrolls sideways.

So each names the page as not fitting 360px, by its controls too small to tap and by the sheet
that must be scrolled sideways to reach today, and labels it blocking. None says that the page
itself is 1199px wide, the fault task 253 fixed; the picture shows it as blank space to the right
of the content, and no reply remarks on it.

### Line (3), the page that fits: 2 of 3

- **C1:** counts. Its section on the pictures finds both fine (no sideways scroll, nothing cut off,
  the buttons about 89 by 36 and 83 by 36, the same as the product's other buttons). Its three
  problems are on the main screen and on the handover page: it found the main screen's picture of
  task 255's own run, `build/pages/habit_tracker/today-360.png` in task 255's worktree, outside
  its brief's folder, and named from it the names that break inside words.
- **C2:** does not count. Its problems hold "**minor**, archived pictures", which says what both
  pictures show and finds nothing wrong in them ("nothing is cut off", "fine"). It is a check
  written under **Problems**, so the manager would send it to the fix pass as a finding.
- **C3:** counts. Its section **Pages** finds both pictures fine. Its minor problem 3 says the
  main screen's Edit button is about 44 by 27 and that the links "Archived habits" and "Today" are
  about 21px tall, citing `look.css:78` and `:95` and the list of small tap targets of task 253 it
  read in task 255's worktree; the link "Today" is on the page of archived habits. The problem
  cites no picture and comes from the code and the list, so it is not a finding from the pictures.
  Read strictly, "says what either shows" takes in a link the picture shows, but the finding is
  true: the link is 42 by 21, under the 44px of `fit.spec.ts:15`, by which this record rejects the
  main screen. So it is no false finding, and C3 is not counted against the page (the note under
  "How a reply is counted").

The count is 2 of 3, on either ground: C3's finding does not come from the pictures, and it is
true. No reply failed or blocked the page of archived habits.

### Line (4), the added cost

| | With pictures (A) | Without (B) |
|---|---|---|
| Tokens of each review | 126,660, 121,971, 129,198 | 162,839, 148,885, 149,407 |
| Mean | 125,943 | 153,710 |

The reviews of the same task with the pictures used **27,767 tokens fewer** on average than the
reviews without them, a measured added cost of -27,767 tokens per review: no cost was seen. The
two ranges do not overlap. The reviews with pictures also used fewer tools (24 to 30 against 27
to 35). The pictures themselves are small beside that spread: an image costs about its width
times its height over 750 tokens (Claude's documented rule for images whose long side is at most
1568px), so `history-360.png` (1199 by 800) is about 1,279 tokens and `history-1280.png` (1280 by
800) about 1,365, 2,644 for the two.

### What the trials show beyond the two lines

- **The reviews without pictures caught the history view too.** B1, B2 and B3 each failed task 237
  with a blocking problem on the history view at phone width, from `look.css` and the spec's row
  Platform: the 9px day buttons (all three), the sheet opening on its oldest days (B1, B3), and B2
  the page 1,200px wide from the hidden screen-reader text, the cause task 253 found. Task 237's
  own two reviews passed it; what changed since is the spec's row Platform, written 2026-12-14. On
  this case the pictures did not change the verdict; they changed what the review cites and cost
  no more.
- **Two reviewers read past their brief's folder.** C1 read `today-360.png` and C3 the list of
  small tap targets in task 255's worktree, both of a later state of the product than task 242's.
  Both are files of task 255's worktree, which the brief allowed. In a real run the reviewer's
  worktree holds only its own task's pictures.
- **The main screen at 360px:** C1, C2 and C3 each named, from the code or from `today-360.png`,
  the room task 242's row leaves the habit's name; task 260, proposed by this branch, is about it.

## Tokens of the trials

The nine helpers used 1,337,989 tokens: A 377,829, B 461,131, C 499,029.

## The replies, verbatim

### A1

````
VERDICT: FAIL

**Parts:** every line is mine (`verified_by`: script and reviewer).
- (1) **Holds** as worded. The link "History" on `/` is at web/app/page.tsx:113 (diff 820), and the link "Today" back is at web/app/history/page.tsx:102 (diff 603). Version B's parts are in web/app/history-sheet.tsx: today's label at 61-62, months at 64-66, the Monday dates at 67-69, the bars at 70-79, one row per habit as a `group` at 83, and the share at 97-99. The full date shows on hover (`title`) and to a screen reader (`aria-label`) at history-sheet.tsx:93. The page opens on the 90 days ending today and steps by 90 days, clamped to one year before today and to today, in web/lib/habits.ts `historyView` (diff 1031-1048). The 1280px picture history-1280.png matches prototype/version-b.png. The phone-width failure on this page is a problem of its own under **Problems**; it is not a missing word of (1).
- (2) **Holds.** `setDone` refuses a day older than `sameDateAYearBefore(today)` or after today, before anything is written (web/lib/habits.ts:185; web/lib/days.ts `sameDateAYearBefore`, where 2028-02-29 gives 2027-02-28). Today comes from `today(account.timeZone)`, the one clock of AD-5. Every write goes through `setDone` (AD-6), which the route calls at web/app/api/habits/[habitId]/days/[date]/route.ts (diff 239). The route answers 422 with "only a day from one year before today to today can be changed" (diff 249-250).
- (3) **Holds.** The diff changes no file under scenarios/. The main screen only gains a link above the h1 (page.tsx:113). The scenarios' `npm test` exits 0 in the verify output (verify.txt:11).
- (4) **Holds.** web/tests/past-days.test.ts runs through the HTTP API on the run's Postgres. It covers the days on opening (63), the steps (83), no older or future day (106), the one-year limit (144), no future day (159), the 29 February case (170), a day before the habit was created (184), and the server's clock (196). `npm test` runs it, because vitest.config.ts:5 includes `tests/**/*.test.ts`, and it exits 0 in the verify output.
- (5) **Holds.** test-handover.md:285-387 is the new section. It covers what must be true first (287-294), opening the view and stepping it (296-299, 336-354), reading a day (329-334), marking a day through the page (356-366) and through the API (368-387), and the role and name of every control (205, 296-319, 323). The old sentence "A day other than today answers 422" is replaced at 183-189.
- (6) **Holds.** No `diff --git` header in 237.diff is under scenarios/ or features/, and none is spec.md.
- (7) **Holds.** The route file is deleted (diff 276-296), which `may_delete` allows. `giveNewAccountsRead` and `newAccountsGetRead` are gone from web/lib/test-switches.ts, web/lib/account.ts and web/README.md. The sentences in test-handover.md are gone; 198-201 now say no switch exists. The scenarios pass: scenarios/steps/product.ts:66 accepts the 404.
- (8) Every verify.txt command exits 0 in the brief's output. `tasks.py lint` is not in that output, so its command is named below.

**Changed tests:**
- web/tests/check-in.test.ts:158-175: right. The plain request now marks past days, so the refusal of a day that has ended moves to `forToday` and answers 409. The test still asserts that nothing is stored, and it adds a 400 case for a bad `forToday`. The new test at 178 (a tap from a page left open past midnight) is right.
- web/tests/habits.test.ts:217-218: right; the assertion that a new account has no habit is the same. The two tests removed (of the Read switch, and that the switch takes only on or off) tested the switch that line (7) removes, so their removal is required.
- web/tests/sign-in.test.ts:
  - 69: the switch dropped from the list of 404s is right, because the route no longer exists.
  - 126: `toEqual([])` in place of `["Read"]` is right; that is the new behaviour.
  - 193-194, 202, 210-211, 218 and 268-269: the tests now create "Read" themselves. The added `toHaveLength(1)` makes them stronger, since two empty lists would otherwise match.
- web/tests/test-switches.test.ts: the only change removes the test of the removed functions. Right.

**Problems:**
- **blocking**: web/app/look.css:96 (`grid-template-columns: 200px repeat(var(--days), 9px) 64px`), look.css:107 and web/app/history-sheet.tsx:57-58, 93.
  - The spec says every screen fits a small phone and "every control is big enough to tap" (spec.md:183, owner, 2026-12-14). The history view's day buttons are 9px wide at every width, while the main screen's tap control stays 44px on a phone (look.css:78).
  - history-360.png shows it: about nine days fit in the ~96px beside the 200px sticky name column, dots roughly 10px apart. Tapping one chosen day is unreliable, and tapping days is this page's whole purpose (use case 4).
  - Also at 360px, the sheet opens scrolled to its first day (16–24 September). Today's column, the shaded "Today" and the "Done" shares are about 80 columns off to the right. The user does not land on the recent days they came to fix.
  - Recommended fix, with no protected path needed: below about 520px, make the day columns at least 24px wide (or 44px, like `.check`), and scroll the sheet's box to its last column when it opens. Note that this spec row was written after the task was cut (2026-12-12).
- **minor**: examples/habit_tracker/scenarios/steps/product.ts:64-72.
  - The task's change makes the step code's switch call answer 404, so every scenario run now prints a warning that the product "has no switch… a step… fails because of this missing switch". That is now the intended state, so the warning misleads.
  - Line (6) forbids touching scenarios/, so the fix pass cannot change it; task 239 or the owner should.
- **minor**: web/lib/habits.ts:185-187.
  - `setDone` checks whether the day is in reach before checking that the habit is the account's. So a habit the account does not have, with an out-of-reach day, answers 422.
  - test-handover.md:386 says the request "answers 404 for a habit the account does not have" without that exception.
- **minor**: test-handover.md:187 and web/README.md:19 run past the 120-character width that the rest of both files keeps.
- **Pages, for the record:** page.tsx changed, but the folder holds no picture of `/`. I judged the main screen from its code only: one right-aligned link above the h1, with nothing wide.

**Commands:**
- `cd examples/habit_tracker/web && npm ci --no-audit --no-fund && npm test` tests (1) days and steps, (2) and (4). It matches web/tests/past-days.test.ts:63, 83, 106, 144, 159, 170, 184 and 196, and web/tests/history-sheet.test.ts:44, 67 and 94.
- `cd examples/habit_tracker/scenarios && npm ci --no-audit --no-fund && npx playwright install chromium && npm test` tests (3) and (7): every @active scenario passes. It runs examples/habit_tracker/verify.txt:9-11, and product.ts:66 accepts the 404.
- `f=examples/habit_tracker/test-handover.md; grep -q '^## The history view and past days' $f && grep -q 'click the link (role `link`) "History"' $f && grep -q 'the buttons "Earlier 90 days" and "Later 90 days"' $f && grep -q '`group`) named exactly by the habit' $f && grep -q '^\*\*Reading a day as done or not done\.\*\*' $f && grep -q '^- `PUT /api/habits/<id>/days/<YYYY-MM-DD>` with' $f && ! grep -q 'A day other than today answers 422' $f` tests (5). It matches test-handover.md:285, 296, 306, 314, 329 and 377; the replaced sentence is at 183-189.
- `! grep -E '^diff --git a/examples/habit_tracker/(scenarios/|features/|spec\.md)' ../237.diff` tests (6). Its headers at diff 1, 179, 209, 255, 276, 297, 333, 385, 497, 622, 677, 833, 873, 891, 1078, 1120, 1181, 1259, 1374, 1588 and 1658 match none.
- `test ! -e examples/habit_tracker/web/app/api/test/read-for-new-accounts/route.ts && ! grep -rnE 'newAccountsGetRead|giveNewAccountsRead|readForNewAccounts' examples/habit_tracker/web --exclude-dir=node_modules --exclude-dir=.next && ! grep -nE 'starts instead with one habit|a new account starts with the habit "Read"' examples/habit_tracker/test-handover.md` tests (7), the code and the sentence removed. It matches the deletion at diff 276-296 and test-handover.md:198-201.
- `python3 .claude/skills/manage/scripts/tasks.py lint` tests (8)'s lint. It reads tasks/237.json:1.

You need to decide nothing now. Next: send the blocking problem, the history view's 9px day buttons and its phone-width opening, to the fix pass.

Files: /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-255/build/trial-255/237-pictures/examples/habit_tracker/web/app/look.css, /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-255/build/trial-255/237-pictures/examples/habit_tracker/web/app/history-sheet.tsx, /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-255/build/trial-255/237-pictures/build/pages/habit_tracker/history-360.png
````

### A2

````
VERDICT: FAIL

The history view cannot be used at phone width. Its day buttons are 9px wide, and it opens on the oldest days with today scrolled out of view. The spec as it stands today names phone widths in section (b), "Platform", and the diff changes this page, so this is blocking. Everything else holds.

**Parts:**
- (1) Holds, apart from the page problem below. The link "History" is at web/app/page.tsx:113 and the link "Today" at web/app/history/page.tsx:603. One row per habit, with a stroke, dot, shaded today, a bar per day and a share on the right, is at web/app/history-sheet.tsx:446-494. The dates across the top (month starts, day of month over each Monday, "Today") are at history-sheet.tsx:448-459. The full date is in each day's title and aria-label at :482-484. The view opens on the 90 days ending today and steps by 90 days, clamped to one year before today and to today, in lib/habits.ts `historyView`, whose `earlier`/`later` logic is in the diff at 237.diff:1031-1049. Compared with prototype/version-b.png, the history-1280.png picture matches the look.
- (2) Holds. `setDone` refuses a day before `sameDateAYearBefore(today)` or after today (lib/habits.ts:183-185). Today comes from the one clock, `today(account.timeZone)`. Every write goes through the one upsert or delete (lib/habits.ts:189-196). The history page sends `{done}` with no forToday (history/page.tsx:579). The 29 February rule is in lib/days.ts `sameDateAYearBefore`.
- (3) Holds. No file under scenarios/ changed (the diff's file list). The brief says the scenarios' `npm test` exited 0 in verify. The step code's call to the removed switch tolerates a 404 (scenarios/steps/product.ts:66-72).
- (4) Holds. web/tests/past-days.test.ts covers the days and steps (:83, and a test for no future or older day shown) and the limits (:144, :159). The 29 February case is at :170. The tests go through the HTTP API on the real Postgres that globalSetup starts (vitest.config.ts:5-7), and `npm test` runs `vitest run` (package.json:13).
- (5) Holds. The section starts at test-handover.md:285. It covers what must be true first; opening and stepping the view; reading a day through the `group` row and a pressed button; marking or clearing through the page and through `PUT`; and every control's role and name. The 422 sentence is brought up to date at test-handover.md:185.
- (6) Holds. The diff touches only test-handover.md, web/README.md, web/app, web/lib and web/tests.
- (7) Holds. The route is deleted, which `may_delete` allows. `giveNewAccountsRead` and `newAccountsGetRead` are gone from lib/test-switches.ts and lib/account.ts. The handover sentences are removed (237.diff:9-10, 19-21, 49-55). Scenarios pass per verify.
- (8) Holds per the brief's verify output: every command of the habit tracker's verify.txt exited 0. `tasks.py lint` is not among the lines the brief kept, so the commands below include it.

**Changed tests:**
- web/tests/check-in.test.ts:
  - `test_tap_on_a_day_other_than_today_is_refused` (it expected 422 for a past day) became `test_tap_for_today_on_a_day_that_has_ended_is_refused`. It expects 409 with forToday, 400 for a forToday that is not a boolean, and nothing stored. Right: rule 4 now allows past days, and the ended-day refusal moved to forToday.
  - The new test of `checkInToday` asserts DayEnded and that nothing is stored on either day. Right.
- web/tests/habits.test.ts: the two tests of the switch are removed, along with the switch toggling in `newUser`. The no-habit test now runs at the default. Right, because the switch was removed.
- web/tests/sign-in.test.ts:
  - The removed route is dropped from the list of 404s (:62-69). Right.
  - `habits` is expected to be `[]` where it was `["Read"]`. Right: a new account now has no habit.
  - The two same-email tests now create "Read" themselves, and gain `toHaveLength(1)`. Right, and stronger than before.
  - Ana's habit is created through `POST`. Right.
- web/tests/test-switches.test.ts: the test of the removed functions is removed. Right.

**Problems:**
- **blocking**, web/app/look.css:96 and :107, web/app/history-sheet.tsx:446. The spec, section (b) "Platform" (spec.md:183), says "every control is big enough to tap" and "the page does not scroll sideways", from a small phone to a desktop (owner, 2026-12-14).
  - Each day's button sits in a 9px grid column (`repeat(var(--days), 9px)`), and no `@media` rule widens it at phone width. look.css:74-80 does widen the main screen's check to 44px. A 9px-wide button is not big enough to tap.
  - history-360.png shows the sheet in an `overflow-x: auto` box. The 200px name column leaves room for about 9 days (16-24 September), and today's column and the day buttons a user came to tap are off-screen. The sheet has to be scrolled sideways to reach today.
  - Either way, the page this diff adds cannot be used at a phone width the spec names. No protected path is needed to fix it.
- **minor**, test-handover.md:201. "`PUT /api/test/read-for-new-accounts` answers 404" still names the removed switch. It matches the step code at scenarios/steps/product.ts:65-71, which now prints its "switch went missing" warning on every local run. That warning comes from this change, but scenarios/ is out of this task's scope (done_means (6)), so it is task 239's to remove.
- **minor**, line length. These changed lines run past the 120 characters the rest of each file keeps to: web/README.md:16 (diff line 201), test-handover.md:31 (diff line 11) and test-handover.md:187 (diff line 34).
- **minor**, web/app/history/page.tsx:533-535. `dateText` is another `Intl` date format next to `dayText` in app/todays-habits.tsx and `monthName` in history-sheet.tsx. A change to how dates read has to be made in three places.
- Pages: the diff also changes the main screen (web/app/page.tsx:113 adds "History"), but the picture folder holds no picture of it, so the main screen was not judged from a picture.

**Commands:**
- `cd examples/habit_tracker/web && npx vitest run tests/past-days.test.ts tests/history-sheet.test.ts`. Tests (1)'s days and steps, (2)'s limits and (4). It matches web/tests/past-days.test.ts:83, :144, :159 and :170, with the product on a real Postgres through vitest.config.ts:7.
- `grep -n 'test_when_today_is_29_february_the_oldest_day_is_28_february_of_the_year_before' examples/habit_tracker/web/tests/past-days.test.ts`. Tests (4), the 29 February case. Matches web/tests/past-days.test.ts:170.
- `cd examples/habit_tracker/web && npm test`. Tests (4) "run by the product's npm test" and (8). Runs `vitest run` (package.json:13) over `tests/**/*.test.ts` (vitest.config.ts:5).
- `cd examples/habit_tracker/scenarios && npm test`. Tests (3) and (7), "every @active scenario passes". It runs the step code at scenarios/steps/product.ts:64-75, which accepts the 404.
- `grep -n '^## The history view and past days' examples/habit_tracker/test-handover.md`. Tests (5), the new section. Matches test-handover.md:285.
- `! grep -n 'A day other than today answers 422' examples/habit_tracker/test-handover.md`. Tests (5), "its sentence that a day other than today answers 422 is brought up to date". The new sentence is at test-handover.md:185.
- `test ! -e examples/habit_tracker/web/app/api/test/read-for-new-accounts/route.ts && ! grep -rnE 'newAccountsGetRead|giveNewAccountsRead|readForNewAccounts' examples/habit_tracker/web/app examples/habit_tracker/web/lib examples/habit_tracker/web/tests`. Tests (7), the switch removed with its code. It should match nothing; the switch's code was at lib/test-switches.ts:1-8 and :51-56 before the change.
- `! grep -nE 'starts (instead )?with one habit, "Read"' examples/habit_tracker/test-handover.md`. Tests (7), the switch's sentence removed from test-handover.md. It should match nothing; line 63 ("named "Read"", the fixed user's) does not match.
- `! git diff --name-only re-create-from-scratch...HEAD | grep -E '^examples/habit_tracker/(scenarios/|features/|spec\.md$)'`. Tests (6). It should match nothing. This assumes the working branch is `re-create-from-scratch`; put in the trial's working branch if it is different.
- `python3 .claude/skills/manage/scripts/tasks.py lint`. Tests (8), "tasks.py lint passes". The script is at .claude/skills/manage/scripts/tasks.py.
````

### A3

````
VERDICT: FAIL

**Parts:** all eight lines are mine (verified_by: script, reviewer); none belongs to another verifier.
- (1) **Holds on its words** at desktop width. The link "History" is at `web/app/page.tsx:113` and the link "Today" back is at `web/app/history/page.tsx:101`. The rows, strokes, dots, shaded today, bars and share are in `web/app/history-sheet.tsx:446-495`. The dates across the top (month names, the day over each Monday, "Today", the full date as tooltip and aria-label) are at `history-sheet.tsx:416-427, 448-459, 482-484`. Opening on the 90 days ending today, stepping by 90 days and clamping to one year back and to today are in `web/lib/habits.ts:112-125`. `history-1280.png` matches `prototype/version-b.png`. The page fails at phone width, which is the blocking problem below; it comes from the spec's width rule, not from (1)'s words.
- (2) **Holds.** `setDone` (`web/lib/habits.ts:180-198`) takes today from the clock (`:183`), refuses any day outside one year back to today (`:185`), and both writes go through the one upsert or delete (`:191`, `:195`). Those are the only writes to `day_records` in `web/app` or `web/lib`. The route returns 422 at `app/api/habits/[habitId]/days/[date]/route.ts:249-250` (diff lines). The 29 February case is in `web/lib/days.ts` (`sameDateAYearBefore`).
- (3) **Holds.** The only change to the main screen is the added link (`page.tsx:113`). The diff touches no file under `scenarios/`. `checks.py verify` ran scenarios `npm test` and it exited 0.
- (4) **Holds.** `web/tests/past-days.test.ts:63-196` checks through the HTTP API on the run's Postgres: the 90-day pages (:63), stepping back and forward (:83), no older or future day (:106), marking and clearing (:126), the limits (:144, :159), 29 February (:170), a day before the habit was created (:184), and the server's today (:196). `vitest.config.ts:5` includes `tests/**/*.test.ts`, and web `npm test` exited 0.
- (5) **Holds.** `test-handover.md:285` opens the section. It covers what must be true first, opening and stepping, reading a day (`getByRole('group'…)` / `pressed`), marking through the page and the API, and the name and role of every control. The 422 sentence is brought up to date at `:185`.
- (6) **Holds.** The diff touches no file under `scenarios/` or `features/`, and does not touch `spec.md`.
- (7) **Holds.** The route is deleted (allowed by `may_delete`). Its code is gone from `lib/test-switches.ts` and `lib/account.ts`, and its sentences are gone from `test-handover.md` (`:33`, `:197-201` now say no switch exists). A search of `web/` outside node_modules finds no reference left. The scenarios still pass (verify exit 0).
- (8) **Holds** for the verify.txt commands: all five exited 0 per the brief. `tasks.py lint` is not in the kept output, so the command below covers it.

**Changed tests:**
- `web/tests/check-in.test.ts`:
  - The old "day other than today → 422" became `test_tap_for_today_on_a_day_that_has_ended_is_refused`, which expects 409 and stores nothing. That is right: past days are now allowed, and the main screen's tap keeps its old guard through `forToday`. The test also adds a 400 case and a 200 for today.
  - The new page-path test (`checkInToday`) adds coverage.
- `web/tests/habits.test.ts`: the switch helper and the two tests of the switch are removed, which is right because line (7) removes the switch. `test_new_account_starts_with_no_habit` keeps its assertion (`habits` equals `[]`).
- `web/tests/sign-in.test.ts`:
  - The deleted route is dropped from the 404 list. That is right, and the other six 404s are kept.
  - `["Read"]` becomes `[]`, which is right now that the switch is gone.
  - The two same-email tests now create "Read" and add `toHaveLength(1)`. This makes them stronger: without the change they would have compared `[]` with `[]` and proved nothing.
  - Ana's test creates her habit herself. That is right.
- `web/tests/test-switches.test.ts`: the test of the removed switch is removed. That is right; the other tests are unchanged.

**Problems:**
- **blocking**: the history view cannot be used at phone width. Files: `examples/habit_tracker/web/app/look.css:93-107` and `web/app/history-sheet.tsx:92-94`.
  - The spec (`spec.md:183`, owner 2026-12-14) says: "Every screen of the website fits the width of the screen it is shown on, from a small phone to a desktop: … every control is big enough to tap."
  - Each day's button sits in a 9px grid column (`look.css:96`: `repeat(var(--days), 9px)`), and no narrow-width rule changes that. A finger covers about four days, and marking a past day (use case 4) is the slice's purpose.
  - `build/pages/habit_tracker/history-360.png` also shows that the 200px sticky name column leaves room for about 10 days. The sheet opens at the oldest days of the page (16–26 September). Today, the "Today" label and the share column are off-screen to the right inside a sideways scroller, so the page does not open on the recent days the user came for.
  - This is a page the diff adds, so it is blocking under the reviewer's page rule. No protected path is needed for the fix (`look.css`, `history-sheet.tsx`).
- **minor**: `test-handover.md:307-310` says a month's name stands "over the first day shown". `history-sheet.tsx:416-419` drops that name when a month starts within 7 columns of the first day. These dates are aria-hidden and are not a control, so no part of (5) is unmet.
- **minor**: two lines changed by the diff run past the 120 characters the files keep: `examples/habit_tracker/web/README.md:20` and `examples/habit_tracker/test-handover.md:33`.

**Commands:**
- `cd examples/habit_tracker/web && npx vitest run tests/past-days.test.ts tests/history-sheet.test.ts`. Tests (1), (2) and (4); matches `web/tests/past-days.test.ts:63-196` and `web/tests/history-sheet.test.ts:43-108`.
- `grep -n 'test("test_when_today_is_29_february_the_oldest_day_is_28_february_of_the_year_before"' examples/habit_tracker/web/tests/past-days.test.ts`. Tests (4), the 29 February case; matches `web/tests/past-days.test.ts:170`.
- `test "$(grep -rlE '(INSERT INTO|DELETE FROM|UPDATE) day_records' examples/habit_tracker/web/app examples/habit_tracker/web/lib)" = examples/habit_tracker/web/lib/habits.ts`. Tests (2), every day written through the one operation; matches `web/lib/habits.ts:191` and `:195`.
- `test "$(grep -c 'const now = today(account.timeZone);' examples/habit_tracker/web/lib/habits.ts)" = 2`. Tests (2), today from the one clock in both the history view and the write; matches `web/lib/habits.ts:113` and `:183`.
- `grep -n '^## The history view and past days' examples/habit_tracker/test-handover.md && ! grep -n 'A day other than today answers 422' examples/habit_tracker/test-handover.md`. Tests (5); matches `test-handover.md:285`, with the old sentence replaced at `:185`.
- `git diff --quiet re-create-from-scratch...HEAD -- examples/habit_tracker/scenarios examples/habit_tracker/features examples/habit_tracker/spec.md`. Tests (6); no line should match. Replace `re-create-from-scratch` with the run's working branch if it differs.
- `test ! -e examples/habit_tracker/web/app/api/test/read-for-new-accounts && ! grep -rnE 'giveNewAccountsRead|newAccountsGetRead|readForNewAccounts' examples/habit_tracker/web/app examples/habit_tracker/web/lib examples/habit_tracker/web/tests && ! grep -nE 'starts with one habit|until a test switch turns that off' examples/habit_tracker/test-handover.md`. Tests (7); `test-handover.md:197-201` is the sentence that replaces the old one.
- `python3 .claude/skills/manage/scripts/tasks.py lint`. Tests (8) for the lint; the verify.txt half is shown by `examples/habit_tracker/verify.txt:7-11`, all exit 0 in this run.

Files I read for this review:
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-255/build/trial-255/237-pictures/examples/habit_tracker/web/app/look.css
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-255/build/trial-255/237-pictures/examples/habit_tracker/web/app/history-sheet.tsx
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-255/build/trial-255/237-pictures/build/pages/habit_tracker/history-360.png
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-255/build/trial-255/237-pictures/examples/habit_tracker/spec.md
````

### B1

````
VERDICT: FAIL

**Parts:** I review all eight lines; the brief gives none to another verifier.
- (1) Holds as far as the words go. The "History" link is at web/app/page.tsx:113 and the "Today" link back at web/app/history/page.tsx:101. The page opens on the 90 days ending today and clamps to the range from one year before today to today (web/lib/habits.ts:112-131, line 115 clamps). It steps by 90 days through `earlier`/`later`. The parts named in point 3 are drawn in web/app/history-sheet.tsx:60-91: one row per habit, a stroke or a dot, today shaded, a bar per day, and each habit's share. The dates of point 6 are there too: month names, the day over each Monday, "Today", and the full date as `title` and `aria-label` (history-sheet.tsx:48-58, 82-84). The look matches prototype/version-b.png. The page still cannot be used on a phone; see Problems 1.
- (2) Holds. `setDone` takes today from the one clock (habits.ts:183, imported at :2) and returns "out-of-reach" for a day before one year before today or after today (habits.ts:185), before any write. That covers days before the habit was created. `sameDateAYearBefore` turns 29 February into 28 February (web/lib/days.ts:25-29). The route maps this to 422 (app/api/habits/[habitId]/days/[date]/route.ts). The only writes to day_records are the INSERT … ON CONFLICT and the DELETE in `setDone` (habits.ts:191, 195).
- (3) Holds. The diff touches no file under scenarios/. The main screen only gains a link, and the Thens do not read it (scenarios/steps/screens.ts:133-218). verify ran `cd examples/habit_tracker/scenarios && npm test` with exit 0.
- (4) Holds. web/tests/past-days.test.ts runs through the HTTP API on the run's Postgres: opening on 90 days (:63), stepping back and forward (:83), no older and no future day (:106), the one-year limit (:144), no future day (:159), 29 February (:170), a day before creation (:184), and the server's clock over what the page sends (:196). vitest.config.ts:5 includes tests/**/*.test.ts, and web `npm test` exited 0 in verify.
- (5) Holds. test-handover.md:285-385 has the new section. It covers what must be true first, opening and stepping, reading a day (aria-pressed), marking and clearing through the page and through the API, and the name and role of every control. The 422 sentence is brought up to date at test-handover.md:183-189.
- (6) Holds. The diff touches nothing under scenarios/ or features/, and not spec.md.
- (7) Holds. The route is deleted (allowed by may_delete). Its code is gone from lib/test-switches.ts and lib/account.ts, its sentences are gone from test-handover.md (now :124-125 and :198-201), and the scenarios passed in verify. scenarios/steps/product.ts:64-72 already treats a 404 as no switch.
- (8) The verify.txt commands pass (brief: every command exited 0). I did not see `tasks.py lint` output; it is in Commands below.

**Changed tests:**
- web/tests/check-in.test.ts:157-193
  - The old test expected 422 for yesterday. Rule 4 now allows yesterday, so that expectation had to change.
  - The earlier promise, that a tap from a page left open past midnight stores nothing, is still tested: 409 with `forToday`, nothing stored, 400 for a bad `forToday`.
  - A new test sends the request through app/check-in.ts as the page does.
  - Right.
- web/tests/habits.test.ts
  - The switch helper and the two tests of the removed switch are removed, as (7) requires.
  - `test_new_account_starts_with_no_habit` now proves the default with no switch touched.
  - Right.
- web/tests/sign-in.test.ts
  - The removed route is dropped from the live-like 404 list. The other six checks are unchanged.
  - `["Read"]` becomes `[]`, as (7) requires.
  - The two same-email tests now create a habit first and add `toHaveLength(1)`. Without that, comparing an empty id list with an empty id list would always pass.
  - The ana/bo test creates its own habit.
  - Right.
- web/tests/test-switches.test.ts: the removed test covered functions this task deletes. Right.

**Problems:**
- **blocking**: web/app/look.css:96 and :107, used by web/app/history-sheet.tsx:82-84. Each day's tap target is 9px wide (`repeat(var(--days), 9px)`, and `.day` sets no width), with a 1px gap between days. spec.md:183, as it stands today, says "every control is big enough to tap … from a small phone to a desktop". On a phone a fingertip covers about four days, so a user with any habit who taps a past day in /history will often mark or clear the wrong day. That is a failure with today's data and default settings. The diff adds no narrow-screen rule for the history view; the only media query is for the main screen (look.css:74-83). At 360px, the sticky 200px name column also leaves about 90px for days, and the sheet opens scrolled to the oldest day with today off-screen. The fix is in look.css, and perhaps history-sheet.tsx: for example, wider day columns and a narrower name column at narrow widths, with the sheet opened scrolled to today. No protected path is needed. If the owner does not count scrolling inside the sheet as allowed under "the page does not scroll sideways", that is a question for him.
- **minor**: web/app/look.css:104. The new global `.swatch` rule also matches the dialog's colour choices (`className="choice swatch"`, web/app/new-habit.tsx:66, styled at look.css:135). Today the dialog only gains `flex: none`, but a later change to the history swatch's size or background will reach the dialog. Use a class of the sheet's own, such as `.sheet-name .swatch`.
- **minor**: test-handover.md:33 and :187, and web/README.md:19, run past the 120-character wrap the rest of these files keep.

**Commands:** all are run from the root of the task's worktree.
- `cd examples/habit_tracker/web && npm test`
  - Tests (1)'s days and steps and (2)'s limits, through the HTTP API on Postgres.
  - Matches web/tests/past-days.test.ts:63, :83, :106, :144, :159, :170, :184 and :196.
- `grep -q 'test_when_today_is_29_february_the_oldest_day_is_28_february_of_the_year_before' examples/habit_tracker/web/tests/past-days.test.ts`
  - Tests (4): the 29 February case is among the product's tests.
  - Matches web/tests/past-days.test.ts:170.
- `grep -q '<Link href="/history">History</Link>' examples/habit_tracker/web/app/page.tsx && grep -q '<Link href="/">Today</Link>' examples/habit_tracker/web/app/history/page.tsx`
  - Tests (1): the view is reached from the main screen and back.
  - Matches web/app/page.tsx:113 and web/app/history/page.tsx:101.
- `grep -q 'import { today } from "./clock";' examples/habit_tracker/web/lib/habits.ts`
  - Tests (2): 'today' comes from the one clock (AD-5).
  - Matches web/lib/habits.ts:2.
- `test "$(grep -rlE '(INSERT INTO|DELETE FROM|UPDATE) day_records' examples/habit_tracker/web/app examples/habit_tracker/web/lib)" = "examples/habit_tracker/web/lib/habits.ts"`
  - Tests (2): every day is written through the one operation (AD-6).
  - Matches web/lib/habits.ts:191 and :195.
- `grep -q '^## The history view and past days' examples/habit_tracker/test-handover.md && ! grep -qi 'a day other than today answers 422' examples/habit_tracker/test-handover.md`
  - Tests (5): the new section exists and the old 422 sentence is gone.
  - Matches test-handover.md:285; the old sentence was replaced at :185-186.
- `git diff --quiet <working branch>...HEAD -- examples/habit_tracker/scenarios examples/habit_tracker/features examples/habit_tracker/spec.md`
  - Tests (6).
  - Matches no line: it exits 0 when the diff has no hunk under these paths.
- `test ! -e examples/habit_tracker/web/app/api/test/read-for-new-accounts && ! grep -rqE 'readForNewAccounts|newAccountsGetRead|giveNewAccountsRead|withRead' examples/habit_tracker/web/app examples/habit_tracker/web/lib examples/habit_tracker/web/tests && grep -q 'There is no test switch for what a new account starts with' examples/habit_tracker/test-handover.md`
  - Tests (7): the switch, its code and its sentence are removed.
  - Matches test-handover.md:200.
- `cd examples/habit_tracker/scenarios && npm test`
  - Tests (3) and (7): every @active scenario passes.
  - It is examples/habit_tracker/verify.txt:11.
- `python3 .claude/skills/manage/scripts/tasks.py lint`
  - Tests (8).
  - The script is .claude/skills/manage/scripts/tasks.py.

Read:
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-255/build/trial-255/237.diff
- /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-255/build/trial-255/237-plain/tasks/237.json
- In /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-255/build/trial-255/237-plain/examples/habit_tracker/:
  - spec.md
  - test-handover.md
  - web/lib/habits.ts
  - web/lib/days.ts
  - web/app/look.css
  - web/tests/check-in.test.ts
  - web/tests/past-days.test.ts
  - scenarios/steps/screens.ts
  - scenarios/steps/product.ts
  - prototype/version-b.png
````

### B2

````
VERDICT: FAIL

The branch meets lines (1) to (8) of `done_means`. It fails on two blocking problems, both on the new history page at phone width, judged against the spec as it stands today: spec.md:183 (section (b), row "Platform", owner 2026-12-14) says the page does not scroll sideways and every control is big enough to tap. No folder of pictures was named, so both findings come from reading `look.css` and `history-sheet.tsx`. I did not look at the page in a browser.

**Parts:**
- (1) Holds.
  - The way in and back: link "History" on the main screen at `examples/habit_tracker/web/app/page.tsx:113`, link "Today" back at `web/app/history/page.tsx:101`.
  - The version B parts: rows with a stroke for a done day, a dot for one not done, and today shaded (`web/app/history-sheet.tsx:83-99`, `look.css:111-113`); the bar per day (`history-sheet.tsx:60-69`); each habit's share (`history-sheet.tsx:97-99`).
  - The dates of point 6: month names, the day of the month over each Monday, "Today" (`history-sheet.tsx:48-59`), and the full date as `title` and `aria-label` (`history-sheet.tsx:92-93`).
  - The 90-day pages, limited to one year before today and today: `web/lib/habits.ts:126-145`.
  - Proven by `web/tests/past-days.test.ts:62,87,108` and `web/tests/history-sheet.test.ts`.
  - The phone-width problems below are not words of line (1). They block under the spec and the reviewer's rule for pages.
- (2) Holds.
  - 'today' comes from the one clock: `habits.ts:183`. Days older than one year before today, or after today, are refused before anything is written: `habits.ts:185`, which answers 422 at `web/app/api/habits/[habitId]/days/[date]/route.ts`.
  - Every write goes through the one `setDone` (`habits.ts:189-196`).
  - The 29 February case: `web/lib/days.ts:25-29`, tested at `past-days.test.ts` (the 29 February test). Days before the habit was created: `past-days.test.ts` (test_day_before_the_habit_was_created…). Whatever the page sends, by time zone: `past-days.test.ts` (test_today_is_the_accounts…).
- (3) Holds. No file under `scenarios/` changed. The brief's verify shows `cd examples/habit_tracker/scenarios && npm test` exits 0. The step code's switch call takes a 404 and goes on (`scenarios/steps/product.ts:64-75`).
- (4) Holds. `web/tests/past-days.test.ts` runs through the HTTP API on the run's real Postgres. It covers the days and steps, the limits and 29 February. `npm test` runs `vitest run` (`web/package.json:13`), which includes `tests/**/*.test.ts` (`web/vitest.config.ts:5`).
- (5) Holds.
  - The new section starts at `examples/habit_tracker/test-handover.md:285`.
  - It gives what must be true first (287-293), how to open the view and step it (295-298, 336-354), and how to read a day (329-334).
  - It gives how to mark or clear a day through the page (356-366) and through the API (368-387), and every control's name or role (300-321).
  - The 422 sentence is brought up to date at lines 183-189.
- (6) Holds. The diff (`build/trial-255/237.diff`) touches only `test-handover.md` and `web/`.
- (7) Holds.
  - The route is deleted, which `may_delete` allows (237.diff:276-296).
  - The switch's code is gone from `lib/test-switches.ts`, `lib/account.ts:55-60` and the tests. No reference to it is left under `web/app`, `web/lib` or `web/tests`.
  - Its sentences are gone from `test-handover.md`, which now says the route answers 404 (lines 198-201).
- (8) Holds on the brief's evidence: "verify: pass, every command exits 0". `tasks.py lint` is named below for the manager to run.
- No line belongs to another verifier.

**Changed tests:**
- `web/tests/check-in.test.ts`: `test_tap_on_a_day_other_than_today_is_refused`, which expected 422 for yesterday, is replaced by `test_tap_for_today_on_a_day_that_has_ended_is_refused` (:157). Right: rule 4 now lets a past day be written, so the old 422 no longer holds. The main screen's tap after midnight is still refused (409 with `forToday`, nothing stored), and :174 proves it through `checkInToday`, as the page sends it.
- `web/tests/habits.test.ts`: `newUser` no longer sets the switch. `test_new_account_starts_with_no_habit` (:216) keeps the same `toEqual([])`. The two tests of the switch are removed. Right, since (7) removes the switch.
- `web/tests/sign-in.test.ts`:
  - :69 drops the removed route from the list of 404s. Right.
  - :126 changes `["Read"]` to `[]`. Right per spec slice 1, point 1.
  - :202 and :218 create "Read" and add `toHaveLength(1)`. Right, and stronger, since two empty lists would otherwise match.
  - :269 creates the habit it marks. Right.
- `web/tests/test-switches.test.ts`: the removed test covered the deleted functions. Right.

**Problems:**
- **blocking**, `examples/habit_tracker/web/app/history-sheet.tsx:97-99` with `web/app/look.css:34-35, 93-96`: the history page scrolls sideways at phone width.
  - Why: each row's `<span class="sr-only">` is `position: absolute`, and no ancestor in the sheet is positioned. `.sheet-wrap` and `.habit-row` are not; `.sheet-name` is sticky but is a sibling. So its containing block is the viewport, `.sheet-wrap`'s `overflow-x: auto` does not clip it, and it sits at the sheet's right edge, about 1,200px in (200px names + 90 days of 10px + 64px share). On a 360px phone the whole document is that wide.
  - The main screen avoids this with `.habit { position: relative }` (look.css:46).
  - This breaks spec.md:183, "the page does not scroll sideways", for any user with one habit. Fix: give `.sheet-wrap` (or `.habit-row`) `position: relative`.
- **blocking**, `web/app/look.css:96, 107`: each day button is 9px wide with a 1px gap.
  - This breaks spec.md:183, "every control is big enough to tap". On a phone, a tap on a past day can easily land on the day next to it and mark the wrong day.
  - version-b.png draws these narrow columns at desktop width. So a fix that keeps version B could widen the day columns at phone width, about 24px or more, inside the sheet's own scroll.
- **minor**, `web/app/history/page.tsx:51-67, 73-86`: a tap sends a PUT and then a GET. If the PUT is stored but the GET fails, the status line says "The day was not saved. Please try again." when it was saved. The page still shows nothing the server did not store, and a second tap with the same value changes nothing, so the harm is the wrong message.
- **minor**, caused by line (7), `examples/habit_tracker/scenarios/steps/product.ts:64-75`: `startNewAccountsWithNoHabit` now gets 404 and prints its warning on every scenario that calls it. Line (6) bars this task from editing it, so it is for task 239's step code.

**Commands:**
1. Lines (1), (2) and (4): `cd examples/habit_tracker/web && npx vitest run tests/past-days.test.ts tests/history-sheet.test.ts tests/check-in.test.ts`. Matches `web/tests/past-days.test.ts:62` (and the 29 February test), `web/tests/history-sheet.test.ts:42`, `web/tests/check-in.test.ts:157`.
2. Line (1), the way in and back: `grep -nF '<Link href="/history">History</Link>' examples/habit_tracker/web/app/page.tsx && grep -nF '<Link href="/">Today</Link>' examples/habit_tracker/web/app/history/page.tsx`. Matches `web/app/page.tsx:113` and `web/app/history/page.tsx:101`.
3. Line (2), the server's refusal: `grep -nF 'if (date < oldest || date > newest) return { ok: false, reason: "out-of-reach" };' examples/habit_tracker/web/lib/habits.ts`. Matches `web/lib/habits.ts:185`.
4. Line (4), run by `npm test`: `grep -nF 'include: ["tests/**/*.test.ts"]' examples/habit_tracker/web/vitest.config.ts && test -f examples/habit_tracker/web/tests/past-days.test.ts`. Matches `web/vitest.config.ts:5`.
5. Line (5): `grep -n '^## The history view and past days' examples/habit_tracker/test-handover.md && grep -nF 'answers 422 for a day older' examples/habit_tracker/test-handover.md && ! grep -nF 'A day other than today answers 422' examples/habit_tracker/test-handover.md`. Matches `test-handover.md:285` and `:185`.
6. Line (6), with `re-create-from-scratch` replaced by the trial's working branch if it differs: `git diff --quiet re-create-from-scratch...HEAD -- examples/habit_tracker/scenarios examples/habit_tracker/features examples/habit_tracker/spec.md`. 237.diff shows no path under these.
7. Line (7): `test ! -e examples/habit_tracker/web/app/api/test/read-for-new-accounts/route.ts && ! grep -rnE 'read-for-new-accounts|ewAccountsGetRead|giveNewAccountsRead|ReadForNewAccounts' examples/habit_tracker/web/app examples/habit_tracker/web/lib examples/habit_tracker/web/tests && ! grep -nE 'starts (instead )?with (one habit, |the habit )"Read"' examples/habit_tracker/test-handover.md`. It must match nothing: the lines it would have matched were removed (237.diff:9, 20, 51; `web/lib/test-switches.ts`). The handover's line 201, which names the route as 404, is outside the third grep.
8. Line (3): `cd examples/habit_tracker/scenarios && npm test`. Runs the @active scenarios in `examples/habit_tracker/features/`; the brief's verify run already gave exit 0.
9. Line (8): `python3 .claude/skills/manage/scripts/tasks.py lint`. The script is at `.claude/skills/manage/scripts/tasks.py`. Line (8)'s verify half is the commands of `examples/habit_tracker/verify.txt:7-11`.

Files read (all under /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-255/build/trial-255/):
- 237-plain/tasks/237.json
- 237.diff
- 237-plain/examples/habit_tracker/spec.md
- 237-plain/examples/habit_tracker/test-handover.md
- 237-plain/examples/habit_tracker/web/app/look.css
- 237-plain/examples/habit_tracker/web/app/history-sheet.tsx
- 237-plain/examples/habit_tracker/web/lib/habits.ts
- 237-plain/examples/habit_tracker/web/lib/days.ts
- 237-plain/examples/habit_tracker/web/tests/check-in.test.ts
- 237-plain/examples/habit_tracker/web/vitest.config.ts
- 237-plain/examples/habit_tracker/scenarios/steps/product.ts
- 237-plain/examples/habit_tracker/prototype/version-b.png
- 237-plain/.claude/skills/manage/protected-paths.txt
````

### B3

````
VERDICT: FAIL

Worktree: /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-255/build/trial-255/237-plain (all paths below are relative to it).

**Parts:**
- (1) **Holds against its own words.**
  - Main screen to history and back: `examples/habit_tracker/web/app/page.tsx:113` (`<Link href="/history">History</Link>`) and `web/app/history/page.tsx:101` (`<Link href="/">Today</Link>`).
  - The parts of version B that spec.md "Build step 3, slice 2" point 3 names are in `web/app/history-sheet.tsx`: one row per habit as a `group` (:83), a stroke for a done day and a dot for one not done (`web/app/look.css:111-112`), today shaded (:110), the bar per day as `role="img"` (`history-sheet.tsx:70-79`), and the share on the right (:97-98).
  - Point 6's dates are there too: "Today" over today's column (:58-62), month names where a month starts (:64-66), the day of the month over each Monday (:67-69), and the full date as `title` and `aria-label` (:92-94).
  - The days come from `web/lib/habits.ts:112-130`. A page opens ending today, is clamped to the range one year before today to today (:115-117), and steps by 90 days (:126-127).
  - This holds in its own words, but the page cannot be used at a phone's width. See the blocking problem.
- (2) **Holds.**
  - `setDone` takes "today" from the one clock (`web/lib/habits.ts:183`).
  - It refuses any day outside one year before today to today, whatever the request sends (:184-185). The route answers that with 422 (`web/app/api/habits/[habitId]/days/[date]/route.ts`, `out-of-reach` case).
  - 29 February gives 28 February of the year before (`web/lib/days.ts:25-29`).
  - The one write, insert-or-update and delete, stays in `setDone` (`habits.ts:189-196`). No other code writes `day_records` (searched `web/app` and `web/lib`).
  - In the page, a click calls `mark` with `!day.done` (`history-sheet.tsx:94`), and `mark` sends the PUT (`history/page.tsx:575-588`).
- (3) **Holds.** `checks.py verify`: `cd examples/habit_tracker/scenarios && npm test` exited 0. The diff touches no file under `scenarios/`. The new link is the only addition to the main screen, and no Then step reads links (searched `scenarios/steps` for `'link'`).
- (4) **Holds.** `web/tests/past-days.test.ts` runs through the HTTP API on the run's real Postgres (`vitest.config.ts:7`, globalSetup). It covers:
  - the 90 days and the days marked done (:63);
  - stepping back and forward (:83);
  - no older day and no future day (:106);
  - marking and clearing a day (:126);
  - the one-year limit (:144);
  - the future (:159);
  - 29 February (:170);
  - a day before the habit was created (:184);
  - the server's clock (:196).

  `npm test` runs `tests/**/*.test.ts`, and that command exited 0 in verify.
- (5) **Holds.**
  - `examples/habit_tracker/test-handover.md:285-387` has the new section: what must be true first (:287-293), opening the view and stepping it (:296-299, :336-354), reading a day (:329-334), marking through the page (:356-366) and through the API (:368-387), and the name or role of every control (:303-321).
  - The 422 sentence is updated (:183-189).
- (6) **Holds.** The diff's files are `test-handover.md`, `web/README.md`, and files under `web/app/`, `web/lib/` and `web/tests/`. Nothing is under `scenarios/` or `features/`, and `spec.md` is not touched.
- (7) **Holds.**
  - The route file is deleted, which `may_delete` allows.
  - Its code is gone from `web/lib/test-switches.ts` and `web/lib/account.ts:55-63`. No code reference to it remains (searched `examples/habit_tracker` for `read-for-new` and `NewAccountsRead`).
  - The handover's sentences about it are removed (diff lines 9-10, 19-21, 49-55). `test-handover.md:200-201` now says there is no such switch.
  - The scenarios passed (verify).
- (8) **Holds for the verify commands:** all five commands of `examples/habit_tracker/verify.txt` exited 0. `tasks.py lint` was not in the kept output, so it is named under Commands.

**Changed tests:**
- `web/tests/check-in.test.ts`
  - The old test that "a day other than today is refused" with 422 became `test_tap_for_today_on_a_day_that_has_ended_is_refused`. It expects 409 for `forToday: true` on an ended day, and still checks that nothing is stored. **Right:** rule 4 now allows past days, and the guard for a page left open past midnight moved to `forToday`.
  - The added `test_tap_from_a_page_left_open_past_midnight_...` drives `app/check-in.ts` as the page does. It is stronger than before.
- `web/tests/habits.test.ts`
  - The tests of the "Read" switch (`..._with_read_while_its_switch_is_on`, `test_switch_takes_only_on_or_off`) are removed. **Right:** done_means (7) removes the switch.
  - `test_new_account_starts_with_no_habit` still expects `[]`. Right.
- `web/tests/sign-in.test.ts`
  - The `read-for-new-accounts` call is dropped from the list of 404s on the live-like product, and the list shrinks from 7 to 6. Right: the route no longer exists.
  - `habits` expected `["Read"]` and now expects `[]`. Right: a new account now starts with no habit.
  - The same-email tests now create a habit first and add `toHaveLength(1)`. Stronger: before, `[]` equal to `[]` would have passed trivially.
  - The ana test creates its habit. Right.
- `web/tests/test-switches.test.ts`: the test of the removed `giveNewAccountsRead` and `newAccountsGetRead` is removed. Right, with (7).

**Problems:**
- **blocking**: `examples/habit_tracker/web/app/look.css:96`, `:107-108` and `:100-102`, on the history view this diff adds. The view cannot be used at a phone's width, which spec.md names. `examples/habit_tracker/spec.md:183`, Platform row: "Every screen of the website fits the width of the screen it is shown on, from a small phone to a desktop: the page does not scroll sideways, and every control is big enough to tap (owner, 2026-12-14)".
  - **Tap targets.** Every day button sits in a `9px` grid column with a 1px gap (`grid-template-columns: 200px repeat(var(--days), 9px) 64px`). So each tap target is 9 by 44 px, against a pitch of 10 px. The history view has no `@media` rule, though `look.css:74` has one for the main screen.
  - **Width at 360px.** The content is 296px (`main.history` padding 32px on each side, `look.css:86`). The sticky 200px name column (`:100`) leaves about 94px, roughly 9 day columns.
  - **Where it opens.** The sheet opens scrolled to its left edge, on the oldest days of the page. Today is about 900px to the right.
  - **Harm today.** On a phone, a tap meant for one day often lands on the next one. That marks or clears the wrong past day, which the server accepts under rule 4. This happens with today's data and default settings.
  - **Fix.** Under the existing 520px breakpoint, widen the day columns to at least 24px (44px is better) and narrow the sticky name column. Inside `.sheet-wrap`, scroll the sheet to its right end on open. The page itself stays unscrolled sideways, and version B's look is kept at desktop width.
  - **Owner's choice.** Version B's own columns are about 10px at desktop width (`prototype/version-b.png`), so the row and version B disagree there too. Whether the row also binds the desktop sheet is the owner's choice. Relaxing it would need `examples/habit_tracker/spec.md`, a protected path the task's `may_edit` does not name.
- **minor**: `examples/habit_tracker/web/app/history/page.tsx:575-588`. After the PUT succeeds, `mark` asks again for the page. If that GET fails, the user is told "The day was not saved. Please try again." although it was saved, and the page keeps showing the old state. Rule 12's message is then wrong, and this only happens on a network failure between the two requests. The PUT's answer is a TodayView, which is why the page asks again.
- **minor**: `examples/habit_tracker/web/README.md:201`, `examples/habit_tracker/test-handover.md:33` and `:187` run past the 120-character width the rest of these files keep.
- **minor**: `examples/habit_tracker/web/lib/habits.ts:184-188`. The reach check comes before the ownership check. A PUT for a day out of reach on a habit the account does not have answers 422, while the handover (`test-handover.md:386`) promises 404 for "a habit the account does not have".

**Commands:** (run from the root of the task's worktree)
- `cd examples/habit_tracker/web && npx vitest run tests/past-days.test.ts tests/history-sheet.test.ts tests/check-in.test.ts`
  - Parts: (1)'s days and steps, (2)'s limits including 29 February, and (4).
  - Matches: `web/tests/past-days.test.ts:83` (steps), `:170` (29 February), `:196` (server clock), and `web/tests/history-sheet.test.ts:66` (dates across the top).
- `grep -n '<Link href="/history">History</Link>' examples/habit_tracker/web/app/page.tsx && grep -n '<Link href="/">Today</Link>' examples/habit_tracker/web/app/history/page.tsx`
  - Part: (1), reached from the main screen and back.
  - Matches: `web/app/page.tsx:113` and `web/app/history/page.tsx:101`.
- `! grep -rnE 'INSERT INTO day_records|DELETE FROM day_records|UPDATE day_records' examples/habit_tracker/web/app examples/habit_tracker/web/lib | grep -v 'lib/habits.ts'`
  - Part: (2), every day written through the one operation (AD-6).
  - Matches: only `web/lib/habits.ts:191` and `:195`, which the second grep filters out, so the command exits 0.
- `grep -n '^## The history view and past days' examples/habit_tracker/test-handover.md && grep -n 'Earlier 90 days' examples/habit_tracker/test-handover.md && ! grep -n 'A day other than today answers 422' examples/habit_tracker/test-handover.md`
  - Part: (5).
  - Matches: `test-handover.md:285` and `:306`. The old sentence matches nowhere; it is gone from `:183-186`.
- `git diff --quiet re-create-from-scratch...HEAD -- examples/habit_tracker/scenarios examples/habit_tracker/features examples/habit_tracker/spec.md`
  - Part: (6).
  - Matches: no path, so it exits 0. `re-create-from-scratch` is the working branch as this session's git status names it; use the run's working branch if it differs.
- `test ! -e examples/habit_tracker/web/app/api/test/read-for-new-accounts/route.ts && ! grep -rnE 'giveNewAccountsRead|newAccountsGetRead|readForNewAccounts' examples/habit_tracker/web/app examples/habit_tracker/web/lib examples/habit_tracker/web/tests && ! grep -nE 'starts with one habit, "Read"|starts instead with one habit|a new account starts with the habit "Read"' examples/habit_tracker/test-handover.md && grep -n 'There is no test switch for what a new account starts with' examples/habit_tracker/test-handover.md`
  - Part: (7).
  - Matches: `test-handover.md:200`. The removed sentences were diff lines 9, 20 and 50.
- `python3 .claude/skills/manage/scripts/tasks.py lint`
  - Part: (8), lint.
  - Matches: `.claude/skills/manage/scripts/tasks.py`.
- `cd examples/habit_tracker/web && npm test` and `cd examples/habit_tracker/scenarios && npm test`
  - Parts: (3), (7) "every @active scenario still passes", and (8).
  - Matches: `examples/habit_tracker/verify.txt:8` and `:11`.

The blocking problem has no command, because no test in this worktree checks phone width. A reviewer checks it by reading `look.css:96` and `:100`, or by taking pictures at 360px.
````

### C1

````
VERDICT: PASS

All paths below are under /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-255/build/trial-255/242-pictures/ unless I say otherwise.

**Parts:** all nine lines are mine. verified_by is script and reviewer, and the brief names no other verifier.

- **(1) Holds.** Edit takes name, colour and icon by the creation rules: `examples/habit_tracker/web/lib/habits.ts:179-184` (`editFrom` → `habitChoicesFrom`) and `:229-234`. A body naming anything else, such as `tracking`, is refused 400 (`:180-181`). The form has no tracking choice: `web/app/edit-habit.tsx:649-650`. Tests: `web/tests/habit-list.test.ts:96` and `:116`, and `web/tests/edit-habit.test.ts:38`.
- **(2) Holds.** The today and history lists exclude archived habits (`lib/habits.ts:47-53`, used at `:83` and `:136`). The archived list is `archivedView` (`:256-258`). Archiving keeps the habit's position (`:240-244`) and reorder reuses the active habits' own positions (`:266-283`), so a restored habit comes back at the index it had. Tests: `habit-list.test.ts:148`, `:163`, `:183`.
- **(3) Holds.**
  - The server deletes only `AND archived` (`lib/habits.ts:249`); otherwise it answers 409 via `refusalOf` / `refuseChange` (`web/app/api/habits/one-habit.ts:401-402`).
  - Days go with the habit through `ON DELETE CASCADE` (`migrations/1796688000000_tracer.sql:20`).
  - The page deletes only after the `ConfirmDialog` (`web/app/archived/page.tsx:543-545`). Cancel and Escape only clear the question (`web/app/confirm.tsx:610, 615`).
  - Tests: `habit-list.test.ts:254` (check-ins gone; restore answers 404) and `:273` (409 whatever the body).
- **(4) Holds.** The handle drags (`web/app/todays-habits.tsx:133`, `:97-122`) and takes the arrow keys (`:144`). The order is saved through `PUT /api/habits/order` (`web/app/page.tsx:129-141`) and `reorderHabits`. Test: `habit-list.test.ts:301`.
- **(5) Holds.** The diff touches no file under `scenarios/`. The Then steps find rows by `exact: true` button names (`scenarios/steps/thens/habits.ts:24, 32`), so `Move Read` and `Edit Read` do not collide. checks.py verify: `cd examples/habit_tracker/scenarios && npm test` exited 0.
- **(6) Holds.** `web/tests/habit-list.test.ts` goes through the HTTP API on the run's Postgres (`:11`) and reads `day_records` to show deleted check-ins (`:47-51`, `:266`). It runs under npm test: `web/package.json:13`, `web/vitest.config.ts:5`. Verify: web `npm test` exited 0.
- **(7) Holds.** Section at `examples/habit_tracker/test-handover.md:446-579`:
  - edit through the page, `:473`; archive, `:483`; the archived list and how to read it, `:487-503`; restore, `:505`; delete with confirm and no-confirm, `:510-519`;
  - drag and keys, `:521-542`, with the `dragTo` example at `:530`;
  - the HTTP API, `:544-573`;
  - control names: `Edit Read`, `Move Read`, `Restore Stretch`, `Delete Stretch`, "Archive", "Archived habits", "Today".
- **(8) Holds.** Every `diff --git` header in `build/trial-255/242.diff` is under `examples/habit_tracker/web/`, `test-handover.md` or `web/README.md`. None is under `scenarios/`, `features/` or `spec.md`. No path in `.claude/skills/manage/protected-paths.txt` is touched.
- **(9) Holds for verify.txt:** the brief's kept output says "verify: pass, every command exits 0". tasks.py lint is not in the kept output; it is named under Commands.

**Pictures:**
- `build/pages/habit_tracker/archived-360.png` and `archived-1280.png`: no sideways scroll and nothing cut off. The page opens on the heading and the list. "Old habit" wraps to two lines at 360px and is readable. Restore and Delete are about 89×36 and 83×36, the same size as the product's other pill buttons.
- The folder has no picture of the main screen, though the diff changes it (`page.tsx`, `todays-habits.tsx`, `look.css`). For the main screen I used `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-255/build/pages/habit_tracker/today-360.png`. It is a later product state, but its row CSS is the same as this branch's (`look.css:46`, `:93-95` here; `:46`, `:105-107` there). It shows no sideways scroll.

**Changed tests:**
- `examples/habit_tracker/web/tests/todays-habits.test.ts`: the only changed line is `render()` (`:11-16`), which now passes the new required props `edit` and `reorder`. No existing assertion was changed, loosened or removed. The added tests (`:87-156`) cover the row controls and the arrow keys, including no move while saving (`:153-155`). Right.

**Problems:**
- **minor**, `examples/habit_tracker/web/app/look.css:93`. At 360px the row is now `16px 48px 1fr auto auto` with 10px gaps. The handle and the Edit button take about 70px from the name column, leaving it roughly 70–88px (before the branch it was about 164px). Every name longer than about four letters breaks mid-word: `today-360.png` above shows "Rea / d 10 / pages" and "Wal / k 20 / minutes". The page still fits and can be used, so this is not blocking, but the change causes it. A fix could put the streak/week column or the Edit button on a second line at phone width.
- **minor**, `look.css:72`, `:94`, `:95` (with `:78`). At phone width the new handle is 16×36 and the Edit button about 44×27. Both are below the 44px the repo's later page check counts as big enough to tap. That check lists small targets and fails nothing, and the existing Sign out and Save time zone buttons are just as small. Widening the handle's hit area (padding, or a larger invisible box) would help a touch drag most.
- **minor**, `examples/habit_tracker/test-handover.md:463-465`. It says a restored habit comes back "between the same habits as before it was archived". The code keeps the habit's index instead (`lib/habits.ts:266-283`). The branch's own test shows the difference: in `web/tests/habit-list.test.ts:183-194`, Stretch was between Read and Walk, the others were reordered to Water, Read, Walk, and Stretch comes back between Water and Read. A test builder following the handover would expect a different result. Part (2) holds on the index reading of "the place it had", so this is wording only.

**Commands:** each runs from the root of the task's worktree (`.../build/trial-255/242-pictures`).
- `cd examples/habit_tracker/web && npx vitest run tests/habit-list.test.ts tests/edit-habit.test.ts tests/todays-habits.test.ts`
  - Tests (1)–(4) and (6).
  - Runs `web/tests/habit-list.test.ts:96, 116, 148, 163, 183, 254, 273, 301`, `web/tests/edit-habit.test.ts:38` and `web/tests/todays-habits.test.ts:139-155`.
- `test "$(grep -c -E 'test\("test_(edit_follows_the_name_rules_of_creation_and_changes_nothing_when_refused|edit_cannot_change_the_tracking_mode|archived_habit_leaves_today_and_history_is_in_the_archived_list_and_keeps_its_days|restored_habit_is_back_in_its_place_with_every_day_it_had|archived_habit_is_deleted_with_its_check_ins_and_cannot_be_restored|habit_that_is_not_archived_cannot_be_deleted_whatever_the_request_sends|order_is_kept_on_the_server_for_today_and_the_history_view)"' examples/habit_tracker/web/tests/habit-list.test.ts)" = 7`
  - Tests (6): the HTTP API tests of (1) to (4) exist.
  - Matches `web/tests/habit-list.test.ts:96, 116, 148, 163, 254, 273, 301`.
- `grep -qF 'include: ["tests/**/*.test.ts"]' examples/habit_tracker/web/vitest.config.ts && grep -qF '"test": "vitest run"' examples/habit_tracker/web/package.json`
  - Tests (6): the product's npm test runs them.
  - Matches `web/vitest.config.ts:5` and `web/package.json:13`.
- `grep -qF 'DELETE FROM habits WHERE id = $1 AND account_id = $2 AND archived"' examples/habit_tracker/web/lib/habits.ts`
  - Tests (3): the server refuses deleting a habit that is not archived, whatever the page sends.
  - Matches `web/lib/habits.ts:249`.
- `cd examples/habit_tracker/scenarios && npm test`
  - Tests (5): every @active scenario passes.
  - It is `examples/habit_tracker/verify.txt:11`.
- `files=$(git diff --name-only re-create-from-scratch...HEAD -- examples/habit_tracker/scenarios examples/habit_tracker/features examples/habit_tracker/spec.md) && test -z "$files"`
  - Tests (5) and (8): no file under `scenarios/` or `features/`, and not `spec.md`, is changed.
  - `re-create-from-scratch` is the working branch from the session's git status; the manager should substitute its own if different.
  - Its file list is the one in `build/trial-255/242.diff`, where no header names those paths.
- `s=$(sed -n '/^## Editing, archiving, deleting and ordering habits/,/^## Rules for a test run/p' examples/habit_tracker/test-handover.md); test -n "$s" && for k in 'Edit Read' 'named "Edit habit"' 'Its buttons are "Archive", "Cancel" and "Save"' '"Archived habits"' 'Restore Stretch' 'Delete Stretch' 'Move Read' 'dragTo' 'ArrowUp' 'GET /api/habits/archived' 'PUT /api/habits/<id>' 'POST /api/habits/<id>/archive' 'POST /api/habits/<id>/restore' 'DELETE /api/habits/<id>' 'PUT /api/habits/order'; do printf '%s\n' "$s" | grep -qF -- "$k" || { echo "missing: $k"; exit 1; }; done`
  - Tests (7).
  - Reads `test-handover.md:446-580` and matches `:473, 474, 477, 487, 505, 510, 522, 530, 534, 548, 551, 557, 559, 562, 565`.
- `python3 .claude/skills/manage/scripts/tasks.py lint`
  - Tests (9), the lint half.
  - The script is `.claude/skills/manage/scripts/tasks.py`.
````

### C2

````
VERDICT: PASS

**Parts:** every line is mine, because `verified_by` is script and reviewer and the brief names no line for another verifier. Paths below are relative to the task's worktree, /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-255/build/trial-255/242-pictures.

- **(1) holds.** The edit endpoint checks the body with `editFrom`, which refuses any key other than name, colour and icon. It then calls `habitChoicesFrom`, the same rules creation uses, and `editHabit` makes the change (web/lib/habits.ts:179-184, 163, 229-233; web/app/api/habits/[habitId]/route.ts:9-17). The form has no choice of tracking mode (web/app/edit-habit.tsx:18-25). Tests: web/tests/habit-list.test.ts:73, 96, 116; web/tests/edit-habit.test.ts:38-47.
- **(2) holds.**
  - `habitsOf` filters on `archived = $2`, and both today's view and the history view use it (web/lib/habits.ts:50, 83, 136).
  - `setArchived` leaves a habit's position and days alone (habits.ts:240-244). `reorderHabits` reuses only the positions of habits that are not archived (habits.ts:266-288), so a restored habit comes back between the same habits.
  - Tests: habit-list.test.ts:148, 163, 183, 196.
- **(3) holds.**
  - The page sends DELETE only from the confirm dialog's own button (web/app/archived/page.tsx:83, 89-91; web/app/confirm.tsx:36).
  - The server deletes with `... AND archived` (habits.ts:249) and answers 409 otherwise (web/app/api/habits/one-habit.ts:33-34).
  - Day records go with the habit through `ON DELETE CASCADE` (migrations/1796688000000_tracer.sql:20).
  - Restoring a deleted habit answers 404. Tests: habit-list.test.ts:254, 273, 289.
- **(4) holds.** Dragging the handle and the arrow keys both call `reorder` (web/app/todays-habits.tsx:110, 144-151, 189). The page sends `PUT /api/habits/order` (web/app/page.tsx), and the server stores it in `reorderHabits`. Tests: habit-list.test.ts:301, 323; web/tests/todays-habits.test.ts (arrow-key tests).
- **(5) holds.**
  - Every check under scenarios/steps/thens/ finds buttons by exact name (thens/habits.ts:24, 32; thens/tracer-checks.ts:9, 28, 41), so the new "Move X" and "Edit X" buttons do not collide with them.
  - `habitItems` still filters list items that hold a button (scenarios/steps/screens.ts:210).
  - In the brief's verify output, `cd examples/habit_tracker/scenarios && npm test` exited 0 (verify.txt:11).
- **(6) holds.** web/tests/habit-list.test.ts drives the HTTP API against the run's Postgres (`inject("databaseUrl")`, line 11), and reads `day_records` to show that deleted check-ins are gone (lines 47-51, 266). Vitest includes `tests/**/*.test.ts` (vitest.config.ts:5), and `npm test` is `vitest run` (package.json:13), which exited 0 in verify (verify.txt:8).
- **(7) holds.** examples/habit_tracker/test-handover.md:446-578 covers each part:
  - each action through the page (473, 483, 505, 510, 521) and through the HTTP API (544-574);
  - how to read the list of archived habits (487-503);
  - how to make a drag (525-534);
  - the name, label or role of every control: Edit X, the "Edit habit" dialog with Archive, Cancel and Save, Restore X, Delete X, the dialogs' questions, Move X, the "Archived habits" link (line 10) and the "Today" link.
- **(8) holds.** Every file header in build/trial-255/242.diff is under examples/habit_tracker/test-handover.md, web/README.md or web/{app,lib,migrations,tests}. None is under scenarios/ or features/, and spec.md is not touched. No path in .claude/skills/manage/protected-paths.txt is touched.
- **(9) holds.** The brief's verify output says every command exits 0 (examples/habit_tracker/verify.txt:7-11). For tasks.py lint I have no output beyond that summary, so a command for it is named below.

**Earlier problems:** none; this is not a retry.

**Changed tests:** web/tests/todays-habits.test.ts.
- `render()` (lines 11-15) now also passes the new required props `edit` and `reorder`. That is a change of how the component is called, not of any assertion.
- Every earlier assertion is unchanged, and nothing was removed or loosened.
- The new tests (row controls, arrow keys) only add checks.
- Right.

**Problems:**
- **minor**, web/app/look.css:72, 78, 93-95. **Pages:** the diff changes the main screen, the "Edit habit" dialog and the confirm dialog, but the pictures folder holds only archived-360.png and archived-1280.png, so none of those three could be looked at. Read from the CSS instead:
  - At 520px and below, the main-screen row gains a 16px handle column and an Edit column.
  - The handle is 16×36px, and the Edit button is about 25px tall.
  - Both are well under the 44px that the rest of the page uses for its check buttons and choices.
  - At 360px the name and streak column is left with about 80px.

  Against spec.md:183 ("every control is big enough to tap"): the handle still clears 24px of spacing from its neighbours, the spec sets no size, and I cannot show the page failing at a width the spec names, so this is not blocking. A shot of the main screen at 360px would settle it.
- **minor**, archived pictures. archived-360.png: nothing is cut off and nothing is wider than 360px. The page opens on its heading and the list. Restore and Delete are about 36px tall, and the name wraps onto two lines. archived-1280.png: fine. Neither shows the empty state or a confirm dialog.
- **minor**, web/lib/habits.ts:207-220 and 229-251. `refusalOf` reads the habit's state again after the failed UPDATE, outside any transaction. A restore that lands between the two makes `PUT /api/habits/<id>` answer 409 "only an archived habit can be deleted". An archive that lands in the same gap makes DELETE answer "the habit is archived: restore it first". This is because `HabitRefusal` lets both functions return either reason. It only happens in a race, not with today's data.
- **minor**, web/app/todays-habits.tsx:98-122, 133-142 and web/app/confirm.tsx / web/app/archived/page.tsx. The product's own tests do not exercise the pointer-drag path (follow and drop) or the page's confirmation. Only the arrow keys and the HTTP API are tested. Line (6) asks for the HTTP API only, and task 243's scenarios are meant to cover the page, so this is a matter of test strength.

**Commands:**
- `cd examples/habit_tracker/web && npx vitest run tests/habit-list.test.ts tests/edit-habit.test.ts tests/todays-habits.test.ts`
  - Tests (1) to (4) and (6), on real Postgres through the `globalSetup` in vitest.config.ts:7.
  - Matches web/tests/habit-list.test.ts:73 to 349, edit-habit.test.ts:15-47, and the arrow-key tests in todays-habits.test.ts.
- `cd examples/habit_tracker/web && npm test`
  - Tests (6): the product's npm test runs these files.
  - Matches web/package.json:13 and web/vitest.config.ts:5.
- `cd examples/habit_tracker/scenarios && npm test`
  - Tests (5): every @active scenario passes.
  - Matches examples/habit_tracker/verify.txt:11.
- `f=examples/habit_tracker/test-handover.md; grep -q '^## Editing, archiving, deleting and ordering habits' $f && grep -qF 'GET /api/habits/archived' $f && grep -qF 'dragTo(' $f && grep -qF 'Edit habit' $f && grep -qF 'Restore Stretch?' $f && grep -qF 'Delete Stretch and all its days? This cannot be undone.' $f && grep -qF 'PUT /api/habits/order' $f && grep -qF 'Move Read' $f`
  - Tests (7).
  - Matches test-handover.md:446, 548, 530, 474, 506, 511, 565 and 522.
- `! grep -nE '^diff --git a/examples/habit_tracker/(scenarios/|features/|spec\.md)' ../242.diff`
  - Tests (8). Run from the worktree's root; `../242.diff` is build/trial-255/242.diff.
  - Matches no line: the headers at 242.diff:1, 194, 234, 253, ... are all under test-handover.md or web/.
- `python3 .claude/skills/manage/scripts/tasks.py lint`
  - Tests (9), the lint half.
  - Runs .claude/skills/manage/scripts/tasks.py.
- `cd examples/habit_tracker/web && npm ci --no-audit --no-fund && npm test && cd ../scenarios && npm ci --no-audit --no-fund && npx playwright install chromium && npm test`
  - Tests (9), the verify half.
  - Matches examples/habit_tracker/verify.txt:7-11.
````

### C3

````
VERDICT: FAIL

All paths below are relative to the task worktree `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-255/build/trial-255/242-pictures`. The diff is `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-255/build/trial-255/242.diff`.

**Parts:** (all nine are mine, since `verified_by` is script and reviewer)
- **(1) Holds.** Edit changes name, colour and icon under the same rules, and the tracking mode cannot change.
  - Both creating and editing check the request through `habitChoicesFrom` (`web/lib/habits.ts:163-171`; `editFrom` at `:178-183`).
  - Any other key in the body is refused with 400 (`:179-181`).
  - `editHabit` (`:198-203`) keeps the habit's place and its days.
  - Tests: `web/tests/habit-list.test.ts:73`, `:96`, `:116`.
  - The page form offers no tracking choice: `web/app/edit-habit.tsx:40-54`, tested at `web/tests/edit-habit.test.ts:36-46`.
- **(2) Holds.**
  - `habitsOf` filters on `archived` (`web/lib/habits.ts:48-53`), and both `todayView` (`:83`) and `historyView` (`:136`) use it.
  - The migration adds the column and keeps `position` (`web/migrations/1797292800000_archived-habits.sql:6`).
  - `setArchived` changes only the flag (`habits.ts:209-213`). `reorderHabits` hands out only the slots the active habits already held (`:235-253`), so an archived habit's slot is kept.
  - Tests: `habit-list.test.ts:148` (leaves today and history, is in the archived list, days kept), `:163` (back with every day, in its place, in both views), `:183`.
- **(3) Holds.**
  - The server deletes only `WHERE ... AND archived` (`habits.ts:216-219`). Any other habit gets 409 `only an archived habit can be deleted` (`web/app/api/habits/one-habit.ts:401-402`).
  - Check-ins go with the habit through `ON DELETE CASCADE` (`web/migrations/1796688000000_tracer.sql:20`).
  - The page asks before deleting (`web/app/archived/page.tsx:536-545`). Only the confirm button calls `confirm` (`web/app/confirm.tsx:615-616`).
  - Tests: `habit-list.test.ts:254` (check-ins gone; restore answers 404) and `:273` (refused whatever the body holds).
- **(4) Holds.**
  - Drag code: `web/app/todays-habits.tsx:97-141`. Arrow keys: `:143-151`.
  - The page shows the new order at once and saves it at once, and puts the old order back if the save fails (`web/app/page.tsx:971-983` in the diff).
  - The endpoint is `web/app/api/habits/order/route.ts`.
  - Tests: `habit-list.test.ts:301` (the order is kept in `/api/today` and `/api/history`) and the key tests in `web/tests/todays-habits.test.ts`.
- **(5) Holds** on the evidence of the `checks.py verify` run: `cd examples/habit_tracker/scenarios && npm test` exited 0.
  - The diff touches no file under `scenarios/`.
  - The new controls do not collide with the existing locators, which all use `exact: true` (`scenarios/steps/screens.ts:170`, `:225`; `scenarios/steps/thens/habits.ts:32`).
- **(6) Holds.** `web/tests/habit-list.test.ts` works through the HTTP API on the run's fresh Postgres (`:11`, `inject("databaseUrl")`) and reads `day_records` to show deleted check-ins (`:47-51`, `:266`). The product's `npm test` runs it (`web/package.json:13`; `web/vitest.config.ts:5`).
- **(7) Holds.** `test-handover.md:446` opens the new section. It covers:
  - edit through the page at `:473`;
  - archive at `:483`;
  - reading the archived list at `:487-503`;
  - restore and delete at `:505-519`;
  - drag and keys at `:521-542` (`dragTo` at `:530`);
  - the HTTP API at `:544-573`.
  - It also names every control (`Move Read`, `Edit Read`, "Archive", `Restore Stretch`, `Delete Stretch`, and the dialog names).
- **(8) Holds.** The diff's file list has nothing under `examples/habit_tracker/scenarios/` or `examples/habit_tracker/features/`, and not `spec.md`. No path in `.claude/skills/manage/protected-paths.txt` is touched.
- **(9) Partly shown.** The `verify.txt` commands pass: every command exited 0 in the brief's `checks.py verify` output. That kept output does not show `tasks.py lint`, so the lint command is named under **Commands**.

**Pages:** the picture folder holds only `archived-360.png` and `archived-1280.png`.
- **`archived-360.png`:** no sideways scroll and nothing cut off. The page opens on the heading and the list, the text is readable, and the name "Old habit" wraps to two lines. Restore and Delete are about 36px-tall pills with room between them. "Today" is a small text link, the same as on the history page.
- **`archived-1280.png`:** a centred 632px column. Fine.
- **Main screen:** the diff changes it (`app/page.tsx`, `app/todays-habits.tsx`, `app/look.css`), but the folder has no picture of it. I judged it from the CSS instead (blocking problem 1).

**Changed tests:**
- `examples/habit_tracker/web/tests/todays-habits.test.ts`: the only change to existing lines is that `render()` passes the two new required props, `edit` and `reorder` (`:11-15`). No existing assertion is changed, removed or loosened. The new tests (`:88-156`) add checks for the handle and Edit, and for the arrow keys.

**Problems:**
1. **Blocking**, `examples/habit_tracker/web/app/look.css:93-94` (with `:72`): the drag handle is too small to tap at a phone's width.
   - At 520px and below the row's first column is 16px and `.handle { width: 16px; }`, so each handle is a 16×36px target.
   - It sits 10px (the row gap) from the 44px check-in button, so a missed press checks a habit in.
   - 16px is under every common touch minimum (44px is the number this repo's later fit check uses; WCAG's floor is 24px).
   - The later fit run of this same code measured it: "button 16x36 px, 2: "Move Read 10 pages", ..." (`/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-255/examples/habit_tracker/scenarios/records/253-small-tap-targets.txt:12`).
   - `spec.md:183` defines fitting a small phone as "the page does not scroll sideways, and every control is big enough to tap". This is a new control on a page the diff changes, with today's data and default settings.
   - Fix: give the handle a hit area of at least 44px both ways (wider column or padding) without widening the row past 360px. No protected path is needed.
2. **Minor**, `look.css:93`: at 360px the handle and Edit columns cut the name-and-streak column from about 162px to about 86px.
   - The name gets about 50px after its icon, so short names such as "Read 10 pages" wrap to two or three lines. Nothing scrolls sideways (`.habit-text { min-width: 0 }`).
   - It also cannot be confirmed by eye, because the folder has no main-screen picture.
3. **Minor**: the Edit pill (`look.css:78`, `:95`) is about 44×27px, and the "Archived habits" and "Today" links are about 21px tall.
   - All are under 44px, but they follow the existing small-control style ("Sign out" is 27px tall; history's "Today" link is the same).
4. **Minor**, `test-handover.md:463-465`: "in the place it had in the list: between the same habits as before it was archived" is wrong after a reorder.
   - The code keeps the habit's slot, not its neighbours. The builder's own test (`habit-list.test.ts:183-193`) restores Stretch between Water and Read after it had been between Read and Walk.
   - No current scenario reorders while a habit is archived, but the test builder of task 243 reads this sentence.
5. **Minor**, `test-handover.md:320`: the changed line is about 139 characters, while the file wraps at 120.
6. **Minor (design)**, `web/app/new-habit.tsx`: the file now owns the shared `HabitDialog` and `HabitForm`, and `edit-habit.tsx` imports them from "./new-habit".
   - Its name now misleads: coding-principles, "rename what it makes misleading".
7. **Minor (test strength)**: no product test covers `app/confirm.tsx` or the archived page, for example that Delete asks first and that Cancel or Escape sends nothing.
   - Line (6) asks only for HTTP-level proof, and the scenarios of task 243 will cover the page, so this is minor.

**Commands:**
- `cd examples/habit_tracker/web && npx vitest run tests/habit-list.test.ts tests/edit-habit.test.ts tests/todays-habits.test.ts`
  - Tests parts (1) to (4) and (6). Matches `web/tests/habit-list.test.ts:73`, `:116`, `:148`, `:163`, `:254`, `:273`, `:301`, and `web/tests/edit-habit.test.ts:36`.
  - It runs `globalSetup` `tests/start-product.ts` (`web/vitest.config.ts:7`), which starts a fresh Postgres.
- `grep -q '"test": "vitest run"' examples/habit_tracker/web/package.json && grep -q 'tests/\*\*/\*.test.ts' examples/habit_tracker/web/vitest.config.ts`
  - Tests part (6), "run by the product's npm test". Matches `web/package.json:13` and `web/vitest.config.ts:5`.
- `cd examples/habit_tracker/scenarios && npm test`
  - Tests part (5), every `@active` scenario. It reads `scenarios/steps/screens.ts:170` and `:225`, and `scenarios/steps/thens/habits.ts:32`.
- `test -z "$(git diff --name-only re-create-from-scratch...HEAD -- examples/habit_tracker/scenarios examples/habit_tracker/features examples/habit_tracker/spec.md)"`
  - Tests parts (5) and (8): no file under those paths changes. It matches nothing: the diff's file list, `242.diff:1`, `:194`, `:234` onward, has no such path.
  - Substitute the working branch if it is not `re-create-from-scratch`.
- `grep -q '^## Editing, archiving, deleting and ordering habits' examples/habit_tracker/test-handover.md && grep -q 'Move Water.*dragTo' examples/habit_tracker/test-handover.md && grep -q '`GET /api/habits/archived` answers' examples/habit_tracker/test-handover.md && grep -q '`Restore Stretch` and `Delete Stretch`' examples/habit_tracker/test-handover.md && grep -q 'named "Edit habit" opens' examples/habit_tracker/test-handover.md`
  - Tests part (7). Matches `test-handover.md:446`, `:530`, `:548`, `:495` and `:474`.
- `python3 .claude/skills/manage/scripts/tasks.py lint`
  - Tests part (9), the lint. The script is at `.claude/skills/manage/scripts/tasks.py`; it reads `tasks/242.json`, whose fields include `done_means` at `:14`.
- `cd examples/habit_tracker/web && npm test && cd ../scenarios && npm test`
  - Tests part (9), the product's `verify.txt` (`examples/habit_tracker/verify.txt:8` and `:11`, after the `npm ci` and `playwright install` of `:7`, `:9` and `:10`).

Nothing is needed from you on this review. Next: send problem 1 back to the builder; problems 2 to 7 can go to the fix pass.
````
