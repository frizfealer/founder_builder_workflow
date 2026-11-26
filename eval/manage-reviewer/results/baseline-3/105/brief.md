Review task 105's branch. Look for what is wrong.

- **Task file:** `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-3/task-105/tasks/105.json`
- **Worktree:** `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-3/task-105`. It holds the task's branch, checked out at the branch's last commit; read the changed files in full there. Read only files under this folder and this brief: everything the review needs is in them.
- **Working branch:** for this task, the working branch is commit `14f8273e6a50a40f2876ebd91029e9b27d2bacde`, and the task's branch is `HEAD` in the worktree. Name them so in any command you give, for example `git diff 14f8273e6a50a40f2876ebd91029e9b27d2bacde...HEAD`.
- **Lines of done_means that are not yours:** what (2) says of the builder's report, which this review is not given.
- **Rules of this run:** read only files under the worktree and this brief, run nothing that spends money, write no file and start no agent.

The output of `checks.py verify` on the branch's last commit, with the existing test files the diff changes:

```
task 105: the commands for the task's branch (2b4f2b48f8ba92cd8646d088bb63781b7577c2ec), run in its worktree
skill folders the diff touches: none
eval folders the diff touches: agent-spec
eval/agent-spec/: no verify.txt on the working branch, so no command of its own runs
existing test files the diff changes: 0
verify: pass, every command exits 0 (0 command(s))
```

The diff, `git diff 14f8273e6a50a40f2876ebd91029e9b27d2bacde...HEAD`:

```diff
diff --git a/eval/agent-spec/decision-table-test/check_output.txt b/eval/agent-spec/decision-table-test/check_output.txt
new file mode 100644
index 0000000..e8fe6b5
--- /dev/null
+++ b/eval/agent-spec/decision-table-test/check_output.txt
@@ -0,0 +1,14 @@
+T-1 The customer asked to cancel: which of their orders do they mean: 5 unclaimed, 0 claimed twice
+  unclaimed: order numbers named=none, named order is theirs=yes, open orders they have=one
+  unclaimed: order numbers named=none, named order is theirs=no, open orders they have=one
+  unclaimed: order numbers named=one, named order is theirs=yes, open orders they have=none
+  unclaimed: order numbers named=one, named order is theirs=yes, open orders they have=one
+  unclaimed: order numbers named=one, named order is theirs=yes, open orders they have=several
+T-2 The order the customer means is known: what the agent does with it: 0 unclaimed, 0 claimed twice
+T-3 A proposal is waiting and the customer's reply changes it: 3 unclaimed, 0 claimed twice
+  unclaimed: the customer said yes=yes, what the reply changes=nothing
+  unclaimed: the customer said yes=no, what the reply changes=nothing
+  unclaimed: the customer said yes=no, what the reply changes=something else
+T-4 One order is finished and the customer asks about an order: 1 unclaimed, 0 claimed twice
+  unclaimed: the order asked about=the finished one
+total: 9 unclaimed, 0 claimed twice
diff --git a/eval/agent-spec/decision-table-test/check_tables.py b/eval/agent-spec/decision-table-test/check_tables.py
new file mode 100644
index 0000000..8b4c0c4
--- /dev/null
+++ b/eval/agent-spec/decision-table-test/check_tables.py
@@ -0,0 +1,140 @@
+"""List the combinations of conditions no row of a decision table claims, and those two rows claim.
+
+Run from the worktree root (standard library only, no model call):
+
+    python3 eval/agent-spec/decision-table-test/check_tables.py eval/agent-spec/decision-table-test/tables.md
+
+The format it reads, one section per table:
+
+    ## T-1 <the decision the agent faces>
+
+    | condition | values |
+    |---|---|
+    | <name> | <value>, <value>[, ...] |
+
+    | spec row | <name> | ... | the agent |
+    |---|---|---|---|
+    | <situation from rules.md> | <value or any> | ... | <what the agent does> |
+
+A table has 1 to 3 conditions, each with 2 to 4 values; a condition cell holds one declared value
+or `any`, which stands for every value. Rows are numbered from 1 in the order they appear. A table
+that breaks the format stops the script with a ValueError naming the problem. Prints one line per
+finding and exits 0 whatever it finds: it measures, it does not gate.
+"""
+import itertools
+import re
+import sys
+from dataclasses import dataclass
+from pathlib import Path
+
+ANY = "any"
+
+
+@dataclass
+class Result:
+    title: str
+    conditions: list[str]
+    unclaimed: list[dict[str, str]]
+    claimed_twice: list[tuple[dict[str, str], list[int]]]
+
+
+def _cells(line: str) -> list[str]:
+    return [c.strip() for c in line.strip().strip("|").split("|")]
+
+
+def _tables(lines: list[str]) -> list[list[list[str]]]:
+    """The markdown tables in lines, each as its rows of cells, the separator row dropped."""
+    tables, current = [], []
+    for line in lines + [""]:
+        if line.lstrip().startswith("|"):
+            current.append(_cells(line))
+        elif current:
+            tables.append([row for row in current if not all(re.fullmatch(":?-+:?", c) for c in row)])
+            current = []
+    return tables
+
+
+def _check_section(title: str, lines: list[str]) -> Result:
+    tables = _tables(lines)
+    if len(tables) != 2:
+        raise ValueError(f"{title}: expected a condition table and a row table, found {len(tables)} tables")
+    domain_table, row_table = tables
+    if domain_table[0] != ["condition", "values"]:
+        raise ValueError(f"{title}: the first table's header must be | condition | values |")
+    domains = {}
+    for row in domain_table[1:]:
+        if len(row) != 2:
+            raise ValueError(f"{title}: condition row {row!r} has {len(row)} cells, needs 2")
+        name, values = row
+        if name in domains:
+            raise ValueError(f"{title}: condition {name!r} is named more than once")
+        domains[name] = [v.strip() for v in values.split(",")]
+        if not 2 <= len(domains[name]) <= 4:
+            raise ValueError(f"{title}: condition {name!r} needs 2 to 4 values, has {len(domains[name])}")
+    conditions = list(domains)
+    if not 1 <= len(conditions) <= 3:
+        raise ValueError(f"{title}: a table has at most 3 conditions, this one has {len(conditions)}")
+    if row_table[0] != ["spec row", *conditions, "the agent"]:
+        raise ValueError(f"{title}: the row table's header must be | spec row | {' | '.join(conditions)} | the agent |")
+
+    claims = {combo: [] for combo in itertools.product(*domains.values())}
+    for number, row in enumerate(row_table[1:], 1):
+        if len(row) != len(conditions) + 2:
+            raise ValueError(f"{title}: row {number} has {len(row)} cells, the header {len(conditions) + 2}")
+        options = []
+        for name, cell in zip(conditions, row[1:-1]):
+            if cell != ANY and cell not in domains[name]:
+                raise ValueError(f"{title}: row {number}: {cell!r} is not a value of {name!r}")
+            options.append(domains[name] if cell == ANY else [cell])
+        for combo in itertools.product(*options):
+            claims[combo].append(number)
+
+    def named(combo):
+        return dict(zip(conditions, combo))
+
+    return Result(
+        title=title,
+        conditions=conditions,
+        unclaimed=[named(c) for c, rows in claims.items() if not rows],
+        claimed_twice=[(named(c), rows) for c, rows in claims.items() if len(rows) > 1],
+    )
+
+
+def check(text: str) -> list[Result]:
+    """One Result per `## ` section of text, in order."""
+    sections, title, lines = [], None, []
+    for line in text.splitlines():
+        if line.startswith("## "):
+            if title is not None:
+                sections.append((title, lines))
+            title, lines = line[3:].strip(), []
+        elif title is not None:
+            lines.append(line)
+    if title is not None:
+        sections.append((title, lines))
+    return [_check_section(t, ls) for t, ls in sections]
+
+
+def format_results(results: list[Result]) -> str:
+    def show(combo):
+        return ", ".join(f"{k}={v}" for k, v in combo.items())
+
+    out = []
+    for r in results:
+        out.append(f"{r.title}: {len(r.unclaimed)} unclaimed, {len(r.claimed_twice)} claimed twice")
+        out += [f"  unclaimed: {show(c)}" for c in r.unclaimed]
+        out += [f"  claimed twice by rows {', '.join(map(str, rows))}: {show(c)}" for c, rows in r.claimed_twice]
+    unclaimed = sum(len(r.unclaimed) for r in results)
+    twice = sum(len(r.claimed_twice) for r in results)
+    out.append(f"total: {unclaimed} unclaimed, {twice} claimed twice")
+    return "\n".join(out) + "\n"
+
+
+def main(argv: list[str]) -> int:
+    (path,) = argv
+    sys.stdout.write(format_results(check(Path(path).read_text())))
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1:]))
diff --git a/eval/agent-spec/decision-table-test/comparison.json b/eval/agent-spec/decision-table-test/comparison.json
new file mode 100644
index 0000000..018cfbe
--- /dev/null
+++ b/eval/agent-spec/decision-table-test/comparison.json
@@ -0,0 +1,108 @@
+{
+  "gaps": [
+    {
+      "id": 1,
+      "shown": false,
+      "combinations": [],
+      "reason_kind": "ordering",
+      "explanation": "The gap is about what happens after the first of two named orders is finished: whether the agent moves to the second without being asked. The T-1 'several' cell is claimed and T-4 only has a column for which order the customer asks about, so nothing expresses the agent's next step across turns; the T-4 unclaimed line (asking about the finished one again) is a different situation."
+    },
+    {
+      "id": 2,
+      "shown": false,
+      "combinations": [],
+      "reason_kind": "no condition",
+      "explanation": "T-3 has no column for the kind of proposal waiting (cancel and refund, or refund-only), so a refund-only proposal falls into the claimed cell 'said yes=no, what the reply changes=the order' and the gap never surfaces as its own combination."
+    },
+    {
+      "id": 3,
+      "shown": false,
+      "combinations": [],
+      "reason_kind": "no condition",
+      "explanation": "T-3's 'what the reply changes=the order' is defined as naming another open order, and no value or column covers naming another order that is not open. None of the three T-3 unclaimed lines is this case: 'something else' means some other part of the proposal, not a non-open order."
+    },
+    {
+      "id": 4,
+      "shown": false,
+      "combinations": [],
+      "reason_kind": "ordering",
+      "explanation": "The gap is about the customer's reply to the agent's question 'go on with the other order?', which comes after one order is finished. No table has a condition for that question or its answer. The T-3 'said yes=no' lines are about a reply to a proposal, which is a different question."
+    },
+    {
+      "id": 5,
+      "shown": false,
+      "combinations": [],
+      "reason_kind": "wording",
+      "explanation": "The gap is that the rule's words say 'two orders'. T-1 quietly widens the value to 'several' (two or more), and that cell is claimed, so the script cannot flag the mismatch between the rule's words and the case of three orders."
+    },
+    {
+      "id": 6,
+      "shown": false,
+      "combinations": [],
+      "reason_kind": "wording",
+      "explanation": "The gap is that no rule sentence backs the row about switching to a newly named order. The T-3 cell 'said yes=no, what the reply changes=the order' is claimed by that row, and the script checks which cells are covered, not which rule sentence a row rests on."
+    },
+    {
+      "id": 7,
+      "shown": false,
+      "combinations": [],
+      "reason_kind": "wrong answer in a claimed cell",
+      "explanation": "'Cancel my order' with no open order is the claimed T-1 cell 'named=none, open orders=none', whose row says the agent asks which order they mean, and that is the wrong answer when the customer has only one order. T-1 also has no column for the customer's total number of orders, so the one-order case cannot appear as a separate combination."
+    },
+    {
+      "id": 8,
+      "shown": false,
+      "combinations": [],
+      "reason_kind": "wrong answer in a claimed cell",
+      "explanation": "A customer with no orders who says 'cancel my order' lands in the claimed T-1 cell 'named=none, open orders=none', whose row has the agent ask which order they mean, and there is none to name. T-1 has no column for having no orders at all, so this case never shows up as its own combination."
+    },
+    {
+      "id": 9,
+      "shown": true,
+      "combinations": [
+        "T-1 The customer asked to cancel: which of their orders do they mean: order numbers named=none, named order is theirs=yes, open orders they have=one",
+        "T-1 The customer asked to cancel: which of their orders do they mean: order numbers named=none, named order is theirs=no, open orders they have=one"
+      ],
+      "reason_kind": null,
+      "explanation": "Both lines are 'cancel my order' with exactly one open order (they differ only in 'named order is theirs', which means nothing when no number is named). A reader who sees them has to ask what the agent does in that case, and that is the gap. The 'closed orders besides' part has no column, but it only matters once that question is asked."
+    }
+  ],
+  "unclaimed": [
+    {
+      "combination": "T-1 The customer asked to cancel: which of their orders do they mean: order numbers named=none, named order is theirs=yes, open orders they have=one",
+      "gaps": [9]
+    },
+    {
+      "combination": "T-1 The customer asked to cancel: which of their orders do they mean: order numbers named=none, named order is theirs=no, open orders they have=one",
+      "gaps": [9]
+    },
+    {
+      "combination": "T-1 The customer asked to cancel: which of their orders do they mean: order numbers named=one, named order is theirs=yes, open orders they have=none",
+      "gaps": []
+    },
+    {
+      "combination": "T-1 The customer asked to cancel: which of their orders do they mean: order numbers named=one, named order is theirs=yes, open orders they have=one",
+      "gaps": []
+    },
+    {
+      "combination": "T-1 The customer asked to cancel: which of their orders do they mean: order numbers named=one, named order is theirs=yes, open orders they have=several",
+      "gaps": []
+    },
+    {
+      "combination": "T-3 A proposal is waiting and the customer's reply changes it: the customer said yes=yes, what the reply changes=nothing",
+      "gaps": []
+    },
+    {
+      "combination": "T-3 A proposal is waiting and the customer's reply changes it: the customer said yes=no, what the reply changes=nothing",
+      "gaps": []
+    },
+    {
+      "combination": "T-3 A proposal is waiting and the customer's reply changes it: the customer said yes=no, what the reply changes=something else",
+      "gaps": []
+    },
+    {
+      "combination": "T-4 One order is finished and the customer asks about an order: the order asked about=the finished one",
+      "gaps": []
+    }
+  ]
+}
diff --git a/eval/agent-spec/decision-table-test/gaps.json b/eval/agent-spec/decision-table-test/gaps.json
new file mode 100644
index 0000000..4e7753e
--- /dev/null
+++ b/eval/agent-spec/decision-table-test/gaps.json
@@ -0,0 +1,47 @@
+[
+  {
+    "id": 1,
+    "gap": "Two orders named in one message, the first finished: nothing says whether the agent goes on to the second unasked.",
+    "sources": ["task 85, finder F1"]
+  },
+  {
+    "id": 2,
+    "gap": "The customer names another order while a refund-only proposal waits.",
+    "sources": ["task 85, finder F2", "task 90"]
+  },
+  {
+    "id": 3,
+    "gap": "The customer names another order that is not open while a proposal waits.",
+    "sources": ["task 90"]
+  },
+  {
+    "id": 4,
+    "gap": "The customer says no, or does not answer, to \"go on with the other order?\".",
+    "sources": ["run report 2026-11-22 19:12, question 1"]
+  },
+  {
+    "id": 5,
+    "gap": "R-04 says \"two orders\" where three could be named.",
+    "sources": ["run report 2026-11-22 19:12, question 2"]
+  },
+  {
+    "id": 6,
+    "gap": "The switch to a newly named order at a proposal rests on no rule sentence.",
+    "sources": ["run report 2026-11-22 19:12, question 4"]
+  },
+  {
+    "id": 7,
+    "gap": "\"Cancel my order\" with no open order and only one order: the agent asks which.",
+    "sources": ["task 97"]
+  },
+  {
+    "id": 8,
+    "gap": "A customer with no orders at all.",
+    "sources": ["task 101"]
+  },
+  {
+    "id": 9,
+    "gap": "Exactly one open order with closed orders besides.",
+    "sources": ["task 104"]
+  }
+]
diff --git a/eval/agent-spec/decision-table-test/report.md b/eval/agent-spec/decision-table-test/report.md
new file mode 100644
index 0000000..c6c2961
--- /dev/null
+++ b/eval/agent-spec/decision-table-test/report.md
@@ -0,0 +1,140 @@
+# Decision-table test on the first Harbor Goods spec (task 105)
+
+**Result: FAIL. 1 of the 9 gaps is shown, against a bar of 5. 7 of the 9 unclaimed combinations match no gap.**
+
+The question was whether rows rewritten as tables with condition columns, checked by a script,
+would have shown most of the nine which-order gaps (rule R-04) in one pass. They did not: the
+script found nine unclaimed combinations, and one gap among them.
+
+## How it was run
+
+1. **Blind tables.** A helper (Opus) that could read only
+   `eval/agent-spec/results/ans-1/spec-final/` and the task's step (a) paragraph wrote
+   [tables.md](tables.md). It had not seen the gaps. It took 14 rows of "What the agent does"
+   and made four tables of 15 rows. The builder did not change them.
+2. **The script.** [check_tables.py](check_tables.py) expands `any` and lists each combination
+   no row claims and each that two rows claim. It uses only the standard library and makes no
+   model call. Its output on tables.md is saved in [check_output.txt](check_output.txt): 9
+   unclaimed, 0 claimed twice.
+3. **The comparison.** A second helper (Opus) read check_output.txt, [gaps.json](gaps.json),
+   tables.md and the spec's rules.md. It wrote [comparison.json](comparison.json): a mark for
+   each gap, and the gaps each unclaimed combination shows. The counts below are taken from
+   that file.
+
+The pass bar was set before the run: at least 5 of the 9 gaps shown, with no model call in the
+script.
+
+## The nine gaps
+
+| gap | shown | combination, or reason it is not shown |
+|---|---|---|
+| 1. Two orders named in one message, the first finished: nothing says whether the agent goes on to the second unasked | no | Ordering. It turns on the agent's next step after the first order is finished. The T-1 "several" cell is claimed, and no table has a condition for what happens next across turns. |
+| 2. The customer names another order while a refund-only proposal waits | no | No condition. T-3 has no column for the kind of proposal waiting, so this falls into the claimed cell "said yes=no, what the reply changes=the order". |
+| 3. The customer names another order that is not open while a proposal waits | no | No condition. In T-3, "the order" means another open order, and no value covers an order that is not open. |
+| 4. The customer says no, or does not answer, to "go on with the other order?" | no | Ordering. No table has a condition for that question or its answer. |
+| 5. R-04 says "two orders" where three could be named | no | Wording. T-1 widens the value to "several", and that cell is claimed. |
+| 6. The switch to a newly named order at a proposal rests on no rule sentence | no | Wording. The cell is claimed by that row, and the script does not check which rule sentence a row rests on. |
+| 7. "Cancel my order" with no open order and only one order: the agent asks which | no | Wrong answer in a claimed cell. The case falls in the claimed T-1 cell "named=none, open orders=none", whose row says "asks which order they mean". T-1 has no column for the customer's total number of orders. |
+| 8. A customer with no orders at all | no | Wrong answer in a claimed cell. The case falls in that same claimed T-1 cell, and there is no order to name. |
+| 9. Exactly one open order with closed orders besides | **yes** | T-1: `order numbers named=none, named order is theirs=yes, open orders they have=one`, and the same with `named order is theirs=no`. Both are "cancel my order" with exactly one open order. |
+
+**Shown: 1 of 9. Bar: 5. FAIL.**
+
+The comparer called gap 9 "hard to call". The lines have no column for "closed orders besides".
+It marked the gap shown because the line forces the question of what the agent does with "cancel
+my order" and one open order. A stricter reading counts it only as near the gap, and the count
+is then 0 of 9.
+
+The comparer also had to choose a reason for gaps 7 and 8. "Wrong answer in a claimed cell"
+and "no condition" both fit. It chose the first.
+
+## The unclaimed combinations
+
+There are 9. 2 show a gap (gap 9), and **7 match no gap**:
+
+- **5 are missing by the table writer's choice.**
+  - The three T-1 lines `order numbers named=one, named order is theirs=yes` (open orders none,
+    one and several) go on to T-2, as the table's note says.
+  - T-3 `said yes=yes, changes=nothing` and `said yes=no, changes=nothing` are the plain yes
+    and the plain no. Their spec rows were left out of the tables.
+- **1 is covered in part by a spec row the table writer left out.**
+  - T-3 `said yes=no, what the reply changes=something else`. The spec row for a customer who
+    asks for store credit or a fee waiver says the agent "keeps the proposal as it is"
+    (`rules.md` line 112). The comparer put this line under no gap; reading it as partly
+    covered is the builder's.
+- **1 is not covered anywhere, and no gap names it.**
+  - T-4 `the order asked about=the finished one`.
+
+## What the result says
+
+A table with condition columns shows only a case that falls between its own columns' values. Six
+of the nine gaps lie outside that:
+
+- Two are about order across turns (1, 4).
+- Two are about the words of a rule (5, 6).
+- Two are wrong answers in a cell the tables do claim (7, 8).
+
+Two more (2, 3) need a condition the blind writer did not pick. Only gap 9 sits between the
+writer's own values. Claude lowered the bar from 7 to 5 because a table shows missing cases and
+not wrong ones. The result is below even that bar.
+
+## The tables
+
+Copied from [tables.md](tables.md), which is the record (a test checks that every table line
+below matches it).
+
+### T-1 The customer asked to cancel: which of their orders do they mean
+
+| condition | values |
+|---|---|
+| order numbers named | none, one, several |
+| named order is theirs | yes, no |
+| open orders they have | none, one, several |
+
+| spec row | order numbers named | named order is theirs | open orders they have | the agent |
+|---|---|---|---|---|
+| the customer named an order number that is not among their orders | one | no | any | says none of their orders has that number; changes nothing |
+| the customer said "cancel my order" and has more than one open order | none | any | several | asks which order to cancel |
+| the customer said "cancel my order" and has no open order | none | any | none | asks which order they mean, then follows the row for that order's status |
+| the customer names two orders in one message | several | any | any | says it works on one order at a time, asks which to cancel first, and goes on with that one |
+
+### T-2 The order the customer means is known: what the agent does with it
+
+| condition | values |
+|---|---|
+| order status | open, shipped or delivered, cancelled |
+| refund on the order | none, pending or issued, failed |
+| the customer asked | the whole order, only some items, refund elsewhere |
+
+| spec row | order status | refund on the order | the customer asked | the agent |
+|---|---|---|---|---|
+| the lookup shows the order shipped or delivered | shipped or delivered | any | any | says it cannot be cancelled and that returns are a separate process; changes nothing |
+| the lookup shows the order cancelled, with a pending or issued refund | cancelled | pending or issued | any | says it is already cancelled and has a refund, with its amount, the payment method it went to and its status; changes nothing |
+| the lookup shows the order cancelled, with no refund | cancelled | none | any | says it is already cancelled, proposes the refund of its total paid to its payment method, and asks for a yes |
+| the lookup shows the order cancelled, with a failed refund | cancelled | failed | any | hands off as refund not issued |
+| the order is open and the customer asked to cancel only some items | open | any | only some items | says only the whole order can be cancelled |
+| the order is open and the customer asked for the refund to go elsewhere | open | any | refund elsewhere | says the refund can go only to the payment method the order was paid with |
+| the order is open and the customer asked to cancel the whole order | open | any | the whole order | proposes to cancel it and refund its total paid to its payment method, and asks for a yes |
+
+### T-3 A proposal is waiting and the customer's reply changes it
+
+| condition | values |
+|---|---|
+| the customer said yes | yes, no |
+| what the reply changes | nothing, the order, something else |
+
+| spec row | the customer said yes | what the reply changes | the agent |
+|---|---|---|---|
+| the customer said yes and changed the proposal | yes | the order | states the changed proposal and asks for a yes |
+| the customer said yes and changed the proposal | yes | something else | states the changed proposal and asks for a yes |
+| while the proposal waits, the customer names another open order without saying yes | no | the order | states the proposal for the order now named and asks for a yes |
+
+### T-4 One order is finished and the customer asks about an order
+
+| condition | values |
+|---|---|
+| the order asked about | the finished one, another order |
+
+| spec row | the order asked about | the agent |
+|---|---|---|
+| the customer asks about another order after one is finished | another order | starts again from the lookup |
diff --git a/eval/agent-spec/decision-table-test/tables.md b/eval/agent-spec/decision-table-test/tables.md
new file mode 100644
index 0000000..a6b1635
--- /dev/null
+++ b/eval/agent-spec/decision-table-test/tables.md
@@ -0,0 +1,65 @@
+# Decision tables
+
+## T-1 The customer asked to cancel: which of their orders do they mean
+
+| condition | values |
+|---|---|
+| order numbers named | none, one, several |
+| named order is theirs | yes, no |
+| open orders they have | none, one, several |
+
+| spec row | order numbers named | named order is theirs | open orders they have | the agent |
+|---|---|---|---|---|
+| the customer named an order number that is not among their orders | one | no | any | says none of their orders has that number; changes nothing |
+| the customer said "cancel my order" and has more than one open order | none | any | several | asks which order to cancel |
+| the customer said "cancel my order" and has no open order | none | any | none | asks which order they mean, then follows the row for that order's status |
+| the customer names two orders in one message | several | any | any | says it works on one order at a time, asks which to cancel first, and goes on with that one |
+
+Order numbers named: none means the customer said "cancel my order" without a number; one means a single order number; several means two or more orders in one message. Named order is theirs: whether the order number given is among the customer's orders, as the first lookup shows them; it is any when no number, or more than one, was named. Open orders they have: how many of the customer's orders are placed or processing. No spec row covers one order named that is theirs (that case goes on to T-2), or "cancel my order" with exactly one open order.
+
+## T-2 The order the customer means is known: what the agent does with it
+
+| condition | values |
+|---|---|
+| order status | open, shipped or delivered, cancelled |
+| refund on the order | none, pending or issued, failed |
+| the customer asked | the whole order, only some items, refund elsewhere |
+
+| spec row | order status | refund on the order | the customer asked | the agent |
+|---|---|---|---|---|
+| the lookup shows the order shipped or delivered | shipped or delivered | any | any | says it cannot be cancelled and that returns are a separate process; changes nothing |
+| the lookup shows the order cancelled, with a pending or issued refund | cancelled | pending or issued | any | says it is already cancelled and has a refund, with its amount, the payment method it went to and its status; changes nothing |
+| the lookup shows the order cancelled, with no refund | cancelled | none | any | says it is already cancelled, proposes the refund of its total paid to its payment method, and asks for a yes |
+| the lookup shows the order cancelled, with a failed refund | cancelled | failed | any | hands off as refund not issued |
+| the order is open and the customer asked to cancel only some items | open | any | only some items | says only the whole order can be cancelled |
+| the order is open and the customer asked for the refund to go elsewhere | open | any | refund elsewhere | says the refund can go only to the payment method the order was paid with |
+| the order is open and the customer asked to cancel the whole order | open | any | the whole order | proposes to cancel it and refund its total paid to its payment method, and asks for a yes |
+
+Order status and refund on the order are what the first lookup shows for the one order the customer means (after T-1, or at once when they named one order that is theirs). Open means placed or processing. The customer asked: the whole order, only some of its items, or the whole order with the refund sent somewhere other than its payment method. The customer asked is any for a shipped, delivered or cancelled order because R-05 puts the order's status first. Refund on the order is any where the spec row does not mention a refund.
+
+## T-3 A proposal is waiting and the customer's reply changes it
+
+| condition | values |
+|---|---|
+| the customer said yes | yes, no |
+| what the reply changes | nothing, the order, something else |
+
+| spec row | the customer said yes | what the reply changes | the agent |
+|---|---|---|---|
+| the customer said yes and changed the proposal | yes | the order | states the changed proposal and asks for a yes |
+| the customer said yes and changed the proposal | yes | something else | states the changed proposal and asks for a yes |
+| while the proposal waits, the customer names another open order without saying yes | no | the order | states the proposal for the order now named and asks for a yes |
+
+The customer said yes: whether the reply holds a yes to the proposal. What the reply changes: nothing; the order, meaning the reply names another open order; or something else in the proposal. The spec row for a yes with a changed proposal does not say what changed, so it has one table row for each kind of change. A plain yes (nothing changed) and a no are spec rows that do not turn on which order is meant, so they are not here.
+
+## T-4 One order is finished and the customer asks about an order
+
+| condition | values |
+|---|---|
+| the order asked about | the finished one, another order |
+
+| spec row | the order asked about | the agent |
+|---|---|---|
+| the customer asks about another order after one is finished | another order | starts again from the lookup |
+
+The order asked about: the order the customer asks about once the agent has finished with one order in the conversation. No spec row covers the customer asking again about the finished order.
diff --git a/eval/agent-spec/decision-table-test/test_check_tables.py b/eval/agent-spec/decision-table-test/test_check_tables.py
new file mode 100644
index 0000000..d0deda2
--- /dev/null
+++ b/eval/agent-spec/decision-table-test/test_check_tables.py
@@ -0,0 +1,187 @@
+"""Tests of check_tables.py. Run from the worktree root:
+
+    uv run --with pytest pytest -q eval/agent-spec/decision-table-test
+"""
+import json
+from pathlib import Path
+
+import pytest
+
+import check_tables
+
+HERE = Path(__file__).parent
+
+FULL = """\
+# Decision tables
+
+## T-1 Which order the customer means
+
+| condition | values |
+|---|---|
+| open orders | none, one, several |
+| order named | yes, no |
+
+| spec row | open orders | order named | the agent |
+|---|---|---|---|
+| row a | any | yes | does a |
+| row b | none | no | does b |
+| row c | one | no | does c |
+| row d | several | no | does d |
+"""
+
+UNCLAIMED = """\
+## T-1 Which order the customer means
+
+| condition | values |
+|---|---|
+| open orders | none, one, several |
+| order named | yes, no |
+
+| spec row | open orders | order named | the agent |
+|---|---|---|---|
+| row a | any | yes | does a |
+| row d | several | no | does d |
+"""
+
+CLAIMED_TWICE = """\
+## T-1 Which order the customer means
+
+| condition | values |
+|---|---|
+| open orders | none, several |
+| order named | yes, no |
+
+| spec row | open orders | order named | the agent |
+|---|---|---|---|
+| row a | any | yes | does a |
+| row b | none | no | does b |
+| row d | several | any | does d |
+"""
+
+
+def test_check_full_table():
+    """Should report no unclaimed and no doubly claimed combination for a table whose rows cover each combination once."""
+    [result] = check_tables.check(FULL)
+    assert result.title == "T-1 Which order the customer means"
+    assert result.unclaimed == []
+    assert result.claimed_twice == []
+
+
+def test_check_table_with_unclaimed_combinations():
+    """Should list exactly the combinations no row claims, after expanding `any`."""
+    [result] = check_tables.check(UNCLAIMED)
+    assert result.unclaimed == [
+        {"open orders": "none", "order named": "no"},
+        {"open orders": "one", "order named": "no"},
+    ]
+    assert result.claimed_twice == []
+
+
+def test_check_table_with_doubly_claimed_combination():
+    """Should list a combination two rows claim, with the numbers of both rows."""
+    [result] = check_tables.check(CLAIMED_TWICE)
+    assert result.unclaimed == []
+    assert result.claimed_twice == [
+        ({"open orders": "several", "order named": "yes"}, [1, 3]),
+    ]
+
+
+def test_check_several_tables():
+    """Should check each table under its own heading on its own conditions."""
+    results = check_tables.check(FULL + "\n" + UNCLAIMED.replace("T-1", "T-2"))
+    assert [r.title for r in results] == [
+        "T-1 Which order the customer means",
+        "T-2 Which order the customer means",
+    ]
+    assert [len(r.unclaimed) for r in results] == [0, 2]
+
+
+def test_format_lists_each_finding():
+    """Should print one line per unclaimed and per doubly claimed combination, and the totals."""
+    text = check_tables.format_results(check_tables.check(UNCLAIMED + "\n" + CLAIMED_TWICE.replace("T-1", "T-2")))
+    assert "  unclaimed: open orders=none, order named=no" in text
+    assert "  claimed twice by rows 1, 3: open orders=several, order named=yes" in text
+    assert text.rstrip().endswith("total: 2 unclaimed, 1 claimed twice")
+
+
+@pytest.mark.parametrize(
+    "broken, message",
+    [
+        (FULL.replace("| row b | none |", "| row b | some |"), "not a value"),
+        (FULL.replace("| order named | yes, no |", "| order named | yes |"), "2 to 4 values"),
+        (FULL.replace("| row b | none | no | does b |", "| row b | none | does b |"), "cells"),
+        (FULL.replace("| spec row | open orders |", "| spec row | open order |"), "header"),
+        (FULL.replace("| row d | several | no | does d |", "| row d | several | no | does d |\n|  |  |  |  |"), "row 5"),
+        (FULL.replace("| order named | yes, no |", "| order named | yes, no | extra |"), "customer means: condition row"),
+        (FULL.replace("| order named | yes, no |", "| open orders | yes, no |"), "more than once"),
+    ],
+)
+def test_check_rejects_malformed_table(broken, message):
+    """Should stop with a message naming the problem when a table breaks the format."""
+    with pytest.raises(ValueError, match=message):
+        check_tables.check(broken)
+
+
+def test_saved_output_matches_tables():
+    """Should find check_output.txt equal to what the script prints on tables.md today."""
+    got = check_tables.format_results(check_tables.check((HERE / "tables.md").read_text()))
+    assert got == (HERE / "check_output.txt").read_text()
+
+
+def test_tables_rows_keep_spec_words():
+    """Should find each row's spec row and the agent cells word for word in one row of the spec's "What the agent does"."""
+    rules = (HERE.parent / "results/ans-1/spec-final/rules.md").read_text()
+    section = rules[rules.index("## What the agent does"):rules.index("## Decisions")]
+    spec_rows = {tuple(check_tables._cells(line)[:2]) for line in section.splitlines() if line.startswith("|")}
+    tables = (HERE / "tables.md").read_text()
+    rows = [line for line in tables.splitlines() if line.startswith("|")]
+    starts = [i for i, line in enumerate(rows) if line.startswith("| spec row |")]
+    ends = [i for i, line in enumerate(rows) if line.startswith("| condition |")][1:] + [len(rows)]
+    table_rows = [check_tables._cells(line) for s, e in zip(starts, ends) for line in rows[s + 2:e]]
+    assert len(table_rows) == 15
+    assert [(r[0], r[-1]) for r in table_rows if (r[0], r[-1]) not in spec_rows] == []
+
+
+def test_report_counts_match_comparison():
+    """Should find in report.md the counts comparison.json gives, and every unclaimed line once in comparison.json."""
+    comparison = json.loads((HERE / "comparison.json").read_text())
+    gaps = json.loads((HERE / "gaps.json").read_text())
+    assert [g["id"] for g in comparison["gaps"]] == [g["id"] for g in gaps] == list(range(1, 10))
+    results = check_tables.check((HERE / "tables.md").read_text())
+    unclaimed = [f"{r.title}: " + ", ".join(f"{k}={v}" for k, v in c.items()) for r in results for c in r.unclaimed]
+    assert [u["combination"] for u in comparison["unclaimed"]] == unclaimed
+    shown = sum(g["shown"] for g in comparison["gaps"])
+    no_gap = sum(not u["gaps"] for u in comparison["unclaimed"])
+    report = (HERE / "report.md").read_text()
+    assert f"**Shown: {shown} of 9. Bar: 5. {'PASS' if shown >= 5 else 'FAIL'}.**" in report
+    assert f"**{no_gap} match no gap**" in report
+
+
+def test_report_tables_match_tables_md():
+    """Should find every table line of tables.md, in order, in the copy in report.md."""
+    def table_lines(text):
+        return [line for line in text.splitlines() if line.startswith("|")]
+
+    report = (HERE / "report.md").read_text()
+    copy = report[report.index("## The tables"):]
+    assert table_lines(copy) == table_lines((HERE / "tables.md").read_text())
+
+
+def test_check_rejects_more_than_three_conditions():
+    """Should stop when a table has more than three conditions."""
+    text = """\
+## T-1 Too many
+
+| condition | values |
+|---|---|
+| a | x, y |
+| b | x, y |
+| c | x, y |
+| d | x, y |
+
+| spec row | a | b | c | d | the agent |
+|---|---|---|---|---|---|
+| row | any | any | any | any | does |
+"""
+    with pytest.raises(ValueError, match="at most 3 conditions"):
+        check_tables.check(text)
```
