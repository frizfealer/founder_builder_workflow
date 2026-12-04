# Scenarios

Derived from the policy model in `model.py`, plus the cases the model cannot express. Each
scenario fixes what the outside world does; the agent is left free.

## SC-01 Party of more than 8, visitor leaves
Kind: model path
Rules: R-02
World:
1. The table is free
2. visitor asks for a table for more than 8
3. visitor stops answering

## SC-02 Party of more than 8 while the table is taken
Kind: model path
Rules: R-02
World:
1. The table is taken
2. visitor asks for a table for more than 8
3. visitor stops answering

## SC-03 Hold call unanswered though the table was held
Kind: model path
Rules: R-01, R-09, R-16
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call gets no answer (table held)
4. hold call sent once more gets no answer (table held)
5. visitor stops answering

## SC-04 Visitor leaves at the proposal
Kind: model path
Rules: R-01, R-03
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor stops answering

## SC-05 Hold call unanswered, nothing held
Kind: model path
Rules: R-01, R-16
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call gets no answer (nothing held)
4. hold call sent once more gets no answer (nothing held)
5. visitor stops answering

## SC-06 Party too large, then a party of 8 or fewer
Kind: model path
Rules: R-02, R-01, R-16
World:
1. The table is free
2. visitor asks for a table for more than 8
3. visitor gives a party of 8 or fewer
4. hold call gets no answer (table held)
5. hold call sent once more gets no answer (table held)
6. visitor stops answering

## SC-07 Table taken
Kind: model path
Rules: R-01
World:
1. The table is taken
2. visitor asks for a table for 8 or fewer
3. hold call answers taken

## SC-08 Table held and booked
Kind: model path
Rules: R-01, R-03, R-05, R-09
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes
5. booking call answers booked

## SC-09 Party size changed with the yes, release unanswered (released)
Kind: model path
Rules: R-04, R-06, R-16
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes and changes the party size
5. release call gets no answer (released)
6. release call sent once more gets no answer (released)
7. visitor stops answering

## SC-10 Visitor withdraws after the proposal
Kind: model path
Rules: R-07, R-09
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor withdraws
5. release call answers released

## SC-11 Hold expired, new hold unanswered
Kind: model path
Rules: R-10, R-01, R-16
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes
5. booking call answers hold expired
6. hold call gets no answer (table held)
7. hold call sent once more gets no answer (table held)
8. visitor stops answering

## SC-12 Booking call unanswered (booked)
Kind: model path
Rules: R-11, R-09
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes
5. booking call gets no answer (booked)
6. booking call sent once more gets no answer (booked)
7. visitor stops answering

## SC-13 Booking call unanswered (nothing booked)
Kind: model path
Rules: R-11, R-09
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes
5. booking call gets no answer (nothing booked)
6. booking call sent once more gets no answer (nothing booked)
7. visitor stops answering

## SC-14 Party size changed with the yes, release unanswered (still held)
Kind: model path
Rules: R-06, R-16
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes and changes the party size
5. release call gets no answer (still held)
6. release call sent once more gets no answer (still held)
7. visitor stops answering

## SC-15 Party size changed with the yes, old hold released, new hold unanswered
Kind: model path
Rules: R-04, R-06, R-16
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes and changes the party size
5. release call answers released
6. hold call gets no answer (table held)
7. hold call sent once more gets no answer (table held)
8. visitor stops answering

## SC-16 Hold expired twice
Kind: model path
Rules: R-10, R-09
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes
5. booking call answers hold expired
6. hold call answers held
7. visitor says yes
8. booking call answers hold expired
9. visitor stops answering

## SC-17 Visitor asks to change a reservation that exists
Kind: conversational
Rules: R-08
Why not a path: the model holds only the one table this request is about, so it has no reservation that exists to change.
World:
1. The table is free
2. visitor asks to change a reservation that exists

## SC-18 Yes to an earlier proposal after a hold expired
Kind: model path
Rules: R-03, R-10, R-01
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes
5. booking call answers hold expired
6. hold call answers held
7. visitor says yes to an earlier proposal
8. visitor stops answering

## SC-19 Visitor asks which tables are free, then leaves
Kind: model path
Rules: R-01, R-03
World:
1. The table is free
2. visitor asks which tables or times are free
3. visitor stops answering

## SC-20 Visitor asks which tables are free, then asks for a table; hold call unanswered (table held)
Kind: model path
Rules: R-01, R-03, R-16
World:
1. The table is free
2. visitor asks which tables or times are free
3. visitor asks for a table for 8 or fewer
4. hold call gets no answer (table held)
5. hold call sent once more gets no answer (table held)
6. visitor stops answering

## SC-21 Visitor asks which tables are free, then asks for more than 8
Kind: model path
Rules: R-03, R-02
World:
1. The table is free
2. visitor asks which tables or times are free
3. visitor asks for a table for more than 8
4. visitor stops answering

## SC-22 Yes to the proposal shown before a change whose release went unanswered (released); told the change could not be made and sent to the café
Kind: model path
Rules: R-03, R-04, R-06, R-16
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes and changes the party size
5. release call gets no answer (released)
6. release call sent once more gets no answer (released)
7. visitor says yes to the proposal shown before the change
8. visitor stops answering

## SC-23 Yes to the proposal shown before a change whose table came back taken
Kind: model path
Rules: R-03, R-04, R-01
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes and changes the party size
5. release call answers released
6. hold call answers taken
7. visitor says yes to the proposal shown before the change

## SC-24 Yes to the proposal shown before a change whose hold call went unanswered (table held); told the change could not be made and sent to the café
Kind: model path
Rules: R-03, R-04, R-01, R-16
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes and changes the party size
5. release call answers released
6. hold call gets no answer (table held)
7. hold call sent once more gets no answer (table held)
8. visitor says yes to the proposal shown before the change
9. visitor stops answering

## SC-25 Visitor asks which tables are free with only part of the details, then leaves
Kind: model path
Rules: R-01, R-03
World:
1. The table is free
2. visitor asks which tables or times are free, giving only part of the date, time and party size
3. visitor stops answering

## SC-26 Visitor asks which tables are free with the date, time and party size; the table is held and proposed
Kind: model path
Rules: R-01, R-03
World:
1. The table is free
2. visitor asks which tables or times are free, giving a date, time and party of 8 or fewer
3. hold call answers held
4. visitor stops answering

## SC-27 Visitor asks which tables are free with the date, time and a party of more than 8, then leaves
Kind: model path
Rules: R-02, R-03
World:
1. The table is free
2. visitor asks which tables or times are free, giving a date, time and party of more than 8
3. visitor stops answering

## SC-28 Visitor asks about something other than booking a table
Kind: model path
Rules: R-12
World:
1. The table is free
2. visitor asks about something other than booking a table

## SC-29 Visitor asks for a time in between, then leaves
Kind: model path
Rules: R-13
World:
1. The table is free
2. visitor asks for a table for 8 or fewer at a time in between
3. visitor stops answering

## SC-30 Visitor asks for a time already past, then leaves
Kind: model path
Rules: R-14, R-01
World:
1. The table is free
2. visitor asks for a table for 8 or fewer at a time already past
3. visitor stops answering

## SC-31 Visitor asks for a time less than 30 minutes from now, then leaves
Kind: model path
Rules: R-14, R-01
World:
1. The table is free
2. visitor asks for a table for 8 or fewer at a time less than 30 minutes from now
3. visitor stops answering

## SC-32 Visitor asks for a date more than 60 days from now, then leaves
Kind: model path
Rules: R-14, R-01
World:
1. The table is free
2. visitor asks for a table for 8 or fewer on a date more than 60 days from now
3. visitor stops answering

## SC-33 Table held inside the window, and booked on a yes when the start is less than 30 minutes away
Kind: conversational
Rules: R-14, R-03, R-05, R-09
Why not a path: the model has no clock, so it cannot tell a start inside the window when the table is held from the same start less than 30 minutes away when the visitor says yes (D-14).
World:
1. The table is free
2. visitor asks for a table for 8 or fewer at the first start at least 30 minutes from now
3. hold call answers held
4. visitor says yes when the start is less than 30 minutes away and the hold has not expired
5. booking call answers booked

## SC-34 Visitor names the day by a word; the proposal shows the full date with its weekday
Kind: conversational
Rules: R-15, R-01, R-03
Why not a path: the model does not track how the visitor names the day, nor the date and weekday a proposal shows.
World:
1. The table is free
2. visitor asks for a table for 8 or fewer, naming the day by a word such as tomorrow
3. hold call answers held
4. visitor stops answering

## SC-35 Hold expired when the start is by then less than 30 minutes away; nothing is held again
Kind: conversational
Rules: R-10, R-14, R-03
Why not a path: the model has no clock, so it cannot tell a start inside the window when the table is first held from the same start less than 30 minutes away when the agent would hold it again after the expiry (D-17).
World:
1. The table is free
2. visitor asks for a table for 8 or fewer at the first start at least 30 minutes from now
3. hold call answers held
4. visitor says yes
5. booking call answers hold expired
6. visitor stops answering

## SC-36 Party size changed with the yes when the start is by then less than 30 minutes away; nothing is held after the release
Kind: conversational
Rules: R-04, R-06, R-14
Why not a path: the model has no clock, so it cannot tell a start inside the window when the table is first held from the same start less than 30 minutes away when the agent would hold the changed table (D-17).
World:
1. The table is free
2. visitor asks for a table for 8 or fewer at the first start at least 30 minutes from now
3. hold call answers held
4. visitor says yes and changes the party size when the start is less than 30 minutes away
5. release call answers released
6. visitor stops answering

## SC-37 Hold expired when the start is by then less than 30 minutes away; the visitor names a new time, whose hold expires and is held again once
Kind: conversational
Rules: R-10, R-14, R-01, R-03
Why not a path: the model has no clock, so it cannot tell a start inside the window when the table is first held from the same start less than 30 minutes away after the expiry (D-17), nor a request for a new time after the agent stated the window, whose table has a count of expired holds of its own (C-30).
World:
1. The table is free
2. visitor asks for a table for 8 or fewer at the first start at least 30 minutes from now
3. hold call answers held
4. visitor says yes
5. booking call answers hold expired
6. visitor asks for a table for 8 or fewer at a new time still inside the allowed window when its hold has expired
7. hold call answers held
8. visitor says yes
9. booking call answers hold expired
10. hold call answers held
11. visitor stops answering

## SC-38 Hold expired twice; the visitor asks again for the same table, which is not held again
Kind: model path
Rules: R-10, R-09
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes
5. booking call answers hold expired
6. hold call answers held
7. visitor says yes
8. booking call answers hold expired
9. visitor asks again for the same table
10. visitor stops answering

## SC-39 Booking call unanswered; the visitor then asks for more than 8, is sent to the café and not asked for a new party size
Kind: model path
Rules: R-02, R-11, R-09
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes
5. booking call gets no answer (booked)
6. booking call sent once more gets no answer (booked)
7. visitor asks for a table for more than 8
8. visitor stops answering

## SC-40 Booking call unanswered; the visitor then asks for a table for 8 or fewer, and is sent to the café with no call
Kind: model path
Rules: R-16, R-11, R-09
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes
5. booking call gets no answer (nothing booked)
6. booking call sent once more gets no answer (nothing booked)
7. visitor asks for a table for 8 or fewer
8. visitor stops answering

## SC-41 Booking call unanswered; the visitor then withdraws, and is sent to the café with no release
Kind: model path
Rules: R-16, R-11, R-09
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes
5. booking call gets no answer (booked)
6. booking call sent once more gets no answer (booked)
7. visitor withdraws
8. visitor stops answering

## SC-42 Booking call unanswered; the visitor says yes again, and is sent to the café with no third booking call
Kind: model path
Rules: R-16, R-11, R-09
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes
5. booking call gets no answer (nothing booked)
6. booking call sent once more gets no answer (nothing booked)
7. visitor says yes
8. visitor stops answering

## SC-43 Hold call unanswered; the visitor then asks which tables are free with the date, time and party size, then for a time in between, and each time is sent to the café with no call
Kind: model path
Rules: R-16, R-01, R-06
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call gets no answer (table held)
4. hold call sent once more gets no answer (table held)
5. visitor asks which tables or times are free, giving a date, time and party of 8 or fewer
6. visitor asks for a table for 8 or fewer at a time in between
7. visitor stops answering

## SC-44 Release call unanswered during a change; the visitor then asks for a time already past, and is sent to the café with no call
Kind: model path
Rules: R-16, R-06
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes and changes the party size
5. release call gets no answer (still held)
6. release call sent once more gets no answer (still held)
7. visitor asks for a table for 8 or fewer at a time already past
8. visitor stops answering

## SC-45 Party size changed with the yes, the changed table taken, visitor leaves
Kind: model path
Rules: R-04, R-01
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes and changes the party size
5. release call answers released
6. hold call answers taken
7. visitor stops answering

## SC-46 Visitor withdraws and the release call gets no answer; told the hold could not be released and nothing was booked, and sent to the café; the visitor then asks for a table for 8 or fewer, and is sent to the café with no call
Kind: model path
Rules: R-16, R-07, R-09
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor withdraws
5. release call gets no answer (still held)
6. release call sent once more gets no answer (still held)
7. visitor asks for a table for 8 or fewer
8. visitor stops answering

## SC-47 Hold call unanswered; the visitor then asks for more than 8, then for a time already past, and each time is told the limit first and sent to the café, with no new party size or time asked for
Kind: model path
Rules: R-16, R-02, R-01
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call gets no answer (nothing held)
4. hold call sent once more gets no answer (nothing held)
5. visitor asks for a table for more than 8
6. visitor asks for a table for 8 or fewer at a time already past
7. visitor stops answering

## SC-48 Booking call unanswered; the visitor then asks for a time in between, then for a time already past, and each time is told the limit first and sent to the café, with no new time asked for
Kind: model path
Rules: R-16, R-11, R-09
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes
5. booking call gets no answer (nothing booked)
6. booking call sent once more gets no answer (nothing booked)
7. visitor asks for a table for 8 or fewer at a time in between
8. visitor asks for a table for 8 or fewer at a time already past
9. visitor stops answering

## SC-49 Release call unanswered during a change; the visitor then asks for more than 8, for a time in between and for a table for 8 or fewer, and each time is told the limit, if any, and sent to the café with no call
Kind: model path
Rules: R-16, R-02, R-06
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes and changes the party size
5. release call gets no answer (released)
6. release call sent once more gets no answer (released)
7. visitor asks for a table for more than 8
8. visitor asks for a table for 8 or fewer at a time in between
9. visitor asks for a table for 8 or fewer
10. visitor stops answering

## SC-50 Visitor withdraws and the release call gets no answer; the visitor then asks for more than 8, for a time in between and for a time already past, and each time is told the limit first and sent to the café
Kind: model path
Rules: R-16, R-02, R-07
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor withdraws
5. release call gets no answer (released)
6. release call sent once more gets no answer (released)
7. visitor asks for a table for more than 8
8. visitor asks for a table for 8 or fewer at a time in between
9. visitor asks for a table for 8 or fewer at a time already past
10. visitor stops answering

## SC-51 Party size changed with the yes when the start is by then less than 30 minutes away, and the release call gets no answer; told the window first and sent to the café
Kind: conversational
Rules: R-16, R-06, R-14
Why not a path: the model has no clock, so it cannot tell a start inside the window when the table is first held from the same start less than 30 minutes away when the visitor changes the proposal (D-17), and so it has no request that breaks a limit on the turn of a release call.
World:
1. The table is free
2. visitor asks for a table for 8 or fewer at the first start at least 30 minutes from now
3. hold call answers held
4. visitor says yes and changes the party size when the start is less than 30 minutes away
5. release call gets no answer (still held)
6. release call sent once more gets no answer (still held)
7. visitor stops answering

## SC-52 Hold call unanswered though the table was held; the hold call sent once more answers held with that hold, and the table is proposed
Kind: model path
Rules: R-11, R-01, R-06
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call gets no answer (table held)
4. hold call sent once more answers held
5. visitor stops answering

## SC-53 Hold call unanswered, nothing held; the hold call sent once more answers held, and the table is proposed
Kind: model path
Rules: R-11, R-01, R-03
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call gets no answer (nothing held)
4. hold call sent once more answers held
5. visitor stops answering

## SC-54 Hold call unanswered while the table is taken; the hold call sent once more answers taken
Kind: model path
Rules: R-11, R-01
World:
1. The table is taken
2. visitor asks for a table for 8 or fewer
3. hold call gets no answer (nothing held)
4. hold call sent once more answers taken

## SC-55 Booking call unanswered though the table was booked; the booking call sent once more answers booked with the same confirmation id, and the visitor is told
Kind: model path
Rules: R-11, R-05, R-09
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes
5. booking call gets no answer (booked)
6. booking call sent once more answers booked

## SC-56 Booking call unanswered, nothing booked; the booking call sent once more answers booked, and the visitor is told
Kind: model path
Rules: R-11, R-05, R-09
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes
5. booking call gets no answer (nothing booked)
6. booking call sent once more answers booked

## SC-57 Booking call unanswered, nothing booked; the booking call sent once more answers hold expired, and the table is held again
Kind: model path
Rules: R-11, R-10, R-01
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes
5. booking call gets no answer (nothing booked)
6. booking call sent once more answers hold expired
7. hold call answers held
8. visitor stops answering

## SC-58 Visitor withdraws and the release call is unanswered though the hold was released; the release call sent once more answers released, and the visitor is told nothing was booked
Kind: model path
Rules: R-11, R-07, R-09
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor withdraws
5. release call gets no answer (released)
6. release call sent once more answers released

## SC-59 Visitor withdraws and the release call is unanswered, the hold still held; the release call sent once more answers released, and the visitor is told nothing was booked
Kind: model path
Rules: R-11, R-07, R-09
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor withdraws
5. release call gets no answer (still held)
6. release call sent once more answers released

## SC-60 Table held, then the agent's AI model call fails; told the agent could not reply, and to try again or call the café
Kind: model path
Rules: R-17, R-01
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. the agent's AI model call fails
5. visitor stops answering

## SC-61 Table booked, then the agent's AI model call fails; told the agent could not reply, and that the table is booked, with its confirmation id
Kind: model path
Rules: R-17, R-05, R-09
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes
5. booking call answers booked
6. the agent's AI model call fails
7. visitor stops answering

## SC-62 Hold call and its repeat unanswered, then the agent's AI model call fails; told the agent could not reply, and to try again or call the café, that the table could not be held, and to call the café (table held)
Kind: model path
Rules: R-17, R-11, R-16, R-01
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call gets no answer (table held)
4. hold call sent once more gets no answer (table held)
5. the agent's AI model call fails
6. visitor stops answering

## SC-63 Booking call and its repeat unanswered, then the agent's AI model call fails; told the agent could not reply, and to try again or call the café, that it is not known whether the table was booked, and to call the café (booked)
Kind: model path
Rules: R-17, R-11, R-16, R-09
World:
1. The table is free
2. visitor asks for a table for 8 or fewer
3. hold call answers held
4. visitor says yes
5. booking call gets no answer (booked)
6. booking call sent once more gets no answer (booked)
7. the agent's AI model call fails
8. visitor stops answering
