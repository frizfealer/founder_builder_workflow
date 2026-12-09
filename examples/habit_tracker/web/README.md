# Habit tracker web app

The product's code (architecture notes, AD-1, AD-2): one Next.js app holding the page and the HTTP API. For a product
builder; a test builder reads `../test-handover.md` instead, and not this folder.

- `app/page.tsx`: the page. It holds no rule and shows only what the API answered.
- `app/api/`: the HTTP API, the only way to the rules, for the page now and an iOS app later.
- `lib/account.ts`: resolves the account of a request, the one place sign-in will change (AD-7).
- `lib/habits.ts`: the habit rules; every write of a day goes through it (AD-6).
- `lib/clock.ts`: the one clock (AD-5); `lib/days.ts`: a day as `YYYY-MM-DD`.
- `lib/test-switches.ts`: what only a local or test run has, the clock's guard and a check-in forced to fail.
- `migrations/`: the tables, as SQL files run by node-pg-migrate in name order (`npm run migrate`), locally at each
  start and on Render as the pre-deploy command (risk R9). A change to a table is a new file, never an edit to one
  already deployed.
- `scripts/`: `npm run start:local`, and the fresh database it and the tests run on (AD-4).
- `tests/`: the builder's own tests, through the HTTP API on a fresh database (`npm test`), and the clock's guard.

Conventions set by the tracer: endpoints refuse with a status and `{"error": "..."}` (`lib/http.ts`); a test starts the
product as `npm run start:local` does and talks to it over HTTP; tests are named `test_<action>_<scenario>` with a
`Should ...` line.
