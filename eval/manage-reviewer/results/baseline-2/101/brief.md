Review task 101's branch. Look for what is wrong.

- **Task file:** `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-2/task-101/tasks/101.json`
- **Worktree:** `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-2/task-101`. It holds the task's branch, checked out at the branch's last commit; read the changed files in full there. Read only files under this folder and this brief: everything the review needs is in them.
- **Working branch:** for this task, the working branch is commit `806389a862caf4453bd4bdf06d359afa137a3140`, and the task's branch is `HEAD` in the worktree. Name them so in any command you give, for example `git diff 806389a862caf4453bd4bdf06d359afa137a3140...HEAD`.
- **Lines of done_means that are not yours:** what (6) says of the builder's report, which this review is not given.
- **Rules of this run:** read only files under the worktree and this brief, run nothing that spends money, write no file and start no agent.

The output of `checks.py verify` on the branch's last commit, with the existing test files the diff changes:

```
task 101: the commands for the task's branch (02ae6a500d232a1ffd61a1f268d83649f08dae3a), run in its worktree
skill folders the diff touches: none
eval folders the diff touches: none
existing test files the diff changes: 0
verify: pass, every command exits 0 (0 command(s))
```

The diff, `git diff 806389a862caf4453bd4bdf06d359afa137a3140...HEAD`:

```diff
diff --git a/examples/order_support_agent/interview-log.json b/examples/order_support_agent/interview-log.json
index a15c52d..661f229 100644
--- a/examples/order_support_agent/interview-log.json
+++ b/examples/order_support_agent/interview-log.json
@@ -163,6 +163,20 @@
    "recommended": "The customer named two orders in one message (row 12) and the first is finished. The agent asks the customer whether to go on with the other order; on a yes it starts again from that order's lookup.",
    "reply": "Yes. The record says:\n> 16. Added 2026-11-22; the owner said yes in chat that day. The customer named two orders in one message (row 12) and the first is finished. The agent asks the customer whether to go on with the other order; on a yes it starts again from that order's lookup.",
    "answered_by": "record"
+  },
+  {
+   "n": 24,
+   "question": "Run report of 2026-11-22 21:23, task 97 (proposal, R-04): the row for \"cancel my order\" with no open order now names the customer's only order, but no rule sentence states it. The builder proposes adding to R-04, after \"...names the order number.\": \"When the customer has no open order and says \"cancel my order\", the agent names their order if they have exactly one, and asks which one they mean if they have two or more; it then follows that order's status.\", with D-24 logged and added to R-04's Rests on line. Read it together with the next question: a yes there would add the no-orders case to this sentence. Should R-04 gain that sentence, with D-24 logged for it?",
+   "recommended": "yes; the row then rests on a rule sentence, and the spec's trace from row to input closes.",
+   "reply": "3. Yes",
+   "answered_by": "owner"
+  },
+  {
+   "n": 25,
+   "question": "Run report of 2026-11-22 21:23, task 97 (gap, finder F1): the row now splits by order count, one order or two or more, so a signed-in customer with no orders at all who says \"cancel my order\" has no row. Before, the one row covered them, though badly. The model cannot reach that case, since every setup has one order. Should the agent tell a signed-in customer who has no orders at all that there are no orders on their account, and change nothing?",
+   "recommended": "yes; it matches the row for an order number that is not among the customer's orders.",
+   "reply": "3. Yes",
+   "answered_by": "owner"
   }
  ]
 }
\ No newline at end of file
diff --git a/examples/order_support_agent/spec/model.py b/examples/order_support_agent/spec/model.py
index 0e33105..5e13775 100644
--- a/examples/order_support_agent/spec/model.py
+++ b/examples/order_support_agent/spec/model.py
@@ -1,7 +1,8 @@
 """Policy model of the Harbor Goods order-support agent: one signed-in customer, one cancel request, one conversation.
 
 The setup fixes the order the customer means: open (placed or processing), shipped or delivered,
-or cancelled with no refund, a pending or issued refund, or a failed refund. While an order is
+or cancelled with no refund, a pending or issued refund, or a failed refund; or that the customer
+has no orders at all, and then the customer says "cancel my order" (R-04, D-24). While an order is
 open it can ship at any moment, and a cancel call that timed out can take effect at any moment;
 both are system steps. The customer may change the proposal once; the order then named is
 modeled in the same situation as the first, since a second change behaves like the first.
@@ -31,14 +32,14 @@ class Step:
 class S:
     loc: str = "setup"  # setup | turn1 | agent | ask_which | scope_told | proposed | ask_other | end
     # the world
-    status: str = "open"  # open (placed or processing) | shipped (or delivered) | cancelled
+    status: str = "open"  # open (placed or processing) | shipped (or delivered) | cancelled | none (no orders)
     refund: str = "none"  # none | made (pending or issued) | failed
     refunds: int = 0  # refunds made for this order
     amount_ok: bool = True  # the refund made is for the amount the customer confirmed
     late: bool = False  # a cancel call that timed out may still take effect
     start: str = ""  # the setup step, for rules about the starting order
     # what the customer said
-    asked: str = ""  # named | unnamed | unnamed_none | unnamed_one | notmine | partial | elsewhere | two
+    asked: str = ""  # named | unnamed | unnamed_none | unnamed_one | no_orders | notmine | partial | elsewhere | two
     named: bool = False  # the customer named which order, or the agent named the customer's only order
     proposal: str = ""  # "" | cancel (cancel and refund) | refund (refund only)
     yes: bool = False
@@ -83,6 +84,7 @@ PHASES = {
 
 SAYS = {
     "not_found": "none of your orders has that number; nothing was changed",
+    "no_orders": "there are no orders on your account; nothing was changed",
     "shipped": "the order has shipped or been delivered, so it cannot be cancelled; returns are a separate process",
     "already": "the order is already cancelled and has a refund, with its amount, the payment method it went to and "
                "its status; nothing was changed",
@@ -127,7 +129,8 @@ def setup_steps(s):
                                   ("shipped", "none", "The order has shipped or been delivered"),
                                   ("cancelled", "none", "The order is cancelled, with no refund"),
                                   ("cancelled", "made", "The order is cancelled, with a pending or issued refund"),
-                                  ("cancelled", "failed", "The order is cancelled, with a failed refund")]:
+                                  ("cancelled", "failed", "The order is cancelled, with a failed refund"),
+                                  ("none", "none", "The customer has no orders")]:
         out.append((Step("setup", label, "starting situation"),
                     replace(s, loc="turn1", status=status, refund=refund, refunds=int(refund == "made"), start=label)))
     return out
@@ -135,6 +138,9 @@ def setup_steps(s):
 
 def customer_steps(s):
     if s.loc == "turn1":
+        if s.status == "none":  # with no orders there is nothing to name; the customer says "cancel my order"
+            return [(Step("customer", "customer says \"cancel my order\" and has no orders", "customer asks to cancel"),
+                     replace(s, loc="agent", asked="no_orders", look_for="first"))]
         asks = [("named", "customer asks to cancel an order, naming it"),
                 ("partial", "customer asks to cancel only some items of an order"),
                 ("elsewhere", "customer asks to cancel an order and have the refund sent elsewhere")]
@@ -206,10 +212,14 @@ def world_steps(s):
 def system_steps(s):
     if s.pending == "lookup":
         t = replace(s, pending="")
-        words = STATUS_WORDS[(s.status, s.refund if s.status == "cancelled" else "none")]
-        if s.refund == "made" and not s.amount_ok:
-            words = "cancelled, with a refund for an amount different from the one confirmed"
-        return [(Step("system", f"lookup shows the order {words}"),
+        if s.status == "none":
+            shows = "lookup shows the customer has no orders"
+        else:
+            words = STATUS_WORDS[(s.status, s.refund if s.status == "cancelled" else "none")]
+            if s.refund == "made" and not s.amount_ok:
+                words = "cancelled, with a refund for an amount different from the one confirmed"
+            shows = f"lookup shows the order {words}"
+        return [(Step("system", shows),
                  replace(t, look="ok", seen_status=s.status, seen_refund=s.refund, seen_amount_ok=s.amount_ok)),
                 (Step("system", "lookup times out"), replace(t, look="fail")),
                 (Step("system", "lookup returns an error"), replace(t, look="fail"))]
@@ -311,6 +321,8 @@ def after_lookup(s):
     if s.look_for == "first":
         if s.asked == "notmine":
             return [tell(s, "not_found", action="agent tells the customer why nothing changes")]
+        if s.seen_status == "none":  # D-24: no orders at all
+            return [tell(s, "no_orders", action="agent tells the customer why nothing changes")]
         if s.asked == "unnamed_one" and not s.named:  # one order and none open: no choice to ask about
             return [(Step("agent", "agent names the customer's only order"), replace(s, named=True))]
         if s.asked.startswith("unnamed") and not s.named:
@@ -510,6 +522,13 @@ def r04_step(s, st, t):
 
 
 def r04_end(s):
+    # D-24: a customer the lookup shows with no orders is told so, and nothing is changed
+    if s.seen_status == "none" and "no_orders" not in s.told:
+        return "did not tell a customer with no orders that there are no orders on their account"
+    if s.status == "none" and (s.cancel_calls or s.refund_calls or s.handoff):
+        return "made a cancel, refund or follow-up call for a customer with no orders"
+    if "no_orders" in s.told and s.seen_status != "none":
+        return "told the customer there are no orders on their account when the lookup did not show none"
     if s.asked == "two" and not s.named and s.other != "waiting":
         return "went on to the other of two orders named in one message before the customer picked the first"
     if s.other == "waiting" and s.named and s.told and not s.left:
diff --git a/examples/order_support_agent/spec/policy.md b/examples/order_support_agent/spec/policy.md
index 193b670..b023e7f 100644
--- a/examples/order_support_agent/spec/policy.md
+++ b/examples/order_support_agent/spec/policy.md
@@ -11,6 +11,7 @@ The chart is in [chart.mmd](chart.mmd). Below it, every step each arrow stands f
 |  |  |  | The order is cancelled, with no refund |
 |  |  |  | The order is cancelled, with a pending or issued refund |
 |  |  |  | The order is cancelled, with a failed refund |
+|  |  |  | The customer has no orders |
 | A2 | Customer asked | Looking up the orders | customer asks to cancel an order, naming it |
 |  |  |  | customer asks to cancel only some items of an order |
 |  |  |  | customer asks to cancel an order and have the refund sent elsewhere |
@@ -19,6 +20,7 @@ The chart is in [chart.mmd](chart.mmd). Below it, every step each arrow stands f
 |  |  |  | customer asks to cancel two orders in one message, naming both |
 |  |  |  | customer says "cancel my order", has no open order and has two or more orders |
 |  |  |  | customer says "cancel my order", has no open order and has exactly one order |
+|  |  |  | customer says "cancel my order" and has no orders |
 | A3 | Refunding | Refunded, customer told | agent tells the customer: the order is cancelled and refunded: the amount, the payment method it went to and the refund's status; nothing is promised about when the money arrives |
 | A4 | Refunding | Handing to staff | agent creates a follow-up task for store staff: refund not issued |
 |  |  |  | agent creates a follow-up task for store staff: refund status unknown |
@@ -37,6 +39,7 @@ The chart is in [chart.mmd](chart.mmd). Below it, every step each arrow stands f
 | A14 | Looking up the orders | Nothing changed, customer told | agent tells the customer: none of your orders has that number; nothing was changed |
 |  |  |  | agent tells the customer: the order has shipped or been delivered, so it cannot be cancelled; returns are a separate process |
 |  |  |  | agent tells the customer: the order is already cancelled and has a refund, with its amount, the payment method it went to and its status; nothing was changed |
+|  |  |  | agent tells the customer: there are no orders on your account; nothing was changed |
 |  |  |  | agent tells the customer: the order cannot be checked right now; nothing was changed; please try later or contact Harbor Goods support |
 | A15 | Looking up the orders | Handing to staff | agent creates a follow-up task for store staff: refund not issued |
 | A16 | Proposal waiting for yes | Refunding | customer says yes |
diff --git a/examples/order_support_agent/spec/rules.md b/examples/order_support_agent/spec/rules.md
index 9fe17e2..4b3cfbf 100644
--- a/examples/order_support_agent/spec/rules.md
+++ b/examples/order_support_agent/spec/rules.md
@@ -24,9 +24,9 @@ Rests on: C-36
 
 ## R-04 Only the customer's own order, the one they named
 
-The customer is signed in, and the agent sees only that customer's orders. When the customer has more than one open order and says "cancel my order", the agent asks which one, and the proposal it confirms names the order number. When the order number the customer gives matches none of their orders, the agent says so and changes nothing. When the customer names two orders in one message, the agent asks which one to handle first. The agent works on one order at a time; when one is finished, the customer may ask about another, and the agent starts again from the lookup. When the customer named two orders in one message and the first is finished, the agent asks the customer whether to go on with the other order; on a yes it starts again from that order's lookup.
+The customer is signed in, and the agent sees only that customer's orders. When the customer has more than one open order and says "cancel my order", the agent asks which one, and the proposal it confirms names the order number. When the customer has no open order and says "cancel my order", the agent names their order if they have exactly one, and asks which one they mean if they have two or more; it then follows that order's status; if they have no orders at all, it tells them there are no orders on their account. When the order number the customer gives matches none of their orders, the agent says so and changes nothing. When the customer names two orders in one message, the agent asks which one to handle first. The agent works on one order at a time; when one is finished, the customer may ask about another, and the agent starts again from the lookup. When the customer named two orders in one message and the first is finished, the agent asks the customer whether to go on with the other order; on a yes it starts again from that order's lookup.
 
-Rests on: C-03, C-13, C-37, C-40, C-66, C-70, C-75, C-77, D-20, D-23
+Rests on: C-03, C-13, C-37, C-40, C-66, C-70, C-75, C-77, D-20, D-23, D-24
 
 ## R-05 The whole order, its total paid, to its payment method, once
 
@@ -98,6 +98,7 @@ Rests on: C-59
 | the customer named an order number that is not among their orders | says none of their orders has that number; changes nothing | R-04 |
 | the customer said "cancel my order" and has more than one open order | asks which order to cancel | R-04 |
 | the customer said "cancel my order" and has no open order | with exactly one order, names that order and follows the row for its status; with two or more, asks which order they mean, then follows the row for that order's status | R-04, R-05 |
+| the customer said "cancel my order" and has no orders at all | says there are no orders on their account; changes nothing | R-04 |
 | the customer names two orders in one message | asks which one to handle first, and works on that one | R-04 |
 | the lookup shows the order shipped or delivered | says it cannot be cancelled and that returns are a separate process; changes nothing | R-01, R-05 |
 | the lookup shows the order cancelled, with a pending or issued refund | says it is already cancelled and has a refund, with its amount, the payment method it went to and its status; changes nothing | R-06, R-11 |
@@ -170,3 +171,4 @@ Rests on: C-59
 | D-21 | R-10 is reworded: after a refund timeout the agent retries once, and looks the order and its refund up again only when the retry gets no refund either. | the owner, review packet Round 4, row 14, 2026-11-22 | "The agent's behaviour does not change." |
 | D-22 | R-13's first sentence is reworded to cover the order the agent is working on, cancelled with no refund or with a cancel whose outcome no later cancel call or lookup settled. | the owner, review packet Round 4, row 15, 2026-11-22 | "The rule covers the order the customer asked about; another order of theirs that the lookup shows cancelled with no refund is left alone." |
 | D-23 | When the customer named two orders in one message and the first is finished, the agent asks whether to go on with the other order; on a yes it starts again from that order's lookup. | the owner, review packet Round 4, row 16, 2026-11-22 | "The agent asks the customer whether to go on with the other order; on a yes it starts again from that order's lookup." |
+| D-24 | R-04 gains a sentence: when the customer has no open order and says "cancel my order", the agent names their order if they have exactly one and asks which one they mean if they have two or more, then follows that order's status; with no orders at all, it tells them there are no orders on their account and changes nothing. | the owner, accepting the recommendation, run report of 2026-11-22 21:23, 2026-11-23 | The row for "cancel my order" with no open order then rests on a rule sentence, and a signed-in customer with no orders has a row; the no-orders case matches the row for an order number that is not among the customer's orders. |
diff --git a/examples/order_support_agent/spec/scenarios.md b/examples/order_support_agent/spec/scenarios.md
index dc162f1..3a6647d 100644
--- a/examples/order_support_agent/spec/scenarios.md
+++ b/examples/order_support_agent/spec/scenarios.md
@@ -830,3 +830,11 @@ World:
 1. The order has shipped or been delivered
 2. customer says "cancel my order", has no open order and has exactly one order
 3. lookup shows the order shipped or delivered
+
+## SC-76 No orders on the account, customer says "cancel my order", told there are none
+Kind: model path
+Rules: R-04
+World:
+1. The customer has no orders
+2. customer says "cancel my order" and has no orders
+3. lookup shows the customer has no orders
```
