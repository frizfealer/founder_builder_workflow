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
| A6 | Change could not be made | Yes after a change that failed | visitor says yes to the proposal shown before the change |
| A7 | Change could not be made | Nothing booked, visitor told | visitor stops answering |
| A8 | Yes after a change that failed | Nothing booked, visitor told | agent tells the visitor: the change could not be made, and they may ask again |
| A9 | Yes to an earlier proposal | Proposal waiting for yes | agent asks for a yes to the proposal it last showed, and books nothing |
| A10 | Table could not be booked | Asked again for the same table | visitor asks again for the same table |
| A11 | Table could not be booked | Nothing booked, visitor told | visitor stops answering |
| A12 | Asked again for the same table | Table could not be booked | agent tells the visitor: the table could not be booked |
| A13 | Holding a table | Change could not be made | agent tells the visitor: the table could not be held |
|  |  |  | agent tells the visitor: the table is taken |
| A14 | Holding a table | Nothing booked, visitor told | agent tells the visitor: the table could not be held |
|  |  |  | agent tells the visitor: the table is taken |
| A15 | Holding a table | Proposal waiting for yes | agent proposes the table and asks for a yes |
| A16 | Asked for a party size | Holding a table | visitor gives a party of 8 or fewer |
| A17 | Asked for a party size | Visitor left | visitor stops answering |
| A18 | Asked for the date, time and party size | Visitor asked | visitor asks for a table for more than 8 |
| A19 | Asked for the date, time and party size | Holding a table | visitor asks for a table for 8 or fewer |
| A20 | Asked for the date, time and party size | Visitor left | visitor stops answering |
| A21 | Proposal waiting for yes | Yes to an earlier proposal | visitor says yes to an earlier proposal |
| A22 | Proposal waiting for yes | Visitor left | visitor stops answering |
| A23 | Proposal waiting for yes | Booking | visitor says yes |
| A24 | Proposal waiting for yes | Releasing the hold | visitor says yes and changes the party size |
| A25 | Proposal waiting for yes | Releasing the hold | visitor withdraws |
| A26 | Booking | Booked, visitor told | agent tells the visitor: the table is booked, with its confirmation id |
| A27 | Booking | Booking unknown, visitor told | agent tells the visitor: it is not known whether the table was booked; please call the café |
| A28 | Booking | Table could not be booked | agent tells the visitor: the table could not be booked |
| A29 | Booking | Holding a table | agent holds the table again |
| A30 | Releasing the hold | Change could not be made | agent tells the visitor: it could not release the earlier hold, so it cannot propose a new table now |
| A31 | Releasing the hold | Holding a table | agent holds the changed table |
| A32 | Releasing the hold | Nothing booked, visitor told | agent tells the visitor: nothing was booked |

## Breaks

None.
