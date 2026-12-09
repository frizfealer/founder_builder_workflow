# Habit tracker scenarios: questions for the owner

Lines of `../decisions.md` the builder of the scenarios (task 215) found unclear or in
conflict with another line. The builder answered none. Each names the line, what was unclear, and
what the scenarios did until it was answered.

The owner answered all sixteen in chat on 2026-12-08. The answers are in `../decisions.md` only,
in the line each question names, marked "owner, 2026-12-08"; this file does not repeat them. The
"Meanwhile" sentences describe the scenarios before the answer.

**Q1. What a period is for a habit due on chosen days.** (a) use case 8: "The streak counts the
periods in which the goal was met"; (c) rule 4a: a check-in on a day that is not due "neither
extends nor breaks the streak". For a habit due on, say, Monday, Wednesday and Friday, is a period
each chosen day, or the week? Meanwhile: no scenario gives a streak number for such a habit; the
two rule 4a scenarios of file 04 say only that the streak stays as it was.
Answered in use case 8.

**Q2. How a count or measure day is cleared.** (c) rule 5d: "A measure accepts a positive number
with up to two decimals"; rule 5b: "an amount can be lowered"; use case 4: "marks or clears a past
day". Zero is not a positive number. Can the user enter 0 to clear a measure day, or is a day
cleared another way? Meanwhile: no scenario enters 0 or clears a count or measure day.
Answered in rules 5b and 5d.

**Q3. A tap with "add one" after the goal is reached.** (c) rule 5b: "'add one' adds one to
today's total". Once the daily goal is reached, does a tap still add one (9 of a goal of 8), and is
an amount above the goal kept? `reference-flows.md` says the reference app opens the editor
instead, and does not show whether it keeps an amount above the goal. Meanwhile: the count
scenarios stop at the goal.
Answered in rule 5b.

**Q4. Whether restoring or importing counts as adding an active habit.** (c) rule 8a: the offer to
pay "appears when a free user tries to add a fourth active habit"; rule 8: "The free limit counts
active habits only"; rule 11: "An import adds habits". When a free user with three active habits
restores an archived habit, or loads a file holding more habits, what happens? Meanwhile: no
scenario restores or imports past three active habits.
Answered in rule 8.

**Q5. How an import matches a habit in the file to one in the account.** (c) rule 11: "Where a day
is in both the file and the account, the larger amount is kept." Is it the same habit when the
user has renamed it since the file was made, or when the file comes from another account?
Meanwhile: the import scenarios load a file downloaded from the same account, with no habit
renamed.
Answered in rule 11.

**Q6. Which 90 days the history view shows, and where older days are marked.** (b) row "Name and
look": "the 90-day sheet with one row per habit"; (c) rule 4: "Any day from one year before today
to today". Does the history view show the 90 days ending today, and where does a user mark a day
more than 90 days back? Meanwhile: file 03 says the history view shows 90 days for each habit,
not which; file 04 says a day one year back can be marked, not where.
Answered in rule 4.

**Q7. One year before 29 February.** (c) rule 4: "Any day from one year before today". When today
is 29 February, is the oldest day that can be changed 28 February or 1 March of the year before?
Meanwhile: the scenarios use 5 March.
Answered in rule 4.

**Q8. A tap in a second open tab.** (c) rule 5: "Two open tabs cannot create two records for one
day"; rule 5b: "a tap marks the day done and a second tap undoes it". When one tab has marked a
yes-or-no habit done and a second tab still shows it not done, does a tap in the second tab mark it
done or undo it? Meanwhile: a `@gap` scenario in file 02 keeps it done, the cautious choice.
Answered in rule 5.

**Q9. A habit on a day it is not due.** (a) use cases 3 and 8; (c) rule 4a: "a check-in on another
day is allowed and shown". On a day a habit is not due, is it in the list of today's habits, and
does it look different there? Meanwhile: the scenarios say only that a check-in on such a day is
allowed and shown.
Answered in rule 4a.

**Q10. Which habits get a reminder email.** (c) rule 10: "only if that habit is not yet done that
day". Is a reminder sent on a day the habit is not due, for an archived habit, and for a habit that
is read-only after a lapsed payment (rule 7)? Meanwhile: the reminder scenarios use active habits
due every day. File 06's deletion scenario turns on a reminder for an archived habit and checks
only that no email is sent after the habit is deleted, which holds under either answer; if
archived habits get no reminder, that check cannot tell a deleted reminder from a kept one.
Answered in rule 10.

**Q11. A cancelled subscription.** (c) rule 7: "A lapsed payment"; (d): the payment provider
"reports a lapsed or cancelled one". Is a cancelled subscription treated as a lapsed payment, and
from when: at once, or at the end of the period already paid? Meanwhile: the scenarios cover a
lapsed payment only.
Answered in rule 7.

**Q12. The ready-made categories, and what a category does.** (a) use case 13: "from a ready-made
list or ones they create, as the reference app does. The ready-made list uses plain words of the
same kind with our own icons." Which words make our ready-made list? And does "as the reference
app does" include choosing a category to see only its habits? Meanwhile: no scenario names a
ready-made category, and a `@gap` scenario in file 13 has choosing a category show only its
habits, as `reference-flows.md` describes.
Answered in use case 13.

**Q13. Which changes count as a changed goal.** (c) rule 6: "A changed goal. The whole history is
counted again under the new goal." Does this also cover changing how often a habit is due to
another kind (every day to a number per week) or to other chosen days, and changing a measure's
daily goal? Meanwhile: the scenarios change a count's daily goal and a number per week only.
Answered in rule 6.

**Q14. "Starting at" in the price.** (b) row "Price": "Monthly and yearly only, starting at 3 US
dollars a month and 20 a year". Does "starting at" mean these are the prices at launch, or that a
dearer option exists beside them? Meanwhile: the scenarios show 3 US dollars a month and 20 a year
as the two prices.
Answered in section (b), row "Price".

**Q15. Where an archived habit is hidden.** (a) use case 6: "Archiving hides a habit and keeps its
history." Is an archived habit hidden from the history view as well as from the list of today's
habits? Meanwhile: the scenarios say only that it leaves the list of today's habits and is in the
list of archived habits.
Answered in use case 6.

**Q16. Which habits are the oldest after a lapsed payment.** (c) rule 7: "The three oldest active
habits keep working." Is a habit's age the day it was created, or the day it last became active,
for a habit restored from the archive? Meanwhile: the scenarios use habits created in a given order
and never archived before the lapse.
Answered in rule 7.
