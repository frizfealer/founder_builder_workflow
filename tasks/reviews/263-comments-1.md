COMMENTS: 12 findings

All paths are under /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-263/examples/habit_tracker/web/ unless they start with `../`.

- lib/full-version.ts:16-17: "The version an account is on: "confirming" when the user has paid and Stripe's event has not arrived, which allows what "free" allows and offers no payment.": this is not what the code decides ("Document What Code Cannot Say"). lib/payment.ts:21-22 needs `returned`. A user who has paid but is not back from the payment page is "free", and tests/payment.test.ts:232-233 expects that. An event that arrives without a paid period also leaves the account "confirming". The comment should say "is back from the payment page with the payment made, and no paid period is stored yet". lib/habits.ts:418-419 ("when the user has already paid for the full version and it is not confirmed yet") holds a second copy of the definition, with the same error ("Put Knowledge in One Place"). It should name AccountVersion's "confirming" instead.
- app/client.ts:41: "Whether one more active habit was refused only until the user's payment is confirmed.": the comment leaves out what a caller must know ("Document What Code Cannot Say"). The body tests only for status 409, which app/api/habits/one-habit.ts:32-35 also gives for "archived" and "not-archived". So the answer is right only for a request that creates or restores a habit. app/archived/page.tsx:68 has to add `action === "restore"` for this reason.
- app/api/payment/return/route.ts:6-7: "It gives no full version: only Stripe's event does.": the same rule is in migrations/1797552000000_subscriptions.sql:9 ("It gives no full version.") and lib/payment.ts:10-11 ("Only an event whose signature is Stripe's gives it."). Its owner is AD-7 (../architecture-notes.md:185-186), which lib/payment.ts enforces ("Put Knowledge in One Place"). Keep it in lib/payment.ts and drop the other two.
- lib/payment.ts:66: "The first two are in the log.": this reads as if "taken" logs nothing, which is wrong ("Document What Code Cannot Say"). Lines 81-82 log a "taken" event whose subscription is no account's, and one that gains the full version.
- lib/stripe.ts:72: "An event Stripe sent, and Stripe's id of the subscription it is about, or null when it is about none.": this is false for event types the product does not use ("Document What Code Cannot Say"). `subscriptionOf` (lines 91-102) gives null for every type but four, so `customer.subscription.created` gives null although it is about a subscription. lib/payment.ts:65-66 ("as it is stored, or is about nothing of ours") has the same gap: an event of an unused type about our own subscription is also "taken" and not stored.
- migrations/1797552000000_subscriptions.sql:13-15: "Stripe's own word: "active"; "past_due" after a failed charge, while Stripe still tries the card; "canceled" once ended, ...": this reads as the full list and is not ("Document What Code Cannot Say"). lib/payment.ts:21 itself tests for 'incomplete_expired', and the Stripe library's `Status` type also has incomplete, unpaid, paused and trialing. Line 22 has the same fault ("in Stripe's words: "cancellation_requested", "payment_failed""): Stripe's type also has payment_disputed and canceled_by_retention_policy. Say "such as", or name the ones the code acts on.
- lib/environment.ts:11: "RENDER_EXTERNAL_URL is the one Render gives the service; a local run sets BETTER_AUTH_URL.": this reads as if BETTER_AUTH_URL were for local runs only. ../DEPLOY.md:223-225 tells the owner to set it on the live service when the service answers at another address, and line 13 gives it precedence there too ("Document What Code Cannot Say"). render.yaml:35-36 also states the RENDER_EXTERNAL_URL half.
- lib/test-switches.ts:7-9: "The stand-ins for Google, the email service and Stripe (lib/google.ts, lib/email.ts, lib/stripe.ts) take the place of the real ones under the same setting.": the list of outside systems with a stand-in is kept by hand in four comments ("Put Knowledge in One Place"). The others are scripts/local-product.mjs:3, render.yaml:58 and tests/start-product.ts:3-4. This branch had to edit all four to add Stripe, and the next provider will need the same. Keep the list here and let the others say "the stand-ins". The pointer is also off, since Stripe's stand-in is in lib/stripe-stand-in.ts.
- render.yaml:49-55: "the test key, which starts with sk_test_ or rk_test_; the product refuses any other", "which starts with whsec_", "which starts with price_": these are copies ("Put Knowledge in One Place"). The key's prefixes and the refusal belong to `TEST_KEY` in lib/stripe.ts:17-18. All three forms are also in ../DEPLOY.md step 9 (lines 239-240, 243-244, 259), which lines 47-48 already point to. When live keys are allowed, this line goes stale. Say only what each value is.
- tests/payment.test.ts:1-2: "through the HTTP API (AD-2) on this run's fresh database (AD-4), with the stand-in in Stripe's place (lib/stripe-stand-in.ts).": this is not true of the whole file ("Document What Code Cannot Say"). The tests at lines 160-171 and 456-473 run on the live-like product, with its own database and no stand-in. "No request here goes to Stripe" holds there for another reason, the refused key, which tests/start-product.ts:4-5 gives. Say "most tests", as tests/sign-in.test.ts:2 does.
- tests/payment.test.ts:475: "Pays without Stripe's event being sent, and gives Stripe's id of the subscription, which no one at the product has.": this misdescribes the function ("Document What Code Cannot Say"). The id returned is not the one the payment made: line 479 makes up a new one, and lines 480-483 set a second subscription under it with the same metadata. The last clause hints at the reason without saying it. The function also does not hold the event back. The caller must first call `stripeWill({ accepts: true, sendsEvents: false })`, as lines 293 and 310 do, and the comment does not say so.
- lib/stripe-stand-in.ts:111: "Sends an event to the product's own address for events, signed as Stripe signs.": the code already says this ("Document What Code Cannot Say"). The name is `sendEvent`, and its short body shows the address, `generateTestHeaderString` and the `stripe-signature` header. Deleting the comment loses nothing.

**Not checked:** what the comments say of Stripe's web pages (event ordering, automatic retries, the renewal order at lib/stripe.ts:133-134), since I have no web access. Claims about the Stripe library were checked against the installed stripe 23.3.0.

**Read:** every listed line in all 26 files:
- app/api/habits/[habitId]/restore/route.ts
- app/api/habits/route.ts
- app/api/payment/events/route.ts
- app/api/payment/return/route.ts
- app/api/payment/route.ts
- app/api/test/stripe/pay/[pageId]/route.ts
- app/api/test/stripe/route.ts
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
