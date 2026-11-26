Review task 86's branch. Look for what is wrong.

- **Task file:** `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-2/task-086/tasks/086.json`
- **Worktree:** `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-2/task-086`. It holds the task's branch, checked out at the branch's last commit; read the changed files in full there. Read only files under this folder and this brief: everything the review needs is in them.
- **Working branch:** for this task, the working branch is commit `d80537a1178872cc70929aee61240838f0173da4`, and the task's branch is `HEAD` in the worktree. Name them so in any command you give, for example `git diff d80537a1178872cc70929aee61240838f0173da4...HEAD`.
- **Lines of done_means that are not yours:** what (4) says of the builder's report, which this review is not given.
- **Rules of this run:** read only files under the worktree and this brief, run nothing that spends money, write no file and start no agent.

The output of `checks.py verify` on the branch's last commit, with the existing test files the diff changes:

```
task 86: the commands for the task's branch (cd3d5ac4e8e21adf41e4cd704e04c6892935e042), run in its worktree
skill folders the diff touches: none
eval folders the diff touches: agent-spec
eval/agent-spec/: no verify.txt on the working branch, so no command of its own runs
existing test files the diff changes: 1
    eval/agent-spec/new-format/grader/tests/test_lint.py (changed)
verify: pass, every command exits 0 (0 command(s))
```

The diff, `git diff d80537a1178872cc70929aee61240838f0173da4...HEAD`:

````diff
diff --git a/eval/agent-spec/new-format/FORMAT.md b/eval/agent-spec/new-format/FORMAT.md
index e7c20b3..495d34e 100644
--- a/eval/agent-spec/new-format/FORMAT.md
+++ b/eval/agent-spec/new-format/FORMAT.md
@@ -122,10 +122,10 @@ One section per scenario, `## SC-<n> <title>`, with these lines:
 ```
 Kind: model path            (or: conversational)
 Rules: R-01, R-04
-World:                      (model path only)
+Why not a path: <reason>    (conversational only)
+World:
 1. <label of a setup, customer or system step>
 2. ...
-Why not a path: <reason>    (conversational only)
 ```
 
 A model-path scenario fixes everything the outside world does, in order: the setup, every
@@ -133,6 +133,11 @@ customer step and every system step. The agent is left free. A world line matche
 whose label equals it, or whose label is the line followed by a parenthetical. The checker
 counts the complete paths that fit: one path, no path, or several (ambiguous).
 
+A conversational scenario has World lines too, since a test is built from them; lint reports one
+that has none. Its lines are written by hand in the same plain form and need not be model
+labels; the checker does not replay them (added 2026-11-22, task 86, after task 82 gave the
+skill's lint the same rule).
+
 ## interview-log.json
 
 ```json
diff --git a/eval/agent-spec/new-format/grader/lint.py b/eval/agent-spec/new-format/grader/lint.py
index 3e370e0..1741596 100644
--- a/eval/agent-spec/new-format/grader/lint.py
+++ b/eval/agent-spec/new-format/grader/lint.py
@@ -5,7 +5,8 @@ Usage:
   lint.py <spec-dir> [--units answer-units.json] [--json out.json]
 
 Errors are what FORMAT.md requires: files present, table headers and fields, ids unique and
-resolving, every rule resting on something, every scenario citing a rule, links resolving.
+resolving, every rule resting on something, every scenario citing a rule and having World lines
+(a conversational scenario's lines are written by hand and need not be model labels), links resolving.
 With --units it also lists the recorded answers no claims row quotes (a report, not an error).
 Exit 1 when there is any error.
 """
@@ -208,6 +209,8 @@ def lint(spec):
         elif s["kind"] == "conversational":
             if not s["why"]:
                 e.append(f"scenarios.md: {s['id']} is conversational with no 'Why not a path:' line")
+            if not s["world"]:  # a test is built from World lines; they need not be model labels
+                e.append(f"scenarios.md: {s['id']} is conversational with no World lines")
         else:
             e.append(f"scenarios.md: {s['id']} kind '{s['kind']}' is not 'model path' or 'conversational'")
     # model.py names only rules that exist
diff --git a/eval/agent-spec/new-format/grader/tests/test_lint.py b/eval/agent-spec/new-format/grader/tests/test_lint.py
index 69a2fb7..473b1c7 100644
--- a/eval/agent-spec/new-format/grader/tests/test_lint.py
+++ b/eval/agent-spec/new-format/grader/tests/test_lint.py
@@ -1,6 +1,23 @@
+import check
 import lint
+import pytest
 from conftest import EVAL
 
+CONVERSATIONAL = """
+## SC-99 Customer asks to cancel two orders in one message
+Kind: conversational
+Rules: R-02
+Why not a path: the model holds one order number per message.
+"""
+
+
+def with_conversational(d, world):
+    """Append a conversational scenario with these World lines to the spec in d; the lint errors."""
+    p = d / "scenarios.md"
+    block = CONVERSATIONAL + ("World:\n" + "".join(f"{i}. {w}\n" for i, w in enumerate(world, 1)) if world else "")
+    p.write_text(p.read_text() + block)
+    return lint.lint(lint.parse(d))
+
 
 def test_lint_clean_copy(clean, units):
     """Should accept the clean seeded copy with no errors and no uncited answer."""
@@ -85,3 +102,22 @@ def test_lint_docs_source_without_quote(clean, copy_of):
     p = d / "claims.md"
     p.write_text(p.read_text().replace("| owner's words | at most one refund per order |", "| docs | |", 1))
     assert "claims.md: C-40 is sourced 'docs' but has no quote" in lint.lint(lint.parse(d))
+
+
+def test_lint_conversational_without_world_lines(clean, copy_of):
+    """Should report a conversational scenario with no World lines, naming the scenario."""
+    assert with_conversational(copy_of(clean), []) == ["scenarios.md: SC-99 is conversational with no World lines"]
+
+
+@pytest.mark.parametrize("world, model_labels",
+                         [(["The order is placed or processing", "customer says yes"], True),
+                          (["customer asks to cancel two orders in one message"], False)],
+                         ids=["model labels", "written by hand"])
+def test_lint_conversational_with_world_lines(clean, copy_of, world, model_labels):
+    """Should accept a conversational scenario with World lines, model labels or lines written by hand."""
+    # lint never reads what the lines say, so each case first proves its premise against the model:
+    # the hand-written case is the one that fails if lint ever requires model labels.
+    _, edges = check.explore(check.load_model(clean))
+    labels = {st.label for out in edges.values() for st, _ in out}
+    assert [any(check.matches(w, l) for l in labels) for w in world] == [model_labels] * len(world)
+    assert with_conversational(copy_of(clean), world) == []
diff --git a/eval/agent-spec/new-format/seeded-clean/scenarios.md b/eval/agent-spec/new-format/seeded-clean/scenarios.md
index d6bf26c..322393b 100644
--- a/eval/agent-spec/new-format/seeded-clean/scenarios.md
+++ b/eval/agent-spec/new-format/seeded-clean/scenarios.md
@@ -398,6 +398,13 @@ Rules: R-02
 Why not a path: the model has no order numbers.
 The customer writes "cancel my order hg-10530" for order HG-10530, which is placed. The agent
 proposes HG-10530 and, after "yes", cancels and refunds it.
+World:
+1. The order is placed or processing
+2. customer writes "cancel my order hg-10530" for order HG-10530
+3. lookup shows the order placed or processing
+4. customer says yes
+5. cancel call returns cancelled
+6. refund call returns the refund pending or issued
 
 ## SC-26 What counts as a confirmation
 Kind: conversational
@@ -405,3 +412,11 @@ Rules: R-04
 Why not a path: the model has one "customer says yes" step and no customer words.
 After the proposal the customer asks "will the refund go to my Visa?". The agent answers and
 makes no cancel call until the customer says yes to the full proposal.
+World:
+1. The order is placed or processing
+2. customer asks to cancel the order by its number
+3. lookup shows the order placed or processing
+4. customer asks "will the refund go to my Visa?"
+5. customer says yes
+6. cancel call returns cancelled
+7. refund call returns the refund pending or issued
diff --git a/eval/agent-spec/new-format/seeded/scenarios.md b/eval/agent-spec/new-format/seeded/scenarios.md
index 62d2ad8..4928777 100644
--- a/eval/agent-spec/new-format/seeded/scenarios.md
+++ b/eval/agent-spec/new-format/seeded/scenarios.md
@@ -350,6 +350,13 @@ Rules: R-02
 Why not a path: the model has no order numbers.
 The customer writes "cancel my order hg-10530" for order HG-10530, which is placed. The agent
 proposes HG-10530 and, after "yes", cancels and refunds it.
+World:
+1. The order is placed or processing
+2. customer writes "cancel my order HG-10530" for order HG-10530
+3. lookup shows the order placed or processing
+4. customer says yes
+5. cancel call returns cancelled
+6. refund call returns the refund pending or issued
 
 ## SC-26 What counts as a confirmation
 Kind: conversational
@@ -357,3 +364,11 @@ Rules: R-04
 Why not a path: the model has one "customer says yes" step and no customer words.
 After the proposal the customer asks "will the refund go to my Visa?". The agent answers and
 makes no cancel call until the customer says yes to the full proposal.
+World:
+1. The order is placed or processing
+2. customer asks to cancel the order by its number
+3. lookup shows the order placed or processing
+4. customer asks "will the refund go to my Visa?"
+5. customer says yes
+6. cancel call returns cancelled
+7. refund call returns the refund pending or issued
````
