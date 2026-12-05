# Habit tracker: decisions

Builders read this page in place of a spec. It is a draft for the owner and Claude to finish in
chat (task 208). Every line below is a **recommendation, not yet decided**. When the owner decides
a line, replace its marker with who decided it: `(owner, <date>)` or `(owner accepted the
recommendation, <date>)`.

## (a) Version 1

Use cases that are in, one line each (who, and what they want):

- A visitor wants to create an account and sign in. *(recommendation, not decided)*
- A user wants to add, rename, recolour, reorder and archive a habit. *(recommendation, not decided)*
- A user wants to check a habit off for today, and undo it. *(recommendation, not decided)*
- A user wants to check off or clear a past day. *(recommendation, not decided)*
- A user wants to see each habit's history as a grid of days, and its current streak. *(recommendation, not decided)*
- A user wants to pay for the full version on the website and cancel it. *(recommendation, not decided)*
- A user wants to delete their account. *(recommendation, not decided)*

Left out of version 1:

- Reminders and notifications. *(recommendation, not decided)*
- Sharing, friends and anything social. *(recommendation, not decided)*
- An iOS app, and widgets. *(recommendation, not decided)*
- Habits counted more than once a day, and habits on set weekdays only. *(recommendation, not decided)*
- Import and export. *(recommendation, not decided)*

## (b) Differences on purpose from the reference app

- The name is our own. *(recommendation, not decided)*
- The look is our own, picked from task 211's prototype. *(recommendation, not decided)*
- A website comes before any phone app. *(recommendation, not decided)*
- Payment is taken on the website, not through an app store. *(recommendation, not decided)*
- Data lives on our server, so a user signs in; the reference app keeps it on the phone. *(open: check against the reference description)*

## (c) Rules no screen shows

- **When a day ends:** a day is the user's calendar day in the time zone their browser reports at
  the check-in. A user who changes time zone keeps every day already recorded as it was. *(recommendation, not decided)*
- **A missed day:** a day with no check-in breaks the streak. Nothing else happens: no message, no
  penalty, and the user may still check the day off later. *(recommendation, not decided)*
- **A lapsed payment:** locks adding habits past the free limit and editing past days. Everything
  already recorded stays readable, and today's check-ins keep working. *(recommendation, not decided)*
- **Deleting an account:** removes the account, its habits and every check-in at once, and cancels
  any payment. Nothing is kept but what the payment provider must keep. *(recommendation, not decided)*
- **A check-in sent twice:** the second one changes nothing; a habit holds at most one check-in a day. *(recommendation, not decided)*
- **A call with no answer:** the page shows the check-in as not saved and offers to try again; it
  never shows a check-in the server did not store. *(recommendation, not decided)*

## (d) Outside systems

| System | Used for |
|---|---|
| A hosting service (Render, as the café uses) | Runs the website and its server. *(recommendation, not decided)* |
| A database | Holds accounts, habits and check-ins. *(recommendation, not decided)* |
| A payment provider (Stripe) | Takes payment and reports a lapsed or cancelled one. *(recommendation, not decided)* |
| An email service | Sends sign-in and password-reset mail. *(open: needed only if sign-in uses email)* |

## (e) The gap rule

Where this page is silent, a builder does what `reference-flows.md` says the reference app does.
Where that is silent too, it takes the most cautious behaviour, one that loses no user data and
takes no payment, and names the gap in its report. This is the product's rule, not the manager's
(task 198 measured a rule of this kind on the café, and it missed its bar). *(recommendation, not decided)*
