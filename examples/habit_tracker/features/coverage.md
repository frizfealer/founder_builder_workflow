# Habit tracker scenarios: coverage, gaps and free choices

The `.feature` files in this folder state, as Given/When/Then sentences, what version 1 of the
habit tracker must do. They are the product's spec; `../decisions.md` keeps who decided each line
and why (task 215). One file per use case of section (a), numbered as the use case is. A rule of
section (c) sits in the file of the use case it acts on.

- **Tags.** Every scenario starts with `@planned`; the slice that builds it changes the tag to
  `@active` (`DECISIONS.md`, "Testing the built agent"). A scenario added by the slice that builds
  it starts with `@active`, as the three of file 07 that task 225 added for the owner's answers
  of 2026-12-10 do. `@uc<n>` is use case n of section (a), `@rule<n>` rule n of section (c),
  lettered sub-rules included (`@rule5b`). `@gap` marks a scenario that states what the decisions
  page does not; the gap list below names each one.
- **Outside systems and days.** A scenario that needs a certain day says so in a Given sentence
  ("Given today is Thursday 5 March 2026 in the account's time zone"). One that needs sign-in,
  email or payment says in a Given sentence what that system does, never which provider it is.
- **Questions.** Lines of the decisions page found unclear are in `questions.md`. The owner
  answered them on 2026-12-08; the answers are in `../decisions.md` only.

## Coverage table

Every use case and every rule has one or more scenarios. The scenarios of a use case or a rule are
the ones that carry its tag. The tags in the feature files are the one record of which scenario
states which item, so this table names the tag and copies no scenario title. To list an item's
scenarios with their titles and files, run from this folder `grep -A1 -w '@rule5a' *.feature`
with the tag in place of `@rule5a`.

| Item of decisions.md | Tag |
|---|---|
| Use case 1, create a habit | `@uc1` |
| Use case 2, check in for today and undo | `@uc2` |
| Use case 3, today's list and each habit's history | `@uc3` |
| Use case 4, mark or clear a past day | `@uc4` |
| Use case 5, current and best streak | `@uc5` |
| Use case 6, edit, archive, restore, reorder (and delete, rule 14) | `@uc6` |
| Use case 7, sign in, pay, three active habits free | `@uc7` |
| Use case 8, how often a habit is due | `@uc8` |
| Use case 9, export and import | `@uc9` |
| Use case 10, email reminder | `@uc10` |
| Use case 11, track by count | `@uc11` |
| Use case 12, track by measure | `@uc12` |
| Use case 13, categories | `@uc13` |
| Rule 1, when a day ends | `@rule1` |
| Rule 2, when a week starts | `@rule2` |
| Rule 3, when a streak breaks | `@rule3` |
| Rule 4, which days can be changed | `@rule4` |
| Rule 4a, a day that is not due | `@rule4a` |
| Rule 5, what is stored | `@rule5` |
| Rule 5a, a done day | `@rule5a` |
| Rule 5b, a tap | `@rule5b` |
| Rule 5c, the tracking mode | `@rule5c` |
| Rule 5d, a measure | `@rule5d` |
| Rule 6, a changed goal | `@rule6` |
| Rule 7, a lapsed payment | `@rule7` |
| Rule 8, the free limit | `@rule8` |
| Rule 8a, the offer to pay | `@rule8a` |
| Rule 9, deleting an account | `@rule9` |
| Rule 10, a reminder email | `@rule10` |
| Rule 11, an import | `@rule11` |
| Rule 12, a save that fails | `@rule12` |
| Rule 13, the best streak | `@rule13` |
| Rule 14, deleting a habit | `@rule14` |

Four lines of the page that are neither a use case nor a rule have no tag of their own. Each is
stated by scenarios of a use case, named here by title:

| Line of decisions.md | File | Scenarios |
|---|---|---|
| Section (b), row "Name and look": first screen and history view | 03 | The first screen is the list of today's habits; The history view shows each habit's history day by day |
| Section (b), row "Account": sign-in required, with Google or a link sent by email; a sign-in lasts 30 days from the last visit, the user can sign out, and one email address is one account | 07 | Sign-in is required; A visitor signs in with Google; A visitor signs in with a link sent by email; A link sent by email signs in once; A link sent by email stops working 15 minutes after it was sent; A sign-in lasts 30 days from the user's last visit; The same email address through Google and through a link is one account; A signed-in user can sign out |
| Section (b), rows "Payment" and "Price", and "No lifetime price" | 07 | The free version allows three active habits, and a fourth brings the offer to pay; The prices are shown in settings, where the full version is offered; A user pays for the full version on the website |
| Section (a), "A done habit stays in place" | 03 | A done habit stays in place |

## Not stated

No use case and no rule is left without a scenario. These lines of the page are stated by no
scenario, with the reason.

| Line of decisions.md | Reason |
|---|---|
| (c) Rule 14: deleting a habit removes its reminders too | Nothing the user sees can show it: only an archived habit can be deleted, an archived habit gets no reminder email (rule 10), and a deleted habit cannot be restored. A check that no email follows would pass whether or not the reminder was removed (owner, 2026-12-08: the step of file 06 that checked it was removed from the scenario, since it could not fail) |
| (a) Use case 13: renaming and deleting a category the user created are left out of version 1 | A feature version 1 does not have |
| (a) Left out of version 1: notes on a check-in, widgets, themes, browser notices, an iOS app, backup to the user's Google Drive | Each is a feature version 1 does not have; a scenario cannot usefully show that something is missing. The last item of the list, reading other apps' export files, is stated in file 09 |
| (a) Also left out: the reference app's choice of what to do with habits already done today; its quit kind of habit, and a habit to quit tracked as a yes-or-no habit | The same: features left out. "A done habit stays in place" is stated in file 03; tracking a habit to quit as yes or no is advice to the user, not behaviour |
| (a) Use case 7: "the number is a guess to revise once real users arrive" | A note on the value three, not behaviour |
| (a) Use case 13: "The ready-made list uses plain words of the same kind with our own icons" | Which icons the list has is look, not behaviour. The twelve categories the page names are stated in file 13 |
| (a) Build order, steps 1 to 8 | The order of work, not behaviour. Each slice takes the scenarios of the use cases its step names |
| (b) Row "Name and look": the reference app's look, our own name decided later, the working name, version A and version B as looks, version C left out | Name and look are seen by the owner's eye, not stated in sentences. What the two screens hold is stated in file 03 |
| (b) Row "Platform": a website first, an iOS app after | Every scenario runs on the website; the iOS app is not in version 1 |
| (b) Row "Account": "data in our own database"; the reference app's account and data | Where data is kept is not seen by the user |
| (b) "No lifetime price, because a website has a hosting cost for each user" | The reason is not behaviour; the absence of a lifetime price is stated in file 07 |
| (c) Rule 2: "There is no setting per user" | The absence of a setting; Monday is stated in file 08 |
| (c) Rule 5: "One record per habit per day, holding an amount. A yes-or-no habit stores 1" | How a check-in is stored is not seen by the user. What the user sees of it is stated: one amount for each habit and day after taps in two open tabs (file 02), and no duplicate after the same file is imported twice (file 09) |
| (c) Rule 9: "The payment provider keeps its own records. Database backups hold the data until they expire; the architecture pass sets that time" | Neither is seen by the user; the backup time is risk R2 of the architecture notes |
| (c) Rule 13: "Version 1 has no statistics screen, so no count of completions and no chart by month" | The absence of a screen |
| (d) Outside systems, the whole table | It names systems, not behaviour. Google sign-in, the email service and the payment provider appear in Given sentences of files 07 and 10; the hosting service, the database and its backups are not seen by the user |
| (e) The gap rule | A rule for builders, not behaviour; a scenario it fills is tagged @gap and listed in the gap list below, which has none |

## Gap list

No scenario carries the `@gap` tag. The first version had eight scenarios that stated behaviour
`decisions.md` did not; the owner accepted each on 2026-12-08 and each is now a line of that
page. A scenario a later change adds for behaviour the page does not state is tagged `@gap` and
listed here with the gap it fills, following the page's gap rule.

## Free choices

Example values the decisions page does not give. A slice may change any of them without asking;
it keeps every value the page gives.

| Kind | Values used |
|---|---|
| Habit names | Names of 50 and 51 characters; "Read", "Read a book", "Walk", "Water", "Stretch", "Swim", "Run", "Piano", "Cycle", "Meditate" |
| Colours and icons | green, blue; the icon of a book |
| A category the user creates | "Languages". The ready-made categories "study" and "evening" used in file 13 are two of the page's twelve |
| Dates, and which day is today | Every date in the files: days of January, February and March 2026, Tuesday 4 and Wednesday 5 March 2025, Saturday 27 and Sunday 28 February 2027, Tuesday 29 February 2028, Monday 30 and Tuesday 31 March and Wednesday 1 April 2026, Friday 17 April and Monday 18 May 2026. The weekday beside each date is the true one |
| Times of day | 23:30, 00:10, 20:00, 20:30, 10:00, 10:16 |
| Time zones | Tokyo, New York |
| Email address | "ana@example.com" |
| Count amounts | 3, 4, 5, 6 and 7, below the daily goal of 8; the goal 6 a changed goal is set to. 9 of a goal of 8 is the page's (rule 5b) |
| Measure units, goals and amounts | "km" with a daily goal of 10; "minutes" with a daily goal of 20; the amounts 0.5, 3, 4, 5.25, 6, 7, 10 and 90; the goal 6 a changed goal is set to; the refused amounts 5.125 and -2; the refused count totals 2.5 and -1 |
| How often a habit is due | Monday, Wednesday and Friday; Saturday and Sunday; Tuesday; Thursday; 2 and 3 per week; 10 per month |
| Numbers of habits | Two active and five archived; one active and one archived; five active habits after a lapsed payment |
| Files | A file the user downloaded at a given time; a file the habit tracker did not export |

Streak numbers are not choices: each follows from the days given and the page's rules. The
following values are the page's and appear unchanged: three active habits, a fourth active habit,
the three oldest active habits (use case 7, rules 7, 8, 8a); one year before today, no future day
(rule 4); neither extends nor breaks the streak (rule 4a); no undo (rule 14); one other place
only (rule 8a); Monday (rule 2); midnight in the account's time zone (rule 1); 3 US dollars a
month and 20 a year, no lifetime price (section (b)); the full version (use case 7, rule 8a); the
"on tap" setting, "add one", "enter total" and the editor (rule 5b); a daily goal of 8 (use case
11); partly filled (rule 5a); a positive number with up to two decimals (rule 5d); one reminder,
whole hours, one click (rule 10); read-only (rule 7); 90 days, and a sign-in that lasts 30 days
from the last visit (section (b)); a short message (rule 12).

## Words of the page that name a screen part

The scenarios name no screen part. Where a line of the page does, the sentence says what the user
sees instead: rule 12's tile becomes the habit's state for the day; rule 8a's sheet and its button
become "the offer to pay" and "leads to the payment page"; its row in settings becomes "in
settings, where the full version is offered"; section (b)'s sheet with one row per habit becomes
"the history view shows 90 days for each habit". Kept as the page writes them: "tap" (rule 5b's
word for the action that checks a habit in), "the editor" (where rule 5b has an amount typed), two
open tabs (rule 5), and the places the page names: the list of today's habits, the history view,
the list of archived habits, settings and the payment page. "Google" is kept because section (b)
gives it as the sign-in the user chooses; no scenario names a provider the architecture pass picks.
