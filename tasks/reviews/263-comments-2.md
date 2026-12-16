COMMENTS: 22 findings

All paths are under /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-263/examples/habit_tracker/web/ unless they start with `../`, which is /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-263/examples/habit_tracker/.

Sentences that disagree with the code, or leave out what a caller must know:

- lib/full-version.ts:16-17: ""confirming" when the user has paid and Stripe's event has not arrived, which allows what "free" allows and offers no payment.": Document What Code Cannot Say. This is not what `accountVersion` answers. A user who has paid but is not back yet is "free" until they return or start again (tests/payment.test.ts:334; ../test-handover.md:868-871). lib/habits.ts:418-419 repeats the same inexact definition: ""payment-confirming" when the user has already paid for the full version and it is not confirmed yet".
- app/api/habits/[habitId]/restore/route.ts:5-6: "402, restoring nothing, when the free limit is reached (rule 8), or 409 while the user's payment is being confirmed": Document What Code Cannot Say. It can be read as 409 for every restore while a payment is being confirmed. `oneMoreRefused` (lib/habits.ts:321) allows the restore below three active habits. app/api/habits/route.ts:12 says it correctly: "409 instead of 402".
- app/client.ts:41: "Whether one more active habit was refused only until the user's payment is confirmed.": Document What Code Cannot Say. The function is true for any 409, and the API also answers 409 for "archived", "not-archived" (app/api/habits/one-habit.ts:33-35) and a changed list. The comment does not say it holds only for the answer to a create or a restore. app/archived/page.tsx:68 has to add `action === "restore"` itself.
- app/settings/page.tsx:10: "The payment page sends the user back here.": Put Knowledge in One Place. It is inexact and a copy. After a payment, the page sends the browser to /api/payment/return (lib/payment.ts:54), which redirects to the settings. Only a user who did not pay comes straight here. app/api/payment/return/route.ts:5-6 owns this and says it right.
- lib/stripe.ts:92: "An event Stripe sent, and Stripe's id of the subscription it is about, or null when it is about none.": Document What Code Cannot Say. `subscriptionOf` gives null for every type but the four it lists, so an event about a subscription, such as `customer.subscription.created`, also gives null. The comment should say that only those four types are read.
- tests/payment.test.ts:576: "Pays without Stripe's event being sent, and gives Stripe's id of the subscription, which no one at the product has.": Document What Code Cannot Say. The function does not hold the event back. That happens only if the caller first ran `stripeWill({ accepts: true, sendsEvents: false })`, as lines 265, 394 and 411 do. The precondition is missing. The id is also of a second subscription the helper makes up, not the one the payment started.
- lib/payment.ts:14-15: "what is stored is the subscription as Stripe answers it is now": Document What Code Cannot Say. This is not true of `paid_until`, which line 126 stores as `GREATEST(paid_until, $5)` so that an unpaid invoice does not clear it. The exception is not mentioned here.
- tests/start-product.ts:4-5: "no test asks it to reach any of them, and it refuses its Stripe key, which is no test key, before it would.": Document What Code Cannot Say. The first half is false for Stripe. tests/payment.test.ts:172 starts a payment on the live-like product, and :565 sends it an event with a valid signature. Only the refused key stops the call.

The same fact in more than one place:

- app/api/payment/return/route.ts:6-7: "It gives no full version: only Stripe's event does.": Put Knowledge in One Place. Same fact as lib/payment.ts:10-11 ("Only an event whose signature is Stripe's gives it.") and migrations/1797552000000_subscriptions.sql:12 ("which gives no full version"). AD-7 in ../architecture-notes.md owns it.
- migrations/1797552000000_subscriptions.sql:29: "An account that could pay on two pages could be charged twice.": Put Knowledge in One Place. Same reason as lib/payment.ts:34-35 ("can no longer be paid by then, so that no one pays twice").
- lib/test-switches.ts:7-9: "The stand-ins for Google, the email service and Stripe (...) take the place of the real ones under the same setting.": Put Knowledge in One Place. The same list is at scripts/local-product.mjs:3-4, tests/start-product.ts:3-4 and render.yaml:58. This branch had to add Stripe to all four. render.yaml:58-60 also repeats lib/test-switches.ts:6-7 (a switch is refused where Render sets RENDER).
- app/api/test/stripe/v1/checkout/sessions/[pageId]/expire/route.ts:5-6: "closes an open payment page and answers an error for any other (https://docs.stripe.com/api/checkout/sessions/expire)": Put Knowledge in One Place. Same fact and same link as lib/stripe.ts:77-78. It is also at lib/stripe-stand-in.ts:82 ("A page not open is refused, as by Stripe.").
- lib/stripe-stand-in.ts:24: "Only an open one takes a payment.": Put Knowledge in One Place. It is repeated at lib/stripe-stand-in.ts:101-102 ("False when the payment is refused, as on a page that is not open") and app/api/test/stripe/pay/[pageId]/route.ts:7-8 ("A page that is paid or has expired has no button, and refuses a payment."). `pay` (line 106) shows it.
- render.yaml:49-53: "the test key, which starts with sk_test_ or rk_test_; the product refuses any other", "which starts with whsec_", "which starts with price_": Put Knowledge in One Place. ../DEPLOY.md step 9 (lines 239-244 and 260-261) holds these, and render.yaml:47-48 already points there. The key's form is also in `TEST_KEY` and its error message in lib/stripe.ts:18-25.
- lib/stripe-stand-in.ts:42: "Kept on globalThis because Next.js may load this module once per route, and every route must see one stand-in.": Put Knowledge in One Place. This is another copy of the fact about Next.js already in lib/clock.ts:16, lib/test-switches.ts:13, lib/email.ts:12, lib/google.ts:44, lib/db.ts:4 and lib/auth.ts:59. It follows the repo's habit, but has no single owner.
- lib/environment.ts:11: "RENDER_EXTERNAL_URL is the one Render gives the service; a local run sets BETTER_AUTH_URL.": Put Knowledge in One Place. render.yaml:35-36 holds the first half. The second half leaves out that the live service may set BETTER_AUTH_URL too, for another address (../DEPLOY.md:223-225).
- lib/stripe-stand-in.ts:146: "Sets what the stand-in answers from now on when it is asked for the subscription, in Stripe's own form.": Put Knowledge in One Place. Same fact as app/api/test/stripe/v1/subscriptions/[subscriptionId]/route.ts:5-6 ("a test's way to say what GET answers from then on, with a body in Stripe's form").
- tests/users.ts:28-29: "started as it runs live with the test switches setting off, and so with no stand-in for the email service": Put Knowledge in One Place. tests/start-product.ts:2-4 owns what the live-like product is.

Sentences the code already says:

- lib/payment.ts:68: "Closes the account's open payment page, if it has one, and stores what became of it.": Document What Code Cannot Say. The name `closeOpenPage`, the early return and the one UPDATE say all of it.
- lib/stripe-stand-in.ts:76: "The page as Stripe's library reads one.": Document What Code Cannot Say. It restates `inStripesForm(page)`.
- lib/stripe-stand-in.ts:134: "Sends an event to the product's own address for events, signed as Stripe signs.": Document What Code Cannot Say. It restates `sendEvent` and its body, which signs with Stripe's library and POSTs to `/api/payment/events`.
- tests/offer-on-pages.test.ts:103: "Opens a page of the product as `user`, and waits until its heading is shown.": Document What Code Cannot Say. It restates `open(page, user)` and its four-line body.

**Read:** I judged every listed line in these 28 files:
- app/api/habits/[habitId]/restore/route.ts
- app/api/habits/route.ts
- app/api/payment/events/route.ts
- app/api/payment/return/route.ts
- app/api/payment/route.ts
- app/api/test/stripe/pay/[pageId]/route.ts
- app/api/test/stripe/route.ts
- app/api/test/stripe/v1/checkout/sessions/[pageId]/expire/route.ts
- app/api/test/stripe/v1/checkout/sessions/[pageId]/route.ts
- app/api/test/stripe/v1/checkout/sessions/route.ts
- app/api/test/stripe/v1/subscriptions/[subscriptionId]/route.ts
- app/client.ts
- app/full-version.tsx
- app/settings/page.tsx
- lib/environment.ts
- lib/full-version.ts
- lib/habits.ts
- lib/payment.ts
- lib/stripe-stand-in.ts
- lib/stripe.ts
- lib/test-switches.ts
- migrations/1797552000000_subscriptions.sql
- render.yaml
- scripts/local-product.mjs
- tests/offer-on-pages.test.ts
- tests/payment.test.ts
- tests/start-product.ts
- tests/users.ts

I checked sentences against ../spec.md, ../architecture-notes.md, ../DEPLOY.md (from line 90), ../test-handover.md (from line 700), README.md and the installed packages. The stripe 23.3.0 line for Claude Code, the five-minute limit on a signature's age and the better-auth 1.7.30 version are correct as written. I did not open the docs.stripe.com links.
