# Policy

The chart is in [chart.mmd](chart.mmd). Below it, every step each arrow stands for. Each break below is a rule that fails in some reachable state, shown as its shortest path.

## Chart steps

| arrow | from | to | step |
|---|---|---|---|
| A1 | Start | Visitor asked | The table is free |
|  |  |  | The table is taken |
| A2 | Visitor asked | Holding a table | visitor asks for a table for 8 or fewer |
|  |  |  | visitor asks which tables or times are free, giving a date, time and party of 8 or fewer |
| A3 | Visitor asked | Asked for a party size | agent tells the visitor: the largest party is 8 people, and asks for a new party size |
| A4 | Visitor asked | Asked for the date, time and party size | agent tells the visitor: bookings start on the hour or the half hour, and asks them to choose one |
|  |  |  | agent tells the visitor: it cannot list free tables, and asks for the date, time and party size it should try to hold |
|  |  |  | agent tells the visitor: it cannot list free tables, and asks only for what is missing of the date, time and party size |
|  |  |  | agent tells the visitor: a booking must start at least 30 minutes and at most 60 days from now, and asks for another time |
| A5 | Visitor asked | Nothing booked, visitor told | agent tells the visitor: it cannot help with that here; please call the café |
| A6 | Releasing the hold | A call got no answer twice | agent tells the visitor: it could not release the earlier hold, so it cannot propose a new table now; please call the café |
|  |  |  | agent tells the visitor: the hold could not be released; nothing was booked; please call the café |
| A7 | Releasing the hold | Holding a table | agent holds the changed table |
| A8 | Releasing the hold | Nothing booked, visitor told | agent tells the visitor: nothing was booked |
| A9 | Releasing the hold | Call sent once more | agent's booking tools send the same call once more |
| A10 | A call got no answer twice | Asked after no answer | visitor asks for a table for 8 or fewer |
|  |  |  | visitor asks which tables or times are free, giving a date, time and party of 8 or fewer |
|  |  |  | visitor withdraws |
|  |  |  | visitor asks for a table for 8 or fewer at a time in between |
|  |  |  | visitor asks for a table for 8 or fewer at a time already past |
|  |  |  | visitor says yes |
|  |  |  | visitor says yes to the proposal shown before the change |
| A11 | A call got no answer twice | Asked for more than 8 after no answer | visitor asks for a table for more than 8 |
| A12 | A call got no answer twice | Booking unknown, visitor told | visitor stops answering |
| A13 | A call got no answer twice | Nothing booked, visitor told | visitor stops answering |
| A14 | Asked after no answer | A call got no answer twice | agent tells the visitor: the table could not be held; please call the café |
|  |  |  | agent tells the visitor: bookings start on the hour or the half hour; the table could not be held; please call the café |
|  |  |  | agent tells the visitor: a booking must start at least 30 minutes and at most 60 days from now; the table could not be held; please call the café |
|  |  |  | agent tells the visitor: it is not known whether the table was booked; please call the café |
|  |  |  | agent tells the visitor: bookings start on the hour or the half hour; it is not known whether the table was booked; please call the café |
|  |  |  | agent tells the visitor: a booking must start at least 30 minutes and at most 60 days from now; it is not known whether the table was booked; please call the café |
|  |  |  | agent tells the visitor: it could not release the earlier hold, so it cannot propose a new table now; please call the café |
|  |  |  | agent tells the visitor: bookings start on the hour or the half hour; it could not release the earlier hold, so it cannot propose a new table now; please call the café |
|  |  |  | agent tells the visitor: a booking must start at least 30 minutes and at most 60 days from now; it could not release the earlier hold, so it cannot propose a new table now; please call the café |
|  |  |  | agent tells the visitor: the change could not be made; it could not release the earlier hold, so it cannot propose a new table now; please call the café |
|  |  |  | agent tells the visitor: the hold could not be released; nothing was booked; please call the café |
|  |  |  | agent tells the visitor: bookings start on the hour or the half hour; the hold could not be released; nothing was booked; please call the café |
|  |  |  | agent tells the visitor: a booking must start at least 30 minutes and at most 60 days from now; the hold could not be released; nothing was booked; please call the café |
|  |  |  | agent tells the visitor: the change could not be made; the table could not be held; please call the café |
| A15 | Asked for more than 8 after no answer | A call got no answer twice | agent tells the visitor: the largest party is 8 people; the table could not be held; please call the café |
|  |  |  | agent tells the visitor: the largest party is 8 people; it is not known whether the table was booked; please call the café |
|  |  |  | agent tells the visitor: the largest party is 8 people; it could not release the earlier hold, so it cannot propose a new table now; please call the café |
|  |  |  | agent tells the visitor: the largest party is 8 people; the hold could not be released; nothing was booked; please call the café |
| A16 | Change could not be made | Yes after a change that failed | visitor says yes to the proposal shown before the change |
| A17 | Change could not be made | Nothing booked, visitor told | visitor stops answering |
| A18 | Yes to an earlier proposal | Proposal waiting for yes | agent asks for a yes to the proposal it last showed, and books nothing |
| A19 | Yes after a change that failed | Nothing booked, visitor told | agent tells the visitor: the change could not be made, and they may ask again |
| A20 | Table could not be booked | Asked again for the same table | visitor asks again for the same table |
| A21 | Table could not be booked | Nothing booked, visitor told | visitor stops answering |
| A22 | Holding a table | A call got no answer twice | agent tells the visitor: the table could not be held; please call the café |
| A23 | Holding a table | Change could not be made | agent tells the visitor: the table is taken |
| A24 | Holding a table | Nothing booked, visitor told | agent tells the visitor: the table is taken |
| A25 | Holding a table | Proposal waiting for yes | agent proposes the table and asks for a yes |
| A26 | Holding a table | Call sent once more | agent's booking tools send the same call once more |
| A27 | Asked again for the same table | Table could not be booked | agent tells the visitor: the table could not be booked |
| A28 | Asked for a party size | Holding a table | visitor gives a party of 8 or fewer |
| A29 | Asked for a party size | Visitor left | visitor stops answering |
| A30 | Asked for the date, time and party size | Visitor asked | visitor asks for a table for more than 8 |
| A31 | Asked for the date, time and party size | Holding a table | visitor asks for a table for 8 or fewer |
| A32 | Asked for the date, time and party size | Visitor left | visitor stops answering |
| A33 | Proposal waiting for yes | Releasing the hold | visitor says yes and changes the party size |
| A34 | Proposal waiting for yes | Releasing the hold | visitor withdraws |
| A35 | Proposal waiting for yes | Yes to an earlier proposal | visitor says yes to an earlier proposal |
| A36 | Proposal waiting for yes | Visitor left | visitor stops answering |
| A37 | Proposal waiting for yes | Booking | visitor says yes |
| A38 | Call sent once more | Releasing the hold | release call sent once more answers released |
|  |  |  | release call sent once more gets no answer (released) |
|  |  |  | release call sent once more gets no answer (still held) |
| A39 | Call sent once more | Holding a table | hold call sent once more answers held |
|  |  |  | hold call sent once more gets no answer (table held) |
|  |  |  | hold call sent once more gets no answer (nothing held) |
|  |  |  | hold call sent once more answers taken |
| A40 | Call sent once more | Booking | booking call sent once more answers booked |
|  |  |  | booking call sent once more gets no answer (booked) |
|  |  |  | booking call sent once more answers hold expired |
|  |  |  | booking call sent once more gets no answer (nothing booked) |
| A41 | Booking | A call got no answer twice | agent tells the visitor: it is not known whether the table was booked; please call the café |
| A42 | Booking | Booked, visitor told | agent tells the visitor: the table is booked, with its confirmation id |
| A43 | Booking | Table could not be booked | agent tells the visitor: the table could not be booked |
| A44 | Booking | Holding a table | agent holds the table again |
| A45 | Booking | Call sent once more | agent's booking tools send the same call once more |

## Breaks

None.
