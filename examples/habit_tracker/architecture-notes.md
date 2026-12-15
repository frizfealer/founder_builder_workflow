# Architecture Notes — Habit tracker

First pass, 2026-12-07 (task 209). The habit tracker has no Agent Spec. This pass reads
`spec.md` in its place, with `reference-flows.md` for what the reference app does. The
product's rules stay in `spec.md`; these notes cite them and do not restate them.

## Scope

**Capabilities covered by the vision:** the thirteen use cases of `spec.md` section (a).

All thirteen have rules in section (c) or are plain enough without one. Build order steps 2 to 8
of section (a) schedule use cases 7 to 12 after the tracer; the vision covers them now.

**Next thin tracer:** not selected yet by to-tickets. Build order step 1 and task 210 propose it:
one fixed user checks one habit in, and the check-in is saved and shown again on the live address.
The fixed user has the time zone America/New_York (owner, 2026-12-07; finding F2).

**Non-goals for that tracer (task 210):**
- sign-in and payment, which are build steps 2 and 4;
- the look the owner picked from the prototype (task 211), which a later slice puts on;
- every use case but 2 and the change of day of rule 1.

## Drivers

- **D1 — A day is a date in the account's time zone, and a test must be able to move time a day forward.** Every rule that names "today" (streaks, which days can change, reminders) depends on the same answer. Source: `spec.md (c) rules 1, 3, 4, 10`; task 209 notes (e); task 210.
- **D2 — Exactly one record per habit per day, holding an amount, even when two tabs write at once.** Taps, past days, the editor and import all write that same record. Source: `spec.md (c) rules 5, 5a, 11`.
- **D3 — The page never shows a check-in the server did not store.** Source: `spec.md (c) rule 12`.
- **D4 — A website first and an iOS app after, on the same accounts, data and rules.** Source: `spec.md (b)`, rows "Platform" and "Account".
- **D5 — An agent can deploy and check the deployed result without the owner.** Source: task 209 notes (c); task 204 (seven deploy problems that each reached the owner).
- **D6 — Tests run against a real database that starts empty and is thrown away after.** Source: `DECISIONS.md`, "What a product's tests run against"; task 209 notes (d).
- **D7 — Whether an account has paid decides what it may write, and never what it may read or export.** Source: `spec.md (a) use case 7`; `(c) rules 7, 8, 8a`.
- **D8 — Each user reaches only their own data, and deleting an account removes it at once, backups aside, which expire after a set time.** Source: `spec.md (b)` row "Account"; `(c) rules 9, 14`.
- **D9 — The code is public, so no key is ever in the repo.** Source: task 209 notes (a); the repo's visibility is PUBLIC (`gh repo view`, 2026-12-07).
- **D10 — A reminder goes out at the chosen time in the account's time zone, only if the habit is not done that day.** Source: `spec.md (c) rule 10`.

Judged to need no special structure: the import merge of rule 11 (ordinary code once D2 holds),
streaks and a changed goal (rules 3, 6, 13; ordinary code inside the habit rules), measures with
two decimals (rule 5d; ordinary validation), categories and ordering (use cases 6, 13), and
availability beyond one web service and one database, which no line of the page asks for.

## Architecture Vision

```text
Browser page ──HTTP──▶ HTTP API ──▶ Habit rules ──▶ Store (Postgres)
 (later: iOS app)       │ account       ▲   ▲
                        │ resolved      │   └── Clock ("today" for an account)
                        ▼ once here     │
              Provider adapters    Reminder job (schedule on the host)
              (sign-in, payment events, email)
```

- **Browser page.** Shows state and sends actions. It holds no rule and never computes "today"
  from the browser's own date. After a failed save it returns the tile to its earlier state (D3).
- **HTTP API.** The only way in, for the page now and an iOS app later (D4). It resolves the
  account once per request, so every read and write is scoped to that account (D8).
- **Habit rules.** Days, due periods, streaks, the free limit, a lapsed payment and the import
  merge. They take "today" from the Clock and decide every write (D1, D2, D7).
- **Clock.** The one place the product reads time. It gives "today" for an account in that
  account's time zone. It can be moved only in local and test runs (D1).
- **Store.** Postgres is the system of record for accounts, habits, day records, categories,
  reminder settings, and whether an account has paid. It enforces one record per habit per day (D2).
- **Provider adapters.** Sign-in, payment events and email each reach their outside system here,
  so tests put a stand-in at this edge (D6).
- **Reminder job.** Runs on the host's schedule, asks the Habit rules which reminders are due and
  not done, and sends them through the email adapter (D10). It arrives at build step 8.

## External systems

- **A hosting service** — Render (AD-3). Runs the Next.js web service, and from build step 8 the reminder job; agents reach it through Render's MCP server.
- **A database** — Render Postgres (AD-3, AD-4), the Store. Its backup expiry is R2.
- **Google sign-in** — reached by the sign-in adapter from build step 2; the library is R3.
- **An email service** — reached by the email adapter for sign-in links (step 2) and reminders (step 8); the provider is R3.
- **A payment provider** — reached by the payment adapter from build step 4; its events update whether an account has paid (AD-7); the provider is R4.

## Significant Decisions

### AD-1 — The product lives in this public repo, and keys live only with the host

**Decision:** We will keep the product's code under `examples/habit_tracker/` in this repo. No key
is ever committed. Keys live in Render's secret settings, and locally in an untracked file.

**Why / Trade-off:** The manager has only ever run in this repo, and a folder can be moved out
later with its history. We accept that anyone can read the product's code, which is why D9 is a
driver and every builder must keep keys out of the repo.

**Status:** Accepted. The owner decided where the product lives in chat on 2026-12-05 (task 209
notes (a)); this pass records it and does not reopen it.

**Revisit when:** the product moves to a repo of its own, or a paying user's data or a business
secret would have to sit in code.

### AD-2 — One TypeScript web app, with every rule on the server behind an HTTP API

**Decision:** We will build the website as one TypeScript Next.js app that holds the pages and the
server. Every rule runs on the server, and the page reaches it only through HTTP endpoints that a
later iOS app can call in the same way. The scenarios of task 215 run with playwright-bdd, which
drives a browser from the scenario sentences.

**Why / Trade-off:** D4 needs a second client later without moving any rule, and D3 needs the
server to be the only judge of what is stored. One language for pages and server is what coding
agents know best, and Playwright is native to it. We accept that the iOS app is separate work later,
in whatever form fits then (R5), and that Next.js server actions are not used for rules, since a
phone app could not call them. The tracer will prove one check-in through this path; it will not
prove that the API suits a phone app.

**Status:** Accepted. The owner chose "TypeScript website now" on 2026-12-07, over one codebase
for web and phone (Expo) and a Python server.

**Revisit when:** work on the iOS app starts, or a slice needs offline check-ins.

### AD-3 — Render hosts the product, driven by agents through Render's MCP server

**Decision:** We will host the web service and Postgres on Render, and later the reminder job.
Agents deploy and check the result through Render's MCP server, with Render's API or command line
for any step the MCP server cannot do. The owner creates the account and the one key agents use.

**Why / Trade-off:** D5 asks whether an agent can deploy and check without the owner. Render and
Railway were judged equal on that test, and Render is known to the owner and the manager, with the
café's `DEPLOY.md` to learn from. Most of the café's seven deploy problems came from MLflow and the
guide, not from Render. We accept about 7 US dollars a month for the web service and 6 for Postgres
before any user pays, and that the MCP server leaves some steps to the owner (R1).

**Status:** Accepted. The owner, 2026-12-07: "We can try Render again, but using its MCP." He named
no preference between Render and Railway.

**Revisit when:** the tracer's first deploy needs the owner for a step R1 said an agent could do,
or task 204's study names a host with fewer manual steps.

### AD-4 — Postgres everywhere, and each test run starts a throwaway Postgres of its own

**Decision:** We will use Postgres as the Store in production. Each test run starts its own
Postgres server from the Postgres binaries installed where the tests run, version 13 or later, in
a temporary folder, and deletes it after, as the café's tests do. The tests do not use Docker.

**Why / Trade-off:** D6 needs a real database that starts empty, and D2 needs the same engine
locally as live, so a unique key that holds in a test also holds in production. We accept that
tests need Postgres on PATH wherever they run and do not run as root (R6), and that the tests do
not pin the major version the live database runs: they last passed on 14.18, and live is 18. We
give up Docker, which pins the version but must be running wherever a builder works; PGlite, which
runs one connection only; and SQLite, a different engine from production.

**Status:** Accepted. The owner chose Docker on 2026-12-07. On 2026-12-09 he changed it to the
throwaway Postgres, after tasks 210 and 217 ran their tests that way because Docker's daemon was
not running (owner, 2026-12-09).

**Revisit when:** a test passes locally and the same statement fails on the live database's
version; or the tests need a second service beside Postgres; or a host is chosen that takes only
containers; or builders run in a cloud session as root.

### AD-5 — The server decides "today" from one clock that never moves live

**Decision:** We will read time from one Clock on the server, which gives "today" for an account
in the account's time zone. The page takes "today" from the server. The Clock can be moved only
when a setting is on that the live product never has, so local and test runs can move a day forward
and the live product always reads real time.

**Why / Trade-off:** D1: every rule that names "today" must agree, and time handled late cost the
café tasks 144 and 200. We accept that the tracer's live run checks in and reloads but skips the
"next day" step, so the change of day is proven locally and not on the live server.

**Status:** Accepted. The owner chose "no, never live" on 2026-12-07, over a clock movable for test
accounts on the live product.

**Revisit when:** a bug about the change of day appears live that the local runs did not show.

### AD-6 — The database enforces one record per habit per day

**Decision:** We will put a unique key on habit and date in the Store. Every write of a day's
amount, whether a tap, a past day, the editor or an import, goes through one server operation that
creates the record or updates it.

**Why / Trade-off:** D2: without this, the check-in slice, the past-days slice and the import slice
could each guard against duplicates in their own way, and two tabs could still create two records.
A database key holds whatever code path writes. We accept one more constraint to carry through
every migration.

**Status:** Accepted. Chosen by Claude in this pass and accepted by the owner on 2026-12-07.

**Revisit when:** a use case needs more than one record for a habit on one day.

### AD-7 — One place resolves the account, and the server checks whether it has paid

**Decision:** We will resolve the account in one place at the HTTP API, and every stored row
belongs to an account. In the tracer that place returns one fixed user, whose time zone is
America/New_York; sign-in replaces it at build step 2. Whether an account has paid is stored in our database, changed only by the payment
provider's events, and checked by the Habit rules on each write the free limit or a lapsed payment
restricts.

**Why / Trade-off:** D7 and D8, and task 209 notes (f): sign-in and payment are later slices, and
the tracer must not block them. Without this, the tracer could store habits with no owner, and the
payment slice could check the limit in the page, which an iOS app would bypass. We accept a fixed
user in the tracer that must be removed, and a copy of the payment state that can lag the provider
until its event arrives. The tracer proves nothing about sign-in or payment.

**Status:** Accepted. Chosen by Claude in this pass and accepted by the owner on 2026-12-07.

**Revisit when:** the sign-in or the payment slice finds that the account or the payment state is
needed somewhere other than the HTTP API and the Habit rules.

### AD-8 — One dev and CI setup, stated here and run by GitHub on every push

**Decision:** The product is built and tested on Node 22 and on Postgres from installed binaries
(`initdb` and `pg_ctl` on PATH, version 13 or later, not as root; AD-4). The commands that must
pass are the lines of `verify.txt`, and nothing else lists them. GitHub Actions
(`.github/workflows/habit-tracker.yml`) runs those lines on every push and pull request that
touches the product, on Node 22 and Postgres 18, the version the live database runs. It holds no
secret and deploys nothing.

**Why / Trade-off:** A setup written in notes and checked by no machine drifts: AD-4 first named
Docker, which was not running where the builders work. The run on GitHub is the one place the
tests meet the live database's version; a builder's machine may run an older Postgres. We accept
that a red run blocks nothing by itself, and that a builder cannot see the run, since it may not
push: the owner's session or the owner reads it.

**Status:** Accepted (owner, 2026-12-10: "Dev setup section, and CI cool"). First run green on
2026-12-12, Postgres 18.7 and Node v22.23.5, 40 unit tests and 17 scenarios (task 227). That run
closes the version gap AD-4 names: the tests have now passed on 14.18, 16 and 18.7.

**Revisit when:** a test passes on a builder's machine and fails on GitHub, or the other way
round; or a second product or a paid plan makes the run cost money.

## Risks / Unknowns

- **R1 — Render's MCP server may not cover every step of the tracer's deploy, and keys can enter
  the agent's context.** Render's own pages, read 2026-12-07
  ([MCP server](https://render.com/docs/mcp-server), [pricing](https://render.com/pricing.md),
  [free plans](https://render.com/docs/free)), say:
  - The MCP server can create a web service, a Postgres database and a cron job, set a service's
    environment variables, trigger a deploy and read logs.
  - It cannot change scaling. Its tools include no deletion, and the page sends deletions to the
    dashboard or the REST API.
  - "Render does not guarantee that sensitive information will not be exposed", so a key the agent
    handles can enter its context.
  - A free Render Postgres expires 30 days after creation and has no backups, so the tracer's
    database needs a paid plan; the cheapest is 6 US dollars a month.

  Learned from the tracer's deploy on 2026-12-10 (task 220; owner, 2026-12-10):
  - The MCP server's direct create tools do not cover the tracer: they cannot set `rootDir`,
    `preDeployCommand`, `healthCheckPath`, `DATABASE_URL` taken from the database, or
    `databaseName`. Its Blueprint tools apply `web/render.yaml` whole, with every field, and no
    connection string passes through the agent. So a deploy goes through the Blueprint tools.
  - Render's plugin signs in through the owner's browser, so no key is made or handled.
  - A builder started by the manager has no MCP tool and may spend no money, so the first deploy
    is done by a session of the owner's own, and he approves the plan and its cost. `DEPLOY.md`
    lists the steps that needed him.

  Still unchecked: how a secret a later slice needs reaches Render's secret settings without
  passing through the agent.
  - **Why safe to defer:** AD-3 fixes the host, so no two tickets can pick different hosts. Only
    the tracer's deploy guide depends on the answer.
  - **Resolve before:** the tracer's first deploy (task 210, done line 6, the deploy guide).
  - **Learn by:** tracer evidence.
  - **Next evidence:** the tracer's deploy guide: which steps the MCP server did, and which reached the owner; task 204's study if it has run.

- **R2 — How long database backups keep a deleted account's data is not recorded.** The owner
  accepts the time Render's backups give on the database's plan, whatever it is, and wants the
  number written here (owner, 2026-12-10); a session of his own reads it from Render. Deleting an
  account is a later slice, so nothing is built for this now. Rule 9 hands this
  time to the architecture pass, and it depends on Render Postgres's backup plans. Render's
  pricing page (read 2026-12-07) gives a point-in-time recovery window of 3 days on a Hobby
  workspace and 7 days on Pro. Whether that recovery applies to the 6 dollar Postgres plan is not
  confirmed; the page lists it as a Postgres feature with no plan named.
  - **Why safe to defer:** the tracer holds one fixed user and no real person's data, and only one
    setting on the host decides the time, so tickets cannot disagree.
  - **Resolve before:** the sign-in slice (build step 2), the first that holds a real person's data.
  - **Learn by:** research, then a later human decision.
  - **Next evidence:** the backup retention Render offers on each Postgres plan; the owner picks the shortest acceptable one.

- **R3 — The sign-in library and the email service are chosen: Better Auth and Resend (owner,
  2026-12-10).** Better Auth keeps accounts in our own Postgres; its team has kept Auth.js since
  2025-09-22 for fixes and recommends Better Auth for new work. Resend's free plan gives 3,000
  emails a month and 100 a day (its pricing page, read 2026-12-10). Open: a sending domain of our
  own, needed before a stranger signs in by email. What stood before the choice:
  - **Why safe to defer:** AD-7 puts the account in one place, so only the sign-in slice chooses
    them, and the tracer does not sign anyone in.
  - **Resolve before:** the sign-in slice (build step 2).
  - **Learn by:** research, then ask the user.
  - **Next evidence:** a library that does Google sign-in and an email link in Next.js on Render; an email service whose sign-in links arrive.

- **R4 — The payment provider is Stripe, in test mode (owner, 2026-12-14).** What stood before: the
  provider is not chosen; the draft of task 208 recommended Stripe.
  - **Why safe to defer:** AD-7 fixes where the payment state lives and who checks it, so only the
    payment slice chooses the provider.
  - **Resolve before:** the payment slice (build step 4).
  - **Learn by:** ask the user.
  - **Next evidence:** Stripe's events for a lapsed and a cancelled subscription, in test mode.

- **R5 — The form of the iOS app is open, and so are the App Store's payment rules for it.**
  - **Why safe to defer:** version 1 is a website only, and AD-2 keeps every rule behind the HTTP
    API, so the app's form does not change any website slice.
  - **Resolve before:** work on the iOS app starts.
  - **Learn by:** research, then a later human decision.
  - **Next evidence:** the App Store's current rules for subscriptions sold outside the app; whether a wrapped website is accepted.

- **R6 — Postgres may be missing, or the user may be root, where a builder runs.** AD-4's tests
  need `initdb` and `pg_ctl` of Postgres 13 or later on PATH, and both refuse to run as root.
  - **Why safe to defer:** builders so far run on the owner's Mac, where Postgres is installed and
    the user is not root, and the tracer needs nothing else.
  - **Resolve before:** the first builder run in a cloud session.
  - **Learn by:** tracer evidence.
  - **Next evidence:** whether the test command passes in a cloud builder session; the café needed
    a `postgres` user there.

- **R7 — The cost of the reminder job on Render is not checked.** Rule 10 now gives whole hours
  and one reminder per habit (owner, 2026-12-07, finding F1), so the job runs once an hour.
  - **Why safe to defer:** only the reminder slice builds the job, and the vision already places it
    on the host's schedule behind the Habit rules.
  - **Resolve before:** the reminder slice (build step 8).
  - **Learn by:** research.
  - **Next evidence:** Render's price for a cron job that runs 24 times a day.

- **R8 — The live tracer is open to anyone with its address, and its test writes to the production
  database.** The tracer has a fixed user and no sign-in, so anyone with the address can write
  check-ins, and each live run of the test adds check-ins to the production database. The owner
  accepted this until the sign-in slice on 2026-12-07.
  - **Why safe to defer:** the tracer holds only the fixed user's test check-ins and no real
    person's data, and AD-7 puts the account in one place, so the sign-in slice closes this by
    changing that place alone.
  - **Resolve before:** the sign-in slice (build step 2).
  - **Learn by:** tracer evidence.
  - **Next evidence:** a test of the sign-in slice showing that a request with no signed-in account writes nothing, and a decision on where the live test's check-ins go after that.

- **R9 — No tool is chosen for changing the database's tables, nor when it runs on deploy.**
  - **Why safe to defer:** the tracer is the first slice that creates tables, so it makes the one
    choice, and every later slice follows it. No other slice runs before or beside it.
  - **Resolve before:** the tracer (task 210).
  - **Learn by:** tracer evidence.
  - **Next evidence:** the tracer's builder report naming the tool and the step of the deploy that runs it, and the first deploy creating the tables.

- **R10 — A problem on the live website is seen in Render's logs, and nowhere else, until
  strangers are invited at build step 4 (owner, 2026-12-10).** The sign-in slice writes the first
  log lines (task 224); task 232 makes logging proper before step 4. What stood before:
  Render's logs are enough until the sign-in slice.
  - **Why safe to defer:** until sign-in, the only user is the owner, who sees a problem on the
    page and can read Render's logs, which the MCP server also reads.
  - **Resolve before:** the sign-in slice (build step 2).
  - **Learn by:** later human decision.
  - **Next evidence:** whether a problem met in the sign-in slice's live run could be found from Render's logs alone.
