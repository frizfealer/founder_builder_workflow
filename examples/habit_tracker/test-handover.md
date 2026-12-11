# Habit tracker: handover to the test builder

What a builder writing the step code of the scenarios in `features/` needs from the product, so that it need not read
the product's source (`web/`). The scenarios say what must be true; this page says how to start the product, put it in
the state a Given names, and reach each built feature. Every later slice adds its feature's section.

## Starting the product and checking it is up

Needs Node 22 and Postgres 13 or later, whose binaries `initdb` and `pg_ctl` are on PATH. An older Postgres fails at
the migration, which needs `gen_random_uuid()`, built in from 13. The live database is Postgres 18 (`web/render.yaml`),
so Homebrew's `postgresql@18` is the closest; the product's own tests last passed on Postgres 14.18. Docker is not
needed.

1. Once, in `examples/habit_tracker/web/`: `npm ci`.
2. Start it, from the same folder: `npm run start:local`. The port is `PORT`, or 3000: `PORT=3100 npm run start:local`.
   It builds the product first, which takes from a few seconds to a few minutes by machine and cache, and only then
   prints `The habit tracker is up at http://localhost:3000 ...`. Wait for that line.
3. Check it is up: `GET /api/health` answers 200 with `{"ok":true}`. It answers 503 while the server cannot reach its
   database, and nothing at all before the server listens.
4. Stop it with Ctrl-C, or SIGINT or SIGTERM to the command.

It builds into `web/.next`, so run one local start or one run of the product's own tests at a time on a checkout.

**The live product** is at the address the owner gives (`DEPLOY.md`, step 5). It answers `GET /api/health` the same way.
Its database is the real one, its clock cannot be moved, it has no test switch and no stand-in, and it acts for no one
who is not signed in. A test cannot sign in there, since Google and the inboxes are real, so on the live product a
scenario can only be a visitor who is not signed in (see "Sign-in").

## A fresh database

Every `npm run start:local` makes a new, empty database on a Postgres server of its own, holding the fixed user and its
one habit with no check-in, and no one who has signed in. Its stand-ins have sent no email, and Google confirms no
account. Stopping the command throws the server and the database away. So a fresh database is a
fresh start: stop the product and start it again. There is no way to empty the database of a running product.

## Moving the clock

The product reads time from one clock (architecture notes, AD-5). Under `npm run start:local` the clock can be moved;
on the live product it cannot, and both requests below answer 404.

- `PUT /api/test/clock` with the body `{"now": "2026-03-02T23:30:00+09:00"}` moves the clock to that instant, and it
  stays there, with no time passing, until moved again. The instant must give its offset or `Z`; without one the
  answer is 400. The answer is 200 with `{"now": "<the instant, in UTC>"}`.
- `GET /api/test/clock` answers `{"now": "<the instant the clock reads, in UTC>"}`.
- Until the first move, the clock reads real time.
- "Today" is the day it is at that instant in the account's time zone: midnight there starts a new day. To move a day
  forward, put the clock at an instant 24 hours later. A page already open does not change its day by itself: reload it.
  A tap on a page whose day has ended saves nothing; the page then shows the new today and the status message
  `A new day has begun, so the check-in was not saved. The page now shows today.`
- The same clock decides when a sign-in link and a sign-in end (see "Sign-in"): a link sent at 10:00 by the clock no
  longer works once the clock is moved to 10:16.

## The fixed user

Under `npm run start:local`, a request from someone who is not signed in acts for one fixed user, from the start and
until a test turns that off (see "Sign-in", "A visitor who is not signed in"). This is how the tracer's scenarios ran
before sign-in, with the fixed user as their "signed-in user". A request from someone who is signed in always acts for
their own account. The live product has no fixed user.

- **Time zone:** America/New_York after a fresh start. It can be changed on the page (below) or by
  `PUT /api/account` with `{"timeZone": "Asia/Tokyo"}`, which answers 200, or 400 for a name that is not a time zone.
  Time zones are IANA names: the time zone of Tokyo is `Asia/Tokyo`, of New York `America/New_York`.
- **Habits:** one, named "Read", tracked as yes or no. No habit can be added yet.
- **Email address:** none. The page shows no "Signed in as" line and no "Sign out" button for it.

## Sign-in (use case 7; section (b), row "Account"; rule 1)

A visitor signs in with Google or with a link sent by email. Under `npm run start:local`, Google and the email service
are stand-ins inside the product, which a test drives through the requests below; they answer 404 on the live product.

**The sign-in screen.** The page at `/` shows it to a visitor who is not signed in, with no habit and no list "Today's
habits":

- the heading "Sign in", and the text "Sign in to the habit tracker with Google, or with a link sent to your email
  address.";
- the button "Sign in with Google";
- the field labelled "Email address", and the button "Email me a sign-in link";
- a status line (role `status`), empty until one of these messages:
  - `A sign-in link is on its way to ana@example.com. Open it to sign in.` once a link was sent;
  - `That sign-in link has expired or has already been used. Ask for a new one below.` when a visitor opened a link
    that no longer works;
  - `Google did not sign you in. Please try again.` when Google did not confirm an account;
  - `The sign-in link could not be sent. Please check the address and try again.` and
    `Sign-in with Google could not start. Please try again.` when the product could not do either.

**The signed-in screen** is the page of "Check-in for today" below, with, above its heading, the line
`Signed in as ana@example.com` and the button "Sign out". A click on "Sign out" ends the sign-in and shows the sign-in
screen.

**A visitor who is not signed in.** `PUT /api/test/fixed-user` with `{"on": false}` turns off acting for the fixed
user, until `{"on": true}`; it answers 200 with `{"on": <the value sent>}`, 400 for any other body. With it off, a
browser that has not signed in (a new Playwright browser context has no cookies) sees the sign-in screen, and
`GET /api/today`, `PUT /api/account` and `PUT /api/habits/...` answer 401 with `{"error": "sign in first"}` and change
nothing, as on the live product. A fresh start has it on.

**Signing in with Google.** `PUT /api/test/google` with `{"account": {"email": "ana@example.com", "name": "Ana"}}`
makes the stand-in confirm that Google account at every sign-in with Google from then on; `{"account": null}`, as after a
fresh start, makes it answer that the visitor did not sign in. It answers 200 with `{"account": <the value sent>}`, 400
for any other body. Then a click on "Sign in with Google" takes the browser to the stand-in, which shows nothing and
sends it straight back to `/`, signed in, or, when it confirms no account, to the sign-in screen with the Google message
above. The address Google confirms counts as verified.

**Signing in with a link sent by email.** Fill "Email address" and click "Email me a sign-in link". The stand-in for
the email service delivers every email the product sends; nothing leaves the machine. Open the link in the email (go to
it in the browser): it signs the browser in and shows `/`. A link that no longer works shows the sign-in screen with the
link message above.

**Reading the emails sent.** `GET /api/test/emails` answers
`{"emails": [{"to": "ana@example.com", "subject": "Your sign-in link for the habit tracker", "text": "..."}]}`, every
email sent since the start, oldest first. A sign-in email's text holds its link on a line of its own; it is the only
text in it starting with `http`, and it starts with the product's address followed by `/api/auth/magic-link/verify?`.

**What sign-in does,** as decisions.md section (b) says:

- A link signs in once: opened a second time, even by the same browser after signing out, it does not sign in.
- A link stops working 15 minutes after it was sent, by the product's clock: move the clock (above) between asking for
  it and opening it. It still works at 14 minutes 59 seconds.
- A sign-in lasts 30 days from the last visit, by the product's clock. A visit is any request of the page to the HTTP
  API, such as opening or reloading `/`. Move the clock past 30 days after the last visit and reload: the sign-in
  screen shows.
- The same email address through Google and through a link is one account, with the same habits and time zone. Case
  does not matter: `Ana@Example.com` is `ana@example.com`.
- A new account starts with one habit, "Read", tracked as yes or no, not done on any day, as the fixed user's: no habit
  can be added yet.

**The browser's time zone.** A new account takes its time zone from the browser, at the first request after sign-up:
the page sends the browser's IANA time zone with each request, in the header `Time-Zone`. Set the browser's time zone
with Playwright's `timezoneId`, as `browser.newContext({ timezoneId: 'Asia/Tokyo' })` or
`test.use({ timezoneId: 'Asia/Tokyo' })`, before the visitor signs up. A request with no such header, or an unknown
name in it, makes the account's time zone `UTC`. The account's time zone shows in the field "Time zone" and in
`GET /api/today`, and the user changes it as "The fixed user" says.

**How often.** Better Auth refuses, with 429, more than 5 requests for a link a minute, more than 5 opened links a
minute, and more than 3 starts of a Google sign-in in 10 seconds, counted by the product's clock and shared by every
browser on the machine. A fresh product starts with none counted. A scenario needing more moves the clock on a minute.

**Through the HTTP API,** for a Given that need not go through the page: the browser's cookies are the sign-in, so a
request made with the browser context's own request object (Playwright's `page.request` or `context.request`) acts for
the signed-in user; a request with no cookies acts as a visitor who is not signed in. A `POST` to `/api/auth/...` must
carry an `Origin` header with the product's address, as a browser's does.


## Check-in for today (use case 2; rules 1 and 5)

**What must be true first:** the product is up; the clock is at the moment the scenario names, moved there before the
page is opened or with a reload after; the account's time zone is the one the scenario names; and "Read" is done or not
done today as the scenario's Given says. A fresh start has no check-in, so "Read is done today" needs a tap first.

**Where it is reached:** the page at `/`.

- Its heading is today's date, as `Monday 2 March 2026`.
- The list "Today's habits" holds, for each habit, a button named by the habit's name ("Read"). The button is pressed
  (`aria-pressed="true"`) when the habit is done today, and the text "Done today" or "Not done today" is beside it.
- A tap is a click on that button. The page shows the new state only once the server has stored it; the button is
  disabled until the answer comes.
- The list "Read, the last 7 days" holds one item per day, oldest first, ending today, each as
  `Monday 2 March 2026: done` or `Monday 2 March 2026: not done`. It is where a scenario's "done on" a given day is
  seen.
- The time zone is changed with the field labelled "Time zone", a list of IANA names, and the button "Save time zone".
  The page then shows today in the new time zone.
- When a save fails, the page keeps the state it showed and a status message says
  `The check-in was not saved. Please try again.`, or the same for the time zone, for 5 seconds from the last failure.
- To make check-ins fail, for rule 12's "a check-in cannot be saved just now": `PUT /api/test/failing-check-ins` with
  `{"on": true}`. Until `{"on": false}`, every check-in answers 503 and stores nothing; the time zone still saves. It
  answers 200 with `{"on": <the value sent>}`, 400 for any other body, and 404 on the live product, like the clock.
  A fresh start has it off.

The same through the HTTP API, for a Given that need not go through the page:

- `GET /api/today` answers
  `{"email": "ana@example.com", "today": "2026-03-02", "timeZone": "Asia/Tokyo", "habits": [{"id": "<id>", "name": "Read", "days": [{"date": "2026-02-24", "done": false}, ..., {"date": "2026-03-02", "done": true}]}]}`,
  the last 7 days, oldest first, ending today. `email` is the signed-in user's address, and `null` for the fixed user.
- Every request here answers 401 with `{"error": "sign in first"}`, and changes nothing, when no one is signed in and
  the product does not act for the fixed user (see "Sign-in").
- `PUT /api/habits/<id>/days/<today, YYYY-MM-DD>` with `{"done": true}` or `{"done": false}` marks the habit done or not
  done today, and answers 200 with the same body as `GET /api/today`. `{"done": true}` on a day already done keeps it
  done. A day other than today answers 422: past days come with a later slice.

**Not built in this slice:** past days, any habit but "Read", and habits tracked by count or measure, so the two-tab
scenario of a count habit cannot run yet.

## Rules for a test run

1. **Check health first.** Before the first step, once `npm run start:local` has printed that the product is up,
   `GET /api/health` must answer 200. If it does not, stop and report the product as down, not as failing scenarios. A
   run that cannot read that line polls `GET /api/health` for up to 5 minutes before calling the product down.
2. **Keep screenshots and traces.** Every failed scenario keeps its screenshot and its trace, where the reviewer and the
   owner can read them.
3. **Clean up after a failed run.** Stop the product even when the run fails, so its database is thrown away. Then no
   `postgres -D /tmp/habit-pg-...` process and no `/tmp/habit-pg-*` folder may remain; if one does, stop that server
   with `pg_ctl --pgdata /tmp/habit-pg-.../data --mode immediate stop` and delete the folder.

**A test builder never edits product code**, which is everything under `web/`. When the product does not do what this page or a scenario says, leave the
scenario failing, change neither the product nor the sentence, and report it with its screenshot; the fix goes to a
product builder.
