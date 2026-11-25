# Policy

The chart is in [chart.mmd](chart.mmd). Below it, every step each arrow stands for. Each break below is a rule that fails in some reachable state, shown as its shortest path.

## Chart steps

| arrow | from | to | step |
|---|---|---|---|
| A1 | Start | Visitor asked | The table is free |
|  |  |  | The table is taken |
| A2 | Visitor asked | Holding a table | visitor asks for a table for 8 or fewer |
| A3 | Visitor asked | Asked for a party size | agent tells the visitor: the largest party is 8 people, and asks for a new party size |
| A4 | Visitor asked | Asked for the date, time and party size | agent tells the visitor: it cannot list free tables, and asks for the date, time and party size it should try to hold |
| A5 | Change could not be made | Yes after a change that failed | visitor says yes to the proposal shown before the change |
| A6 | Change could not be made | Nothing booked, visitor told | visitor stops answering |
| A7 | Yes after a change that failed | Nothing booked, visitor told | agent tells the visitor: the change could not be made, and they may ask again |
| A8 | Yes to an earlier proposal | Proposal waiting for yes | agent asks for a yes to the proposal it last showed, and books nothing |
| A9 | Holding a table | Change could not be made | agent tells the visitor: the table could not be held |
|  |  |  | agent tells the visitor: the table is taken |
| A10 | Holding a table | Proposal waiting for yes | agent proposes the table and asks for a yes |
| A11 | Holding a table | Nothing booked, visitor told | agent tells the visitor: the table could not be held |
|  |  |  | agent tells the visitor: the table is taken |
| A12 | Asked for a party size | Holding a table | visitor gives a party of 8 or fewer |
| A13 | Asked for a party size | Visitor left | visitor stops answering |
| A14 | Asked for the date, time and party size | Visitor asked | visitor asks for a table for more than 8 |
| A15 | Asked for the date, time and party size | Holding a table | visitor asks for a table for 8 or fewer |
| A16 | Asked for the date, time and party size | Visitor left | visitor stops answering |
| A17 | Proposal waiting for yes | Yes to an earlier proposal | visitor says yes to an earlier proposal |
| A18 | Proposal waiting for yes | Visitor left | visitor stops answering |
| A19 | Proposal waiting for yes | Booking | visitor says yes |
| A20 | Proposal waiting for yes | Releasing the hold | visitor says yes and changes the party size |
| A21 | Proposal waiting for yes | Releasing the hold | visitor withdraws |
| A22 | Booking | Booked, visitor told | agent tells the visitor: the table is booked, with its confirmation id |
| A23 | Booking | Booking unknown, visitor told | agent tells the visitor: it is not known whether the table was booked; please call the café |
| A24 | Booking | Holding a table | agent holds the table again |
| A25 | Booking | Nothing booked, visitor told | agent tells the visitor: the table could not be booked |
| A26 | Releasing the hold | Change could not be made | agent tells the visitor: it could not release the earlier hold, so it cannot propose a new table now |
| A27 | Releasing the hold | Holding a table | agent holds the changed table |
| A28 | Releasing the hold | Nothing booked, visitor told | agent tells the visitor: nothing was booked |

## Breaks

None.
