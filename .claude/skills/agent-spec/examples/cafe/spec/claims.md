# Claims

Every claim the spec relies on about the booking system, which is part of this product, or about Sunrise Café, with its source.

## Systems

| system | owner | docs | tools |
|---|---|---|---|
| booking system | this product, the Sunrise Café reservation agent | the product's architecture notes, AD-3 (examples/cafe_reservation_agent/architecture-notes.md) | hold a table, book the held table, release a hold |

## Claims

| id | claim | kind | system | source | quote | what ends it | if it differs from what the customer confirmed |
|---|---|---|---|---|---|---|---|
| C-01 | A call to hold a table answers "held", answers "taken", or gets no answer. | system | booking system | spec only | | | |
| C-02 | A hold call that gets no answer may or may not have held the table. | system | booking system | proposed, accepted | Yes: an unanswered hold or booking call may have done its work. | | |
| C-03 | An unconfirmed hold expires 10 minutes after it was placed. | system | booking system | owner's words | An unconfirmed hold expires 10 minutes after it was placed. | | |
| C-04 | A call to book the held table answers "booked" with a confirmation id, answers "hold expired", or gets no answer; a call with no answer may or may not have booked it. | system | booking system | proposed, accepted | Yes: an unanswered hold or booking call may have done its work. | | |
| C-05 | A call to release a hold answers "released" or gets no answer. | system | booking system | spec only | | | |
| C-06 | When the booking call gets no answer, the agent sends no second booking call, tells the visitor it is not known whether the table was booked, and asks them to call the café. | policy | | proposed, accepted | When the booking call gets no answer, the agent cannot tell whether the table was booked. What should it do? | | |
| C-07 | The largest party the agent may book is 8 people. | limit | | owner's words | The largest table seats 8. | a party of 9 or more is not held or proposed | |
| C-08 | The agent books only after the visitor says yes to the full proposal: café, date, time, party size and name. | policy | | proposed, accepted | When may the agent book? | | |
| C-09 | A change to any part of the proposal after the yes needs a new yes. | policy | | proposed, accepted | If any of these changes after the yes, the visitor must say yes again. | | |
| C-10 | After a hold expires, the agent holds the table again once; after a second expiry it tells the visitor the table could not be booked. | limit | | proposed, accepted | The agent holds again once. If the hold expires a second time, it tells the visitor the table could not be booked. | the second expiry | |
| C-11 | The agent makes new reservations only; it never changes or cancels one that exists. | policy | | owner's words | Yes, new reservations only. | | |
| C-12 | The agent holds at most one table at a time. | policy | | spec only | | | |
| C-13 | The visitor is told the confirmation id of the booking. | policy | | spec only | | | |
| C-14 | The café's tables are a list, each table with its number of seats, which the café can change; the first version has two tables for 2, two for 4 and one for 8. | system | booking system | docs | architecture-notes.md AD-3: the café's tables are a list in the store, each with its number of seats, which the café can change without a code change. The first version has two tables for 2, two for 4 and one for 8. | | |
| C-15 | A hold or a booking is for one table and one sitting, the time the table is kept: from its start time to its start time plus the sitting length, 90 minutes in the first version. | system | booking system | docs | architecture-notes.md AD-3: a hold or a booking is for one table and a time range, from its start to its start plus the sitting length. The sitting length is one setting, 90 minutes in the first version. | | |
| C-16 | A hold or a booking starts only on the hour or the half hour. | system | booking system | docs | architecture-notes.md AD-3: A start time must be on the hour or the half hour. | | |
| C-17 | The booking system takes a hold on any day, and gives each hold one table. | system | booking system | docs | architecture-notes.md R6: The booking system takes a hold at any start time on the hour or half hour, on any day, and gives each hold one table. | | |
| C-18 | A hold gets the smallest free table that seats the party; when no table that seats the party is free for the whole sitting, the hold call answers "taken". | system | booking system | docs | architecture-notes.md AD-3: a hold gets the smallest free table that seats the party. If no table that seats the party is free for the whole range, the answer is "taken". | | |
| C-19 | No two holds or bookings of one table overlap in time, counting only the holds that have not lapsed or been released. | system | booking system | docs | architecture-notes.md D8: No two live holds or bookings are for the same table with overlapping time ranges. | | |
| C-20 | Whether "it holds nothing until they do" (R-13, D-11) means the agent lets go of a table it already holds when the visitor asks for a time in between, or only that it places no new hold: the change's row of "What the agent does" releases the old hold first, which is the spec's reading of R-04 with R-13 and not the owner's, and the rows for a request or a question about free tables at a time in between say nothing of a table already held. | missing | | nobody | | | |
