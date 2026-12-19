COMMENTS: 19 findings

Paths are relative to `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-266/examples/habit_tracker/web/`.

**The comment says something the code or its owner does not**

- lib/stripe-stand-in.ts:155-157: "The report is the one Stripe sent in the owner's sandbox on 2026-12-18: "lapsed", ... is customer.subscription.deleted ...; "cancelled" is customer.subscription.updated, with the cancellation set for the end of the period paid.": Put Knowledge in One Place. The owners of this fact (tasks/266.json notes, "SEEN WITH STRIPE'S TEST CLOCK", and DEPLOY.md:90-91) record only the failing card in the sandbox. Neither records a user's cancellation there, so the claim holds for "lapsed" only. The event types and reasons also repeat the body of endSubscription just below.
- tests/ended-payment.test.ts:3-5: "The database is read for a check-in that should not have been stored, and written only to make what no request can: a subscription that ended before this was built, and an account that had more than three active habits before the free limit existed.": Document What Code Cannot Say (wrong). The read at lines 134-136 checks that five check-ins are still stored, and line 69 reads the subscription's id. A third kind of write, at line 486, sets `stripe_customer_id = 'cus_none'`.
- app/archived/page.tsx:16-19: "... but for a user with more active habits than the free version allows: the list would archive the habits rule 7 keeps readable, so nothing else happens.": Put Knowledge in One Place. The reason is written again in lib/habits.ts:537-539, its owner. "Nothing else happens" is also wrong: line 86 shows the message "... was not restored: the free version allows 3 active habits."
- app/archived/page.tsx:19-20: "It shows only what the server answered and holds no rule: the server alone decides what can be deleted or restored.": Document What Code Cannot Say (made stale by this change). The page now compares `habits.length > FREE_ACTIVE_HABITS` itself at line 85, the condition chooseActiveHabits enforces as "too-many-active".
- app/page.tsx:29-30: "When habits are read-only and the user has not chosen which keep working, a warning above the list offers to pay or to choose (rule 7).": Put Knowledge in One Place. The owner is `readOnlyWarning` in lib/habits.ts:56-58. This copy already differs: it leaves out "not while their payment is being confirmed". The page only reads the flag.
- app/api/test/stripe/report/route.ts:7-8: "Answers 200, once the product has had the event, with ...": Document What Code Cannot Say (wrong in one case). While a test has set "sendsEvents": false, `report` in lib/stripe-stand-in.ts holds the event and the route answers 200 without the product having had it (test-handover.md:944 says so).
- lib/payment.ts:12-13: "Only an event whose signature is Stripe's changes what is stored of a subscription": Document What Code Cannot Say (wrong as written). In the same file, returnedFromPayment (line 91) and closeOpenPage (line 84) update a `subscriptions` row's page_status with no event, which can make the account "confirming". Architecture notes AD-7 owns the narrower fact: only events change whether an account has paid.
- app/choose-habits.tsx:9-10: "or which keep working when a payment has ended (rule 7)": Put Knowledge in One Place. This is narrower than its owner, lib/habits.ts:23-24. An account that never paid and had more habits before the limit gets this list too, as app/read-only-warning.tsx:5-6 says.
- tests/offer-on-pages.test.ts:302: "A user with five active habits, Read the oldest, whose payment then ended as Stripe reports it.": Document What Code Cannot Say (wrong for one argument). With "cancelled" the full version goes on until the end of the period paid, and the tests at lines 361-373 and 405-411 rely on that.

**The same fact in two or more places**

- app/full-version.tsx:9-10 and app/full-version.tsx:91: "the button of a user who has paid to the page of Stripe's on which they cancel or change their card" / "The button to the page of Stripe's on which the user cancels or changes their card": Put Knowledge in One Place. It is written twice in one file, and what that page offers is written again in lib/payment.ts:63, lib/stripe.ts:114 and app/api/payment/manage/route.ts:5-6. The owners are spec.md, "Build step 4", point 4, and the portal setting in DEPLOY.md, step 9.
- app/todays-habits.tsx:12-13 and app/todays-habits.tsx:62: "it has "Archive" in place of "Edit" (rule 7)" / "or its "Archive", which only a read-only habit has": Put Knowledge in One Place. The file header and the component's doc state one fact, which HabitRow's JSX also shows.
- tests/ended-payment.test.ts:30: "So that a visitor without a sign-in is no one.": Put Knowledge in One Place. The sentence and the helper under it are a copy of tests/payment.test.ts:34-37. The shared place is tests/users.ts or tests/visitor.ts.

**The code already says it**

- lib/stripe-stand-in.ts:48: "A page of the customer portal's, opened for one customer.": Document What Code Cannot Say. It restates `PortalPage` and its `customerId`.
- lib/stripe-stand-in.ts:57: "The events not sent yet.": Document What Code Cannot Say. It restates `held`, which the settings' doc at line 21 already explains.
- lib/habits.ts:37: "Whether a habit that is not archived is read-only (rule 7).": Document What Code Cannot Say. It restates `readOnly: boolean`. The rule and its limit to active habits are in the file's header, lines 23-26.
- tests/ended-payment.test.ts:242: "Should count Read, archived and restored after Stretch was created, as the oldest: its age is the day it was created.": Document What Code Cannot Say. It repeats the test's name, "the three oldest by creation work whatever was moved, archived and restored since", and spec.md rule 7.

**History, or a condition the code does not have**

- lib/stripe-stand-in.ts:122: "whether or not the user has paid before": Document What Code Cannot Say. `pay` knows nothing of a user, so the clause denies a check that is not there. It comes from the task's notes ("a payment accepted from a user who paid before").
- lib/account-version.ts:8: "and one that ended before this rule was built counts too": Document What Code Cannot Say. It tells the order in which slices were built. "It is told anew each time", in the same sentence, already gives the lasting reason.
- tests/payment.test.ts:487: "Should have shown the owner, on 2026-12-18, that an amount stood in the place of a price's id.": Document What Code Cannot Say. It tells an incident whose owner is tasks/266.json, notes, point (c), and not what the test holds. What a reader lacks is that `amount` is Stripe's real message for a price setting that holds an amount.

**Read:** every listed line in these 35 files was judged.
- app/api/habits/[habitId]/categories/route.ts, app/api/habits/[habitId]/days/[date]/route.ts, app/api/habits/[habitId]/route.ts, app/api/habits/active/route.ts, app/api/habits/working/route.ts
- app/api/payment/manage/route.ts, app/api/payment/route.ts
- app/api/test/stripe/portal/[portalId]/route.ts, app/api/test/stripe/report/route.ts, app/api/test/stripe/route.ts, app/api/test/stripe/v1/billing_portal/sessions/route.ts
- app/archived/page.tsx, app/check-in.ts, app/choose-habits.tsx, app/client.ts, app/full-version.tsx, app/history-sheet.tsx, app/history/page.tsx, app/look.css, app/page.tsx, app/read-only-warning.tsx, app/settings/page.tsx, app/todays-habits.tsx
- lib/account-version.ts, lib/clock.ts, lib/habits.ts, lib/payment.ts, lib/stripe-stand-in.ts, lib/stripe.ts
- migrations/1797638400000_chosen-habits.sql
- tests/ended-payment.test.ts, tests/offer-on-pages.test.ts, tests/payment.test.ts, tests/start-product.ts, tests/stripe.ts

I checked facts against spec.md, DEPLOY.md (from line 80), test-handover.md (from line 805), AD-7 in architecture-notes.md, web/README.md, migrations/1797552000000_subscriptions.sql, scripts/local-product.mjs, lib/full-version.ts, and tasks 265 and 266. I did not open the Stripe pages the comments link to. The claim in lib/account-version.ts:47-48, that Stripe charges up to an hour after a period begins, names no source and I did not check it.
