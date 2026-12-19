# Habit tracker scenarios

The step code that runs the `@active` scenarios of `../features/` in a browser, with playwright-bdd (AD-2). It is
written by a test builder who did not write the product and does not read its source: it knows the product only from
`../test-handover.md` and from what the page shows (task 217), except that `pages/fit.spec.ts` reads the list of
pages from the build's own files (task 253). It sits beside `../web/` and not in it, so it never
changes product code, and `../web/`'s own tests stay the product builder's.

Run from this folder, once `npm ci` has run here and in `../web/`, and `npx playwright install chromium` once:

- `npm test`: each `@active` scenario on a product of its own on a fresh database. The run builds the product once,
  with `npm run build` in `../web/` before the first scenario (`global-setup.ts`; its output says `Built the product
  once for this run`), and each scenario then starts that build with `npm run start:local:built`, which does not
  build, and stops it after, which throws the database away (`../test-handover.md`, "Starting the product"). So never
  build in `../web/` while a run is on. `@planned` scenarios are left out. A scenario's user
  signs in through the product's stand-in for Google, with the product's fixed user turned off (test-handover.md,
  "Sign-in"); the browser's time zone is New York's unless a scenario names one. Every account a scenario makes starts
  with no habit, as on the live product, and a scenario's Givens create the habits it names.
- `LIVE_URL=<the live address> npm test`: the same scenarios against the deployed product. Its clock cannot move, it
  has no test switch and no stand-in (AD-5), and Google and the inboxes are real, so no scenario can sign in there: a
  scenario stops, as skipped, at the first step that needs a sign-in, a stand-in, the clock or a test switch. Only
  "Sign-in is required" runs, as a visitor who is not signed in, and it changes nothing on the live product.
- `npm run before-slice -- <commit>`: the slice's scenarios against the product as it was at `<commit>`, the commit
  before a slice. The slice's scenarios are the ones `@active` here and not `@active` at `<commit>`, since a slice
  turns `@planned` into `@active` for each scenario it builds; earlier slices' scenarios are left out. It names each
  that passes there and exits 1 if any does: a scenario a slice built must fail before it. It exits 0 when none
  passes, and 2 when it cannot tell: a bad commit, a slice with no scenario, a failed install, or a scenario of the
  slice that did not run. It builds that copy of the product once, as `npm test` does; a copy from before
  `npm run start:local:built` existed (task 250) is built at each scenario's start, with `npm run start:local`.

**Every page at a phone's width.** Beside the scenarios, `npm test` runs `pages/fit.spec.ts` on the same build, with one
start of the product of its own (spec.md, section (b), row "Platform": every screen fits the width it is shown on, and
every control is big enough to tap). It opens every page of the product at a phone's width and fails when one scrolls
sideways, and it fails when its list of pages and the pages of the build differ. The same visit writes a list of the tap
targets too small to tap, with their sizes, which fails nothing. The file holds the widths, the tap size, the list of
pages and the account it signs in with. Each run writes, into `build/pages/habit_tracker/` at the root of the worktree
the run is in (git ignores it; the folder is emptied at each run), a picture of the whole of each page at each width,
`<page>-<width>.png`, and the list, `small-tap-targets.txt`. Both tests are left out under `LIVE_URL`, and
`npm run before-slice` does not run them.

**A free port.** `npm test` also runs `tests/free-port.spec.ts`, on the step code alone: the port a product is started on
is never one another program uses, whether that program holds it on all addresses or on 127.0.0.1 only. It is left out
under `LIVE_URL`, where the step code starts no product, and `npm run before-slice` does not run it.

A scenario's screenshot after each tap, `after-tap-<n>.png`, and a failed scenario's screenshots and trace stay in
`test-results/` until the next run of `npm test` or `npm run before-slice` (`npx playwright show-trace <trace.zip>`).
`records/` keeps screenshots and run outputs committed as a task's records.

Where things are:

- `steps/screens.ts`: every name a screen shows, in one place, and what a user does on each screen. Controls are
  found by role, visible name or label, never by an id or a path in the page's code.
- `steps/thens/`: every Then step and every check a Then step calls, one file or more per slice: `tracer.ts` and
  `tracer-checks.ts` for `02-check-in-today.feature`, `sign-in.ts` for the sign-in scenarios of
  `07-sign-in-payment-free-limit.feature`, `habits.ts` for creating habits and the main screen (`01-create-habit.feature`
  and the scenarios of `03-today-list-and-history.feature` that slice 1 of build step 3 built), `history.ts` for the
  history view and past days (the scenarios of `03-today-list-and-history.feature` that slice 2 built, and
  `04-past-days.feature`), `streaks.ts` for a habit's current and best streak (`05-streaks.feature` and the streak
  scenario of `04-past-days.feature` that slice 3 built), `edit-archive.ts` for editing, archiving, restoring, deleting
  and ordering habits (the scenarios of `06-edit-archive-reorder-delete.feature` that slice 4 built), `categories.ts`
  for putting habits in categories and choosing one (`13-categories.feature`, slice 5), `free-limit.ts` for the free
  limit, the offer to pay and the prices in Settings (the scenarios of `07-sign-in-payment-free-limit.feature` that
  slice 1 of build step 4 built), `payment.ts` for the offer that a fourth habit brings, the payment page and the full
  version (the scenarios of that file that slice 2 built), `lapsed-payment.ts` for what a user keeps after a lapsed
  payment or a cancelled subscription (the scenarios of that file that slice 3 built), `count-measure.ts` for tracking by
  count and by measure (`11-track-by-count.feature` and `12-track-by-measure.feature`, build step 6). The folder is
  append-only in
  the manager's list of protected paths (`.claude/skills/manage/protected-paths.txt`): a slice adds its own file and
  changes no Then step or check an earlier slice wrote, so it cannot change what an earlier scenario promises
  (`DECISIONS.md`). Only the owner changes one, on the working branch. A new slice's checks are functions in its own
  file, not methods added to a screen.
- `steps/check-in.steps.ts`, `steps/sign-in.steps.ts`, `steps/habits.steps.ts`, `steps/history.steps.ts`,
  `steps/streaks.steps.ts`, `steps/edit-archive.steps.ts`, `steps/categories.steps.ts`,
  `steps/free-limit.steps.ts`, `steps/payment.steps.ts`, `steps/lapsed-payment.steps.ts` and
  `steps/count-measure.steps.ts`: the Givens and Whens of those scenarios. A Given puts the account in its state through
  the HTTP API of `test-handover.md`, or says at the step why it does not; a When acts on the page as the user would.
- `steps/product.ts`: starting the product or reaching the live one, its test switches and stand-ins, and the HTTP API
  that Givens and the checks of Then steps use, which acts for whoever the browser is signed in as.
- `pages/fit.spec.ts`: every page at a phone's width, above.
- `tests/`: the tests of the step code itself, such as the free port, above.
- `steps/tracker.ts`: the browser a scenario's visitor or user has open, its tabs and its sign-in;
  `steps/fixtures.ts`: the fixtures every step gets; `steps/parameters.ts`: days, times, cities, colours, icons, prices,
  amounts, "on tap" settings, choices in the amount editor, numbers of habits and lists of habit names in sentences.
