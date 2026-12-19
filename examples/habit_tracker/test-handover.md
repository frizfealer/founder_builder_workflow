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
2. Start it, from the same folder, by one of two commands. The port is `PORT`, or 3000: `PORT=3100 npm run start:local`.
   Both print `The habit tracker is up at http://localhost:3000 ...` once it is up. Wait for that line.
   - `npm run start:local` builds the product and then starts it. The build takes from a few seconds to a few minutes
     by machine and cache.
   - `npm run start:local:built` starts the build that `npm run build` made, without building. Build first, once,
     with `npm run build` in the same folder. With no build there, it exits at once with a message that ends
     ``run `npm run build` there first``.
3. Check it is up: `GET /api/health` answers 200 with `{"ok":true}`. It answers 503 while the server cannot reach its
   database, and nothing at all before the server listens.
4. Stop it with Ctrl-C, or SIGINT or SIGTERM to the command.

Each start, by either command, has a fresh database of its own and every test switch on, and everything this page says
of `npm run start:local` holds for `npm run start:local:built` too. The build holds nothing of a database or of one
start, so many starts can run from one build, at once or one after another, each on its own port.

**A test run builds once and starts many times:** `npm run build` once, before the first scenario, and then
`npm run start:local:built` for each scenario that needs a fresh product. A build replaces `web/.next`, which every
running start reads, so never build while a product from this checkout is running: not `npm run build`, not
`npm run start:local`, and not the product's own tests, which build too. A change to `web/` shows only after a new
build.

**The live product** is at the address the owner gives (`DEPLOY.md`, step 5). It answers `GET /api/health` the same way.
Its database is the real one, its clock cannot be moved, it has no test switch and no stand-in, and it acts for no one
who is not signed in. A test cannot sign in there, since Google and the inboxes are real, so on the live product a
scenario can only be a visitor who is not signed in (see "Sign-in").

## A fresh database

Every `npm run start:local` and every `npm run start:local:built` makes a new, empty database on a Postgres server of its own, holding the fixed user and its
one habit with no check-in, and no one who has signed in. Its stand-ins have sent no email, Google confirms no
account, Stripe accepts no payment, and every test switch is as a fresh start has it. Stopping the command throws the server and the database away. So a fresh database is a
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
- **Habits:** one after a fresh start, named "Read", green with the book, tracked as yes or no. More are created as
  "Creating habits and the main screen" says.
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

**The signed-in screen** is the main screen of "Check-in for today" and "Creating habits and the main screen" below,
with, at its foot below the list, the line `Signed in as ana@example.com` and the button "Sign out". A click on
"Sign out" ends the sign-in and shows the sign-in screen.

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

**What sign-in does,** as spec.md section (b) says:

- A link signs in once: opened a second time, even by the same browser after signing out, it does not sign in.
- A link stops working 15 minutes after it was sent, by the product's clock: move the clock (above) between asking for
  it and opening it. It still works at 14 minutes 59 seconds.
- A sign-in lasts 30 days from the last visit, by the product's clock. A visit is any request of the page to the HTTP
  API, such as opening or reloading `/`. Move the clock past 30 days after the last visit and reload: the sign-in
  screen shows.
- The same email address through Google and through a link is one account, with the same habits and time zone. Case
  does not matter: `Ana@Example.com` is `ana@example.com`.
- A new account starts with no habit, as on the live product, and is invited to create one (see "Creating habits and
  the main screen").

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

**Where it is reached:** the page at `/`, the main screen; "Creating habits and the main screen" below gives all of it.

- Its heading (level 1) is today's date, as `Monday 2 March`, with no year, as version A of the prototype shows it.
- The list "Today's habits" holds, for each habit, a round button named by the habit's name ("Read"). The button is
  pressed (`aria-pressed="true"`) and filled with the habit's colour when the habit is done today. In the habit's list
  item is also the text "Done today" or "Not done today", for screen readers only (below).
- A tap is a click on that button. The page shows the new state only once the server has stored it; the button is
  disabled until the answer comes. A done habit stays in its place in the list.
- The list "Read, the last 7 days", in the habit's list item and for screen readers only, holds one item per day,
  oldest first, ending today, each as `Monday 2 March 2026: done` or `Monday 2 March 2026: not done`. It is where a
  scenario's "done on" a given day is read.
- **For screen readers only** means that the text is in the page and in its accessibility tree, found by role, name
  and text as any other, but drawn in a box of one pixel that hides it from the eye (spec.md, "Build step 3, slice
  1", answer 4: what version A does not show is not seen). Playwright's `toBeVisible()` passes on it, since its box is
  not empty. Nothing a user clicks or fills is hidden this way.
- The time zone is changed, at the foot of the page, with the field labelled "Time zone", a list of IANA names, and
  the button "Save time zone". The page then shows today in the new time zone.
- When a save fails, the page keeps the state it showed and a status message says
  `The check-in was not saved. Please try again.`, or the same for the time zone, for 5 seconds from the last failure.
- To make check-ins fail, for rule 12's "a check-in cannot be saved just now": `PUT /api/test/failing-check-ins` with
  `{"on": true}`. Until `{"on": false}`, every check-in answers 503 and stores nothing; the time zone still saves. It
  answers 200 with `{"on": <the value sent>}`, 400 for any other body, and 404 on the live product, like the clock.
  A fresh start has it off.

The same through the HTTP API, for a Given that need not go through the page:

- `GET /api/today` answers
  `{"email": "ana@example.com", "today": "2026-03-02", "timeZone": "Asia/Tokyo", "habits": [{"id": "<id>", "name": "Read", "colour": "green", "icon": "book", "tracking": {"mode": "yes-or-no"}, "days": [{"date": "2026-02-24", "done": false}, ..., {"date": "2026-03-02", "done": true}], "weeks": [{"start": "2025-12-08", "done": 0}, ..., {"start": "2026-03-02", "done": 1}], "streak": {"current": 1, "best": 1}, "categories": ["study"], "readOnly": false}], "categories": [{"name": "fitness", "readyMade": true}, ..., {"name": "evening", "readyMade": true}], "readOnlyWarning": false}`,
  the habits in the order of the list of today's habits; for each, the last 7 days, oldest first, ending today, the
  13 weeks of its bars (see "Creating habits and the main screen"), its streaks (see "Streaks"), and the categories
  it is in; and every category the user can choose (both in "Categories"). `email` is the signed-in user's address,
  and `null` for the fixed user.
- Every request here answers 401 with `{"error": "sign in first"}`, and changes nothing, when no one is signed in and
  the product does not act for the fixed user (see "Sign-in").
- `PUT /api/habits/<id>/days/<today, YYYY-MM-DD>` with `{"done": true}` or `{"done": false}` marks the habit done or not
  done today, and answers 200 with the same body as `GET /api/today`. `{"done": true}` on a day already done keeps it
  done. The same request marks or clears any day from one year before today to today, and answers 422 for a day older
  than that or after today: see "The history view and past days".
- The page's own tap sends `{"done": true or false, "forToday": true}`: with `"forToday": true` the day must still be today, and
  a day that is no longer today, as from a page left open past midnight, answers 409 with
  `{"error": "that day is no longer today"}` and stores nothing.

This section is about a habit tracked as yes or no. What a tap does to a count or a measure, and how its amounts are
read and stored, is in "Tracking by count and by measure".

## Creating habits and the main screen (use cases 1 and 3; spec.md, "Build step 3, slice 1")

**What must be true first:** the product is up, and the user is signed in (or, under `npm run start:local`, is the
fixed user).

**What a new account starts with.** A new account starts with no habit, under `npm run start:local` as on the live
product. A Given that names a habit creates it (below). An account is made at the user's first request after signing
up (opening `/` once signed in, or `GET /api/today`). There is no test switch for what a new account starts with:
`PUT /api/test/read-for-new-accounts` answers 404.

**The main screen,** the page at `/` for someone signed in, from top to bottom:

- the link (role `link`) "History", at the top right, which opens the history view (see "The history view and past
  days"), and beside it the links "Archived habits" (see "Editing, archiving, deleting and ordering habits") and
  "Settings" (see "The free limit, the offer to pay and Settings");
- the heading (level 1), today's date, as `Thursday 5 March`;
- when the account has a habit that is not archived: the text `2 of 3 done today` (how many habits are done today, of
  how many), and the button "New habit";
- when it has none that is not archived, instead of that line and of the list: an invitation, a region named by its
  heading (level 2) "Start your first habit", with the text "Create a habit with a name, a colour and an icon, then tap
  its circle here on each day you do it." and the button "New habit". There is then no list "Today's habits". One
  button "New habit" is on the page at a time;
- when a habit is in a category, the group "Filter by category", which chooses the habits the list shows (see
  "Categories");
- the list "Today's habits" (role `list`), one item (role `listitem`) per habit that is not archived, in the list's
  order: the habit created last comes first, checking a habit in or undoing it moves no habit, and the user moves
  habits as "Editing, archiving, deleting and ordering habits" says. Each item holds:
  - the round button named exactly by the habit's name, pressed when done today (see "Check-in for today"). Two
    habits of the same name have two items whose buttons have the same name; they are told apart by their place;
  - the habit's icon, an image (role `img`) named by the icon's label, as "Book" (the table below), or by the emoji
    itself, as "🏃";
  - the habit's name as text;
  - under the name, the line of its current and best streak, as `4 days in a row, best run 5` (see "Streaks");
  - for screen readers only: "Done today" or "Not done today", and the list "<name>, the last 7 days";
  - the week bars, an image (role `img`) named `Days done in each of the last 13 weeks, oldest first: ` followed by
    13 numbers, as `0, 0, 1, 3, 7, 5, 2, 0, 0, 4, 6, 7, 2`. A week starts on Monday (rule 2), the last is the week of
    today, and each number is how many of its days are done, up to today. A bar's height is that number of 7;
  - under the bars, drawn for the eye and hidden from screen readers (`aria-hidden`), the date of the first week's
    Monday at the left, as `8 Dec`, and `this week` at the right (spec.md, "Build step 3, slice 1", point 7);
  - at its left, the handle (role `button`) named `Move Read`, and at its right the button `Edit Read`, seen as "Edit"
    (see "Editing, archiving, deleting and ordering habits");
- the note "Each bar is one week of the last 13, from Monday: the taller, the more days done.", when there is a habit
  that is not archived;
- the status line (role `status`);
- at the foot, "Signed in as" with "Sign out" (see "Sign-in"), and the field "Time zone" with "Save time zone".

**A habit's colour** is seen as its round button's border, and as the button's fill when the habit is done today. A
scenario reads it as the button's computed `border-color`:

| Colour, as a scenario names it and the HTTP API writes it | `border-color` |
|---|---|
| green | `rgb(76, 138, 90)` |
| blue | `rgb(79, 91, 166)` |
| teal | `rgb(44, 120, 150)` |
| yellow | `rgb(176, 111, 36)` |
| red | `rgb(169, 71, 58)` |
| purple | `rgb(134, 73, 127)` |

**A habit's icon** is one of twelve of our own or one emoji:

| As a scenario names it | Label, the image's name on the page and the radio button's in the form | The HTTP API's name |
|---|---|---|
| the icon of a book | Book | `book` |
| the icon of a shoe | Shoe | `shoe` |
| the icon of a glass of water | Glass of water | `glass` |
| the icon of a bed | Bed | `bed` |
| the icon of a dumbbell | Dumbbell | `dumbbell` |
| the icon of an apple | Apple | `apple` |
| the icon of a pen | Pen | `pen` |
| the icon of a music note | Music note | `music` |
| the icon of a leaf | Leaf | `leaf` |
| the icon of a sun | Sun | `sun` |
| the icon of a heart | Heart | `heart` |
| the icon of a pill | Pill | `pill` |
| an emoji, such as 🏃 | the emoji itself | the emoji itself |

**Creating a habit through the page.** Click the button "New habit". A dialog (role `dialog`) named "New habit" opens,
holding:

- the field labelled "Name", empty;
- the group "Tracking", with "Yes or no" checked (see "Tracking by count and by measure");
- the group "Colour": six radio buttons named Green, Blue, Teal, Yellow, Red and Purple, with Green checked;
- the group "Icon": twelve radio buttons named by the labels above, with Book checked, and the field labelled
  "Or an emoji". An emoji typed there is the icon in place of the checked one, and no radio button is then checked;
  emptied, it gives back Book;
- the group "Categories", the field "New category" and the button "Add" (see "Categories");
- the buttons "Create" and "Cancel".

Fill "Name", check a colour and an icon, and click "Create". Once the server has created the habit, the dialog closes
and the list shows the habit first. When the server refuses it, the dialog stays open and an alert (role `alert`) in it
says why: `The habit was not created: a name is required.`, `The habit was not created: a name has up to 50
characters.`, or, when the server cannot be reached, `The habit was not created. Please try again.` The page itself
limits nothing: it sends the name as typed, so a name of 51 characters reaches the server, which refuses it. "Cancel"
or the Escape key closes the dialog and creates nothing. With three active habits already, "Create" closes the dialog,
creates nothing and opens the offer to pay (see "The free limit, the offer to pay and Settings"), so this dialog closing
does not alone show that the habit was created.

**Creating a habit through the HTTP API,** for a Given, acting for the signed-in user as in "Through the HTTP API":
`POST /api/habits` with `{"name": "Read", "colour": "green", "icon": "book"}`, the colour and the icon by the HTTP
API's names above, or `"icon": "🏃"`. All three are required. It answers 201 with the same body as `GET /api/today`,
the new habit first. It answers 400, creating nothing, with `{"error": "a name is required"}` for a missing or empty
name or one of spaces only, `{"error": "a name has up to 50 characters"}` for a longer one (spaces at either end do
not count), and an error naming the choices for a colour or an icon not offered; 402, creating nothing, when the
account has three active habits or more (see "The free limit, the offer to pay and Settings"); and 401 with no one
signed in. A name
counts its characters as Unicode code points: `"😀"` is one. Two habits may have the same name. To give a user the
habits "Walk" and "Stretch", in that order, create "Stretch" first, then "Walk".

## The history view and past days (use cases 3 and 4; rule 4; spec.md, "Build step 3, slice 2")

**What must be true first:** the product is up; the user is signed in (or, under `npm run start:local`, is the fixed
user); the clock is at the scenario's today, moved there before the page is opened or with a reload after; and the
habits and the days done are as the Givens say, made through the HTTP API below. A past day is marked through the HTTP
API with the clock at today: there is no need to move the clock to that day.

A Given that moves today far on, such as "the day has become Tuesday 29 February 2028" from Thursday 5 March 2026, must
keep the sign-in alive: a sign-in ends 30 days after the last visit by the product's clock (see "Sign-in"). Move the
clock on less than 30 days at a time, with a visit (`GET /api/today` with the browser's cookies) after each move.

**Opening it and leaving it.** On the main screen, click the link (role `link`) "History", at the top right above the
date. The history view opens as a page of its own at `/history`; going to `/history` opens it too. Its link "Today",
at its top right, leads back to the main screen at `/`. A visitor who is not signed in sees the sign-in screen at
`/history` too. The view is shown once its heading "History" and its first habit's row are there.

**What it shows,** from top to bottom, in the look of `prototype/version-b.png`:

- the heading (level 1) "History", and beside it the days shown, as `6 December 2025 to 5 March 2026`; on the page that
  ends today it goes on with how many habits are done today, as `6 December 2025 to 5 March 2026, 1 of 2 done today`;
- the link "Today";
- the buttons "Earlier 90 days" and "Later 90 days" (below);
- the sheet, whose dates across the top are drawn for the eye and hidden from screen readers (`aria-hidden`): the word
  "Today" over today's column, a month's short name where each month starts and over the first day shown, the first
  name and each January's with its year (`Dec 2025`, `Jan 2026`, `Feb`, `Mar`), and the day of the month over each
  Monday (`8`, `15`, ...);
- under the dates, a bar for each day shown of how many habits were done that day: an image (role `img`) named
  `Habits done each day, oldest first: ` followed by one number per day shown, as `0, 2, 1, ..., 1`;
- one row per habit, every habit the account has that is not archived, in the order of the list of today's habits. A row is a group (role
  `group`) named exactly by the habit's name. It holds the habit's name, one button per day shown, oldest first, and
  the habit's share of the days shown that are done, rounded to a whole percent: seen as `62%`, read by a screen reader
  as `62% of these days done`. Two habits of the same name have two rows of the same name, told apart by their place;
- the key "A stroke is a day done, a dot a day not done. The shaded column is today. Tap a day to mark it done, and tap
  it again to clear it.";
- the status line (role `status`), empty until a message below.

With no habit, there is no sheet: instead of it, the text `No habit yet. Create one on the main screen, under “Today”.`

**A day's button** is named `<habit>, <weekday> <day> <month> <year>`, as `Read, Monday 2 March 2026`, and is pressed
(`aria-pressed="true"`) when the habit is done that day, not pressed (`"false"`) when it is not. Its tooltip (`title`)
is the full date, as `Monday 2 March 2026`. It is seen as a stroke in the habit's colour when done and a small grey dot
when not; today's column is shaded, and today not done is a small ring in the habit's colour. A day before the habit was
created is a day not done, like any other.

**Reading a day as done or not done.** In the habit's row, the day's button is pressed or not:
`page.getByRole('group', { name: 'Read', exact: true }).getByRole('button', { name: 'Read, Monday 2 March 2026', exact: true, pressed: true })`
has a count of 1 when "Read" is done on Monday 2 March 2026, and `pressed: false` when it is not. Each day shown has
exactly one button in each habit's row, so "the history view shows the 90 days ending today for Read" is 90 buttons in
the row "Read", the first named `Read, Saturday 6 December 2025` and the last `Read, Thursday 5 March 2026` when today
is Thursday 5 March 2026. A day not shown has no button.

**Which days it shows, and stepping.** It opens on the 90 days ending today. "Earlier 90 days" shows the 90 days before
the first day shown, and "Later 90 days" the 90 after the last day shown, up to today. So the pages end today, 90, 180,
270 and 360 days before it, and the earliest page starts on one year before today and is shorter. With today Thursday
5 March 2026 the pages are:

| Page | First day | Last day | Days |
|---|---|---|---|
| The one it opens on | Saturday 6 December 2025 | Thursday 5 March 2026 (today) | 90 |
| 1 step back | Sunday 7 September 2025 | Friday 5 December 2025 | 90 |
| 2 steps back | Monday 9 June 2025 | Saturday 6 September 2025 | 90 |
| 3 steps back | Tuesday 11 March 2025 | Sunday 8 June 2025 | 90 |
| 4 steps back, the earliest | Wednesday 5 March 2025 | Monday 10 March 2025 | 6 |

One year before today is the same date a year earlier; when today is 29 February, it is 28 February of the year before.
No day older than that and no day after today is ever shown. "Earlier 90 days" is disabled on the earliest page,
"Later 90 days" on the page that ends today, and both while a step or a tap waits for the server's answer. To step back
until a day is shown: click "Earlier 90 days", wait for the line beside the heading to change, and repeat until the
day's button is there. On the earliest page, the button of the day before one year before today is not there and
"Earlier 90 days" is disabled. A reload opens the page that ends today again.

**Marking or clearing a past day through the page,** for a habit tracked as yes or no (a count's or a measure's day opens
the amount editor; see "Tracking by count and by measure"). Click the day's button in the habit's row: a day not done
becomes done, and a done day is cleared (rule 5b), for any day shown, today included. The page shows the new state only once
the server has stored it: every day's button is disabled until the answer comes, and the page then shows the same days
as they are stored. So a click has been answered when the buttons are enabled again and either the day's button has
flipped or the status line has a message. When the save fails, the page keeps what it showed and the status line says
`The day was not saved. Please try again.` for 5 seconds; the switch of "Check-in for today" that makes check-ins fail
(`PUT /api/test/failing-check-ins`) makes these saves fail too. When the server refuses the day because it can no
longer be changed, as on a page left open past midnight on the earliest page, the status line says
`That day can no longer be changed. The page now shows the days that can.` and the page shows the days as they are.
The page has no button for a day older than one year before today or after today, so trying to mark one through the
page is finding no button for it; through the HTTP API the try is refused (below).

**Through the HTTP API,** acting for the signed-in user as in "Through the HTTP API" of "Sign-in":

- `GET /api/history` answers the page that ends today:
  `{"today": "2026-03-05", "first": "2025-12-06", "last": "2026-03-05", "earlier": "2025-12-05", "later": null, "habits": [{"id": "<id>", "name": "Read", "colour": "green", "icon": "book", "tracking": {"mode": "yes-or-no"}, "days": [{"date": "2025-12-06", "done": false}, ..., {"date": "2026-03-05", "done": true}]}]}`.
  `today` is the account's today; `first` and `last` the days shown; each habit's `days` every day shown, oldest first;
  `earlier` and `later` the `end` to send for the page before and the page after, or `null` when there is none.
  `GET /api/history?end=2025-12-05` answers the page that ends on that day. An `end` after today gives the page that ends
  today, and an `end` before one year before today the page of that oldest day alone. An `end` that is not a day written
  `YYYY-MM-DD` answers 400, and no one signed in 401.
- `PUT /api/habits/<id>/days/<YYYY-MM-DD>` with `{"done": true}` marks the habit done on that day, and `{"done": false}`
  clears it, for any day from one year before today to today, days before the habit was created included. Today is the
  account's, by the product's clock, whatever the request sends. It answers 200 with the same body as `GET /api/today`.
  `{"done": true}` on a day already done keeps it done; `{"done": false}` on a day not done changes nothing.
- A day older than one year before today, or after today, answers 422 with
  `{"error": "only a day from one year before today to today can be changed"}` and stores nothing. With today Thursday
  5 March 2026, Wednesday 5 March 2025 can be changed and Tuesday 4 March 2025 answers 422; with today Tuesday 29
  February 2028, Sunday 28 February 2027 can be changed and Saturday 27 February 2027 answers 422; Friday 6 March 2026
  answers 422 on Thursday 5 March 2026.
- It answers 404 for a habit the account does not have, 401 with no one signed in, and 503, storing nothing, while
  check-ins are made to fail.

## Streaks (use case 5; rules 3 and 13; spec.md, "Build step 3, slice 3")

**What must be true first:** the product is up; the user is signed in (or, under `npm run start:local`, is the fixed
user); the clock is at the scenario's today, moved there before the page is opened or with a reload after; and the
days done are as the Givens say, marked through the HTTP API as in "The history view and past days". A day not named
done is not done: a new habit has no day done.

**What the product counts.** Every habit is due every day in this step. A streak is a run of done days in a row,
counted by the server from the days stored, with today the account's by the product's clock:

- the **current streak** is the run that ends today or yesterday. A day not yet done today does not break it, and a day
  not done before today does: with today not done and yesterday not done, it is 0;
- the **best streak** is the longest run among all the days stored, never less than the current streak; a run older
  than the 13 week bars or the history view's page counts too;
- a done day counts whatever day the habit was created;
- a day marked or cleared, today or a past day, changes both at once: the answer to the change already carries them.

With today Thursday 5 March 2026, the days of the scenarios give:

| Days done | Current | Best |
|---|---|---|
| Monday 2, Tuesday 3, Wednesday 4 March and today | 4 | 4 |
| Monday 2, Tuesday 3 and Wednesday 4 March, not today | 3 | 3 |
| Sunday 1, Monday 2 and Tuesday 3 March, not Wednesday 4 March or today | 0 | 3 |
| Monday 9 to Friday 13 February, then none until Wednesday 4 March, and today | 2 | 5 |
| Monday 2 and Wednesday 4 March, not Tuesday 3 March or today | 1 | 1 |
| the same, once Tuesday 3 March is marked | 3 | 3 |

**Where the page shows them:** on the main screen only, nowhere else (spec.md, "Build step 3, slice 3", point 1). In
each habit's list item (see "Creating habits and the main screen"), the line under the habit's name gives both, side
by side, in version A's words:

- a current streak of 1 or more: `4 days in a row, best run 5`, and `1 day in a row, best run 1` for 1;
- a current streak of 0: the eye sees `Not kept yesterday, best run 3`, where 3 is the best streak. The 0 is in the
  line for screen readers only, so the line's text, as a screen reader reads it and as its `textContent` is, is
  `Not kept yesterday: 0 days in a row, best run 3`.

So the line's text always holds `<current> day(s) in a row, best run <best>`, and one regular expression reads both
numbers whatever the current streak:
`item.getByText(/(\d+) days? in a row, best run (\d+)$/)` finds the line in the habit's list item `item`, and its
`textContent()` matched against the same expression gives the current streak as the first number and the best as the
second. Playwright's `toHaveText` reads `textContent` too. Do not read `innerText`: it breaks the line where the text for
screen readers only starts.

**Through the HTTP API:** each habit of `GET /api/today`, and of the answer to `POST /api/habits` and to
`PUT /api/habits/<id>/days/<YYYY-MM-DD>`, carries `"streak": {"current": 4, "best": 5}`, the same two numbers the line
shows. `GET /api/history` does not carry them.

**Not built yet:** streaks of a habit due on chosen days, per week or per month (feature 8).

## Editing, archiving, deleting and ordering habits (use case 6; rules 5c and 14; spec.md, "Build step 3, slice 4")

**What must be true first:** the product is up; the user is signed in (or, under `npm run start:local`, is the fixed
user); and the habits, their days and which of them are archived are as the Givens say, made through the HTTP API
below. An archived habit is made by creating it, marking its days, and then archiving it: an archived habit's days
cannot be marked.

**What the product does,** as spec.md says:

- **Editing** changes a habit's name, colour and icon, by the same rules as creating one (see "Creating habits and the
  main screen"). The habit keeps its place in the list and its days. The mode a habit is tracked in cannot be changed,
  and neither the form nor the HTTP API offers to; the daily goal, the unit and the "on tap" setting of a count or a
  measure can (see "Tracking by count and by measure"). "Still a yes-or-no habit" is seen as its round button, which a
  tap presses and a second tap releases (see "Check-in for today").
- **Archiving** takes a habit out of the list of today's habits, out of the history view and out of `GET /api/today`
  and `GET /api/history`, into the list of archived habits. Its days are kept. An archived habit cannot be checked in,
  have a past day marked, or be edited until it is restored.
- **Restoring** puts it back in the list of today's habits and the history view, with every day it had, in the place it
  had in the list: between the same habits as before it was archived. A habit created while it was archived still comes
  first.
- **Deleting** is done from the list of archived habits only, after a confirmation, and has no undo. The habit and all
  its days are removed; it is in no list, cannot be restored, and its id answers 404 from then on. A habit that is not
  archived cannot be deleted: the server refuses it whatever the request holds, and the page offers no way to.
- **Ordering:** the user drags a habit by its handle to the place they want in the list of today's habits, or moves it
  one place at a time with the arrow keys. The order is kept on the server, so it is the same on every page opened
  after, in the history view too.

**Editing a habit through the page.** On the main screen, click the button `Edit Read` (seen as "Edit") in the habit's
list item. A dialog (role `dialog`) named "Edit habit" opens, holding what the dialog "New habit" holds (see "Creating a
habit through the page") filled with the habit's choices: the field "Name" with its name, its colour's radio button
checked, and its icon's radio button checked, or, for an emoji, the emoji in "Or an emoji" and no icon checked. It holds
no choice of the mode the habit is tracked in, and, for a count or a measure, its other settings (see "Tracking by count
and by measure"). Its buttons are "Add" (of "New category"; see "Categories"), "Archive", "Cancel" and "Save". Change
what the scenario names and click "Save": once the server has saved it, the dialog closes and the list shows the habit with its new name and
colour, in the same place. When the server refuses it, the dialog stays open and an alert (role `alert`) in it says
why: `The habit was not saved: a name is required.`, `The habit was not saved: a name has up to 50 characters.`, or
`The habit was not saved. Please try again.` "Cancel" or the Escape key closes the dialog and changes nothing.

**Archiving a habit through the page.** Open its dialog "Edit habit" as above and click "Archive". Once the server has
archived it, the dialog closes and the habit is no longer in the list of today's habits. When it fails, the alert says
`The habit was not archived. Please try again.` and the habit stays.

**The list of archived habits.** On the main screen, click the link (role `link`) "Archived habits", beside "History".
It opens as a page of its own at `/archived`; going to `/archived` opens it too, and a visitor who is not signed in sees
the sign-in screen there. From top to bottom it shows:

- the link "Today", at the top right, which leads back to the main screen at `/`;
- the heading (level 1) "Archived habits";
- the list (role `list`) "Archived habits", one item (role `listitem`) per archived habit, in the order they had in the
  list of today's habits. Each item holds the habit's icon, an image named as on the main screen; its name as text; and
  the buttons `Restore Stretch` and `Delete Stretch`, seen as "Restore" and "Delete". With no archived habit there is no
  list, and instead the text `No archived habit. A habit is archived from its “Edit” on the main screen.`;
- the status line (role `status`), empty until a message below.

The page is shown once its heading and either the list or that text are there. "Stretch is in the list of archived
habits" is one item of the list "Archived habits" holding the text "Stretch" exactly, as
`page.getByRole('list', { name: 'Archived habits', exact: true }).getByRole('listitem').filter({ has: page.getByText('Stretch', { exact: true }) })`
having a count of 1, or the button `Restore Stretch` being there; "not in the list" is a count of 0, which holds too when
the page shows the text for no archived habit. Two archived habits of the same name are told apart by their place.

**Restoring through the page.** In the list of archived habits, click `Restore Stretch`. A dialog (role `dialog`) named
`Restore Stretch?` opens, with the buttons "Cancel", which has the focus, and "Restore". Click "Restore": once the server
has restored it, the dialog closes and the habit is gone from the list. "Cancel", or the Escape key, closes the dialog and
restores nothing. With three active habits already, "Restore" restores nothing and opens the offer to pay (see "The free
limit, the offer to pay and Settings").

**Deleting through the page.** In the list of archived habits, click `Delete Stretch`. A dialog (role `dialog`) named
`Delete Stretch and all its days? This cannot be undone.` opens, with the buttons "Cancel", which has the focus, and
"Delete". "The user confirms" is a click on "Delete" in that dialog: once the server has deleted the habit, the dialog
closes and the habit is gone from the list. "The user does not confirm" is a click on "Cancel", or the Escape key: the
dialog closes and nothing is deleted. While the server has not answered, the buttons of the list and the dialog's
"Delete" are disabled. When a restore or a delete fails, the dialog closes, the list stays as it was, and the status
line says `Stretch was not restored. Please try again.` or `Stretch was not deleted. Please try again.` for 5 seconds.
"The user cannot delete Read", for a habit that is not archived: "Read" has no item and no button `Delete Read` in the
list of archived habits, and the main screen and its dialog "Edit habit" have no button to delete; through the HTTP API
the try is refused with 409 (below).

**Ordering through the page.** Each item of the list of today's habits has at its left a handle, a button named
`Move Read`, seen as six dots, described to screen readers by `Drag a habit by its handle, or press the up or down
arrow key on the handle, to move it in the list.`

- **A drag** is made with the mouse on the handle: press it, move the pointer to the place wanted, and release it. While
  the button is held, the list shows the habit at the place the pointer is over, lifted by a shadow; on release the new
  order is shown at once and sent to the server at once. The place is decided by the pointer's height alone: above the
  middle of a row is before it, below is after it. So "drag Water to the top" is to press Water's handle and release
  the pointer above the middle of the first row:
  `await page.getByRole('button', { name: 'Move Water', exact: true }).dragTo(firstItem, { targetPosition: { x: 30, y: 2 } })`,
  where `firstItem` is the first item of the list as "Creating habits and the main screen" finds the items. To drag to
  the bottom, release below the middle of the last row. Playwright's `page.mouse` (`move` to the handle's centre,
  `down`, `move` to the place, `up`) does the same. A press that is released where it started moves nothing.
- **The keyboard:** focus the handle (`focus()`, or Tab to it) and press ArrowUp or ArrowDown to move the habit one
  place up or down, sent to the server at once. The handle keeps the focus. ArrowUp on the first habit and ArrowDown on
  the last do nothing.
- **When it is stored.** While the server has not answered a move, every round button of the list is disabled and every
  handle is marked disabled (`aria-disabled="true"`, which Playwright's `toBeEnabled()` reads as disabled), and a drag or
  a key on a handle does nothing. So before the next move, wait until a handle is enabled again; a move has then been
  stored, or has failed. When it fails, the list goes back to the order the page showed before the move and the status
  line says `The order was not saved. Please try again.` for 5 seconds.
- "When the user opens the habit tracker again" is a new tab or a reload: the list shows the order the server holds.

**Through the HTTP API,** acting for the signed-in user as in "Through the HTTP API" of "Sign-in". The `<id>` is the
habit's `id` from `GET /api/today`, or, for an archived habit, from `GET /api/habits/archived`. Each answers 401 with
`{"error": "sign in first"}`, and changes nothing, when no one is signed in.

- `GET /api/habits/archived` answers the list of archived habits, in the order they had in the list of today's habits:
  `{"habits": [{"id": "<id>", "name": "Stretch", "colour": "green", "icon": "book"}]}`, and `{"habits": []}` when there
  is none.
- `PUT /api/habits/<id>` with `{"name": "Read a book", "colour": "blue", "icon": "book"}` edits the habit, all three
  required, by the names and the rules of `POST /api/habits`. It answers 200 with the same body as `GET /api/today`.
  It answers 400, changing nothing, with the errors of `POST /api/habits` for a name, colour or icon refused, and with
  `{"error": "only a habit's name, colour and icon can be changed"}` for a body naming anything else, or asking a
  yes-or-no habit for another mode, as `"tracking": "count"`; 404 with `{"error": "no such habit"}` for a habit the
  account does not have; and 409 with `{"error": "the habit is archived: restore it first"}` for an archived habit.
- `POST /api/habits/<id>/archive`, with no body, archives the habit and answers 200 with the same body as
  `GET /api/today`, now without it. Archiving an archived habit changes nothing and answers the same.
- `POST /api/habits/<id>/restore`, with no body, restores the habit and answers 200 with the same body as
  `GET /api/habits/archived`, now without it. Restoring a habit that is not archived changes nothing and answers the
  same. It answers 402, restoring nothing, when the account has three active habits or more (see "The free limit, the
  offer to pay and Settings").
- `DELETE /api/habits/<id>` deletes an archived habit with all its days, for good, and answers 200 with the same body as
  `GET /api/habits/archived`, now without it. For a habit that is not archived it answers 409 with
  `{"error": "only an archived habit can be deleted"}` and deletes nothing, whatever the request holds.
- `PUT /api/habits/order` with `{"habitIds": ["<id of Water>", "<id of Read>", "<id of Walk>"]}` puts the list of
  today's habits in that order and answers 200 with the same body as `GET /api/today`, in the new order. The ids must be
  those of every habit in the list, archived habits left out, each once; otherwise, as when a habit was created or
  archived since the list was read, it answers 409 with `{"error": "the list of habits has changed: reload it"}` and
  changes nothing. A body without a list of strings answers 400.
- Archive, restore and delete answer 404 with `{"error": "no such habit"}` for a habit the account does not have, or no
  longer has: so a deleted habit's restore answers 404, which is "it cannot be restored".
- A check-in or a past day of an archived habit, `PUT /api/habits/<id>/days/<YYYY-MM-DD>`, answers 409 with
  `{"error": "the habit is archived: restore it first"}` and stores nothing.

**Not built yet:** downloading a file of the user's history, which is build step 7, so the last Then of "An archived
habit is deleted after a confirmation, with its check-ins" cannot run yet: through the HTTP API, a deleted habit's
days are gone with it, and the product's own tests read the database to show it. Rule 14's reminders arrive at build
step 8.

## Categories (use case 13; spec.md, "Build step 3, slice 5")

**What must be true first:** the product is up; the user is signed in (or, under `npm run start:local`, is the fixed
user); and the habits and the categories they are in are as the Givens say, made through the HTTP API below.

**What the product does,** as spec.md says:

- **The ready-made list** has twelve categories, in this order: fitness, art, study, health, social, finances, work,
  nutrition, other, morning, day, evening. A scenario names each as the page shows it and the HTTP API writes it, in
  lower case, as `study`. Each has an icon of our own; a category the user creates has the icon of a tag. Icons are
  drawn for the eye only (`aria-hidden`): a category is always named by its name, never by its icon.
- **A category the user creates** has a name of 1 to 30 characters, spaces at either end not counted, and counted as
  Unicode code points (`"😀"` is one). A name the user already has, or one of the twelve, in any case, picks that
  category instead of making a second: "LANGUAGES" picks "Languages", and "Study" picks "study". It keeps the case it
  was first created with. It belongs to that account only: another account is never offered it, cannot put a habit in
  it, and may create its own of the same name. It cannot be renamed or deleted in version 1.
- **A habit** is in any number of categories, none to begin with, ready-made and the user's own together. An archived
  habit keeps its categories; restored, it is back in them.
- **Choosing a category** in the row above the list of today's habits shows only the habits in it; choosing "All"
  shows every habit that is not archived again. The history view is never narrowed by it.

**The habit's categories in its form.** The dialogs "New habit" and "Edit habit" (see "Creating a habit through the
page" and "Editing a habit through the page") hold, under the group "Icon" and above the alert:

- the group (role `group`) "Categories": one checkbox (role `checkbox`) per category the user can choose, named exactly
  by the category's name: the twelve ready-made ones in the order above, then the user's own in the order of their
  names, case aside. Any number may be checked. In "New habit" none is checked; in "Edit habit" the habit's own are;
- the field (role `textbox`) labelled "New category", and beside it the button "Add".

**Creating a category through the page.** Open either dialog, type the name in "New category" and click "Add" (or press
Enter in the field, which adds and does not send the dialog). While the server has not answered, every button of the
dialog but "Cancel" is disabled, and Enter adds nothing; so too while "Create", "Save" or "Archive" waits for it.
Once it has created the category, or picked the one the name means, the field is emptied and the category's checkbox
is in the group "Categories" and checked. The category exists from then on, whether the dialog is then saved or
cancelled; only "Create" or "Save" puts the habit in it. When the server refuses it, the field keeps the name and the
dialog's alert (role `alert`) says `The category was not added: a category's name is required.`, `The category was not
added: a category's name has up to 30 characters.`, or `The category was not added. Please try again.` The page
limits nothing: a name of 31 characters reaches the server, which refuses it. The alert is emptied when "Add", "Create"
or "Save" is clicked again.

**Putting a habit in categories through the page.** On the main screen, click `Edit Read` (seen as "Edit"), check the
categories wanted in the group "Categories" and uncheck the others, and click "Save" (see "Editing a habit through the
page"): once the server has saved them, the dialog closes. "Save" sends the name, colour and icon first, then the
categories. When the first fails, the alert says `The habit was not saved. Please try again.` and nothing is saved.
When the second fails, the list shows the new name, colour and icon, the dialog stays open, the alert says `The name,
colour and icon were saved, but the categories were not. Please try again.`, or, for a count or a measure, `The habit was
saved, but its categories were not. Please try again.`, and saving again sends both. A new habit is put in categories by
checking them in "New habit" before "Create". "The user chooses a category for Read" is opening the dialog "Edit habit" of "Read": the first twelve checkboxes of its group "Categories" are the
ready-made list.

**Reading a habit's categories.** The list of today's habits does not show a habit's categories. On the page, they are
the checked checkboxes of the group "Categories" in the habit's dialog "Edit habit" (close it with "Cancel" after);
through the HTTP API, the habit's `categories` in `GET /api/today`, below. "Read is in both categories" is both names
checked there, or both in that list.

**Choosing a category through the page.** When at least one habit that is not archived is in a category, the main screen
has, between the line `2 of 3 done today` and the list "Today's habits", the group (role `group`) "Filter by category",
whose name is for screen readers only. It holds one radio button (role `radio`) named "All", then one per category
some habit of the list is in, named exactly by the category's name, in the order of the form's group "Categories", each
drawn with its icon. A category no habit of the list is in has no radio button. With no category in use there is no
such group. "All" is checked each time the page is opened or reloaded. Check a category's radio button (`check()`, or a
click on it): the list "Today's habits" then holds only the habits in that category, at once, with no request to the
server; check "All" to see every habit again. While a category is chosen:

- the line `2 of 3 done today` still counts every habit of the list, not only those shown;
- a habit dragged or moved by the keyboard moves among the habits shown, and keeps its place among the others;
- when no habit of the list is left in the category chosen, as after its last one was archived, or after the user
  creates a habit, "All" is checked again, and stays checked when a habit goes back into that category;
- the history view, opened by its link, shows every habit that is not archived.

**Through the HTTP API,** acting for the signed-in user as in "Through the HTTP API" of "Sign-in". A category is named by
its name, in any case. Each answers 401 with `{"error": "sign in first"}`, and changes nothing, when no one is signed in.

- `GET /api/today` gives, beside `habits`, `"categories"`: every category the user can choose, in the form's order, as
  `[{"name": "fitness", "readyMade": true}, ..., {"name": "evening", "readyMade": true}, {"name": "Languages",
  "readyMade": false}]`; and each habit's `"categories"`, the names of the categories it is in, in that order, as
  `["evening", "Languages"]`, or `[]`.
- `GET /api/today?category=Languages` answers the same, with only the habits in that category in `habits`, in the
  list's order; `[]` for a category no habit of the list is in; 404 with `{"error": "no such category"}` for a name the
  user has no category of.
- `POST /api/categories` with `{"name": "Languages"}` creates the category and answers 201 with
  `{"category": {"name": "Languages", "readyMade": false}, "categories": [<as GET /api/today gives them>]}`. For a name
  the user already has, or one of the twelve, in any case, it creates nothing and answers 200 with that category, as
  `{"category": {"name": "study", "readyMade": true}, ...}`. It answers 400, creating nothing, with
  `{"error": "a category's name is required"}` for a missing or empty name or one of spaces only, and
  `{"error": "a category's name has up to 30 characters"}` for a longer one.
- `PUT /api/habits/<id>/categories` with `{"categories": ["Languages", "evening"]}` puts the habit in exactly those
  categories, and takes it out of any other; `{"categories": []}` takes it out of all. A category named twice, in any
  case, counts once. It answers 200 with the same body as `GET /api/today`. It answers 400, changing nothing, with
  `{"error": "no such category: Cooking"}` for a name the user has no category of (a category of another account's
  included), and with `{"error": "categories is a list of category names"}` for a body without a list of strings; 404
  with `{"error": "no such habit"}` for a habit the account does not have; and 409 with
  `{"error": "the habit is archived: restore it first"}` for an archived habit.
- `POST /api/habits` takes `"categories"` too, as `{"name": "Read", "colour": "green", "icon": "book", "categories":
  ["study"]}`, which may be left out. A name the user has no category of answers 400 with `{"error": "no such
  category: Cooking"}` and creates no habit.
- `PUT /api/habits/<id>` does not take `"categories"`: it changes the name, colour and icon only, and answers 400 with
  `{"error": "only a habit's name, colour and icon can be changed"}` to a body naming them.

So a Given "the user has created the category Languages" is `POST /api/categories` with `{"name": "Languages"}`, and
"only Read is in the category Languages" is `PUT /api/habits/<id of Read>/categories` with
`{"categories": ["Languages"]}`.

## The free limit, the offer to pay and Settings (use case 7; rules 8 and 8a; spec.md, "Build step 4", point 1)

**What must be true first:** the product is up; the user is signed in (or, under `npm run start:local`, is the fixed
user, whose "Read" counts as one active habit); and the habits are as the Givens say, made through the HTTP API below.
This section says what a user on the free version meets, as every user is who has not paid (see "Paying for the full
version").

**What the product does,** as spec.md says:

- **The limit.** An account has at most three active habits. A fourth, created or restored, is refused by the server,
  which stores nothing. Archived habits do not count, however many there are.
- **The offer to pay** opens on the page when the server has refused a habit for that reason, with the two prices, a
  button to the payment page for each, and a button to close it without paying.
- **The choice of three.** When the refused habit was one to restore, closing the offer opens a list of the active
  habits and that habit. The three the user chooses are active and the others archived, in one step. Every habit keeps
  its days and its place. Leaving the list changes nothing.
- **An account with more than three active habits,** as after a payment that ended, keeps them all, three of them working
  (see "Lapsed and cancelled payments"), and is refused a further one.

**Giving a user the habits a Given names,** through the HTTP API: a habit can be archived only once it is created, and
created only while fewer than three are active. So create and archive the archived habits first, one after the other
(marking its days before archiving a habit that "has check-ins"), then create the active ones, the last named first. "Two
active habits and five archived habits" is five times `POST /api/habits` then `POST /api/habits/<id>/archive`, then two
`POST /api/habits`.

**Reaching the offer by creating a habit.** With three active habits, on the main screen, click "New habit", fill the
dialog "New habit" as in "Creating a habit through the page", and click "Create". The dialog closes and the offer opens
over the main screen. The habit is not created, and what was typed is not kept. A name refused for itself, such as an
empty one, shows its alert in the dialog instead, and no offer.

**Reaching the offer by restoring a habit.** With three active habits, at `/archived`, click `Restore Stretch`, then
"Restore" in the dialog `Restore Stretch?` (see "Restoring through the page"). That dialog closes and the offer opens.
The habit stays in the list of archived habits.

**The offer** is a dialog (role `dialog`) named "The full version", at the foot of the screen on a phone and in its middle
on a wider one. It holds:

- the heading (level 2) "The full version";
- the text `The free version allows 3 active habits. The full version has no such limit. Archived habits do not count.`;
- the list (role `list`) "Prices of the full version", of two items (role `listitem`): `3 US dollars a month` and
  `20 US dollars a year`. No other price is in the dialog, and no word of a lifetime price;
- the buttons "Pay monthly" and "Pay yearly", which lead to the payment page ("Paying for the full version" says how);
- an alert (role `alert`), empty until the payment page could not be opened;
- the button "Not now".

"The user does not pay" is a click on "Not now", or the Escape key: the dialog closes. After a creation nothing more
opens. After a restore the list to choose from opens, once the page has asked the server for the active habits; if that
fails, the status line says `Stretch was not restored. Please try again.` While the offer is closed, its text and prices
are not in the page at all.

**The list to choose from** is a dialog (role `dialog`) named "Choose which 3 habits stay active". It holds:

- the heading (level 2) of that name, and the text `The others are archived. Every habit keeps its days.`;
- the list (role `list`) "Habits to choose from", one item (role `listitem`) per habit: the active habits in the order of
  the list of today's habits, then the habit being restored. Each item holds a checkbox (role `checkbox`) named exactly
  by the habit's name. None is checked when the list opens;
- the text `0 of 3 chosen`, which counts the checkboxes checked;
- an alert (role `alert`), empty until a message below;
- the buttons "Cancel" and "Keep these 3". "Keep these 3" is disabled unless exactly three checkboxes are checked.

"The user chooses Read, Walk and Stretch" is `check()` on those three checkboxes and a click on "Keep these 3". Once the
server has stored the choice, the dialog closes, and the list of archived habits behind it holds the habit left out and
no longer the one restored. The main screen then shows the three chosen, each in the place it had in the list. "Cancel"
or the Escape key closes the dialog and changes nothing: the three active habits stay, and the habit to restore stays
archived. While the server has not answered, the checkboxes and "Keep these 3" are disabled. When the choice cannot be
saved, the dialog stays open and the alert says `Your choice was not saved. Please try again.` When the habits have
changed since the list was shown, as after one was created in another tab, nothing is changed, the dialog closes and the
status line of the page says `Your habits have changed since the list was shown, so nothing was changed. Please restore
the habit again.` for 5 seconds.

**Settings.** On the main screen, click the link (role `link`) "Settings", beside "Archived habits". It opens as a page of
its own at `/settings`; going to `/settings` opens it too, and a visitor who is not signed in sees the sign-in screen
there. It is shown once its heading is there. From top to bottom it shows:

- the link "Today", at the top right, which leads back to the main screen at `/`;
- the heading (level 1) "Settings";
- the region (role `region`) "Full version", named by its heading (level 2), holding the same text, the same list "Prices
  of the full version", the same buttons "Pay monthly" and "Pay yearly" and the same alert as the offer. Once the user
  has paid it holds another text, without prices, and the button "Manage payment" ("Paying for the full version" and
  "Lapsed and cancelled payments" say which).

The time zone and "Sign out" are not here but at the foot of the main screen.

**Where a price is shown.** A price is written `<number> US dollars a <month or year>`. The offer and Settings are the
only places with one: the main screen, the history view and the list of archived habits have none, as long as the offer
is closed.

**Through the HTTP API,** acting for the signed-in user as in "Through the HTTP API" of "Sign-in":

- `POST /api/habits`, for a habit that would be a fourth active one, and `POST /api/habits/<id>/restore`, for an archived
  habit that would be, answer 402 with `{"error": "the free version allows 3 active habits"}` and store nothing. No
  other refusal answers 402. A name, colour or icon that is refused answers 400 first. Of two such requests sent at once
  with two active habits, one is done and the other answers 402.
- "The user has three active habits" is three habits in `GET /api/today`; the archived ones are in
  `GET /api/habits/archived`.
- `PUT /api/habits/active` with `{"chosen": ["<id of Read>", "<id of Walk>", "<id of Stretch>"], "others":
  ["<id of Water>"]}` makes the three chosen active and archives the others, all or nothing. The two lists together must
  name every active habit; they may name archived ones too. It answers 200 with the same body as
  `GET /api/habits/archived`, after the change. It answers 400, changing nothing, with `{"error": "choose 3 habits"}` for
  a number of chosen habits other than three, with `{"error": "each habit is named once"}` for a habit named twice, and
  with an error giving the form for a body without the two lists; 409, changing nothing, with
  `{"error": "the list of habits has changed: reload it"}` when an active habit is named in neither list, or a habit
  named is not the account's; and 401 with no one signed in.
- "Water and Stretch keep their check-ins": an active habit's days are in `GET /api/today` and `GET /api/history`. An
  archived habit's days are in no answer; archive one of the three active habits and restore it to read them.

## Paying for the full version (use case 7; rule 8a; spec.md, "Build step 4", point 2)

**What must be true first:** the product is up and the user is signed in (or, under `npm run start:local`, is the fixed
user). Under `npm run start:local`, Stripe is a stand-in inside the product: no card is asked for, no money moves and
nothing leaves the machine. Its addresses answer 404 on the live product.

**Making the payment provider accept payments.** On a fresh start the stand-in accepts no payment.
`PUT /api/test/stripe` with `{"accepts": true}` makes it accept every payment, by any user, from then on;
`{"accepts": false}` makes it refuse them again. It answers 200, or 400 for any other body. It needs no sign-in.
`"closing": "failed"` or `"closing": "refused"` beside `"accepts"` makes it fail or refuse to close a payment page, until
the next such request without it: a user who has opened one page then cannot open another.

**Reaching the payment page.** In the offer, or in the region "Full version" of the settings, click the button "Pay
monthly" for the price of 3 US dollars a month, or "Pay yearly" for 20 US dollars a year. The browser leaves the habit
tracker for the payment page. From the click on, both buttons are disabled; they can be clicked again when the browser's
"Back" shows the page again. When the payment page cannot be opened, the page stays, the buttons can be clicked again at
once, and the alert beside them says `The payment page was not opened. Please try again.`, or why it was refused.

**The payment page** is the stand-in's, at `/api/test/stripe/pay/<an id>`. It holds:

- the heading (level 1) "Payment page";
- the price chosen and no other: `3 US dollars a month` or `20 US dollars a year`, a text of its own in the line
  `Full version: 3 US dollars a month`;
- the button "Pay";
- an alert (role `alert`), empty until a payment is refused;
- the link "Back to the habit tracker", which leads to the settings without paying.

**One page at a time.** Opening a payment page closes the one the same user opened before, so of all the pages a user has
opened only the last can be paid, and it only once. A page closed holds the text `This payment page has expired.` in place
of the button "Pay", and a page paid `This payment page has been paid.` A user who has left a page without paying can
always open another.

It is not the page a user meets live, which is Stripe's own, with Stripe's controls.

**Paying.** "The user pays at the monthly price on the payment page" is the click on "Pay monthly", then, on the payment
page, on "Pay". When the stand-in accepts, it reports the payment to the product first, as Stripe does with a signed
event, and then sends the browser to `/settings`, so by then the user has the full version. When it does not accept, the
payment page is shown again with the alert `The payment was refused.`, and the user stays on the free version.

**The full version on the page.** The region "Full version" of the settings then holds the text `You have the full
version: you can have any number of active habits.` and the button "Manage payment" (see "Lapsed and cancelled
payments"), and no price. A fourth habit, and any further one,
is created or restored on the page like one of the first three, and no offer opens.

**The payment being confirmed.** Live, the user can be back before Stripe's event is. `PUT /api/test/stripe` with
`{"accepts": true, "sendsEvents": false}` makes the stand-in accept payments and hold their events back;
`{"accepts": true}` sends those held, before it answers, and every later one at once. A user who has paid and come back
meanwhile:

- sees in the region "Full version" of the settings, with no price and no button, the status (role `status`) `Your
  payment is being confirmed. This page shows the full version as soon as it is. There is no need to pay again.` The page
  asks the server every 2 seconds, so it shows the full version within a few seconds of the event, with no reload;
- has the free limit still, but meets no offer. "Create" for a fourth habit leaves the dialog "New habit" open with the
  alert `The habit was not created: your payment is being confirmed, so try again in a moment.`; restoring one shows the
  status line `Stretch was not restored: your payment is being confirmed, so try again in a moment.`

A user who has paid but not come back, say in another tab, is still offered to pay until the event arrives. A click on
"Pay monthly" or "Pay yearly" then opens no page, and from then on the user meets what the two points above say:

- in the settings the region "Full version" changes by itself, with no reload, to the status of the first point; the
  prices, the buttons and their alert go away;
- in the offer, which stays open with its prices, the alert beside the buttons says `The payment page was not opened:
  your payment is being confirmed, so there is no need to pay again.`

A page opened before the event arrived still offers to pay after it, too. The same click then opens no page either: the
settings change to the text of the full version, and the offer's alert says `The payment page was not opened: you have the
full version already.`

**Through the HTTP API,** acting for the signed-in user as in "Through the HTTP API" of "Sign-in":

- "The user has the full version", as a Given, is four requests: `PUT /api/test/stripe` with `{"accepts": true}`;
  `POST /api/payment` with `{"period": "month"}` or `{"period": "year"}`, which answers 201 with
  `{"paymentPage": "<address>"}`; `POST` to that address, with no body, which pays and answers 303, or, for a client that follows redirects as
  Playwright's does, 200 from the settings; and `GET /api/payment`, to see that it worked.
- `GET /api/payment` answers `{"version": "<version>", "fullUntil": null, "stillCharged": false}`, the version one of
  `free`; `confirming` while the payment is being confirmed; or `full`. The other two are told in "Lapsed and cancelled
  payments". A Then that says the user has the full version can read it here, or on the settings.
- `POST /api/payment` answers 409, starting nothing, when the user has the full version or a payment being confirmed, or
  has paid and not come back yet, or cancelled while a charge was still being tried (see "Lapsed and cancelled
  payments"); 400 for any other body; and 503 when the payment page could not be opened, or the one
  opened before it not closed.
- Both answer 401 with no one signed in.

The payment is made by the product's clock: move the clock before paying when a scenario says on which day the user paid.

## Lapsed and cancelled payments (use case 7; rules 7 and 8; spec.md, "Build step 4", points 3 and 4)

**What must be true first:** the product is up; the user is signed in (or, under `npm run start:local`, is the fixed
user, whose "Read" counts as an active habit and is older than any created after it); and that user has paid and has the
habits the Givens name, made as below.

**What the product does,** as spec.md says:

- **A lapsed payment** ends the full version at once, when Stripe has stopped trying the card. A charge that failed and is
  still being tried ends nothing. A **cancelled subscription** keeps the full version until the end of the period already
  paid, by the product's clock, and then ends it, with no further event.
- **Read-only habits.** A user on the free version with more than three active habits keeps three working. The others stay
  in the list of today's habits and in the history view, with all their days, and can be moved in the list and archived.
  A check-in, a past day and an edit of one are refused. Nothing is deleted or archived.
- **Which three work.** Until the user has chosen, the three oldest. A habit's age is the order it was created in, whatever
  its place in the list, and whether or not it was archived and restored since. Once the user has chosen, the three chosen.
  When one that works is archived, the oldest read-only habit starts to work at once.
- **The warning** is on the main screen each time it is opened, until the user has chosen, has paid, or has no read-only
  habit left. A choice made is kept; another choice is refused until the user has paid again. When that later payment
  ends too, the warning comes back and the user chooses anew.
- **Paying again** makes every habit work and takes the warning away.
- **An account that never paid** and had more than three active habits before the limit existed is treated the same. A test
  cannot reach that state through the page or the HTTP API.

**Giving a user a subscription that can end.** Each step acts for the signed-in user, but the stand-in's, which need no
sign-in.

1. Move the clock to the day the user pays.
2. `PUT /api/test/stripe` with `{"accepts": true, "paidUntil": "2026-03-31T12:00:00Z"}`: a payment accepted from now on is
   paid until that instant, which must give its offset or `Z`. Without `"paidUntil"` it is paid for one month, or one year,
   from the clock's now.
3. Pay, as in "The user has the full version" of "Paying for the full version".
4. Create the habits with `POST /api/habits`, **the oldest first**. This is the reverse of the order in which the list
   shows them, where a new habit comes first. When a scenario names both an age and a place in the list, create by age and
   then put them in order with `PUT /api/habits/order`. Moving the clock between creations is not needed; a scenario that
   names the days may do it.
5. Mark the days the Givens name while the habits still work.

**Making the provider report it.** Both act on the subscription of the last payment the stand-in accepted, whoever paid
it, so with two paying users report the one's before the other pays. Each answers 200 once the product has taken the
event, with `{"subscription": "<what was sent>", "paidUntil": "<the end of the period paid, in UTC>"}`; 400 for any other
body; and 409 with `{"error": "no payment was accepted yet"}`.

- "The payment lapses", "the provider reports a lapsed payment": move the clock to the day it lapses, then
  `POST /api/test/stripe/report` with `{"subscription": "lapsed"}`. The user is on the free version from that answer on.
- "The user cancelled, and has paid until 31 March": pay with `"paidUntil"` set to an instant on that day, then
  `POST /api/test/stripe/report` with `{"subscription": "cancelled"}`. The user has the full version until that instant.
  To end it, move the clock there or later. No report is needed.
- A subscription first cancelled may be reported lapsed after.
- While `PUT /api/test/stripe` has `"sendsEvents": false`, a report is held like any event of the stand-in's.
- A sign-in ends 30 days after the user was last there. To move the clock further, open the product as the user on a day
  in between, or sign in again.

**Paying again** is the same payment once more: `POST /api/payment`, then `POST` to the page it names. It is refused with
409 as long as the user has the full version, so also by a cancelled subscription whose period is not over.

**Cancelling while a charge is still being tried.** A user whose renewal charge failed, and who then cancels while Stripe
still tries the card, is on the free version once the period paid is over, with the read-only habits and the warning as
above. A charge that still succeeds would bring the full version back, so until Stripe stops trying, or the cancellation
takes effect, the user cannot pay anew and so cannot pay twice. The region "Full version" of the settings then shows no
price, the text `Your subscription is cancelled, but Stripe is still trying your card for the period after the last one you
paid. If a charge goes through, you have the full version until the end of that period. Once Stripe stops trying, you can
pay again here.` and the button "Manage payment". In the offer, a click on "Pay monthly" or "Pay yearly" opens no page, and
the alert says `The payment page was not opened: your card is still being tried for the subscription you cancelled, so
paying again could charge you twice; you can change the card in Settings.` No report of the stand-in's makes this state;
the product's own tests do, with `cancelWhileRetried` of `web/tests/stripe.ts`.

**The warning** is a region (role `region`) on the main screen, above the list of today's habits, named by its heading
(level 2) "Some of your habits are read-only". It holds no price. It holds:

- the text `Nothing was deleted. The free version allows 3 active habits, so your 3 oldest keep working. You can still see
  every day of the others, but not check them in or edit them.`;
- the text `Pay for the full version and every habit works again, or choose which 3 keep working.`;
- the button "Pay for the full version", which opens the offer (see "The offer" of "The free limit, the offer to pay and
  Settings"). Closing the offer leaves the warning there;
- the button "Choose 3 habits", which opens the list below.

"There is no warning" is no region of that name once the list of today's habits is there. A page open while the payment
lapsed shows the warning when it is next opened or reloaded.

**Choosing which three keep working** is a dialog (role `dialog`) named "Choose which 3 habits keep working". It holds that
heading (level 2); the text `The others are read-only until you pay or archive some. Every habit keeps its days.`; the
list (role `list`) "Habits to choose from", of every active habit in the order of the list of today's habits, each a
checkbox (role `checkbox`) named exactly by the habit's name, none checked at first; the text `0 of 3 chosen`; an alert
(role `alert`), empty until a message below; and the buttons "Cancel" and "Keep these 3", which is disabled unless exactly
three are checked. "The user chooses Read, Swim and Stretch" is `check()` on those three and a click on "Keep these 3":
once the server has stored it, the dialog closes and the warning is gone, then and each time the page is opened after.
"Cancel" or the Escape key changes nothing, and the warning stays. When it cannot be saved, the alert says `Your choice
was not saved. Please try again.` When a habit was archived, the choice made or the full version paid for meanwhile in
another tab, nothing is changed, the dialog closes and the status line says `Your habits have changed since the list was
shown, so your choice was not saved.`

**Reading a habit as working or read-only.**

- **On the main screen,** a read-only habit's list item holds the text `Read-only`; its round button, named by the habit as
  ever, is disabled; and it has the button `Archive Swim` (seen as "Archive") in place of `Edit Swim`. Its week bars,
  streak and handle are as any habit's. A working habit's item has no such text, its round button is enabled once no save
  is under way, and it has `Edit Read`.
- **In the history view,** a read-only habit's group (role `group`), named by the habit as ever, holds the text `Read-only`,
  and all its days' buttons are disabled; whether a day is done is read from them as ever (`aria-pressed`). The first row
  may be a read-only one, so do not wait for its buttons to be enabled before reading the page.
- **Through the HTTP API,** `"readOnly"` is `true` or `false` on each habit of `GET /api/today` and `GET /api/history`.
  "The check-in is refused", whatever the page sends, is `PUT /api/habits/<id>/days/<YYYY-MM-DD>` answering 403.

**Archiving a read-only habit through the page.** Click `Archive Swim`. A dialog (role `dialog`) named `Archive Swim? It
keeps its days. On the free version you can restore it once you have fewer than 3 active habits.` opens, with the buttons
"Cancel", which has the focus, and "Archive". Click "Archive": the dialog closes and the habit is in the list of archived
habits. A working habit is archived in its dialog "Edit habit", as before.

**Restoring past the limit.** When a user on the free version has more than three active habits, "Restore" in the list of
archived habits restores nothing and opens the offer, as with three. When the offer is closed no list to choose from
opens, and the status line says `Stretch was not restored: the free version allows 3 active habits.`

**A page opened before the payment lapsed** still shows every habit working. A tap there stores nothing. The page then
shows the habits as they are, and the status line says `The check-in was not saved: the habit is read-only on the free
version.` on the main screen, and `The day was not saved: the habit is read-only on the free version.` in the history
view. "Save" in "Edit habit" leaves the dialog open with the alert `The habit was not saved: the habit is read-only on the
free version.`

**Cancelling through the page.** The region "Full version" of the settings holds, for a user with the full version, the
button "Manage payment". It leads to Stripe's own page for that; under `npm run start:local`, to the stand-in's, at
`/api/test/stripe/portal/<an id>`, with the heading (level 1) "Manage payment", the button "Cancel subscription" and the
link "Back to the habit tracker", which leads to the settings. A click on "Cancel subscription" cancels for the end of the
period paid, as the report above does, and the page then says `Your subscription is cancelled.` When Stripe's page cannot
be opened, the settings stay and the alert says `The page to manage your payment was not opened. Please try again.`

After a cancellation the region holds, beside the text of the full version, the text `Your subscription is cancelled. The
full version lasts until Tuesday 31 March 2026.`, the day in the account's time zone. Once it is over, the region offers
the two prices again.

**Through the HTTP API,** acting for the signed-in user as in "Through the HTTP API" of "Sign-in". Each answers 401 with
no one signed in.

- `GET /api/today` gives, beside `habits`, `"readOnlyWarning"`: `true` while the warning is to be shown.
- `GET /api/payment` gives, beside `"version"`, `"fullUntil"`: the day, as `"2026-03-31"`, until which a cancelled
  subscription gives the full version, and `null` otherwise; and `"stillCharged"`: `true` on the free version while Stripe
  still tries the card for a subscription the user cancelled.
- `PUT /api/habits/working` with `{"chosen": ["<id of Read>", "<id of Swim>", "<id of Stretch>"]}` is the user's choice of
  three. It answers 200 with the same body as `GET /api/today`. It answers 400, changing nothing, for a body that does not
  name three habits, each once; and 409, changing nothing, with `{"error": "no habit is read-only, so there is nothing to
  choose"}`, with `{"error": "you have chosen which habits keep working already"}` when others were chosen before, or with
  `{"error": "the list of habits has changed: reload it"}` when one is not an active habit of the account's.
- For a read-only habit, `PUT /api/habits/<id>/days/<YYYY-MM-DD>`, `PUT /api/habits/<id>` and
  `PUT /api/habits/<id>/categories` answer 403 with `{"error": "the habit is read-only on the free version"}` and store
  nothing. `POST /api/habits/<id>/archive` answers 200.
- `PUT /api/habits/active`, the choice of which habits stay active, answers 409 with `{"error": "more than 3 habits are
  active: choose which of them keep working"}` when more than three are.
- `POST /api/payment/manage`, with no body, answers 201 with `{"managePage": "<address>"}`, 409 without the full version
  unless `"stillCharged"` is `true`, and 503 when the page could not be opened. `POST` to that address, with no body, is
  the click on "Cancel subscription".

**In the log** of the product: `payment lapsed, account <its id>`, `subscription cancelled, account <its id>`, and
`payment event not stored, <the event's type> <its id>: <the cause>`.

## Tracking by count and by measure (use cases 11 and 12; rules 5 to 5d and 6; spec.md, "Build step 6")

**What must be true first:** the product is up; the user is signed in (or, under `npm run start:local`, is the fixed
user); the clock is at the scenario's today, moved there before the page is opened or with a reload after; and the
habits and their amounts are as the Givens say, made through the HTTP API below.

**What the product does,** as spec.md says:

- **Three modes,** chosen when a habit is created and fixed after: yes or no, as every habit was before this step;
  **count**, with a daily goal and an "on tap" setting, "add one" or "enter total"; and **measure**, with a unit the user
  names and a daily goal. The goal, the unit and the "on tap" setting can be changed later.
- **A day holds an amount,** 0 for a day with none. It is **done** when the amount reaches the daily goal, and only then:
  the round button, `2 of 3 done today`, the 13 bars, the history view and both streaks use that. It is **partly filled**
  when it has an amount below the goal. Every day is counted under the goal the habit has now, so a changed goal
  changes days and streaks at once, for the whole history.
- **A tap on today's round button:** a count set to "add one" adds one to what the server holds, also past the goal; a
  count set to "enter total" and every measure open the amount editor.
- **The amount editor** opens for today from the main screen, whatever a tap does, and for any day of the history view.
  It stores nothing until "Save". Saving 0 clears the day.
- **Two tabs:** a tap in a tab that is behind adds one to what the server holds. An amount saved over one that has
  changed since the editor was opened is not stored: the editor says what the amount is now, and a second "Save" replaces
  it.
- The free limit, read-only habits, archiving, categories and ordering hold for a habit of every mode.

**Numbers.** A count's goal is a whole number from 1; a measure's is above 0, with up to two decimals. A count's amount is
a whole number, 0 or more; a measure's is 0 or more, with up to two decimals, written with a point (`5.25`, not `5,25`). No
number is above 1,000,000,000,000. A unit is required and has up to 20 characters, spaces at either end not counted.
Every page writes a number as short as it is: `5.25`, `0.5`, `10`.

**Creating a habit through the page.** In the dialog "New habit" (see "Creating a habit through the page"), after "Name",
is the group (role `group`) "Tracking": three radio buttons named "Yes or no", checked when the dialog opens, "Count" and
"Measure". Checking one shows its fields under the group:

| Mode | Its controls, in order |
|---|---|
| Yes or no | none |
| Count | the field (role `textbox`) "Daily goal", empty; the group "On tap": the radio buttons "Add one", checked, and "Enter total" |
| Measure | the field "Unit", empty; the field "Daily goal", empty |

On each side of "Daily goal" are the buttons "Lower the goal by one", which stops at 1, and "Raise the goal by one". Then
click "Create". When the server refuses, the dialog stays open and its alert says why:
`The habit was not created: a count's daily goal is a whole number, 1 or more.`,
`The habit was not created: a measure's daily goal is a number above 0, with up to two decimals.`,
`The habit was not created: a measure's unit is required.` or
`The habit was not created: a unit has up to 20 characters.`

**Changing the goal, the unit or "on tap" through the page.** Click `Edit Water`. The dialog "Edit habit" holds the same
fields, after "Name", filled with the habit's: "Daily goal" and "On tap" for a count, "Unit" and "Daily goal" for a
measure. It has no group "Tracking". Click "Save". A refusal reads as above, starting `The habit was not saved:`.

**Reading a habit's settings on the page.** The mode: a count's dialog "Edit habit" holds "On tap", a measure's holds
"Unit", and a yes-or-no habit's holds neither, nor "Daily goal". The values are those of these fields: `toHaveValue('8')` on
"Daily goal", `toBeChecked()` on the radio button "Add one".

**The main screen.** The item of a count or a measure in the list "Today's habits" holds everything "Creating habits and
the main screen" says of an item, and more:

- **The round button,** named exactly by the habit's name, as ever. It is pressed (`aria-pressed="true"`) when today is
  done, and "Done today" or "Not done today" is in the item, so the checks of a yes-or-no habit's today hold here too.
  Until today is done it shows a plus in a ring that fills with the amount, and any amount fills a part that can be
  seen. Where a tap opens the editor, the button has `aria-haspopup="dialog"`.
- **Today's amount,** as text, beside the goal: `3 of 8` for a count, `5.25 of 10 km` for a measure, `0 of 8` with nothing
  today. In every state it is the only element of the item with that text exactly:
  `item.getByText('8 of 8', { exact: true })`.
- **Partly filled:** for screen readers only, the text `Partly filled today`, there only while today has an amount below
  the goal: `item.getByText('Partly filled today', { exact: true })` has a count of 1 when today is partly filled, and 0
  when it is done or has nothing. The amount and this text are also the round button's description
  (`toHaveAccessibleDescription`).
- **The button that opens the editor:** `Enter total of Water` for a count, seen as "Enter total"; `Enter amount of Cycle`
  for a measure, seen as "Enter amount". A read-only habit has no such button, and its round button is disabled.
- **The last 7 days:** in the list "Water, the last 7 days", each item holds the text
  `Monday 2 March 2026: not done`, as for any habit, and then, in an element of its own that starts with a comma, the
  day's amount: `, 5 of 8, partly filled`, `, 8 of 8` or `, 0 of 8`.

A tap that adds one is answered when the amount has changed, or the status line has a message: the button stays not
pressed while the day is below its goal, and stays pressed above it, so **do not wait for the button to flip**, as
`TodayScreen.tap` in `scenarios/steps/screens.ts` does for a yes-or-no habit. Until the answer comes, the button is
disabled. When the save fails, the amount stays as it was and the status line says
`The check-in was not saved. Please try again.`

**The history view.** A day's button of a count or a measure keeps its name, `Water, Monday 2 March 2026`, and is pressed
when the day is done and not pressed when it is not. Its description, which is also its tooltip (`title`), is the full date
with the amount: `Monday 2 March 2026: 5 of 8, partly filled`, `Monday 2 March 2026: 8 of 8`,
`Monday 2 March 2026: 5.25 of 10 km, partly filled`, or `Monday 2 March 2026: 0 of 8` for a day with none. So a day is partly
filled when its description ends in `, partly filled`:
`await expect(day).toHaveAccessibleDescription('Monday 2 March 2026: 5 of 8, partly filled')`. It is seen as a shorter and
paler stroke. A click on the button opens the amount editor for that day, done or not, today included; it does not mark or
clear the day. With such a habit in the view, the key under the sheet goes on: "A short pale stroke is a day with an
amount below the goal. For a habit with an amount, a tap opens the day's amount."

**The amount editor** is a dialog (role `dialog`) named by the habit and the day: `Water Today, Thursday 5 March 2026`
for today, `Water Monday 2 March 2026` for a past day. One is open at a time, so
`page.getByRole('dialog', { name: /^Water (Today, )?\w+day \d/ })` finds it on either page. It holds, in order:

| What | Role | Name |
|---|---|---|
| the habit, with its icon | `heading`, level 2 | `Water` |
| the day | text | `Today, Thursday 5 March 2026`, or `Monday 2 March 2026` |
| takes one off the amount typed, not below 0 | `button` | `Minus one` |
| the amount, the day's when the editor opens, `0` for none; it has the focus, its text selected | `textbox` | `Total` for a count, `Amount` for a measure |
| adds one to the amount typed | `button` | `Add one` |
| why the last save was refused, beside the field; empty otherwise | `alert` | |
| the progress of the amount typed towards the goal | `progressbar` | `Progress towards the goal` |
| the same as text | text | `37% of the goal of 8`, `52% of the goal of 10 km` |
| adds five | `button` | `Add five` |
| writes the goal in the field | `button` | `Set to the goal` |
| writes 0 in the field | `button` | `Return to 0` |
| closes the editor and stores nothing, as the Escape key does; after a click on "Save", disabled until the answer comes, and the Escape key then does nothing | `button` | `Cancel` |
| stores the amount, as Enter in the field does | `button` | `Save` |

A measure's unit is seen beside "Amount", as `in km`.

- **"The user types the total 6"** or "enters the amount 5.25" is `fill('6')` in the field, then a click on "Save". Once the
  server has stored it, the dialog closes and the page under it shows the day with the new amount.
- **"The user chooses minus one"** or "return to 0" is a click on that button, which only writes the number in the field, and
  then a click on "Save". The editor is then closed: to choose another, open it again.
- **An amount not accepted:** the dialog stays open, nothing is stored, and the alert says what is accepted:
  `Not saved: a total is a whole number, 0 or more.` for a count,
  `Not saved: an amount is a number, 0 or more, with up to two decimals.` for a measure. The page sends what was typed as
  it was typed, so `-1`, `5.125`, `five` and an empty field each reach the server and are refused there. Typing again
  empties the alert.
- **An amount changed meanwhile,** in another tab: the dialog stays open, and the alert says
  `Not saved: the amount has changed to 7 since you opened this. Save again to replace it.`, with the unit for a measure.
- **A save that fails,** as while check-ins are made to fail: `The amount was not saved. Please try again.` For a habit that
  has become read-only or archived: `Not saved: the habit is read-only on the free version.` or
  `Not saved: the habit is archived: restore it first.`
- An editor left open past midnight stores the amount on the day it names, and the status line of the main screen says
  `A new day has begun. The amount was saved for Thursday 5 March.`

**Through the HTTP API,** for a Given, acting for the signed-in user as in "Through the HTTP API" of "Sign-in":

- `POST /api/habits` takes `"tracking"` beside the name, the colour and the icon; left out, the habit is yes or no:

  | Mode | `"tracking"` |
  |---|---|
  | Yes or no | `{"mode": "yes-or-no"}` |
  | Count | `{"mode": "count", "goal": 8, "onTap": "add-one"}`, or `"onTap": "enter-total"`; both are required |
  | Measure | `{"mode": "measure", "goal": 10, "unit": "km"}`; both are required |

  A scenario that names no "on tap" setting may take either; "add-one" is what the dialog starts with. An unknown mode, or
  a goal, a unit or a setting not taken, answers 400 with why, as the texts above without their first words, and creates
  nothing; an unknown mode's is `a habit's tracking mode is one of yes-or-no, count, measure`.
- `PUT /api/habits/<id>` takes `"tracking"` too, whole and with the mode the habit has, to change the goal, the unit or
  the "on tap" setting; left out, they stay. Another mode answers 400 and changes nothing: with
  `{"error": "a habit's tracking mode is fixed when it is created"}` for a count or a measure, and with
  `{"error": "only a habit's name, colour and icon can be changed"}` for a yes-or-no habit.
- `PUT /api/habits/<id>/days/<YYYY-MM-DD>` with `{"amount": 5, "was": 0}` gives a day an amount: `amount` is the new one, 0
  to clear the day, and `was` the one the day holds now, 0 for none. Both are required. So "Water has 5 today", on a day
  with nothing yet, is `{"amount": 5, "was": 0}`, and "Cycle had 6 km on Monday 2 March 2026" the same with 6 on
  `2026-03-02`; on a day that may have an amount, read it first (below) and send it as `was`. It answers 200 with the
  same body as `GET /api/today`; 412 with `{"error": "the day's amount has changed since it was shown"}`, storing nothing,
  when the day holds neither `was` nor `amount`; and 400 with `{"error": "a total is a whole number, 0 or more"}` or
  `{"error": "an amount is a number, 0 or more, with up to two decimals"}` for an amount not accepted.
- The same request with `{"addOne": true}` adds one to a count's day, as a tap does; the page's tap also sends
  `"forToday": true` (see "Check-in for today"). A measure answers it with 400.
- `{"done": true}` and `{"done": false}` are for a yes-or-no habit only: a count and a measure answer 400, and a yes-or-no
  habit answers 400 to an amount. None of these stores anything.
- Which days can change, and the answers 401, 403 (read-only), 404, 409 (archived), 422 and 503, are those of "The history
  view and past days", "Editing, archiving, deleting and ordering habits" and "Lapsed and cancelled payments".

**Reading amounts through the HTTP API.** Each habit of `GET /api/today` and of `GET /api/history` carries its
`"tracking"`, as above, so the unit is `tracking.unit`. Each of its `days` is
`{"date": "2026-03-05", "done": false, "amount": 5.25}` for a count or a measure, with the amount 0 for a day with none, and
`{"date": "2026-03-05", "done": false}`, with no amount, for a yes-or-no habit. A day is partly filled when `done` is false
and `amount` is above 0. Today is the last of the `days` of `GET /api/today`. An archived habit in
`GET /api/habits/archived` carries no `tracking`.

**Not built yet:** goals per week or per month, and chosen days (build step 5).

## Rules for a test run

1. **Check health first.** Before the first step, once `npm run start:local:built` (or `npm run start:local`) has
   printed that the product is up, `GET /api/health` must answer 200. If it does not, stop and report the product as
   down, not as failing scenarios. A run that cannot read that line polls `GET /api/health` for up to 5 minutes before
   calling the product down.
2. **Keep screenshots and traces.** Every failed scenario keeps its screenshot and its trace, where the reviewer and the
   owner can read them.
3. **Clean up after a failed run.** Stop the product even when the run fails, so its database is thrown away. Then no
   `postgres -D /tmp/habit-pg-...` process and no `/tmp/habit-pg-*` folder may remain; if one does, stop that server
   with `pg_ctl --pgdata /tmp/habit-pg-.../data --mode immediate stop` and delete the folder.

**A test builder never edits product code**, which is everything under `web/`. When the product does not do what this page or a scenario says, leave the
scenario failing, change neither the product nor the sentence, and report it with its screenshot; the fix goes to a
product builder.
