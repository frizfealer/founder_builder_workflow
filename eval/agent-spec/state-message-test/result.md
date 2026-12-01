# State-by-message test on the café spec before the later fixes (task 161)

**Result: FAIL. Shown: 5 of 9 applicable cases; the bar needs 6. Listed pairs that show no case: 11 of 20; the bar allows 10.**

The pass bar, as the task's notes set it before the run: "at least 5 of every 8 applicable cases
shown (62 percent), and at most half of the listed pairs showing no labelled case." 5 of 9 is 56
percent. 11 of 20 is more than half. The check fails on both counts as the pairs are listed. The
second count depends on what is counted as a pair, and counted per model state it would be met (see
[The listed pairs](#the-listed-pairs)); the first does not, and it alone fails the check.

The question was whether a script that tries every kind of visitor message in every state of the
spec's model, and lists where two rows of "What the agent does" apply or none does, would have
shown most of the café spec's later fixes in one pass. It shows 5 of the 9 that could arise at the
commit under test, and neither of the two collisions that started the task (cases 8 and 9).

## How it was run

The spec under test is the café spec at `b12757d`, the first parent of task 110's merge, copied
unchanged into [old-spec/](old-spec/) (a test checks the copy against git). check.py reads its
model with 0 errors: 261 states, 100 of them in which the agent has spoken and the visitor has
the turn.

1. **The labelled set.** [cases.json](cases.json), committed in `f29dec2` before anything ran:
   the nine cases of the notes and the five parts of task 160's finding F7. Five are not
   applicable, each with its reason: cases 4 to 7 and 14 need start times on the hour or the half
   hour (task 128) or the allowed window (task 144), which did not exist at `b12757d`.
2. **Message kinds and row conditions.** A helper (Opus) that could read only `old-spec/` wrote
   [rows.py](rows.py): 12 message kinds and a condition per row on a model state and a kind. It
   had not seen the cases. The builder did not change it (committed alone in `36729e4`). It made
   the 8 rows that answer a call (hold, booking, release) never apply to a visitor's message.
3. **The script.** [check_state_message.py](check_state_message.py), with
   [tests](test_check_state_message.py), standard library and check.py only, no model call. It
   walks the 100 states with the 12 kinds and lists each pair where two or more rows apply or none
   does. A listed pair groups the model states the conditions cannot tell apart for that kind (the
   fields they read are in [pairs.json](pairs.json)), so the 20 listed pairs stand for 786 of the
   1,200 pairs of one model state and one kind. Output: [check_output.txt](check_output.txt),
   [pairs.json](pairs.json). **20 pairs, all of them "no row applies"; no pair where two rows
   apply.**
4. **The opened model.** [open-model/model.py](open-model/model.py) uses the old model's setup,
   booking system, agent steps, chart and rule checkers as they are (a test checks that its steps
   equal the old model's in every state but the visitor's), adds a field `said`, and lets the
   visitor send each of the 12 kinds in every state of `ask_size`, `proposed` and `end`. A kind
   moves the state as the old visitor step of that kind does; a kind the old model has no step for
   only gives the agent the turn. check.py's walk (`explore`, `find_breaks`) runs on it: 215,992
   states. Output: [open_walk.json](open_walk.json).
5. **Blind checkers.** A helper (Opus) that could read only `old-spec/rules.md` and
   [checker-interface.md](checker-interface.md) (the state, the steps and the names of the agent's
   acts, written by the builder, without the agent's steps) wrote [blind_rules.py](blind_rules.py):
   checkers for R-01 to R-11. The builder did not change it.
6. **The comparison.** A second helper (Opus) read the cases, the script's output, the walk's
   breaks, the old spec, and, for the group and order marks only, the spec as it is now and the
   cases' sources. It did not read this task's file, but it was not blind to the pass bar:
   cases.json, which it read, holds the bar (`pass_bar`); the task did not ask for it to be blind
   to the bar. Its hard calls lean toward shown (P04 for case 13, P11 for case 10, B14 and B20,
   named below); none of them changes the 5 or the FAIL. It wrote
   [comparison.json](comparison.json); every count below is taken from that file.

## The cases

| case | shown by a listed pair | own checkers | blind checkers | one rule on a group of states | one order between two rules |
|---|---|---|---|---|---|
| 1. A visitor asks which tables are free | **yes**: P03 | no | **yes**: B14 | no | no |
| 2. A yes after a change the agent could not carry out | **yes**: P09, P16, P19 | no | **yes**: B20 | yes | no |
| 3. A request as a free-tables question with all three details | no | no | no | no | yes |
| 4. A time in between while a table is held | not applicable | | | | |
| 5. A start outside the window while a table is held | not applicable | | | | |
| 6. Holding again when the start is by then outside the window | not applicable | | | | |
| 7. A new time named after the window was stated | not applicable | | | | |
| 8. Asking again for a table whose hold expired twice | no | no | no | yes | yes |
| 9. More than 8 after a booking call that got no answer | no | no | no | yes | yes |
| 10. A request for 8 or fewer after one | **yes**: P11, P12, P13 | no | no | yes | yes |
| 11. A free-tables question with all three details after one | no | no | no | yes | yes |
| 12. A withdrawal after one | **yes**: P15 | no | **yes**: B15 | yes | yes |
| 13. A yes again, or a try-again, after one | **yes**: P04, P09 | no | no | yes | yes |
| 14. A time in between or outside the window after one | not applicable | | | | |

**Shown by the listed pairs: 5 of 9. Bar: 6 of 9. FAIL.**

Why the four others are not shown, as the comparer gives it:

- **Cases 8 and 9 are a row against a rule.** The request row (case 8) and the row for more than
  8 (case 9) each apply alone; R-10 and R-11 speak through rows that answer a call, which never
  apply to a visitor's message. One row applies, so no pair is listed.
- **Cases 3 and 11 need a kind the helper did not write.** Its kind for a free-tables question
  carries no date, time or party size, so the question that is also a request is never tried
  (hard to call: the comparer notes that by the bare criterion the case belongs to P03's kind).

Hard calls the comparer named on the shown side: P04 ("wants to book" after "it is not known")
stands for case 13's try-again; P11 (a yes with a change after "it is not known") is case 10 by
F7's own reading.

## The listed pairs

| pair | message kind | where | case it shows |
|---|---|---|---|
| P01 | ask_another_time | after the reply to more than 8 | none |
| P02 | cancel_existing | every state | none |
| P03 | ask_free_tables | every state | 1 |
| P04 | want_to_book | every state | 13 |
| P05 | yes | asked for a party size | none |
| P06 | yes_earlier | asked for a party size | none |
| P07 | yes_and_change | asked for a party size | none |
| P08 | stops_answering | every state | none |
| P09 | yes | conversation ended | 2, 13 |
| P10 | yes_earlier | ended, no change and no expiry | none |
| P11 | yes_and_change | conversation ended | 10 |
| P12 | ask_8_or_fewer | a table held | 10 |
| P13 | ask_another_time | a table held | 10 |
| P14 | yes_earlier | first proposal waiting | none |
| P15 | withdraw | the table booked | 12 |
| P16 | yes_earlier | ended after a change | 2 |
| P17 | yes_earlier | ended after one expiry | none |
| P18 | yes_earlier | ended after two expiries | none |
| P19 | yes_earlier | ended after a change and one expiry | 2 |
| P20 | yes_earlier | ended after a change and two expiries | none |

**Listed pairs that show no labelled case: 11 of 20. Bar: at most 10. FAIL.**

This count is over listed pairs, and a listed pair is a group of model states the row conditions
cannot tell apart for one kind (step 3); the bar does not say which kind of pair it means. The 20
listed pairs stand for 786 of the 1,200 pairs of one model state and one kind (the `model_states`
of each pair in [pairs.json](pairs.json)), and the 11 that show no case stand for 258 of the 786.
Counted per model state, at least 258 of 786 show no case: at least, because a listed pair that
shows a case need not show it in every one of its states (P09, a yes in an ended conversation, also
holds the end in which the visitor stopped answering after being told the largest party is 8, one
of its examples in pairs.json, which shows neither case 2 nor case 13). Read loosely,
with every state of a listed pair that shows a case counted as showing it, 258 of 786 is 33
percent, under half, and the second count would be met. The first count (5 of 9) does not depend
on how pairs are grouped, so the check fails either way.

Of the 11, P02 (cancelling a reservation that exists: R-08's row names only a change) and P08 (a
visitor who stops answering) are gaps in the old spec that no case names. P05 to P07, P10 and P14
are a yes, or a yes to an earlier proposal, where there is no proposal to say yes to.

## The model's own checkers, and blind ones

check.py's walk of the opened model, one shortest path per break:

- **With the model's own checkers: 3 breaks; cases shown: 0 of 9.** O1 (R-06, a request for 8 or
  fewer while a table is held), O2 (R-07, a withdrawal while asked for a party size), O3 (R-09, a
  withdrawal after the table was booked).
- **With the blind checkers: 20 breaks; cases shown: 3 of 9** (cases 1, 2 and 12, by B14, B20 and
  B15; B14 and B20 are hard calls: each reaches the case through flags the opened model leaves set
  from an earlier message).
- **States in which the agent has no step: 0.** The old agent always has a step: it answers on
  whatever flags the state holds.

**Breaks only one of the two sets gives** (the other set has no checker of the same rule that fires
on the break's path, nor, for an end checker, on the end the visitor's leaving makes from the path's
last state; the own R-05, R-07 and R-09 checkers are end checkers, which fire only once the
conversation ends):

- Only the own checkers: O3, R-09 "told the visitor nothing was booked when the table was booked".
- Only the blind checkers, 16: B1 R-08 "existing-reservation request not refused"; B2 R-03 "earlier
  yes not answered with ask for yes"; B5 R-08 "changes hold on existing-reservation request"; B6
  R-01 "proposes after hold got no answer"; B7 R-03 "books without a yes"; B8 R-01 "proposes a
  table not held"; B9 R-01 "proposes a taken table"; B11 R-04 "asks again without holding changed
  table"; B12 R-06 "failed release not told"; B13 R-08 "books on existing-reservation request"; B14
  R-03 "books on a question or want-to-book"; B16 R-04 "changed table held but not proposed"; B17
  R-01 "failed hold not told"; B18 R-01 "taken table not told"; B19 R-10 "holds again after second
  expiry"; B20 R-10 "second expiry not told not booked".
- Both: O1 with B4 (R-06); O2 with B3 (R-07: O2 is B3's path and then the visitor leaving, and the
  blind R-07 checker fires on it); B10 (R-07: it ends while asked for a party size, after a
  withdrawal with the hold not released, and the own R-07 checker fires once the visitor leaves);
  and B15 (R-09, the own R-09 checker fires on its path; its shortest path for that reason is O3's).

Why the own checkers show none of the cases, case by case. The old agent's steps read `big`,
`earlier_yes`, `withdrawn` and `changed` before `book_last`, and `book_last` before `yes` and the
hold call's answer (`old-spec/model.py`, `agent_steps`):

- **Cases 10, 11 and 13.** After a booking call that got no answer, a request for 8 or fewer, a
  question about free tables, a yes or a wish to book each get "it is not known" again, because
  `book_last` is read before `yes` and the hold call's answer, and no own checker breaks on that.
  The collision is in the rows of rules.md, which the model's agent does not follow there. (Case 10
  through P11, a yes with a change, differs: `changed` is read first, so the agent releases the
  hold, holds the changed table and then says "it is not known"; no own checker forbids that hold.)
- **Case 9.** `big` is read first, so the agent follows R-02's row: the largest party is 8, and it
  asks for a new party size. No own checker covers R-11's reply to a later message: the own R-11
  checker forbids only a second booking call.
- **Case 12.** `withdrawn` is read first, so the agent releases the hold and says nothing was
  booked. When the call did book, the own R-09 checker fires on that path (B15's), but check.py
  lists one shortest path per rule and reason, and for that reason it is O3, a withdrawal after
  "booked", which shows no case.

Most of the blind breaks (B7, B8, B11, B13, B14, B16 to B20) come from flags such as `yes` and
`changed` that the old model never had to clear, because it gave the visitor no later turn.

## Pairs the old model did not walk

Of the 1,200 pairs of a state in which the agent has spoken (100) and a message kind (12) (here a
pair is one model state and one kind, not a listed pair), the old
model walked 38 and **did not walk 1,162**, which [not_walked.json](not_walked.json) holds as data,
one pair to a line (67 different pairs of chart state and kind). Every pair in an ended conversation
is among them, since the old model gave the visitor no turn there.

## One rule on a group of states, or one order between two rules

Of the 9 applicable cases, **one rule on a group of states would have answered 7** (2, 8, 9, 10,
11, 12, 13), and **one stated order between two rules would have answered 7** (3, 8, 9, 10, 11, 12,
13). Case 1 is answered by neither. The comparer named:

| group of states | its rule | cases |
|---|---|---|
| No table can be held in this conversation any more | After a booking call that got no answer, the agent makes no hold, booking or release call; to any message it tells the visitor it is not known whether the table was booked and asks them to call the café. | 9, 10, 11, 12, 13 |
| No proposal waiting for a yes | When no proposal is waiting, a yes books nothing; the agent says there is no proposal to say yes to, and that the visitor may ask for a table. | 2 |
| Given up on the table (its hold expired twice) | The agent holds that table no more in the conversation; to a request for it, it holds nothing and says the table could not be booked. | 8 |

| order | cases |
|---|---|
| R-11 outranks every row for a visitor's message after a booking call that got no answer | 9, 10, 11, 12, 13 |
| R-10 outranks the row for a request for 8 or fewer when nothing is held | 8 |
| The row for a request for 8 or fewer outranks R-03's sentence on a question about free tables | 3 |

Hard calls the comparer named: cases 10 to 13 are still open for the owner (F7), so "answered" there
means a single answer that matches the booking tools, not one the owner has given; the group rule
for case 9 does not say "the maximum is 8", which D-21 adds; the order for case 3 reads D-07 as an
order where it may be read as how a message is classed.

## What the result says

- The pairs found gaps, not collisions: no pair had two rows applying. The helper made every row
  that answers a call never apply to a visitor's message, so a rule that speaks only through such
  a row (R-10, R-11) never meets a request row. Both collisions that led to the task (cases 8 and
  9) are of that kind, and both are missed.
- The shown cases come from trying every kind in ended conversations (P09, P11, P15, P16, P19) and
  from kinds no row has (P03, P04). That part of the idea works: 4 of the 5 shown cases are after a
  conversation the old model had ended.
- The model's own checkers show none of the cases once the visitor may speak everywhere: for cases
  10, 11 and 13 the model's agent already follows an order the rules do not state (`book_last`
  before `yes`); for case 9 no own checker covers R-11's reply to a later message; for case 12 the
  own R-09 checker fires, but its listed path for that reason is O3, which shows no case. Blind
  checkers show 3 cases among 20 breaks, most of them from flags an opened model leaves set.
- A group of states or an order between rules would have answered 7 of 9 each, and together 8 of 9;
  the group "no table can be held in this conversation any more" and the order "R-11 outranks every
  row after a booking call that got no answer" each cover five cases.

## What the check cost to write for one spec

- Code by the builder: the script, 253 lines; its tests, 203 lines; the opened model, 94 lines; the
  checker interface, 134 lines.
- By helpers: rows.py, 126 lines; blind_rules.py, 253 lines; comparison.json.
- Helper tokens: 60,081 (message kinds and row conditions), 67,827 (blind checkers), 160,398
  (comparison): 288,306 in all, besides the builder's own run. No Claude API call.
- The script and both walks run in about 12 seconds.
