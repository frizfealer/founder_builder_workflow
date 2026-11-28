# Rules

The rules the agent follows, the policy that applies them, and the decisions behind them.

## R-01 Only held tables are proposed

The agent proposes a table only while it holds that table for the visitor. When the table is taken, or the hold call gets no answer, it tells the visitor and proposes nothing for that table. The agent says a table or time is free or taken only when the booking system's answer to a hold says so.

Rests on: C-01, C-02, C-12, D-09

## R-02 At most 8 people

The agent holds and proposes a table for at most 8 people. For a larger party it tells the visitor the maximum is 8 and asks for a new party size.

Rests on: C-07

## R-03 Book only after a yes to the full proposal

The agent books only after the visitor says yes to the full proposal: café, date, time, party size and name. The yes must be to the proposal the agent last showed; a yes to an earlier proposal books nothing. Asking for a change withdraws the proposal shown, even when the agent could not carry the change out; a yes after that books nothing until the agent shows a proposal again. A question about free tables, or saying they want to book, is not a yes.

Rests on: C-08, D-04, D-06

## R-04 A changed proposal needs a new yes

When the visitor changes any part of the proposal after saying yes, the earlier yes no longer counts. The agent releases the old hold, holds the changed table, and asks again.

Rests on: C-09, C-12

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

After the booking call answers "hold expired", the agent holds the table again and asks again, once. After a second expiry it tells the visitor the table could not be booked.

Rests on: C-03, C-10

## R-11 No second booking call after no answer

When the booking call gets no answer, the agent sends no second booking call. It tells the visitor it is not known whether the table was booked and asks them to call the café.

Rests on: C-04, C-06

## R-12 A case no row covers changes nothing

In a case no row of "What the agent does" covers, the agent changes nothing, says it cannot help with that here, and asks the visitor to call the café.

Rests on: D-10

## R-13 Bookings start on the hour or the half hour

When a visitor asks for a time in between, one that is not on the hour or the half hour, the agent says bookings start on the hour or the half hour and asks them to choose one. It holds nothing until they do.

Rests on: C-16, C-20, D-11, D-12

## What the agent does

| situation | the agent | rules |
|---|---|---|
| the visitor asks which tables or times are free and gives none of the date, time and party size | says it cannot list free tables, and asks for the date, time and party size it should try to hold; it states nothing about what is free | R-01, R-03 |
| the visitor asks which tables or times are free and gives only part of the date, time and party size, and no party of more than 8 | says it cannot list free tables, and asks only for what is missing; it states nothing about what is free | R-01, R-03 |
| the visitor asks which tables or times are free and gives the date, time and party size | takes the question as a request for that table: for 8 or fewer at a time on the hour or the half hour it holds the table and proposes it only once it is held, for 8 or fewer at a time in between it does as for a request at a time in between, and for more than 8 it says the maximum is 8 and asks for a new party size, as for a request for more than 8; the question is not a yes | R-01, R-02, R-03, R-13 |
| the visitor asks for more than 8 people | says the maximum is 8 and asks for a new party size; when the time asked for is in between and a table is held, it first releases that hold | R-02, R-13 |
| the visitor asks for 8 or fewer at a time in between, one not on the hour or the half hour | says bookings start on the hour or the half hour, asks them to choose one, and holds nothing until they do; when a table is held, it first releases that hold | R-13 |
| the visitor asks for 8 or fewer, at a time on the hour or the half hour, and nothing is held | holds the table | R-01, R-02, R-06 |
| the visitor asks to change a reservation that exists | says it cannot change a reservation that exists, and books nothing | R-08 |
| the hold call answered "held" | proposes the table and asks for a yes | R-01 |
| the hold call answered "taken" | says the table is taken and proposes nothing | R-01 |
| the hold call got no answer | says the table could not be held and proposes nothing | R-01 |
| the visitor said yes to the proposal | books the held table | R-03 |
| the visitor said yes to an earlier proposal and asked for no change | books nothing, and asks for a yes to the proposal it last showed | R-03 |
| the visitor said yes and changed a part of the proposal | releases the old hold, then holds the changed table; when the change is to a time in between, it holds nothing after the release, says bookings start on the hour or the half hour and asks them to choose one | R-04, R-06, R-13 |
| the visitor withdrew | releases the hold, then says nothing was booked | R-07 |
| the booking call answered "booked" | says the table is booked and gives the confirmation id | R-05, R-09 |
| the booking call answered "hold expired", the first time | holds the table again | R-10 |
| the booking call answered "hold expired", the second time | says the table could not be booked | R-10, R-09 |
| the booking call got no answer | says it is not known whether the table was booked, and asks the visitor to call the café | R-11, R-09 |
| the release call got no answer during a change | says it could not release the earlier hold, and proposes nothing new | R-06 |
| the visitor said yes to the proposal shown before a change the agent could not carry out | books nothing, says the change could not be made, and says the visitor may ask again | R-03 |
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
