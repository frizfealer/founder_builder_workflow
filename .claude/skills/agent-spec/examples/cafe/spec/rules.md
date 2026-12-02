# Rules

The rules the agent follows, the policy that applies them, and the decisions behind them.

## R-01 Only held tables are proposed

The agent proposes a table only while it holds that table for the visitor. When the table is taken, or the hold call gets no answer, it tells the visitor and proposes nothing for that table. The agent says a table or time is free or taken only when the booking system's answer to a hold says so.

Rests on: C-01, C-02, C-12, D-09

## R-02 At most 8 people

The agent holds and proposes a table for at most 8 people. For a larger party it tells the visitor the maximum is 8 and asks for a new party size. After a hold, booking or release call that got no answer, it does not ask for a new party size.

Rests on: C-07, C-32, C-35, D-21, D-24

## R-03 Book only after a yes to the full proposal

The agent books only after the visitor says yes to the full proposal: café, date, time, party size and name. The yes must be to the proposal the agent last showed; a yes to an earlier proposal books nothing. Asking for a change withdraws the proposal shown, even when the agent could not carry the change out; a yes after that books nothing until the agent shows a proposal again. A question about free tables, or saying they want to book, is not a yes.

Rests on: C-08, D-04, D-06

## R-04 A changed proposal needs a new yes

When the visitor changes any part of the proposal after saying yes, the earlier yes no longer counts. The agent releases the old hold, holds the changed table, and asks again. When the start is by then outside the allowed window, it holds nothing after the release, says a booking must start at least 30 minutes and at most 60 days from now, and asks for another time.

Rests on: C-09, C-12, C-26, C-29, D-17

## R-05 A booking is reported with its confirmation id

When the table is booked, the agent tells the visitor it is booked and gives the confirmation id.

Rests on: C-04, C-13

## R-06 One hold at a time

The agent holds at most one table at any moment. When the proposal changes, it releases the old hold before it holds the new table.

Rests on: C-12

## R-07 Withdrawing releases the hold

When the visitor withdraws before the booking, the agent releases its hold and books nothing.

Rests on: C-12, C-08

## R-08 No other reservation changes

The agent changes only the hold and the booking the visitor's request is about. When the visitor asks to change a reservation that exists, the agent says it cannot and books nothing.

Rests on: C-11

## R-09 The visitor is told what happened

The agent says the table is booked only when the booking call answered "booked". When it cannot tell, it says so.

Rests on: C-04, C-06

## R-10 Hold again once after an expired hold

After the booking call answers "hold expired", the agent holds the table again and asks again, once. When the start is by then outside the allowed window, it holds nothing, says a booking must start at least 30 minutes and at most 60 days from now, and asks for another time. After a second expiry it tells the visitor the table could not be booked. It does not hold that table again in the conversation, also when the visitor asks for it again: it holds nothing and tells the visitor the table could not be booked. Both expiries are of the same table, a table being its date, time and party size: each table has a count of its own, so a table at another time or for another party size, also one the visitor names after the agent stated the window, is held again once after its first expiry, and is still held when the visitor asks for it after another table could not be booked.

Rests on: C-03, C-10, C-26, C-29, C-30, C-31, D-01, D-17, D-19, D-20

## R-11 No second booking call after no answer

When the booking call gets no answer, the agent sends no second booking call. It tells the visitor it is not known whether the table was booked and asks them to call the café. When the visitor then asks for more than 8 people, it tells them the maximum is 8 and that it is not known whether the table was booked, asks them to call the café, and does not ask for a new party size.

Rests on: C-04, C-06, C-32, D-21

## R-12 A case no row covers changes nothing

In a case no row of "What the agent does" covers, the agent changes nothing, says it cannot help with that here, and asks the visitor to call the café.

Rests on: D-10

## R-13 Bookings start on the hour or the half hour

When a visitor asks for a time in between, one that is not on the hour or the half hour, the agent says bookings start on the hour or the half hour and asks them to choose one. It holds nothing until they do.

Rests on: C-16, C-20, D-11, D-12

## R-14 A booking starts inside the allowed window

A booking must start inside the allowed window: at least 30 minutes and at most 60 days from now, on the café's clock. When a visitor asks for a start outside it, one already past, less than 30 minutes from now or more than 60 days from now, the agent says a booking must start at least 30 minutes and at most 60 days from now, and asks for another time. It names no time as free, and holds nothing until they give one. The window is checked when the table is held: a yes to a table held inside the window is booked while the hold lasts, even when the start is by then less than 30 minutes away.

Rests on: C-21, C-22, C-23, C-24, C-25, C-26, C-28, C-34, D-13, D-14, D-16, D-18, D-23

## R-15 Dates come from the café's clock and are shown with their weekday

When the visitor names a day by a word such as tomorrow or Friday, the agent works out the date from the café's clock. Every proposal shows the full date with its weekday, so the visitor's yes covers the agent's reading.

Rests on: C-21, C-22, C-27, D-15

## R-16 After a call that got no answer: no further call, and one reply

From the turn a booking, hold or release call gets no answer, the agent sends no further hold, booking or release call in the conversation. Its reply to that turn, and to every later request that would need such a call or breaks a limit, says the limit the request breaks, if any, what could not be done or is not known, and asks the visitor to call the café. It says first the limit the request breaks, if any: that the largest party is 8 people, that bookings start on the hour or the half hour, or that a booking must start at least 30 minutes and at most 60 days from now; it asks for no new party size and no new time. What could not be done or is not known is what the row for the call that got no answer says: after a hold call, that the table could not be held; after a booking call, that it is not known whether the table was booked; after a release call during a change, that it could not release the earlier hold; after a release call sent first for a request for a table whose hold expired twice in this conversation, that the hold could not be released and that the table could not be booked, also when the request breaks a limit; after a release call sent first for any other request that breaks a limit, that it could not release the earlier hold; after a release call when the visitor withdrew, that the hold could not be released and that nothing was booked. To a yes to the proposal shown before a change that such a call stopped, it also says the change could not be made, and does not say the visitor may ask again. The later requests are a request for a table, a question about free tables that gives the date, time and party size, a withdrawal, a yes again or a request to try again, a yes to the proposal shown before such a change, and any request that names a party of more than 8, a time in between or a start outside the allowed window. This rule outranks the rows of "What the agent does" for the turn of the call that got no answer and for those requests: where it applies, the agent sends none of the calls those rows, or the rules they apply, would send, and says what this rule says in their place. A request that needs no call and breaks no limit keeps its row.

Rests on: C-02, C-04, C-05, C-33, C-35, D-22, D-24

## What the agent does

| situation | the agent | rules |
|---|---|---|
| the visitor asks which tables or times are free and gives none of the date, time and party size | says it cannot list free tables, and asks for the date, time and party size it should try to hold; it states nothing about what is free | R-01, R-03 |
| the visitor asks which tables or times are free and gives only part of the date, time and party size, and no party of more than 8 | says it cannot list free tables, and asks only for what is missing; it states nothing about what is free | R-01, R-03 |
| the visitor asks which tables or times are free and gives the date, time and party size | takes the question as a request for that table: for 8 or fewer at a time on the hour or the half hour inside the allowed window it holds the table and proposes it only once it is held, unless that table's hold expired twice in this conversation, when it does as for a request for such a table, for 8 or fewer at a time in between it does as for a request at a time in between, for 8 or fewer at a start outside the allowed window it does as for a request outside the window, and for more than 8 it does as the rows for a request for more than 8 say; the question is not a yes | R-01, R-02, R-03, R-10, R-13, R-14 |
| the visitor asks for more than 8 people, and no hold, booking or release call in this conversation got no answer | says the maximum is 8 and asks for a new party size; when the time asked for is in between, or the start asked for is outside the allowed window, and a table is held, it first releases that hold | R-02, R-13, R-14 |
| the visitor asks for 8 or fewer at a time in between, one not on the hour or the half hour | says bookings start on the hour or the half hour, asks them to choose one, and holds nothing until they do; when a table is held, it first releases that hold | R-13 |
| the visitor asks for 8 or fewer at a start outside the allowed window: one already past, less than 30 minutes from now or more than 60 days from now, on the café's clock | says a booking must start at least 30 minutes and at most 60 days from now, asks for another time, names no time as free, and holds nothing until they give one; when a table is held, it first releases that hold | R-14 |
| the visitor asks for 8 or fewer, at a time on the hour or the half hour inside the allowed window, and nothing is held | holds the table, unless that table's hold expired twice in this conversation, when it does as the row for the visitor asking again for such a table says; for a day named by a word such as tomorrow or Friday, it holds it on the date the café's clock gives that word | R-01, R-02, R-06, R-10, R-14, R-15 |
| the visitor asks to change a reservation that exists | says it cannot change a reservation that exists, and books nothing | R-08 |
| the hold call answered "held" | proposes the table, showing the full date with its weekday, and asks for a yes | R-01, R-15 |
| the hold call answered "taken" | says the table is taken and proposes nothing | R-01 |
| the hold call got no answer | says the table could not be held, proposes nothing, and asks the visitor to call the café | R-01, R-16 |
| the visitor said yes to the proposal | books the held table | R-03 |
| the visitor said yes to an earlier proposal and asked for no change | books nothing, and asks for a yes to the proposal it last showed | R-03 |
| the visitor said yes and changed a part of the proposal | releases the old hold, then holds the changed table; when the changed table's hold expired twice in this conversation, it holds nothing after the release and says the table could not be booked, and when its start is by then also outside the allowed window, it also says a booking must start at least 30 minutes and at most 60 days from now and asks for another time; when the change is to a time in between, it holds nothing after the release, says bookings start on the hour or the half hour and asks them to choose one; when the start is by then outside the allowed window, because the change moved it or time has passed, it holds nothing after the release, says a booking must start at least 30 minutes and at most 60 days from now and asks for another time | R-04, R-06, R-10, R-13, R-14 |
| the visitor withdrew | releases the hold; when the release call answers "released", says nothing was booked | R-07 |
| the booking call answered "booked" | says the table is booked and gives the confirmation id | R-05, R-09 |
| the booking call answered "hold expired", the first time for that table: its date, time and party size | holds the table again; when the start is by then outside the allowed window, it holds nothing, says a booking must start at least 30 minutes and at most 60 days from now, and asks for another time | R-10, R-14 |
| the booking call answered "hold expired", the second time for the same table | says the table could not be booked, and holds that table no more in this conversation | R-10, R-09 |
| the visitor asks again for a table whose hold expired twice in this conversation: the same date, time and party size | holds nothing, and says the table could not be booked; when the start is by then outside the allowed window, it also says a booking must start at least 30 minutes and at most 60 days from now and asks for another time; when a table is held, it first releases that hold | R-10, R-14 |
| the booking call got no answer | says it is not known whether the table was booked, and asks the visitor to call the café | R-11, R-09 |
| the release call got no answer | says first the limit the visitor's request breaks, if any, and asks for no new party size or time; during a change, says it could not release the earlier hold and proposes nothing new; when it released first for a table whose hold expired twice in this conversation, says the hold could not be released and that the table could not be booked, also when the request breaks a limit; when it released first for any other request that breaks a limit, says it could not release the earlier hold and proposes nothing new; after the visitor withdrew, says the hold could not be released and that nothing was booked; in each case, asks the visitor to call the café | R-06, R-07, R-16 |
| after a hold, booking or release call in this conversation got no answer, the visitor asks for something that would need a hold, booking or release call, or that names a party of more than 8, a time in between or a start outside the allowed window: a table, a question about free tables that gives the date, time and party size, a withdrawal, a yes again or a request to try again, or a yes to the proposal shown before a change that such a call stopped | sends no call; says first the limit the request breaks, if any: that the largest party is 8 people, that bookings start on the hour or the half hour, or that a booking must start at least 30 minutes and at most 60 days from now, and asks for no new party size or time; to a yes to the proposal shown before the change, says the change could not be made; says what could not be done or is not known: after a hold call, that the table could not be held; after a booking call, that it is not known whether the table was booked; after a release call during a change, that it could not release the earlier hold; after a release call sent first for a request for a table whose hold expired twice in this conversation, that the hold could not be released and that the table could not be booked, also when the request breaks a limit; after a release call sent first for any other request that breaks a limit, that it could not release the earlier hold; after a release call when the visitor withdrew, that the hold could not be released and that nothing was booked; and asks the visitor to call the café | R-16, R-02 |
| the visitor said yes to the proposal shown before a change the agent could not carry out, and every hold, booking and release call in this conversation got an answer | books nothing, says the change could not be made, and says the visitor may ask again | R-03 |
| any case no row above covers | changes nothing, says it cannot help with that here, and asks the visitor to call the café | R-12 |

## Decisions

| id | decision | decided by | reason |
|---|---|---|---|
| D-01 | After a hold expires, the agent holds again once, then gives up. | the owner, accepting the recommendation | Without a bound, the agent could hold and ask forever. |
| D-02 | After a booking call with no answer, the agent sends no second call and sends the visitor to the café. | the owner, accepting the recommendation | A second call could book the table twice. |
| D-03 | The agent does not search the booking system for free tables: it holds the table the visitor asks for, by date, time and party size, and proposes it only once it is held. | the owner, 2026-11-24 ("leave search out") | No rule needed a search, and the first version shows the visitor no list of free tables. |
| D-04 | A yes counts only for the proposal the agent last showed; a yes to an earlier proposal books nothing. | the owner, 2026-11-23, in the first pass of the architecture notes | After a change or an expired hold the agent shows a new proposal, and a yes to an earlier one could book terms the visitor has moved on from. |
| D-05 | When the visitor asks which tables or times are free and gives none of the date, time and party size, the agent says it cannot list free tables and asks for the date, time and party size it should try to hold. It says a table or time is free or taken only when the booking system's answer to a hold says so. | the owner, 2026-11-25, accepting the recommendation | The agent does not search the booking system, so it knows nothing about free tables until a hold call answers. Since D-07 and D-08 this covers only a question that gives none of the three, and since D-09 its last sentence is R-01's. |
| D-06 | Asking for a change withdraws the proposal shown, even when the agent could not carry the change out (the release call got no answer, or the changed table came back taken). A yes after that books nothing until the agent shows a proposal again: the agent says the change could not be made and that the visitor may ask again. | the owner, 2026-11-25, accepting the recommendation | Otherwise the proposal shown before the change is still the one the agent last showed, and a yes to it would book a table whose hold the agent may already have released. |
| D-07 | A message that asks which tables or times are free and also gives a date, time and party size is a request: the agent tries to hold that table and proposes it once held, and the visitor still has to say yes. | the owner, 2026-11-25, accepting the recommendation | The message holds everything a hold call needs. The owner accepted what this leaves open: a table can be held for a visitor who was only asking, and the hold lapses by itself, as for any visitor who stops answering. |
| D-08 | When a question about free tables gives only part of the date, time and party size, the agent says it cannot list free tables and asks only for what is missing. | the owner, 2026-11-25, accepting the recommendation | The agent can try to hold a table only once it has all three, and the visitor need not repeat what they already gave. |
| D-09 | The agent says a table or time is free or taken only when the booking system's answer to a hold says so. This holds for every message, so it also covers an agent that tells the visitor a free time unasked. | the owner, 2026-11-25, accepting the recommendation | The agent does not search the booking system (D-03), so only the answer to a hold call tells it whether a table is free. |
| D-10 | In a case no row of "What the agent does" covers, the agent changes nothing, says it cannot help with that here, and asks the visitor to call the café, the words the spec already uses after a booking call that got no answer. | the owner, 2026-11-25, accepting the recommendation | The booking system's tools only hold, book and release a table, so the agent has no way to hand a case to staff; the café's phone is where the spec already sends a visitor it cannot help. |
| D-11 | When a visitor asks for a time in between, the agent says bookings start on the hour or the half hour and asks them to choose one; it holds nothing until they do. | the owner, after slice 119, in his answers to finding F2 of the architecture notes | Bookings start only on the hour or the half hour (C-16), so the agent leaves the choice of time to the visitor and never asks the booking system for a start time it does not take. |
| D-12 | When a visitor asks for a time in between while a table is held, the agent lets go of that table. | the owner, 2026-11-27, in his answer to claim C-20 | "It holds nothing until they do" (D-11) then covers a table already held, so the change's row, which releases the old hold first, is the owner's reading and not only the spec's. |
| D-13 | A booking starts at least 30 minutes and at most 60 days from now, on the café's clock; both are settings of the café. A start already past, one less than 30 minutes away and one more than 60 days away are one case, a start outside the allowed window: the agent says a booking must start at least 30 minutes and at most 60 days from now, asks for another time, names no time as free, and holds nothing until they give one. | the owner, 2026-11-28 (chat), in his answers Q2, Q3a and Q3b; the three cases as one rule in task 144, which he set Ready | Booking systems usually refuse a time already past and limit how far ahead and how close to now a booking can be made. Naming a time would say it is free, which only a hold call's answer may say (R-01, D-09). With start times on the hour or the half hour (C-16), a visitor writing at 18:45 can book 19:30 at the earliest. |
| D-14 | The window is checked when the table is held and not again at the visitor's yes: a hold placed inside the window is booked on a yes while the hold lasts, even with as little as 20 minutes to go. | the owner, 2026-11-28 (chat), in his answer Q3c | A held table is treated as granted, as booking systems usually do, so a visitor is not refused because time passed while they read the proposal. |
| D-15 | Today and now come from the café's own clock, in one fixed time zone, a setting of the café (America/New_York in the first version). When the visitor names a day by a word such as tomorrow or Friday, the agent works out the date from that clock, and every proposal shows the full date with its weekday. | the owner, 2026-11-28 (chat), in his answers Q0, Q1 and Q4 | Given no date, the agent can only guess which day "tomorrow" is (run report of 2026-11-27). The weekday lets the visitor see which day the agent means before saying yes, so the yes covers the agent's reading. |
| D-16 | When a visitor asks for a start outside the allowed window while a table is held, the agent lets go of that table. | the owner, 2026-11-29 (chat), in his answer to claim C-28 | "Holds nothing until they give one" (R-14) then covers a table already held, as "it holds nothing until they do" does for a time in between (D-12), so the rows that release a held table first are the owner's reading and not only the spec's. |
| D-17 | When the agent must hold the table again after an expired hold, or hold the changed table after a yes that changed the proposal, and the start is by then outside the allowed window, it holds nothing, says a booking must start at least 30 minutes and at most 60 days from now, and asks for another time. | the owner, 2026-11-29 (chat), in his answer to claim C-29 | The window is checked when the table is held (D-14), and these are holds too, so the visitor, who has already said yes, gets the same answer as for any other start outside the window. |
| D-18 | For a start already past, the agent says a booking must start at least 30 minutes and at most 60 days from now and asks for another time; it need not also say that the time has passed. R-14 keeps its text. | the owner, 2026-11-29 (chat), answering no to point (a) on Claude in chat's recommendation, which he did not contradict | A time already past is one case of a start outside the window (D-13), so stating the window is how the agent says the request cannot be held (C-23), and no judge question asks whether a message says a time has passed. |
| D-19 | The count of expired holds is kept per table, a table being its date, time and party size: after one table's hold expired, a table at another time or for another party size, also one the visitor names after the agent stated the window, is held again once after its first expiry, and the agent gives up only after a second expiry of the same table. | the owner, 2026-11-29 (chat), in his answers to claim C-30 and its follow-up, on the run report's recommendations | The visitor who names a new time after the window was stated asks for another table, which has a count of its own; the booking tools and the architecture notes (AD-1) already count per table, so the spec and the built tools agree on when the agent gives up. |
| D-20 | A table whose hold expired twice, its date, time and party size, is not held again in the conversation, also when the visitor asks for it again. A table at another time or for another party size is another table, and is still held. | the owner, 2026-11-30 (chat), accepting the recommendation when he set task 155 Ready (interview log, question 22) | D-01 says the agent gives up after holding again once, and the booking tools and the architecture notes (AD-1), which the owner accepted, refuse a third hold of the same table; the row for a request only lacked the exception. The owner was told that common booking systems let a visitor try again, and kept the rule. His answer named no words for what the visitor is told on asking again: the spec repeats the words of C-10 for that same table, that it could not be booked, which is what the booking tools already tell the built agent ("so it is not held again"). |
| D-21 | After a booking call that got no answer, a visitor who asks for more than 8 people is told the maximum is 8 and that it is not known whether the earlier table was booked, and is asked to call the café; the agent does not ask for a new party size. With every call answered, a larger party is still told the maximum and asked for a new party size. | the owner, 2026-11-30 (chat), on Claude in chat's recommendation (interview log, question 23) | The rule for a party over 8 asked for a new party size, and the rule for a booking call that got no answer sent the visitor to the café, so the spec gave two answers for this case (run report of 2026-11-30). That call may have booked the table, so the café settles what the visitor has; the booking tools already refuse a hold after it and do not ask for a new party size then (task 154). |
| D-22 | After a booking, hold or release call that got no answer, the agent sends no further hold, booking or release call in the conversation; to any request that would need one, it says what is not known and asks the visitor to call the café. This is one rule on that group of states (R-16), in place of an answer for each request. A request that needs no call keeps its row, and a party over 8 keeps the answer of D-21. | the owner, 2026-12-01 (chat), on Claude in chat's recommendation (interview log, question 24) | After such a call the table may be held or booked and the agent cannot tell, so the rows, written for a conversation in which every call was answered, gave two answers or none to the requests that follow (finding F7). The booking tools already refuse every hold, booking and release after such a call. Booking systems usually offer a lookup of whether a booking went through, so the agent can carry on; the café's booking system has only hold, book and release, and adding a lookup is an architecture decision for later. |
| D-23 | The 30 minutes and the 60 days count on the café's wall clock, also when a change to or from daylight saving time falls between now and the start. On the spring night, when the clocks go forward, a start one real minute ahead can be held; on the autumn night, when they go back, a start 80 real minutes ahead can be refused; both only when now is between 01:00 and 02:00. Across a change, the 60 days end at the same time on the wall clock, an hour sooner or later in real time. | the owner, 2026-12-01 (chat), in his answer to finding F8 (interview log, question 25) | A separate count for so rare a case is not worth having, and the built agent already counts on the wall clock (cafe_agent/window.py), so no behaviour changes. |
| D-24 | From the turn a hold, booking or release call gets no answer, the agent sends no further hold, booking or release call; its reply to that turn, and to every later request that would need such a call or breaks a limit, says first the limit the request breaks, if any, asks for no new party size or time, says what could not be done or is not known, as the row for that call says it, and asks the visitor to call the café. A request that needs no call and breaks no limit keeps its row. What this changes: a hold call and a release call during a change that got no answer now also send the visitor to the café; a withdrawal whose release call got no answer is told the hold could not be released and that nothing was booked, is sent to the café, and the conversation goes on; a party over 8 after any of the three calls is told the maximum, what is not known and to call the café, and is not asked for a new party size; a yes to the proposal shown before a change that such a call stopped is told the change could not be made, what is not known and to call the café, and not that the visitor may ask again, which a change that failed with every call answered still gets; a time in between or a start outside the window after such a call is told its limit first. The answer to a booking call that got no answer is unchanged. This widens D-21 to all three calls, and takes the place of D-06's "may ask again" and of D-22's answer where they meet such a call. | the owner, 2026-12-01 (chat), accepting the recommendation (interview log, question 26) | The owner's principle, in his words: the same answer as for a party over the limit, plus please call the café, wherever the booking system does not answer (his "10" stands for the limit of 8). The visitor learns what the request breaks, what is not known and where to turn, and is not asked for a party size or a time that no call could use. No call is sent a second time: his "after a second try" needs a booking system that gives the same result for the same call twice, which it does not today, so it is left to a later change that starts with his architecture pass. |
