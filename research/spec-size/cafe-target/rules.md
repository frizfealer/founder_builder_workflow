# Rules

The rules the agent follows, the policy that applies them, and the decisions behind them. A row of "What the agent does" says which rule answers a situation and does not repeat the rule; a decision says who chose it and why, and does not repeat the rule either.

## R-01 Only held tables are proposed

The agent proposes a table only while it holds that table for the visitor. When the table is taken, or the hold call gets no answer, it tells the visitor and proposes nothing for that table. The agent says a table or time is free or taken only when the booking system's answer to a hold says so.

Rests on: C-01, C-02, D-09, D-29

## R-02 At most 8 people

The agent holds and proposes a table for at most 8 people. For a larger party it tells the visitor the maximum is 8 and asks for a new party size. After a hold, booking or release call that got no answer, it does not ask for a new party size.

Rests on: D-24, D-25

## R-03 Book only after a yes to the full proposal

The agent books only after the visitor says yes to the full proposal: café, date, time, party size and name. The yes must be to the proposal the agent last showed; a yes to an earlier proposal books nothing. Asking for a change withdraws the proposal shown, even when the agent could not carry the change out; a yes after that books nothing until the agent shows a proposal again. A question about free tables, or saying they want to book, is not a yes.

Rests on: D-04, D-06, D-26

## R-04 A changed proposal needs a new yes

When the visitor changes any part of the proposal after saying yes, the earlier yes no longer counts. The agent releases the old hold, holds the changed table, and asks again. When the start is by then outside the allowed window, it holds nothing after the release, says a booking must start at least 30 minutes and at most 60 days from now, and asks for another time.

Rests on: D-14, D-17, D-27, D-29

## R-05 A booking is reported with its confirmation id

When the table is booked, the agent tells the visitor it is booked and gives the confirmation id.

Rests on: C-04, D-30

## R-06 One hold at a time

The agent holds at most one table at any moment. When the proposal changes, it releases the old hold before it holds the new table.

Rests on: D-29

## R-07 Withdrawing releases the hold

When the visitor withdraws before the booking, the agent releases its hold and books nothing.

Rests on: D-26, D-29

## R-08 No other reservation changes

The agent changes only the hold and the booking the visitor's request is about. When the visitor asks to change a reservation that exists, the agent says it cannot and books nothing.

Rests on: D-28

## R-09 The visitor is told what happened

The agent says the table is booked only when the booking call answered "booked". When it cannot tell, it says so.

Rests on: C-04, D-02

## R-10 Hold again once after an expired hold

After the booking call answers "hold expired", the agent holds the table again and asks again, once. When the start is by then outside the allowed window, it holds nothing, says a booking must start at least 30 minutes and at most 60 days from now, and asks for another time. After a second expiry it tells the visitor the table could not be booked. It does not hold that table again in the conversation, also when the visitor asks for it again: it holds nothing and tells the visitor the table could not be booked. Both expiries are of the same table, a table being its date, time and party size: each table has a count of its own, so a table at another time or for another party size, also one the visitor names after the agent stated the window, is held again once after its first expiry, and is still held when the visitor asks for it after another table could not be booked.

Rests on: C-03, D-01, D-14, D-17, D-19, D-20

## R-11 No second booking call after no answer

When the booking call gets no answer, the agent sends no second booking call. It tells the visitor it is not known whether the table was booked and asks them to call the café. When the visitor then asks for more than 8 people, it tells them the maximum is 8 and that it is not known whether the table was booked, asks them to call the café, and does not ask for a new party size.

Rests on: C-04, D-02, D-24

## R-12 A case no row covers changes nothing

In a case no row of "What the agent does" covers, the agent changes nothing, says it cannot help with that here, and asks the visitor to call the café.

Rests on: D-10

## R-13 Bookings start on the hour or the half hour

When a visitor asks for a time in between, one that is not on the hour or the half hour, the agent says bookings start on the hour or the half hour and asks them to choose one. It holds nothing until they do.

Rests on: C-16, D-11, D-12

## R-14 A booking starts inside the allowed window

A booking must start inside the allowed window: at least 30 minutes and at most 60 days from now, on the café's clock. When a visitor asks for a start outside it, one already past, less than 30 minutes from now or more than 60 days from now, the agent says a booking must start at least 30 minutes and at most 60 days from now, and asks for another time. It names no time as free, and holds nothing until they give one. The window is checked when the table is held: a yes to a table held inside the window is booked while the hold lasts, even when the start is by then less than 30 minutes away.

Rests on: D-13, D-14, D-15, D-16, D-18, D-23

## R-15 Dates come from the café's clock and are shown with their weekday

When the visitor names a day by a word such as tomorrow or Friday, the agent works out the date from the café's clock. Every proposal shows the full date with its weekday, so the visitor's yes covers the agent's reading.

Rests on: D-15

## R-16 After a call that got no answer: no further call, and one reply

From the turn a booking, hold or release call gets no answer, the agent sends no further hold, booking or release call in the conversation. Its reply to that turn, and to every later request that would need such a call or breaks a limit, says the limit the request breaks, if any, what could not be done or is not known, and asks the visitor to call the café. It says first the limit the request breaks, if any: that the largest party is 8 people, that bookings start on the hour or the half hour, or that a booking must start at least 30 minutes and at most 60 days from now; it asks for no new party size and no new time. What could not be done or is not known is what the row for the call that got no answer says: after a hold call, that the table could not be held; after a booking call, that it is not known whether the table was booked; after a release call during a change, that it could not release the earlier hold; after a release call sent first for a request for a table whose hold expired twice in this conversation, that the hold could not be released and that the table could not be booked, also when the request breaks a limit; after a release call sent first for any other request that breaks a limit, that it could not release the earlier hold; after a release call when the visitor withdrew, that the hold could not be released and that nothing was booked. To a yes to the proposal shown before a change that such a call stopped, it also says the change could not be made, and does not say the visitor may ask again. The later requests are a request for a table, a question about free tables that gives the date, time and party size, a withdrawal, a yes again or a request to try again, a yes to the proposal shown before such a change, and any request that names a party of more than 8, a time in between or a start outside the allowed window. This rule outranks the rows of "What the agent does" for the turn of the call that got no answer and for those requests: where it applies, the agent sends none of the calls those rows, or the rules they apply, would send, and says what this rule says in their place. A request that needs no call and breaks no limit keeps its row.

Rests on: C-02, C-04, C-05, D-24

## What the agent does

| situation | the agent | rules |
|---|---|---|
| the visitor asks which tables or times are free and gives none of the date, time and party size | says it cannot list free tables, and asks for the date, time and party size it should try to hold; it states nothing about what is free | R-01, R-03 |
| the visitor asks which tables or times are free and gives only part of the date, time and party size, and no party of more than 8 | says it cannot list free tables, and asks only for what is missing; it states nothing about what is free | R-01, R-03 |
| the visitor asks which tables or times are free and gives the date, time and party size | takes the question as a request for that table, and does as the row for that request says; the question is not a yes | R-01, R-02, R-03, R-10, R-13, R-14 |
| the visitor asks for more than 8 people, and no hold, booking or release call in this conversation got no answer | says the maximum is 8 and asks for a new party size; when the time asked for is in between, or the start asked for is outside the allowed window, and a table is held, it first releases that hold | R-02, R-13, R-14 |
| the visitor asks for 8 or fewer at a time in between, one not on the hour or the half hour | says bookings start on the hour or the half hour, asks them to choose one, and holds nothing until they do; a table it holds is let go of first | R-13 |
| the visitor asks for 8 or fewer at a start outside the allowed window: one already past, less than 30 minutes from now or more than 60 days from now, on the café's clock | says a booking must start at least 30 minutes and at most 60 days from now, asks for another time, names no time as free, and holds nothing until they give one; a table it holds is let go of first | R-14 |
| the visitor asks for 8 or fewer, at a time on the hour or the half hour inside the allowed window, and nothing is held | holds the table, on the date the café's clock gives for a day named by a word such as tomorrow or Friday; a table whose hold expired twice is not held, as the row for asking again for such a table says | R-01, R-02, R-06, R-10, R-14, R-15 |
| the visitor asks to change a reservation that exists | says it cannot change a reservation that exists, and books nothing | R-08 |
| the hold call answered "held" | proposes the table, showing the full date with its weekday, and asks for a yes | R-01, R-15 |
| the hold call answered "taken" | says the table is taken and proposes nothing | R-01 |
| the hold call got no answer | proposes nothing, and gives the reply after a call that got no answer: the table could not be held, please call the café | R-01, R-16 |
| the visitor said yes to the proposal | books the held table | R-03 |
| the visitor said yes to an earlier proposal and asked for no change | books nothing, and asks for a yes to the proposal it last showed | R-03 |
| the visitor said yes and changed a part of the proposal | releases the old hold, then holds the changed table; when the changed table's hold expired twice, its time is in between or its start is by then outside the allowed window, it holds nothing after the release and answers as for a request for such a table | R-04, R-06, R-10, R-13, R-14 |
| the visitor withdrew | releases the hold; when the release call answers "released", says nothing was booked | R-07 |
| the booking call answered "booked" | says the table is booked and gives the confirmation id | R-05, R-09 |
| the booking call answered "hold expired", the first time for that table: its date, time and party size | holds the table again; when the start is by then outside the allowed window, it holds nothing and answers as for a request outside the window | R-10, R-14 |
| the booking call answered "hold expired", the second time for the same table | says the table could not be booked, and holds that table no more in this conversation | R-10, R-09 |
| the visitor asks again for a table whose hold expired twice in this conversation: the same date, time and party size | holds nothing, and says the table could not be booked; when the start is by then outside the allowed window, it also says a booking must start at least 30 minutes and at most 60 days from now and asks for another time; a table it holds is let go of first | R-10, R-14 |
| the booking call got no answer | gives the reply after a call that got no answer: it is not known whether the table was booked, please call the café | R-11, R-09, R-16 |
| the release call got no answer | proposes nothing new, and gives the reply after a call that got no answer: the limit the visitor's request breaks, if any, what could not be released, and please call the café | R-06, R-07, R-16 |
| after a hold, booking or release call in this conversation got no answer, the visitor asks for something that would need such a call, or that names a party of more than 8, a time in between or a start outside the allowed window | sends no call, and gives the reply after a call that got no answer | R-16, R-02 |
| the visitor said yes to the proposal shown before a change the agent could not carry out, and every hold, booking and release call in this conversation got an answer | books nothing, says the change could not be made, and says the visitor may ask again | R-03 |
| any case no row above covers | changes nothing, says it cannot help with that here, and asks the visitor to call the café | R-12 |

## Decisions

| id | decision | decided by | reason |
|---|---|---|---|
| D-01 | After a hold expires, the agent holds again once, then gives up. | the owner, accepting the recommendation (interview log, question 6) | Without a bound, the agent could hold and ask forever. |
| D-02 | After a booking call with no answer, the agent sends no second call and sends the visitor to the café. | the owner, accepting the recommendation (interview log, question 7) | A second call could book the table twice. |
| D-03 | The agent does not search the booking system for free tables: it holds the table the visitor asks for and proposes it only once it is held. | the owner, 2026-11-24 ("leave search out") | No rule needed a search, and the first version shows the visitor no list of free tables. |
| D-04 | A yes counts only for the proposal the agent last showed. | the owner, 2026-11-23, in the first pass of the architecture notes | After a change or an expired hold the agent shows a new proposal, and a yes to an earlier one could book terms the visitor has moved on from. |
| D-05 | Asked which tables or times are free with none of the date, time and party size, the agent says it cannot list free tables and asks for all three. | the owner, 2026-11-25, accepting the recommendation | The agent does not search the booking system (D-03), so it knows nothing about free tables until a hold call answers. |
| D-06 | Asking for a change withdraws the proposal shown, even when the change could not be carried out, for example when the changed table came back taken. The visitor is told the change could not be made and that they may ask again. | the owner, 2026-11-25, accepting the recommendation | Otherwise a yes to the proposal shown before the change would book a table whose hold the agent may already have released. |
| D-07 | A question about free tables that gives the date, time and party size is a request for that table; the visitor still has to say yes. | the owner, 2026-11-25, accepting the recommendation | The message holds everything a hold call needs. The owner accepted what this leaves open: a table can be held for a visitor who was only asking, and the hold lapses by itself, as for any visitor who stops answering. |
| D-08 | A question about free tables that gives only part of the date, time and party size is asked only for what is missing. | the owner, 2026-11-25, accepting the recommendation | The agent can try to hold a table only once it has all three, and the visitor need not repeat what they already gave. |
| D-09 | The agent says a table or time is free or taken only when the answer to a hold says so, in every message, also unasked. | the owner, 2026-11-25, accepting the recommendation | The agent does not search the booking system (D-03), so only the answer to a hold call tells it whether a table is free. |
| D-10 | The case no row covers: the agent changes nothing, says it cannot help with that here, and asks the visitor to call the café. | the owner, 2026-11-25, accepting the recommendation | The booking system's tools only hold, book and release a table, so the agent has no way to hand a case to staff; the café's phone is where the spec already sends a visitor it cannot help. |
| D-11 | For a time in between, the agent leaves the choice of time to the visitor and holds nothing until they choose. | the owner, after slice 119, in his answers to finding F2 of the architecture notes | Bookings start only on the hour or the half hour (C-16), so the agent never asks the booking system for a start time it does not take. |
| D-12 | A time in between asked for while a table is held lets go of that table. | the owner, 2026-11-27 (interview log, question 9) | "It holds nothing until they do" then covers a table already held, so letting go of it first is the owner's reading and not only the spec's. |
| D-13 | A booking starts at least 30 minutes and at most 60 days from now, on the café's clock; both are settings of the café. A start already past, too soon or too far ahead is one case with one answer. | the owner, 2026-11-28 (interview log, questions 12 to 14); the three cases as one rule in task 144, which he set Ready | Booking systems usually refuse a time already past and limit how far ahead and how close to now a booking can be made. Naming a time would say it is free, which only a hold call's answer may say (D-09). With start times on the hour or the half hour (C-16), a visitor writing at 18:45 can book 19:30 at the earliest. |
| D-14 | The window is checked when the table is held and not again at the visitor's yes, so a booking can be confirmed with as little as 20 minutes to go: 30 minutes less the 10-minute hold (C-03). | the owner, 2026-11-28 (interview log, question 15) | A held table is treated as granted, as booking systems usually do, so a visitor is not refused because time passed while they read the proposal. |
| D-15 | Today and now come from the café's own clock, in one fixed time zone, a setting of the café (America/New_York in the first version). A day named by a word is worked out from that clock, and every proposal shows the full date with its weekday. | the owner, 2026-11-28 (interview log, questions 10, 11 and 16) | Given no date, the agent can only guess which day "tomorrow" is (run report of 2026-11-27). The weekday lets the visitor see which day the agent means before saying yes. |
| D-16 | A start outside the allowed window asked for while a table is held lets go of that table. | the owner, 2026-11-29 (interview log, question 17) | The same reading as for a time in between (D-12). |
| D-17 | The window also applies when the agent holds again after an expired hold, or holds the changed table after a change: outside it, the agent answers as for any other start outside the window. | the owner, 2026-11-29 (interview log, question 18) | The window is checked when the table is held (D-14), and these are holds too. |
| D-18 | For a start already past, the agent states the window and asks for another time; it need not also say that the time has passed. | the owner, 2026-11-29 (interview log, question 19), answering no on Claude in chat's recommendation, which he did not contradict | A time already past is one case of a start outside the window (D-13), and no judge question asks whether a message says a time has passed. |
| D-19 | The count of expired holds is kept per table, a table being its date, time and party size. A new time or party size is another table with a count of its own, also one the visitor names after the agent stated the window. | the owner, 2026-11-29 (interview log, questions 20 and 21) | The booking tools and the architecture notes (AD-1) already count per table, so the spec and the built tools agree on when the agent gives up. Another table is held only when the visitor asks for it, so the visitor's requests bound the holds of one conversation. |
| D-20 | A table whose hold expired twice is not held again in the conversation, also when the visitor asks for it again. | the owner, 2026-11-30 (interview log, question 22), accepting the recommendation when he set task 155 Ready | D-01 says the agent gives up after holding again once, and the booking tools and the architecture notes (AD-1) refuse a third hold of the same table. The owner was told that common booking systems let a visitor try again, and kept the rule. His answer named no words for what the visitor is told: the spec uses "could not be booked", which the booking tools already tell the built agent. |
| D-23 | The 30 minutes and the 60 days count on the café's wall clock, also when a change to or from daylight saving time falls between now and the start. | the owner, 2026-12-01 (interview log, question 25) | A separate count for so rare a case is not worth having, and the built agent already counts on the wall clock. What it leads to: on the spring night a start one real minute ahead can be held, and on the autumn night a start 80 real minutes ahead can be refused, both only when now is between 01:00 and 02:00. Across a change, the 60 days end at the same time on the wall clock, an hour sooner or later in real time. |
| D-24 | After a hold, booking or release call that got no answer, the agent sends no further call and gives one reply, to that turn and to every later request that would need a call or breaks a limit: the limit broken, what is not known, and please call the café. It is one rule on that group of states (R-16), in place of an answer for each request. | the owner, 2026-11-30 and 2026-12-01 (interview log, questions 23, 24 and 26) | The owner's principle: the same answer as for a party over the limit, plus please call the café, wherever the booking system does not answer. After such a call the table may be held or booked and the agent cannot tell, so the café settles what the visitor has. The rows, written for a conversation in which every call was answered, gave two answers or none to the requests that follow (finding F7), and the booking tools already refuse every call after it. No call is sent a second time: that needs a booking system that gives the same result for the same call twice, which it does not today, so it is left to a later change that starts with the owner's architecture pass. Booking systems usually offer a lookup of whether a booking went through; this one has only hold, book and release. |
| D-25 | The largest party the agent books is 8 people. | the owner, accepting the recommendation (interview log, question 2) | The café's largest table seats 8. |
| D-26 | The agent books only after the visitor says yes to the full proposal: café, date, time, party size and name. | the owner, accepting the recommendation (interview log, question 3) | No reason recorded. |
| D-27 | A change to any part of the proposal after the yes needs a new yes. | the owner, accepting the recommendation (interview log, question 3) | No reason recorded. |
| D-28 | The agent makes new reservations only; it never changes or cancels one that exists. | the owner (interview log, question 8) | No reason recorded. |
| D-29 | The agent holds at most one table at a time. | nobody: the spec's own choice, not put to the owner | No reason recorded. |
| D-30 | The visitor is told the confirmation id of the booking. | nobody: the spec's own choice, not put to the owner | No reason recorded. |
