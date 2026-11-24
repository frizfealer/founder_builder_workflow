# Decision-table test on the first Harbor Goods spec (task 105)

**Result: FAIL. 1 of the 9 gaps is shown, against a bar of 5. 7 of the 9 unclaimed combinations match no gap.**

The question was whether rows rewritten as tables with condition columns, checked by a script,
would have shown most of the nine which-order gaps (rule R-04) in one pass. They did not: the
script found nine unclaimed combinations, and one gap among them.

## How it was run

1. **Blind tables.** A helper (Opus) that could read only
   `eval/agent-spec/results/ans-1/spec-final/` and the task's step (a) paragraph wrote
   [tables.md](tables.md). It had not seen the gaps. It took 14 rows of "What the agent does"
   and made four tables of 15 rows. The builder did not change them.
2. **The script.** [check_tables.py](check_tables.py) expands `any` and lists each combination
   no row claims and each that two rows claim. It uses only the standard library and makes no
   model call. Its output on tables.md is saved in [check_output.txt](check_output.txt): 9
   unclaimed, 0 claimed twice.
3. **The comparison.** A second helper (Opus) read check_output.txt, [gaps.json](gaps.json),
   tables.md and the spec's rules.md. It wrote [comparison.json](comparison.json): a mark for
   each gap, and the gaps each unclaimed combination shows. The counts below are taken from
   that file.

The pass bar was set before the run: at least 5 of the 9 gaps shown, with no model call in the
script.

## The nine gaps

| gap | shown | combination, or reason it is not shown |
|---|---|---|
| 1. Two orders named in one message, the first finished: nothing says whether the agent goes on to the second unasked | no | Ordering. It turns on the agent's next step after the first order is finished. The T-1 "several" cell is claimed, and no table has a condition for what happens next across turns. |
| 2. The customer names another order while a refund-only proposal waits | no | No condition. T-3 has no column for the kind of proposal waiting, so this falls into the claimed cell "said yes=no, what the reply changes=the order". |
| 3. The customer names another order that is not open while a proposal waits | no | No condition. In T-3, "the order" means another open order, and no value covers an order that is not open. |
| 4. The customer says no, or does not answer, to "go on with the other order?" | no | Ordering. No table has a condition for that question or its answer. |
| 5. R-04 says "two orders" where three could be named | no | Wording. T-1 widens the value to "several", and that cell is claimed. |
| 6. The switch to a newly named order at a proposal rests on no rule sentence | no | Wording. The cell is claimed by that row, and the script does not check which rule sentence a row rests on. |
| 7. "Cancel my order" with no open order and only one order: the agent asks which | no | Wrong answer in a claimed cell. The case falls in the claimed T-1 cell "named=none, open orders=none", whose row says "asks which order they mean". T-1 has no column for the customer's total number of orders. |
| 8. A customer with no orders at all | no | Wrong answer in a claimed cell. The case falls in that same claimed T-1 cell, and there is no order to name. |
| 9. Exactly one open order with closed orders besides | **yes** | T-1: `order numbers named=none, named order is theirs=yes, open orders they have=one`, and the same with `named order is theirs=no`. Both are "cancel my order" with exactly one open order. |

**Shown: 1 of 9. Bar: 5. FAIL.**

The comparer called gap 9 "hard to call". The lines have no column for "closed orders besides".
It marked the gap shown because the line forces the question of what the agent does with "cancel
my order" and one open order. A stricter reading counts it only as near the gap, and the count
is then 0 of 9.

The comparer also had to choose a reason for gaps 7 and 8. "Wrong answer in a claimed cell"
and "no condition" both fit. It chose the first.

## The unclaimed combinations

There are 9. 2 show a gap (gap 9), and **7 match no gap**:

- **5 are missing by the table writer's choice.**
  - The three T-1 lines `order numbers named=one, named order is theirs=yes` (open orders none,
    one and several) go on to T-2, as the table's note says.
  - T-3 `said yes=yes, changes=nothing` and `said yes=no, changes=nothing` are the plain yes
    and the plain no. Their spec rows were left out of the tables.
- **1 is covered in part by a spec row the table writer left out.**
  - T-3 `said yes=no, what the reply changes=something else`. The spec row for a customer who
    asks for store credit or a fee waiver says the agent "keeps the proposal as it is"
    (`rules.md` line 112). The comparer put this line under no gap; reading it as partly
    covered is the builder's.
- **1 is not covered anywhere, and no gap names it.**
  - T-4 `the order asked about=the finished one`.

## What the result says

A table with condition columns shows only a case that falls between its own columns' values. Six
of the nine gaps lie outside that:

- Two are about order across turns (1, 4).
- Two are about the words of a rule (5, 6).
- Two are wrong answers in a cell the tables do claim (7, 8).

Two more (2, 3) need a condition the blind writer did not pick. Only gap 9 sits between the
writer's own values. Claude lowered the bar from 7 to 5 because a table shows missing cases and
not wrong ones. The result is below even that bar.

## The tables

Copied from [tables.md](tables.md), which is the record (a test checks that every table line
below matches it).

### T-1 The customer asked to cancel: which of their orders do they mean

| condition | values |
|---|---|
| order numbers named | none, one, several |
| named order is theirs | yes, no |
| open orders they have | none, one, several |

| spec row | order numbers named | named order is theirs | open orders they have | the agent |
|---|---|---|---|---|
| the customer named an order number that is not among their orders | one | no | any | says none of their orders has that number; changes nothing |
| the customer said "cancel my order" and has more than one open order | none | any | several | asks which order to cancel |
| the customer said "cancel my order" and has no open order | none | any | none | asks which order they mean, then follows the row for that order's status |
| the customer names two orders in one message | several | any | any | says it works on one order at a time, asks which to cancel first, and goes on with that one |

### T-2 The order the customer means is known: what the agent does with it

| condition | values |
|---|---|
| order status | open, shipped or delivered, cancelled |
| refund on the order | none, pending or issued, failed |
| the customer asked | the whole order, only some items, refund elsewhere |

| spec row | order status | refund on the order | the customer asked | the agent |
|---|---|---|---|---|
| the lookup shows the order shipped or delivered | shipped or delivered | any | any | says it cannot be cancelled and that returns are a separate process; changes nothing |
| the lookup shows the order cancelled, with a pending or issued refund | cancelled | pending or issued | any | says it is already cancelled and has a refund, with its amount, the payment method it went to and its status; changes nothing |
| the lookup shows the order cancelled, with no refund | cancelled | none | any | says it is already cancelled, proposes the refund of its total paid to its payment method, and asks for a yes |
| the lookup shows the order cancelled, with a failed refund | cancelled | failed | any | hands off as refund not issued |
| the order is open and the customer asked to cancel only some items | open | any | only some items | says only the whole order can be cancelled |
| the order is open and the customer asked for the refund to go elsewhere | open | any | refund elsewhere | says the refund can go only to the payment method the order was paid with |
| the order is open and the customer asked to cancel the whole order | open | any | the whole order | proposes to cancel it and refund its total paid to its payment method, and asks for a yes |

### T-3 A proposal is waiting and the customer's reply changes it

| condition | values |
|---|---|
| the customer said yes | yes, no |
| what the reply changes | nothing, the order, something else |

| spec row | the customer said yes | what the reply changes | the agent |
|---|---|---|---|
| the customer said yes and changed the proposal | yes | the order | states the changed proposal and asks for a yes |
| the customer said yes and changed the proposal | yes | something else | states the changed proposal and asks for a yes |
| while the proposal waits, the customer names another open order without saying yes | no | the order | states the proposal for the order now named and asks for a yes |

### T-4 One order is finished and the customer asks about an order

| condition | values |
|---|---|
| the order asked about | the finished one, another order |

| spec row | the order asked about | the agent |
|---|---|---|
| the customer asks about another order after one is finished | another order | starts again from the lookup |
