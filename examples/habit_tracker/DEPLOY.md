# Deploying the habit tracker on Render

The steps that put the habit tracker's tracer online: one web service and its Postgres database on Render
(architecture notes, AD-3). `web/render.yaml` is the Render Blueprint that describes both. The builder of this guide
(task 210) created no account, entered no key and deployed nothing. The tracer went live on 2026-12-10, as the next
section says; "Your steps" below are the way to do the same by hand in the Render Dashboard.

## The live tracer

Its address is https://habit-tracker-lxog.onrender.com. Who can sign in there is under "Before you start".

It was made on 2026-12-10 from `web/render.yaml`, as the Blueprint `exs-dcdk71t6e07s739d3fu0` on the branch
`re-create-from-scratch`. Render deploys a newer commit only when asked, because of `autoDeployTrigger: "off"` in
`web/render.yaml` (step 6).

Blueprint sync: manual. Render applies a change to `web/render.yaml` only when asked. The manager's check before a
deploy reads this line, so change it when you change that setting in Render.

What an agent did, and with which tool:

| Step | Who | Tool |
| --- | --- | --- |
| Make the database `habit-tracker-db` (`0.1c-256mb`) and the web service `habit-tracker` (`0.5c-512mb`) from `web/render.yaml`, the first deploy (step 3) | Your own Claude Code session | Render's plugin for Claude Code (its MCP server), with Render's Blueprint tools: `create_blueprint` showed the plan, and the session went on once you approved it |
| Check that `/api/health` shows `{"ok":true}` and `/api/test/clock` shows `{"error":"not found"}` (step 4, points 1 and 4) | Task 220's builder, started by the manager, with no Render tool and no key | `curl` |
| Run the tracer's scenarios against the live address (step 5): 3 passed, and the 4 that need the movable clock or a test switch were left out | Task 220's builder | `LIVE_URL=https://habit-tracker-lxog.onrender.com npm test` in `scenarios/`; its output is `scenarios/records/220-live-run.txt` |

Render's direct create tools, `create_postgres` and `create_web_service`, were not used: they cannot set the service's
`rootDir`, `preDeployCommand` or `healthCheckPath`, its `DATABASE_URL` from the database (`fromDatabase`), or the
database's `databaseName`, all of which `web/render.yaml` sets. The Blueprint tools set them all.

The steps that still needed you:

1. Pushing the branch `re-create-from-scratch` to GitHub (step 2), since Render reads it from there.
2. Installing Render's plugin in your Claude Code (`/plugin install render@claude-plugins-official`) and signing in to
   Render through your browser. No key was created or entered.
3. Choosing the Render workspace.
4. Approving the plan and its cost, 14.50 US dollars a month.
5. Running the deploy from your own Claude Code session: a builder started by the manager had no Render tool, so task
   220 parked until you did.

You also checked `/api/health` and a check-in on the page in your browser (step 4).

Sign-in went live on 2026-12-12 (task 247): you made the five secrets of step 8, entered them in the Dashboard, and
deployed commit `a1869c6`, which was live until slice 1 of build step 3 below. In your browser the address showed "Sign in" and no
habit, `/api/today` showed `{"error":"sign in first"}`, and you signed in with Google and with an emailed link and
signed out. The service's log showed `signed in, with Google`, `signed in, by a link sent by email` and
`request refused, no signed-in account`, with no address and no link. A link opened a second time is refused
(`INVALID_TOKEN`), and Resend refuses a link to any address but your Resend sign-up address (`validation_error`)
while the sender is Resend's test sender.

Slice 1 of build step 3 (tasks 234 and 235: creating habits, and the main screen in the look of version A) went live on
2026-12-12 (task 236). Commit `98ac208` was live from then until build step 3 below: the latest commit of the branch
when you deployed it.

| Step | Who | Tool |
| --- | --- | --- |
| Push the branch `re-create-from-scratch` at `98ac208` (step 2) | You | git |
| Deploy it, which ran task 234's migration first (step 6) | You, in your own session | Manual Deploy > Deploy latest commit in the Render Dashboard |
| Check that `/api/health` shows `{"ok":true}`, `/api/test/clock` and the new test switch `/api/test/read-for-new-accounts` show `{"error":"not found"}`, and the new `POST /api/habits` answers 401 with no sign-in and makes nothing | Task 236's builder, with no Render tool and no key | `curl`; its output is `scenarios/records/236-live-curl.txt` |
| Run the scenarios against the live address (step 5): "Sign-in is required" passed, and the 24 that need a sign-in, a stand-in, the movable clock or a test switch were left out | Task 236's builder | `LIVE_URL=https://habit-tracker-lxog.onrender.com npm test` in `scenarios/`; its output is `scenarios/records/236-live-run.txt` |
| Sign in and compare the main screen with `prototype/version-a.png`; your habit "Read" and its check-in from before the deploy were there | You, in your browser | — |

The builder had no Render tool and could not read which commit Render shows as live; that it is `98ac208` rests on your
report. The live product answering `POST /api/habits` at all, which no commit before task 234 did, shows it holds slice 1.
The streak line under each habit's name, which version A shows, comes with slice 3 (task 240); you accepted that.

All of build step 3 (tasks 234 to 245: creating habits, the history view in the look of version B, streaks, editing,
archiving, ordering and categories) went live on 2026-12-14 (task 246). Commit `2884d64` is live since then: the tip of
the branch `re-create-from-scratch` you pushed for this deploy. You did not read the commit off Render's page.

| Step | Who | Tool |
| --- | --- | --- |
| Push the branch `re-create-from-scratch` at `2884d64` (step 2) | You | git |
| Deploy it, which ran the migrations of step 3 first (step 6) | You, in your own session | Manual Deploy on the service's page in the Render Dashboard |
| Check that `/api/health` shows `{"ok":true}`, `/api/test/clock` shows `{"error":"not found"}`, and each endpoint tasks 234, 237, 240, 242 and 244 added or changed answers 401 with no sign-in and changes nothing (`GET /api/today?category=`, task 244's change, was not curled; it reads the query only after the sign-in check) | Task 246's builder, with no Render tool and no key | `curl`; its output is `scenarios/records/246-live-curl.txt` |
| Run the scenarios against the live address (step 5): "Sign-in is required" passed, and the 49 that need a sign-in, a stand-in, the movable clock or a test switch were left out | Task 246's builder | `LIVE_URL=https://habit-tracker-lxog.onrender.com npm test` in `scenarios/`; its output is `scenarios/records/246-live-run.txt` |
| Sign in, compare the history view with `prototype/version-b.png`, and try the streak line, editing, archiving, ordering and categories; your habits and check-ins from before the deploy were there | You, in your browser | — |

The steps that needed you were the push, the Manual Deploy and your look check. The builder had no Render tool and
could not read which commit Render shows as live; that it is `2884d64` rests on your report of the commit you pushed.
The live product answering `POST /api/categories` with 401, where a path with no route answers an HTML 404, shows it
holds slice 5, the last of step 3. One finding of your look check is kept for the look round after step 3: on a phone
the 90-day sheet is wider than the screen and scrolls sideways with no visible hint.

Payment went live in Stripe's test mode on 2026-12-18 (task 265), with slices 1 and 2 of build step 4 (tasks 261 to
264: the limit of three active habits, the offer to pay, Settings, and paying through Stripe). Commit `99cf78f` was live
from then until slice 3 below: the tip of the branch `re-create-from-scratch` you pushed for this deploy. Nobody read
the commit off Render's page. No real card is charged and no money moves.

The steps that needed you were all of step 9: the Stripe sandbox, the two prices, the key, the address for events, the
customer portal and the retry setting, the four values in Render, the push and the Manual Deploy, and the check: signed
in on the live address you paid the monthly price with Stripe's test card, Stripe sent `invoice.paid`, and Settings
showed the full version. With Stripe's test clock you also saw a card that keeps failing: 9 attempts over about 14
days, then Stripe cancelled the subscription. No agent held a key or reached Stripe or Render.

Slice 3 of build step 4 (tasks 266 and 267: what a user keeps after a lapsed payment or a cancelled subscription, and
"Manage payment") went live on 2026-12-19 (task 270). Commit `5b816d4` is live since then, with slices 1 to 3 of build
step 4: the tip of the branch `re-create-from-scratch` you pushed for this deploy. Payment is still in Stripe's test
mode: no real card is charged and no money moves. Slice 4, deleting an account, is put off and not built.

| Step | Who | Tool |
| --- | --- | --- |
| Push the branch `re-create-from-scratch` at `5b816d4` (step 2) | You | git |
| Deploy it, which ran slice 3's migration first (step 6) | You, from your own account | Render |
| Check that `/api/health` shows `{"ok":true}`; that the address for Stripe's events refuses an event with no signature and one with a false signature; that each endpoint build step 4 added for a signed-in user answers 401 with no sign-in (`GET /api/payment/return`, where Stripe sends the browser back to, by design sends it on to the settings instead); and that the movable clock, the stand-in for Stripe and every other test switch answer 404 | Task 271's builder, with no Render tool, no Stripe account and no key | `curl`, through `scenarios/records/271-live-curl.sh`; its output, and how the list of endpoints was made, are in `scenarios/records/271-live-curl.txt` |
| Run the scenarios against the live address (step 5): "Sign-in is required" passed, and the 60 that need a sign-in, a stand-in, the movable clock or a test switch were left out | Task 271's builder | `LIVE_URL=https://habit-tracker-lxog.onrender.com npm test` in `scenarios/`; its output is `scenarios/records/271-live-run.txt` |

The steps that needed you were the push and the deploy; slice 3 needed nothing new in Stripe or in Render (step 9).
Nobody read the commit off Render's page; that it is `5b816d4` rests on your report of the commit you pushed. The live
product answering `POST /api/payment/manage` with 401, an endpoint `99cf78f` does not have, shows it holds slice 3.
What a signed-in user sees of slice 3 was not checked on the live address.

## What it costs each month

The plans `web/render.yaml` names, at the prices the café's guide gives for the same plans (Render's pricing, read
2026-12-04 for the café; the architecture notes give the same 7 and 6 dollars, read 2026-12-07):

| What | Plan | US dollars a month |
| --- | --- | --- |
| Web service | `0.5c-512mb` (0.5 CPU, 512 MB) | 7.00 |
| Postgres database | `0.1c-256mb` (256 MB) | 6.00 |
| Its storage | 5 GB at 0.30 a GB | 1.50 |
| Render workspace | Hobby | 0.00 |
| **Hosting in all** | | **14.50** |

A free Postgres would expire after 30 days and has no backups (architecture notes, R1), so the database is on a paid
plan. The tracer makes no Claude API calls.

## Before you start

Sign-in has been live since 2026-12-12 (task 247): a visitor who is not signed in sees only the sign-in page, and a
live test run signs no one in and writes nothing. As step 8 sets it up, only you can sign in for now: Google's sign-in
client is in Testing with you as its one test user, and Resend's test sender delivers a link only to your own address.
Letting anyone else sign in, by publishing the Google client or sending from a domain of your own, is your decision.

A product with sign-in (task 224) needs five secrets, which `web/render.yaml` names with `sync: false` and which only
you enter, in the Render Dashboard (step 8). A new service made from the Blueprint in step 3 asks for them there; until
they are in, the page loads but every sign-in fails. Payment (task 263) needs four more in the same way (step 9); until
they are in, no payment can be started, and everything else works.

What must be created, paid for or entered as a secret is yours whenever it comes, as a task of your own; so was the
first deployment. A redeploy of this service and its live check are one task for the manager's deploy builder, after
the review (step 7). It deploys only when the next paragraph names every variable `web/render.yaml` names, so add a
name there only once its value is in Render.

Entered in Render: `DATABASE_URL` and `NEXT_TELEMETRY_DISABLED`, set by the Blueprint on 2026-12-10;
`BETTER_AUTH_SECRET`, `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `RESEND_API_KEY` and `EMAIL_FROM`, by you on
2026-12-12 (task 247); `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `STRIPE_PRICE_MONTHLY` and
`STRIPE_PRICE_YEARLY`, by you on 2026-12-18 (task 265).

## Your steps

### 1. Have a Render account

Use the account you made for the café. If you have none, sign up at https://render.com, stay on the free Hobby
workspace, and connect your GitHub account so Render can read this repository.

### 2. Push the branch

Push the branch `re-create-from-scratch` to GitHub, so Render reads its latest commit (`main` does not hold these
files).

### 3. Create the database and the service from the Blueprint, which is the first deploy

1. In the Render Dashboard, click New > Blueprint, connect this repository, and choose the branch
   `re-create-from-scratch`.
2. In Blueprint Path, enter `examples/habit_tracker/web/render.yaml`.
3. Render shows the database `habit-tracker-db` and the service `habit-tracker`. The service takes the database's
   address from the Blueprint. Render asks for the five secrets of sign-in and the four values of payment: make and
   enter them as steps 8 and 9 say.
4. Click Deploy Blueprint.

Render creates the database, then builds the service, makes the tables with the migration (its pre-deploy command,
`npm run migrate`) and starts it. Both are in the region `virginia`, the one nearest New York. To choose another, change
`region` in both places of `web/render.yaml` before this step: a region cannot be changed later.

If the deploy fails, its log on the service's page names the step. Bring that log to Claude.

### 4. Check that it is up

On the service's page, at the top, is its address, `https://habit-tracker` followed by `.onrender.com` or a variant
Render chose; the live one is https://habit-tracker-lxog.onrender.com. In your browser:

1. Open the address followed by `/api/health`. It shows `{"ok":true}`. Anything else means the service cannot reach
   its database: bring the service's log to Claude.
2. Open the address. With sign-in deployed it shows "Sign in" and no habit: sign in as step 8 says. Then it shows
   today's date and your habits, each with its round button. An account with no habit is invited to create one:
   click "New habit", give it a name, and click "Create".
3. Click a habit's round button. It fills with the habit's colour. Reload the page: it is still filled.
4. Open the address followed by `/api/test/clock`. It shows `{"error":"not found"}`: the live clock cannot be moved
   (AD-5).

### 5. Give the address to the test run

The tracer's scenarios, written by task 217, run against the live address with `LIVE_URL=<the address> npm test` in
`scenarios/`. Give that address to the manager, or put it in the task's notes, when you set such a task going. Task
220 ran them against https://habit-tracker-lxog.onrender.com on 2026-12-10 (see "The live tracer").

### 6. Later deploys

Render does not deploy at each commit (`autoDeployTrigger: "off"` in `web/render.yaml`). To put a newer commit live,
push it, then on the service's page click Manual Deploy > Deploy latest commit. The pre-deploy command makes any new
tables first; if it fails, the version before goes on serving.

### 7. How agents deploy: Render's plugin, or a key

A later deploy needs no step of yours, unless something must be created, paid for or entered as a secret: a task for the
manager's deploy builder pushes the branch, deploys it to this service, reads from Render which commit is live, and does
the live check. Before any deploy a check may refuse, and the manager then asks you, with the reason;
`.claude/skills/manage/SKILL.md` lists when, under `checks.py before-deploy`. You can do that one deploy yourself, as
step 6 says.

The architecture notes plan for agents to deploy and read logs through Render's MCP server (AD-3). There are two ways
to give an agent that server:

- Render's plugin for Claude Code, which needs no key: it signs in through your browser. This is the way the tracer
  was deployed, by your own Claude Code session (see "The live tracer"). The manager's deploy
  builder holds six of its tools, none of which creates anything or changes a variable.
- A key that you create, only if a later slice needs an agent to use Render without your session: in the Render
  Dashboard, open Account Settings > API Keys, create a key, and add Render's MCP server to Claude Code yourself, as
  https://render.com/docs/mcp-server says. Enter the key yourself; Render warns that a key an agent handles can enter
  its context (risk R1). Whether a builder started by the manager can then use it has not been checked.

### 8. Sign-in's secrets, and the deploy that turns sign-in on

Sign-in (task 224) uses Better Auth, Google sign-in and Resend for the emailed links (architecture notes, R3). The
service needs five secrets. Each is yours to make and to enter; none goes into the repo, into a chat or to an agent.
All of this is free: a Google sign-in client costs nothing, and Resend's free plan sends 3,000 emails a month and 100 a
day. Do it in this order, in your own browser.

1. **Google's sign-in client** (`GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`). In Google Cloud Console
   (https://console.cloud.google.com), make or pick a project, then:
   - Under APIs & Services > OAuth consent screen, choose External, name the app "habit tracker" (the working name,
     which stays while the client is in testing; spec.md, section (b)), give your own address as the support and
     the contact address, and leave the publishing status at Testing. Under Test users, add your own Google address:
     while in testing, only test users can sign in with Google.
   - Under APIs & Services > Credentials, click Create credentials > OAuth client ID, choose Web application, and under
     Authorized redirect URIs add `https://habit-tracker-lxog.onrender.com/api/auth/callback/google`, the service's
     address followed by `/api/auth/callback/google`. Click Create. Google shows the client ID and the client secret.
2. **Resend's key and the sender** (`RESEND_API_KEY`, `EMAIL_FROM`). Sign up at https://resend.com on the free plan.
   Under API Keys, create a key with sending access; Resend shows it once. For `EMAIL_FROM`, write
   `Habit tracker <the sender address>`. Without a sending domain of your own, the sender address is Resend's own
   test sender, which its pages name, and Resend then delivers only to the address you signed up with: enough while
   you are the only user. Before a stranger signs in by email, add and verify a domain of yours under Domains, and
   change `EMAIL_FROM` to an address on it.
3. **The secret that signs sign-in cookies** (`BETTER_AUTH_SECRET`). In Terminal, run `openssl rand -base64 32` and
   take the line it prints. A new value later signs everyone out.
4. **Enter them in Render.** Push the branch with this change (step 2). In the Render Dashboard, on the service's
   page, open Environment and click Add Environment Variable, once for each of the five names, pasting its value; then
   save. Render asks for the values that `web/render.yaml` marks `sync: false` only when a Blueprint is first created,
   not at a later Manual Sync, so they are entered here by hand.
5. **Deploy.** On the service's page click Manual Deploy > Deploy latest commit (step 6). The pre-deploy command makes
   the sign-in tables before the new version starts.
6. **Check it, in your browser.**
   - Open the address. It shows "Sign in", a button "Sign in with Google", a field "Email address" and a button "Email
     me a sign-in link", and no habit. The address followed by `/api/today` shows `{"error":"sign in first"}`.
   - Click "Sign in with Google" and choose your Google account. The page shows "Signed in as" your address, today's
     date in your browser's time zone, and your habits: an account made before build step 3 has the one habit
     "Read", and one made since starts with none and is invited to create one. Click "Sign out".
   - Enter the address you signed up to Resend with and click "Email me a sign-in link". Open the link in the email
     that arrives within 15 minutes. You are signed in again. When that address is the one of your Google account,
     this is the same account, with the same habits.
   - On the service's Logs page, lines such as `signed in, with Google` and `request refused, no signed-in account`
     appear, each with its time and with no address or link (architecture notes, R10).
   If a step fails, bring the service's log to Claude.

The tracer's fixed user, its habit and its check-ins stay in the database, and no request reaches them any longer. Only
`npm run start:local` and the tests act for the fixed user.

Should the service ever answer at another address of yours, add `BETTER_AUTH_URL` with that address in the Dashboard,
and the same address followed by `/api/auth/callback/google` in Google's client: by default Better Auth takes the address
Render gives the service.

### 9. Payment in Stripe's test mode, and the deploy that turns it on

Paying for the full version (task 263) goes through Stripe (architecture notes, R4), in a test environment only: no real
card is charged and no money moves. The service needs four values from Stripe. Each is yours to make and to enter; none
goes into the repo, into a chat or to an agent. Do it in this order, in your own browser. The names of Stripe's pages and
buttons are those you met on 2026-12-18 where they differ from its documentation, and the documentation's elsewhere.

1. **A test environment.** Sign up at https://stripe.com. On the Sandboxes page (https://dashboard.stripe.com/sandboxes)
   click Create, then open the new sandbox. Do every step below inside it: prices, keys and events made outside it are not
   seen there.
2. **The two prices** (`STRIPE_PRICE_MONTHLY`, `STRIPE_PRICE_YEARLY`). Under More > Product catalog, click Add product
   and name it `Habit tracker, full version`. Give it two prices, both Flat-rate and Recurring, in US dollars: 3.00 with
   the billing period Monthly, and 20.00 with the billing period Yearly. Then copy the **id** of each price, not its
   amount: open the product from the Product catalog, find the price under Pricing on the product's page, and take its id
   from the menu (⋯) beside that price, or from the price's own page. It starts with `price_`. The amount, such as `3.00`, and the id of the product, which starts with `prod_`, are not it: the product then
   starts no payment, and its log says `payment not started: STRIPE_PRICE_MONTHLY is not the id of a price at Stripe,
   which starts with price_`, or the same of `STRIPE_PRICE_YEARLY`. The habit tracker shows 3 and 20 US
   dollars from its own code and does not read the amounts from Stripe, so they must be the same there.
3. **The key** (`STRIPE_SECRET_KEY`). On the API keys page (https://dashboard.stripe.com/apikeys), still in the sandbox,
   copy the secret key, or click Create secret key and give it full access. It starts with `sk_test_` or `rk_test_`. The
   product refuses any other key, so a live one would start no payment. Stay with this sandbox: before the product opens
   a payment page it closes the one the same user opened before, and with a key of another sandbox it cannot, so that
   user could start no payment.
4. **The address for events** (`STRIPE_WEBHOOK_SECRET`). Stripe reports each payment by sending an event to the product;
   only that gives an account the full version. On the Webhooks page (https://dashboard.stripe.com/webhooks) click Add
   receiver (Stripe's documentation still calls it Create an event destination), choose Your account, the payload format Snapshot, and the newest API version. Select these
   four events:

   | Event | What it reports |
   | --- | --- |
   | `invoice.paid` | a payment made, the first one or a renewal |
   | `invoice.payment_failed` | a charge that failed |
   | `customer.subscription.updated` | a subscription that changed: cancelled for the end of the period paid, or waiting for a failed charge to be tried again |
   | `customer.subscription.deleted` | a subscription that has ended: cancelled, or lapsed after its failed charges |

   Stripe also has `customer.subscription.active` and `invoice_payment.paid`. The product does not need them, so leave them
   out.

   Choose Webhook endpoint, and as the Endpoint URL enter
   `https://habit-tracker-lxog.onrender.com/api/payment/events`. Once it is made, click Reveal secret and copy the
   secret, which starts with `whsec_`.
5. **The customer portal,** the page the button "Manage payment" in Settings opens. Under Settings > Billing > Customer portal
   (https://dashboard.stripe.com/settings/billing/portal), let customers cancel their subscriptions, with the
   cancellation at the end of the billing period, and let them update their payment methods. Click Save changes, also
   when both are on already.
6. **Failed payments.** Under Settings > Payment retries, where the retry settings for charges made without the customer
   there have moved (Stripe's documentation still has them under Billing > Revenue recovery > Retries), leave the retries
   on, choose that the subscription is cancelled when they all fail, and save. The habit tracker relies on this choice: only
   that cancellation ends the full version of a user whose card fails. With any other, such as leaving the subscription
   past due or unpaid, they would keep it without paying. You saw it work in this sandbox on 2026-12-18. Points 5 and 6
   follow your answers in spec.md, "Build step 4", points 4 and 3.

   **Live mode has settings of its own.** Before any real payment, points 5 and 6 must be set there in the same way.
7. **Enter the four values in Render.** On the service's page in the Render Dashboard, open Environment and click Add
   Environment Variable, once for each of `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `STRIPE_PRICE_MONTHLY` and
   `STRIPE_PRICE_YEARLY`, pasting its value; then save. A value that is missing stops payments only, and the log names
   it.
8. **Deploy.** Push the branch (step 2) and click Manual Deploy > Deploy latest commit (step 6). The pre-deploy command
   makes the table of subscriptions first.
9. **Check it.**
   - The service's address followed by `/api/health` shows `{"ok":true}`. In Terminal,
     `curl -X POST https://habit-tracker-lxog.onrender.com/api/payment/events` answers
     `{"error":"the signature is not valid"}`: without Stripe's signature nothing is taken.
   - Sign in and add habits until you have three active ones, then one more. The offer opens. Click "Pay monthly" or
     "Pay yearly": Stripe's page opens and names the price you chose.
   - Pay with Stripe's test card `4242 4242 4242 4242`, any date in the future and any three digits. Never enter a real
     card there.
   - You come back to the settings. They may say for a moment that your payment is being confirmed, and then that you have
     the full version. Back on the main screen, add a fourth habit.
   - On the service's Logs page there is a line `full version gained, account <its id>`, with no email address, card or
     key.
   - From build step 4, slice 3, on: in Settings click "Manage payment". Stripe's page opens. Cancel the subscription there
     and go back: Settings says until which day the full version lasts, and the log has a line `subscription cancelled,
     account <its id>`. On Stripe's page you can take the cancellation back.

Slice 3 (task 266) needs no setting in Stripe and no value in Render beyond the ones above, which you made in task 265.
Its deploy is step 6 alone; the pre-deploy command adds a column to the table of accounts. From then on an account with
more than three active habits, as yours had four before the limit, sees a warning on the main screen unless it has the
full version: its three oldest habits work, and the others are read-only until you pay or choose which three work.
Nothing is deleted.

If the settings go on saying that the payment is being confirmed, Stripe's event has not been taken. The service's log
says why: `payment event refused: its signature is not valid` means that `STRIPE_WEBHOOK_SECRET` is not the secret of
this address, and `payment event not stored, ...` names the cause. Put that right, then on Stripe's Webhooks page open the
event and click Resend, which works for 15 days; do not pay again. In a sandbox Stripe itself sends a failed event again
only three times within a few hours. If the payment page does not open, the log has a line `payment not started: ...`
with the cause, and if "Manage payment" opens no page, a line `page to manage the payment not opened: ...`. When Stripe
refused the request, the line ends with Stripe's own message, in which `[left out]` stands for what may be a key, an
email address, a name or a card's number. Bring the log to Claude, with no key.

A payment that ends has a line too: `payment lapsed, account <its id>` once Stripe has stopped trying the card, and
`subscription cancelled, account <its id>` when the user cancels.
