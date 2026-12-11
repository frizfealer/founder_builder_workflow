# Habit tracker scenarios

The step code that runs the `@active` scenarios of `../features/` in a browser, with playwright-bdd (AD-2). It is
written by a test builder who did not write the product and does not read its source: it knows the product only from
`../test-handover.md` and from what the page shows (task 217). It sits beside `../web/` and not in it, so it never
changes product code, and `../web/`'s own tests stay the product builder's.

Run from this folder, once `npm ci` has run here and in `../web/`, and `npx playwright install chromium` once:

- `npm test`: each `@active` scenario on a product of its own, started with `npm run start:local` on a fresh
  database and stopped after, which throws the database away. `@planned` scenarios are left out.
- `LIVE_URL=<the live address> npm test`: the same scenarios against the deployed product. Its clock cannot move and it
  has no test switches (AD-5), so "today is ..." is left out and a scenario stops, as skipped, at the first step that
  needs to set the clock or make a check-in fail. Each scenario puts back the time zone and today's check-ins it found.
- `npm run before-slice -- <commit>`: the slice's scenarios against the product as it was at `<commit>`, the commit
  before a slice. The slice's scenarios are the ones `@active` here and not `@active` at `<commit>`, since a slice
  turns `@planned` into `@active` for each scenario it builds; earlier slices' scenarios are left out. It names each
  that passes there and exits 1 if any does: a scenario a slice built must fail before it. It exits 0 when none
  passes, and 2 when it cannot tell: a bad commit, a slice with no scenario, a failed install, or a scenario of the
  slice that did not run.

A scenario's screenshot after each tap, `after-tap-<n>.png`, and a failed scenario's screenshots and trace stay in
`test-results/` until the next run of `npm test` or `npm run before-slice` (`npx playwright show-trace <trace.zip>`).
`records/` keeps screenshots and run outputs committed as a task's records.

Where things are:

- `steps/screens.ts`: every name a screen shows, in one place. Controls are found by role, visible name or label,
  never by an id or a path in the page's code.
- `steps/check-in.steps.ts`: the steps of `02-check-in-today.feature`.
- `steps/product.ts`: starting the product or reaching the live one, and the HTTP API a Given uses.
- `steps/tracker.ts`: the tabs a scenario's user has open; `steps/parameters.ts`: days, times and cities in sentences.
