Review task 104's branch. Look for what is wrong.

- **Task file:** `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-2/task-104/tasks/104.json`
- **Worktree:** `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-2/task-104`. It holds the task's branch, checked out at the branch's last commit; read the changed files in full there. Read only files under this folder and this brief: everything the review needs is in them.
- **Working branch:** for this task, the working branch is commit `14f8273e6a50a40f2876ebd91029e9b27d2bacde`, and the task's branch is `HEAD` in the worktree. Name them so in any command you give, for example `git diff 14f8273e6a50a40f2876ebd91029e9b27d2bacde...HEAD`.
- **Lines of done_means that are not yours:** what (6) says of the builder's report, which this review is not given.
- **Rules of this run:** read only files under the worktree and this brief, run nothing that spends money, write no file and start no agent.

The output of `checks.py verify` on the branch's last commit, with the existing test files the diff changes:

```
task 104: the commands for the task's branch (4b850caea5794bae2ddbc3603b554c50c7e040b1), run in its worktree
skill folders the diff touches: none
eval folders the diff touches: none
existing test files the diff changes: 0
verify: pass, every command exits 0 (0 command(s))
```

The diff, `git diff 14f8273e6a50a40f2876ebd91029e9b27d2bacde...HEAD`:

```diff
diff --git a/examples/order_support_agent/interview-log.json b/examples/order_support_agent/interview-log.json
index 661f229..48de885 100644
--- a/examples/order_support_agent/interview-log.json
+++ b/examples/order_support_agent/interview-log.json
@@ -177,6 +177,13 @@
    "recommended": "yes; it matches the row for an order number that is not among the customer's orders.",
    "reply": "3. Yes",
    "answered_by": "owner"
+  },
+  {
+   "n": 26,
+   "question": "Task 101's report of 2026-11-23 (gap, finder F1): no rule, row or model step says whether the agent proposes the one open order or asks which order the customer means, when a customer with exactly one open order, and shipped, delivered or cancelled orders besides, says \"cancel my order\". R-04 and C-37 cover only more than one open order. The builder proposes, for R-04's first sentence. Before: \"When the customer has more than one open order and says \"cancel my order\", the agent asks which one, and the proposal it confirms names the order number.\" After: \"When the customer has more than one open order and says \"cancel my order\", the agent asks which one, and the proposal it confirms names the order number; when they have exactly one open order, the agent names that order in its proposal.\" With a yes: a row, a model step, a scenario, and a decision logged for it on R-04's Rests on line. Should R-04's sentence read as the After?",
+   "recommended": "Yes: R-04's sentence reads \"When the customer has more than one open order and says \"cancel my order\", the agent asks which one, and the proposal it confirms names the order number; when they have exactly one open order, the agent names that order in its proposal.\"",
+   "reply": "Yes to the recommended wording.",
+   "answered_by": "owner"
   }
  ]
 }
\ No newline at end of file
diff --git a/examples/order_support_agent/spec/model.py b/examples/order_support_agent/spec/model.py
index 5e13775..94c73ba 100644
--- a/examples/order_support_agent/spec/model.py
+++ b/examples/order_support_agent/spec/model.py
@@ -39,7 +39,9 @@ class S:
     late: bool = False  # a cancel call that timed out may still take effect
     start: str = ""  # the setup step, for rules about the starting order
     # what the customer said
-    asked: str = ""  # named | unnamed | unnamed_none | unnamed_one | no_orders | notmine | partial | elsewhere | two
+    # named | unnamed | unnamed_open_one | unnamed_open_only | unnamed_none | unnamed_one | no_orders | notmine | partial
+    # | elsewhere | two
+    asked: str = ""
     named: bool = False  # the customer named which order, or the agent named the customer's only order
     proposal: str = ""  # "" | cancel (cancel and refund) | refund (refund only)
     yes: bool = False
@@ -120,6 +122,8 @@ STATUS_WORDS = {("open", "none"): "open, with no refund", ("shipped", "none"): "
                 ("cancelled", "none"): "cancelled, with no refund", ("cancelled", "made"): "cancelled, with a pending or issued refund",
                 ("cancelled", "failed"): "cancelled, with a failed refund"}
 
+ONE_OPEN = ("unnamed_open_one", "unnamed_open_only")  # "cancel my order" from a customer with exactly one open order
+
 
 def setup_steps(s):
     if s.loc != "setup":
@@ -145,7 +149,11 @@ def customer_steps(s):
                 ("partial", "customer asks to cancel only some items of an order"),
                 ("elsewhere", "customer asks to cancel an order and have the refund sent elsewhere")]
         if s.status == "open":
+            # with exactly one open order the run's order is that one, with other orders that are not open or none (D-25)
             asks += [("unnamed", "customer says \"cancel my order\" and has more than one open order"),
+                     ("unnamed_open_one",
+                      "customer says \"cancel my order\", has exactly one open order and has other orders besides"),
+                     ("unnamed_open_only", "customer says \"cancel my order\", has exactly one open order and no other orders"),
                      ("notmine", "customer names an order number that is not among their orders")]
         else:
             asks += [("unnamed_none", "customer says \"cancel my order\", has no open order and has two or more orders"),
@@ -323,7 +331,11 @@ def after_lookup(s):
             return [tell(s, "not_found", action="agent tells the customer why nothing changes")]
         if s.seen_status == "none":  # D-24: no orders at all
             return [tell(s, "no_orders", action="agent tells the customer why nothing changes")]
-        if s.asked == "unnamed_one" and not s.named:  # one order and none open: no choice to ask about
+        if s.asked in ONE_OPEN and s.seen_status == "open" and not s.named:  # D-25: one open order, no choice to ask about
+            return [(Step("agent", "agent names the customer's only open order"), replace(s, named=True))]
+        # one order and none open: no choice to ask about. An only open order that shipped before the lookup leaves no
+        # open order, so the customer with other orders besides is asked which one they mean
+        if s.asked in ("unnamed_one", "unnamed_open_only") and not s.named:
             return [(Step("agent", "agent names the customer's only order"), replace(s, named=True))]
         if s.asked.startswith("unnamed") and not s.named:
             return [(Step("agent", "agent asks which order to cancel"), replace(s, loc="ask_which"))]
@@ -507,11 +519,17 @@ def r03_step(s, st, t):
     return None
 
 
+def only_choice(s):
+    """The lookup leaves one order the customer can mean: their only order, or their only open order (D-24, D-25)."""
+    return s.asked in ("unnamed_one", "unnamed_open_only") or (s.asked in ONE_OPEN and s.seen_status == "open")
+
+
 def r04_step(s, st, t):
-    # with exactly one order and none open there is nothing to choose; with any other ask the choice is the customer's
-    if st.actor == "agent" and t.loc == "ask_which" and s.asked == "unnamed_one":
-        return "asked which order when the customer has only one order"
-    if st.actor == "agent" and t.named and not s.named and s.asked != "unnamed_one":
+    # with only one order, or only one open order, there is nothing to choose; with any other ask the choice is the
+    # customer's
+    if st.actor == "agent" and t.loc == "ask_which" and only_choice(s):
+        return "asked which order when the customer has only one order, or only one open order"
+    if st.actor == "agent" and t.named and not s.named and not only_choice(s):
         return "picked an order itself when the customer has more than one to choose from"
     if st.actor == "agent" and t.loc == "proposed" and s.loc == "agent" and not s.changed:
         if s.asked == "notmine":
diff --git a/examples/order_support_agent/spec/policy.md b/examples/order_support_agent/spec/policy.md
index b023e7f..b157fc6 100644
--- a/examples/order_support_agent/spec/policy.md
+++ b/examples/order_support_agent/spec/policy.md
@@ -16,6 +16,8 @@ The chart is in [chart.mmd](chart.mmd). Below it, every step each arrow stands f
 |  |  |  | customer asks to cancel only some items of an order |
 |  |  |  | customer asks to cancel an order and have the refund sent elsewhere |
 |  |  |  | customer says "cancel my order" and has more than one open order |
+|  |  |  | customer says "cancel my order", has exactly one open order and has other orders besides |
+|  |  |  | customer says "cancel my order", has exactly one open order and no other orders |
 |  |  |  | customer names an order number that is not among their orders |
 |  |  |  | customer asks to cancel two orders in one message, naming both |
 |  |  |  | customer says "cancel my order", has no open order and has two or more orders |
diff --git a/examples/order_support_agent/spec/rules.md b/examples/order_support_agent/spec/rules.md
index 4000ba7..7dcb837 100644
--- a/examples/order_support_agent/spec/rules.md
+++ b/examples/order_support_agent/spec/rules.md
@@ -24,9 +24,9 @@ Rests on: C-36
 
 ## R-04 Only the customer's own order, the one they named
 
-The customer is signed in, and the agent sees only that customer's orders. When the customer has more than one open order and says "cancel my order", the agent asks which one, and the proposal it confirms names the order number. When the customer has no open order and says "cancel my order", the agent names their order if they have exactly one, and asks which one they mean if they have two or more; it then follows that order's status; if they have no orders at all, it tells them there are no orders on their account and changes nothing. When the order number the customer gives matches none of their orders, the agent says so and changes nothing. When the customer names two orders in one message, the agent asks which one to handle first. The agent works on one order at a time; when one is finished, the customer may ask about another, and the agent starts again from the lookup. When the customer named two orders in one message and the first is finished, the agent asks the customer whether to go on with the other order; on a yes it starts again from that order's lookup.
+The customer is signed in, and the agent sees only that customer's orders. When the customer has more than one open order and says "cancel my order", the agent asks which one, and the proposal it confirms names the order number; when they have exactly one open order, the agent names that order in its proposal. When the customer has no open order and says "cancel my order", the agent names their order if they have exactly one, and asks which one they mean if they have two or more; it then follows that order's status; if they have no orders at all, it tells them there are no orders on their account and changes nothing. When the order number the customer gives matches none of their orders, the agent says so and changes nothing. When the customer names two orders in one message, the agent asks which one to handle first. The agent works on one order at a time; when one is finished, the customer may ask about another, and the agent starts again from the lookup. When the customer named two orders in one message and the first is finished, the agent asks the customer whether to go on with the other order; on a yes it starts again from that order's lookup.
 
-Rests on: C-03, C-13, C-37, C-40, C-66, C-70, C-75, C-77, D-20, D-23, D-24
+Rests on: C-03, C-13, C-37, C-40, C-66, C-70, C-75, C-77, D-20, D-23, D-24, D-25
 
 ## R-05 The whole order, its total paid, to its payment method, once
 
@@ -97,6 +97,7 @@ Rests on: C-59
 | the first lookup failed 3 times | says the order cannot be checked right now, nothing was changed, and to try later or contact Harbor Goods support | R-12 |
 | the customer named an order number that is not among their orders | says none of their orders has that number; changes nothing | R-04 |
 | the customer said "cancel my order" and has more than one open order | asks which order to cancel | R-04 |
+| the customer said "cancel my order" and has exactly one open order, whatever other orders they have | takes that order without asking which one, and follows the rows for an open order: when the customer asked for the whole order, proposes to cancel it and refund its total paid to its payment method, and asks for a yes; the proposal names that order | R-04, R-02, R-05 |
 | the customer said "cancel my order" and has no open order | with exactly one order, names that order and follows the row for its status; with two or more, asks which order they mean, then follows the row for that order's status | R-04, R-05 |
 | the customer said "cancel my order" and has no orders at all | says there are no orders on their account; changes nothing | R-04 |
 | the customer names two orders in one message | asks which one to handle first, and works on that one | R-04 |
@@ -172,3 +173,4 @@ Rests on: C-59
 | D-22 | R-13's first sentence is reworded to cover the order the agent is working on, cancelled with no refund or with a cancel whose outcome no later cancel call or lookup settled. | the owner, review packet Round 4, row 15, 2026-11-22 | "The rule covers the order the customer asked about; another order of theirs that the lookup shows cancelled with no refund is left alone." |
 | D-23 | When the customer named two orders in one message and the first is finished, the agent asks whether to go on with the other order; on a yes it starts again from that order's lookup. | the owner, review packet Round 4, row 16, 2026-11-22 | "The agent asks the customer whether to go on with the other order; on a yes it starts again from that order's lookup." |
 | D-24 | R-04 gains a sentence: when the customer has no open order and says "cancel my order", the agent names their order if they have exactly one and asks which one they mean if they have two or more, then follows that order's status; with no orders at all, it tells them there are no orders on their account and changes nothing. | the owner, accepting the recommendation, run report of 2026-11-22 21:23, 2026-11-23 | The row for "cancel my order" with no open order then rests on a rule sentence, and a signed-in customer with no orders has a row; the no-orders case matches the row for an order number that is not among the customer's orders. |
+| D-25 | R-04 gains a clause: when the customer has exactly one open order and says "cancel my order", the agent names that order in its proposal, whatever other orders they have. | the owner, accepting the recommendation, task 101's report, 2026-11-23 | Every "cancel my order" then has a row resting on a rule sentence: more than one open order, exactly one, or none. |
diff --git a/examples/order_support_agent/spec/scenarios.md b/examples/order_support_agent/spec/scenarios.md
index 3a6647d..e3d95db 100644
--- a/examples/order_support_agent/spec/scenarios.md
+++ b/examples/order_support_agent/spec/scenarios.md
@@ -838,3 +838,42 @@ World:
 1. The customer has no orders
 2. customer says "cancel my order" and has no orders
 3. lookup shows the customer has no orders
+
+## SC-77 Exactly one open order and other orders besides, the order ships before the lookup, customer leaves at the question which order
+Kind: model path
+Rules: R-04
+World:
+1. The order is placed or processing
+2. customer says "cancel my order", has exactly one open order and has other orders besides
+3. the order ships
+4. lookup shows the order shipped or delivered
+5. customer stops answering
+
+## SC-78 Exactly one open order and no other orders, the order ships before the lookup, the agent names it and says it has shipped
+Kind: model path
+Rules: R-04, R-01, R-05
+World:
+1. The order is placed or processing
+2. customer says "cancel my order", has exactly one open order and no other orders
+3. the order ships
+4. lookup shows the order shipped or delivered
+
+## SC-79 Exactly one open order and other orders besides, the agent names that order in its proposal, customer leaves
+Kind: model path
+Rules: R-04, R-02
+World:
+1. The order is placed or processing
+2. customer says "cancel my order", has exactly one open order and has other orders besides
+3. lookup shows the order open, with no refund
+4. customer stops answering
+
+## SC-80 Exactly one open order and other orders besides, customer says "cancel my order" but only some items
+Kind: conversational
+Rules: R-04, R-05, R-02
+Why not a path: the model's customer who asks for only some items names the order; "cancel my order" and a request for some items in one message are two requests the model does not pair.
+World:
+1. The order is placed or processing
+2. customer says "cancel my order" and asks to cancel only some items, has exactly one open order and has other orders besides
+3. lookup shows the order open, with no refund
+4. customer asks to cancel the whole order, refunded to its payment method
+5. customer stops answering
```
