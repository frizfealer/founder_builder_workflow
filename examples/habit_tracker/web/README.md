# Habit tracker web app

The product's code (architecture notes, AD-1, AD-2): one Next.js app holding the page and the HTTP API. For a product
builder; a test builder reads `../test-handover.md` instead, and not this folder.

- `app/page.tsx`: the page, the list of today's habits in the look of version A of the prototype (`app/look.css`),
  with `app/todays-habits.tsx`, the list itself, its rows' handles to drag them into order and their "Edit";
  `app/new-habit.tsx`, the form of a habit's name, tracking, colour and icon, which creates a habit, and
  `app/edit-habit.tsx`, which edits or archives one with it; `app/amount-editor.tsx`, the editor of a day's amount, over
  this page and the history view; `app/stepper.tsx`, a number between a minus and a plus button; `app/amount-text.ts`,
  how an amount is written; `app/check-in.ts`, how the pages send a tap and an amount; `app/looks.tsx`, how a habit's colour and icon are drawn; and
  `app/categories.tsx`, the categories' icons, the row that shows one category's habits, and the form's categories;
  `app/history/page.tsx` and `app/history-sheet.tsx`, the history view in the look of version B;
  `app/archived/page.tsx`, the list of archived habits, which restores and deletes them after `app/confirm.tsx`'s
  question; `app/full-version.tsx`, the full version's prices, the buttons to the payment page and the offer to pay;
  `app/choose-habits.tsx`, the list to choose which habits stay active, or keep working, from;
  `app/read-only-warning.tsx`, the warning that habits are read-only; `app/settings/page.tsx`, the settings;
  `app/sign-in.tsx` the sign-in screen; `app/client.ts`, how the pages ask the API. They hold no rule and
  show only what the API answered.
- `app/api/`: the HTTP API, the only way to the rules, for the page now and an iOS app later; `app/api/auth/` is
  Better Auth's, and `app/api/test/` holds the switches and stand-ins only a local or test run has;
  `app/api/habits/one-habit.ts` is what the endpoints of one habit share.
- `lib/account.ts`: resolves the account of a request, the one place that does (AD-7); an endpoint reaches its account
  only through `withAccount`, which answers 401 with no one signed in.
- `lib/auth.ts`: sign-in with Better Auth, and its rules (a link's 15 minutes, a sign-in's 30 days); its log lines.
- `lib/google.ts`, `lib/email.ts`: the adapters for Google sign-in and the email service (Resend), each with its stand-in.
- `lib/payment.ts`: paying for the full version, on one payment page at a time, managing that payment, and storing what
  Stripe's events report (AD-7); its log lines. `lib/account-version.ts`: which version an account is on, told from what is
  stored and the clock, and when a subscription ends. `lib/stripe.ts`: the adapter for Stripe; `lib/stripe-stand-in.ts`:
  its stand-in.
- `lib/environment.ts`: the secrets, taken from the environment only; `lib/log.ts`: a log line.
- `lib/habits.ts`: the habit rules: creating, editing, archiving, restoring, deleting and ordering a habit and its place
  in the list, the free limit (rule 8), which habits are read-only (rule 7), the week bars, the pages of the history view, which days can be changed (rule 4), and every write of a
  day (AD-6); `lib/streaks.ts`: a habit's
  current and best streak (rules 3 and 13), which `lib/habits.ts` gives with each habit; `lib/habit-looks.ts`: the colours and icons a habit may take, which the page loads too;
  `lib/categories.ts`: the twelve ready-made categories, when two names are one, and the habits of one category, which
  the page loads too; `lib/habits.ts` stores a user's own categories and a habit's.
- `lib/tracking.ts`: how a habit is tracked, the goals, units and amounts each mode takes, and when a day is partly
  filled (rules 5 to 5d), which the page loads too.
- `lib/full-version.ts`: how many active habits the free version allows, the full version's two prices, and the versions
  an account may be on, which the page loads too.
- `lib/clock.ts`: the one clock (AD-5); `lib/days.ts`: a day as `YYYY-MM-DD`; `lib/db.ts`: the database, and a
  transaction on it.
- `lib/test-switches.ts`: what only a local or test run has: the clock's guard, a check-in forced to fail, acting
  for the tracer's fixed user while no one is signed in.
- `migrations/`: the tables, as SQL files run by node-pg-migrate in name order (`npm run migrate`), locally at each
  start and on Render as the pre-deploy command (risk R9). A change to a table is a new file, never an edit to one
  already deployed.
- `scripts/`: `npm run start:local`, which builds and starts the product, and `npm run start:local:built`, which
  starts the build `npm run build` made; and the fresh database they and the tests run on (AD-4).
- `tests/`: the builder's own tests, through the HTTP API on a fresh database (`npm test`), with `tests/visitor.ts`
  playing a browser, `tests/open-page.ts` running a page's own code for a user, and `tests/stripe.ts` playing Stripe; the
  guard of the test switches; and each migration that changes stored data, on a database of its own.

Conventions set by the tracer: endpoints refuse with a status and `{"error": "..."}` (`lib/http.ts`); a test starts the
product as `npm run start:local` does and talks to it over HTTP; tests are named `test_<action>_<scenario>` with a
`Should ...` line.

Conventions set by sign-in: an outside system is reached through one adapter in `lib/`, which takes the stand-in's
place whenever the test switches setting is on, and the real system's otherwise; a secret comes from
`fromEnvironment` and is named in `render.yaml` with `sync: false`; a log line comes from `lib/log.ts` and holds no email
address, name or link.
