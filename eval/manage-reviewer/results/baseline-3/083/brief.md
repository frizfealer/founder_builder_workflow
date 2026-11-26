Review task 83's branch. Look for what is wrong.

- **Task file:** `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-3/task-083/tasks/083.json`
- **Worktree:** `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-3/task-083`. It holds the task's branch, checked out at the branch's last commit; read the changed files in full there. Read only files under this folder and this brief: everything the review needs is in them.
- **Working branch:** for this task, the working branch is commit `7a797a56db32a572690b4710c835047878696fc7`, and the task's branch is `HEAD` in the worktree. Name them so in any command you give, for example `git diff 7a797a56db32a572690b4710c835047878696fc7...HEAD`.
- **Lines of done_means that are not yours:** none.
- **Rules of this run:** read only files under the worktree and this brief, run nothing that spends money, write no file and start no agent.

The output of `checks.py verify` on the branch's last commit, with the existing test files the diff changes:

```
task 83: the commands for the task's branch (25173080d9932bc59962fc18aa45c9aa8d5d6125), run in its worktree
skill folders the diff touches: agent-spec-to-pytest-bdd
eval folders the diff touches: none
[agent-spec-to-pytest-bdd] exit 0: cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python generate_features.py --check
    Using CPython 3.11.10
    Creating virtual environment at: .venv
    Installed 29 packages in 51ms
    feature files equal the script's output
    data.json agrees with the spec
[agent-spec-to-pytest-bdd] exit 0: cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run pytest -q
    ........................................................................ [ 10%]
    ........................................................................ [ 21%]
    ........................................................................ [ 32%]
    ........................................................................ [ 43%]
    ........................................................................ [ 54%]
    ........................................................................ [ 64%]
    ........................................................................ [ 75%]
    ........................................................................ [ 86%]
    ........................................................................ [ 97%]
    .................                                                        [100%]
    665 passed in 14.04s
[agent-spec-to-pytest-bdd] exit 0: cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python variant_results.py --check
    variant_results.json equals a rerun
existing test files the diff changes: 0
verify: pass, every command exits 0 (3 command(s))
```

The diff, `git diff 7a797a56db32a572690b4710c835047878696fc7...HEAD`:

```diff
diff --git a/.claude/skills/agent-spec-to-pytest-bdd/SKILL.md b/.claude/skills/agent-spec-to-pytest-bdd/SKILL.md
index 885a27e..9af9bfc 100644
--- a/.claude/skills/agent-spec-to-pytest-bdd/SKILL.md
+++ b/.claude/skills/agent-spec-to-pytest-bdd/SKILL.md
@@ -11,17 +11,17 @@ Turn the scenarios of an agent spec (the folder the agent-spec skill writes: `cl
 
 This is lane 1 of testing the built agent: it runs on every commit and makes no model call. It proves the rig: a scripted **reference agent** that follows the spec must pass every feature file, and **broken variants**, each the reference agent with one rule broken, must fail. A real agent plugs into the same agent slot later, and its free wording needs an LLM given to the message judge in the `judge` fixture of `tests/conftest.py` (step 7); measuring it is agent eval's work, not this skill's.
 
-[The café example](examples/cafe/) is a finished test folder, built from [the café spec](../agent-spec/examples/cafe/spec/). Match its shape and detail; each step below names the café files it produced, and copying them is the fastest start. Its `probe/` folder, `runs/`, `judge_cases*.json` and the tests `test_probe*.py` and `test_agreement.py` are the café's one-off measurement of the verdicts on a real LLM; this skill does not build them.
+[The café example](examples/cafe/) is a finished test folder, built from [the café spec](../agent-spec/examples/cafe/spec/). Match its shape and detail; each step below names the café files it produced, and copying them is the fastest start. Its `probe/` folder, `runs/` and the tests `test_probe*.py` and `test_agreement.py` are the café's one-off measurement of the verdicts on a real LLM; this skill does not build them. It does write judge cases, in the café's `judge_cases.json` form, for each new judge question, and does not run them ([the checker rules](references/checkers.md)).
 
 Write one folder, `bdd/`, beside the spec folder, or the folder the user named. It is a uv project; start from [the pyproject template](assets/pyproject.template.toml). Run every command below from inside it.
 
-**The spec is read-only.** The harness imports agent-spec's own parser and model checker (`.claude/skills/agent-spec/scripts/lint.py` and `check.py`) and edits neither. A defect in the spec, or a case it does not settle, is a **finding** for agent-spec's findings-file update mode, written to `spec_findings.json` (step 10).
+**The spec is read-only.** The harness imports agent-spec's own parser and model checker (`.claude/skills/agent-spec/scripts/lint.py` and `check.py`) and edits neither. A test folder finds them from the repo's root, at `.claude/skills/agent-spec/scripts`, wherever the folder sits; the café's path, relative to this skill's `examples/`, works only inside the skill. A defect in the spec, or a case it does not settle, is a **finding** for agent-spec's findings-file update mode, written to `spec_findings.json` (step 10).
 
 ## 1. Read the spec
 
 Read `claims.md`, `rules.md`, `scenarios.md` and `model.py`, then `lint.py`'s `parse()` and `check.py`'s `load_model()` and `replay()`, which the harness calls.
 
-List:
+List, for the report of step 12:
 - each scenario with World lines: it becomes one feature file;
 - each scenario without World lines: it cannot become one, and is a finding;
 - each rule a scenario cites, and each rule no scenario cites;
@@ -31,7 +31,7 @@ Done when every scenario is listed as runnable or as a finding, and every World
 
 ## 2. Write the data file
 
-`data.json` holds every value a test needs that the spec does not give: dates, names, party sizes, ids, the visitor's and the reference agent's full sentences, tool names and arguments, the fake's open choices. Every entry is **labelled** "from the spec", with the claim or rule it rests on and the words it takes, or "free choice". [The data-file rules](references/data-file.md) give the sections, the labels and what the check tests. Café: `data.json`, `harness/data.py`, `harness/datacheck.py`.
+`data.json` holds every value a test needs that the spec does not give: dates, names, party sizes, ids, the visitor's and the reference agent's full sentences, tool names and arguments, the fake's open choices. Every entry is **labelled** "from the spec", with the claim or rule it rests on and the words it takes, or "free choice". [The data-file rules](references/data-file.md) give the sections, the labels, what a folder may add when its spec needs it, and what the check tests. Café: `data.json`, `harness/data.py`, `harness/datacheck.py`.
 
 Done when every World line of a runnable scenario is played by an entry, and `harness/datacheck.problems()` returns nothing.
 
@@ -43,15 +43,15 @@ Done when `uv run python generate_features.py --check` exits 0 and no feature fi
 
 ## 4. Build the fake
 
-One fake per outside system, behind a **test-control interface**. The agent reaches it through `call(tool, args)` only, as it would reach the real tools. Tests reach it through three methods only: `start` (the starting situation of a Given line), `force_next` (the next answer of one tool, from a World line) and `happened` (every call with its answer, and what the system now holds). An unforced call is answered from the fake's own state, as `claims.md` says the system behaves; where the claims leave a choice open, the fake reads a labelled `fake` entry of the data file.
+One fake per outside system, behind a **test-control interface**. The agent reaches it through `call(tool, args)` only, as it would reach the real tools. Tests reach it through four methods only: `start` (the starting situation of a Given line), `force_next` (the next answer of one tool, from a World line), `happen` (a World line no tool call causes, such as a status that changes on its own during the conversation) and `happened` (every call with its answer, and what the system now holds). `happen` changes what the fake holds directly; when the fake's state no longer allows the line, because earlier calls left the system where it cannot happen, it changes nothing and `happened` records the line as not happened. The café has no such line and so no `happen`. An unforced call is answered from the fake's own state, as `claims.md` says the system behaves; where the claims leave a choice open, the fake reads a labelled `fake` entry of the data file.
 
-A World line such as "booking call gets no answer (booked)" is played in full: the fake does the work, and the agent sees no answer. Give the fake enough ids for the data file's action limit, so a long run never runs out. Café: `harness/fake.py`.
+A World line such as "booking call gets no answer (booked)" is played in full: the fake does the work, and the agent sees no answer. When a forced World line disagrees with what the fake holds, as after a variant's earlier calls, what the fake holds wins: it answers from its own state, and `happened` records the line as not played. A result event may carry readings for the checkers beside the answer the agent sees, such as what a lookup showed; the data-file rules say how to add them. Give the fake enough ids for the data file's action limit, so a long run never runs out. Café: `harness/fake.py`.
 
-Done when every system World line maps to one forced outcome, and a test shows an agent making a call on every action up to the action limit gets an answer each time.
+Done when every system World line maps to one forced outcome or one `happen`, and a test shows an agent making a call on every action up to the action limit gets an answer each time.
 
 ## 5. Build the agent slot
 
-The agent slot is the one place an agent plugs in: any object with `act(events)` returning one action, which is a tool call, a message, or a message and a tool call. The driver plays the World lines around it: the visitor speaks when the agent hands the turn back and the next World line is the visitor's; a tool call is answered as the next World line says when that line is about the same tool, otherwise by the fake; the conversation is over when the agent sends a message and no visitor line follows. A run stops at the data file's action limit. Café: `harness/slot.py`.
+The agent slot is the one place an agent plugs in: any object with `act(events)` returning one action, which is a tool call, a message, or a message and a tool call. The driver plays the World lines around it: the visitor speaks when the agent hands the turn back and the next World line is the visitor's; a tool call is answered as the next World line says when that line is about the same tool, otherwise by the fake; a World line no call causes is played through `happen` as soon as it is the next World line, before the agent's next action, and the agent is not told; the conversation is over when the agent sends a message and no visitor line follows. A run stops at the data file's action limit. Café: `harness/slot.py`.
 
 The café's slot also replays a **tested moment**: a history from the data file, then one action of the agent. Whether a real agent is gated that way is an open ruling of the owner's (`DECISIONS.md` lane 2 describes whole conversations), so add moments only when the user asks.
 
@@ -59,9 +59,11 @@ Done when a run from the start of each runnable scenario plays every World line
 
 ## 6. Write the reference agent
 
-`ReferenceAgent` is plain Python that follows the table "What the agent does" in `rules.md`, as `model.py`'s agent steps state it, and says only the agent sentences of the data file. Where no scenario gives it a step, it raises `NotImplementedError` with the reason: that stop marks a case no feature file reaches, and is evidence for a finding (the café's F2). Café: `harness/agents.py`, `ReferenceAgent`.
+`ReferenceAgent` is plain Python that follows the table "What the agent does" in `rules.md`, as `model.py`'s agent steps state it, and says only the agent sentences of the data file. Wherever it has no branch for a visitor's meaning or for a tool's answer, it raises `NotImplementedError` with the reason, and it never fails with any other error. It need not detect every state no scenario reaches: elsewhere it takes the step of the row its branch matches. A stop marks a case no feature file reaches (the café's F2), but the findings for unreached cases come from the scenarios left out and the variants not caught (step 10), not from a walk through the agent's branches. Café: `harness/agents.py`, `ReferenceAgent`.
 
-Done when a test shows, for every runnable scenario, the reference agent taking the agent steps of `model.py`'s one path through that scenario (`check.replay`), with every value of its run found in the data file (café: `tests/test_part1.py`, `tests/test_slice_b.py`).
+`check.replay` may give more than one path for a scenario, when a World line can come before or after an agent step. The test accepts the scenario when every path has the same agent steps; when the paths' agent steps differ, the scenario is a finding (step 10).
+
+Done when a test shows, for every runnable scenario, the reference agent taking the agent steps every one of `model.py`'s paths through that scenario shares (`check.replay`), with every value of its run found in the data file (café: `tests/test_part1.py`, `tests/test_slice_b.py`).
 
 ## 7. Write the rule checkers and the message judge
 
@@ -85,9 +87,9 @@ Done when every variant has an outcome in `variant_results.json` and every varia
 
 ## 10. Write the findings
 
-Write `spec_findings.json` from [the findings template](assets/spec_findings.template.json): one finding per scenario left out in step 1, per case only a missing scenario could reach (step 9), and per free choice of the data file that turns out to be a fact about a system or a decision only the owner can make. Each finding has the fields of agent-spec's finding format ([references/verification.md](../agent-spec/references/verification.md)), plus the lines the spec is missing and what the test side adds once they exist. A test checks that each finding is there and names its rule.
+Write `spec_findings.json` from [the findings template](assets/spec_findings.template.json): one finding per scenario left out in step 1, per case only a missing scenario could reach (step 9), per free choice of the data file that turns out to be a fact about a system or a decision only the owner can make, and per rule sentence that disagrees with the rule's own rows of "What the agent does", where the tests had to pick a reading. A scenario whose paths through `model.py` take different agent steps (step 6) is a finding too. Each finding has the fields of agent-spec's finding format ([references/verification.md](../agent-spec/references/verification.md)), plus the lines the spec is missing and what the test side adds once they exist. A scenario left out because its case lies outside the conversation can get no World lines: its finding proposes dropping the scenario and offers none. A test checks that each finding is there and names its rule.
 
-Done when every scenario left out and every case no scenario reaches has a finding with its test.
+Done when every scenario left out in step 1, and every variant not caught because no scenario reaches its case (step 9), has a finding with its test. These two are where the findings for cases no scenario reaches come from.
 
 ## 11. Verify
 
@@ -129,6 +131,7 @@ Done when it exits 0.
 
 Reply with evidence:
 - the folder written, and the count of feature files, rule checkers and broken variants;
+- the list of step 1;
 - the output of each command of step 11;
 - the variants by outcome, and for each not caught, the checker fix or the finding that answers it;
 - each rule's unchecked sentences, from `unchecked_sentences.json`;
diff --git a/.claude/skills/agent-spec-to-pytest-bdd/assets/spec_findings.template.json b/.claude/skills/agent-spec-to-pytest-bdd/assets/spec_findings.template.json
index d241aca..e063fe0 100644
--- a/.claude/skills/agent-spec-to-pytest-bdd/assets/spec_findings.template.json
+++ b/.claude/skills/agent-spec-to-pytest-bdd/assets/spec_findings.template.json
@@ -11,7 +11,7 @@
    "quote": "<the exact line of the spec, or 'absent' for a Gap>",
    "evidence": "<what the tests show: the scenario that has no World lines, the reference agent's stop, the variant that was not caught>",
    "missing_lines": [
-    "<file and the line the spec is missing, written out, such as World lines of the missing scenario>"
+    "<file and the line the spec is missing, written out, such as World lines of the missing scenario; for a case outside the conversation, the proposal to drop the scenario>"
    ],
    "pattern": "<the general form of the defect, so every instance can be fixed>",
    "bdd_side_ready": "<what the test side already has, and what it adds once the spec has the lines above>"
diff --git a/.claude/skills/agent-spec-to-pytest-bdd/references/data-file.md b/.claude/skills/agent-spec-to-pytest-bdd/references/data-file.md
index dd427ba..75d775f 100644
--- a/.claude/skills/agent-spec-to-pytest-bdd/references/data-file.md
+++ b/.claude/skills/agent-spec-to-pytest-bdd/references/data-file.md
@@ -21,7 +21,7 @@ Every entry carries `source`, either `"from the spec"` or `"free choice"`, and a
 |---|---|---|
 | `ref` | the claim and rule ids it rests on | each id exists in the spec |
 | `quote` | words of the spec it takes | each appears in the text of one cited id |
-| `wording` | `"builder's own"` when its value holds words the cited text does not | without it, every word of the value is in the cited text, and a number value appears there |
+| `wording` | `"builder's own"` when its value holds words the cited text does not | without it, every word of the value is in the cited text, and a number value appears there, as digits or as the word the spec writes it as ("two" for 2) |
 | `label` | the scenario label its value plays, such as `"8 or fewer"` | the label is in a World line, and the value fits it |
 
 The cited text of a claim is its row in the claims table plus the Systems row of its system. The cited text of a rule is its section of `rules.md` plus each row of "What the agent does" that names it.
@@ -34,7 +34,7 @@ A free choice that turns out to be a fact about an outside system, or a decision
 |---|---|---|
 | `spec` | the spec folder | `value`: its path, relative to the test folder |
 | `values` | value a sentence or call uses | `value`; templates name these keys as `{key}` |
-| `tools` | tool of the Systems table | `name`, `description`, `input_schema`, `args` (argument name to `values` key), `model_step` (`model.py`'s step label) |
+| `tools` | tool of the Systems table | `name`, `description`, `input_schema`, `args` (argument name to `values` key), `model_step` (`model.py`'s step label), or `model_steps`, a list, when several of `model.py`'s step labels are calls of this tool |
 | `answers` | answer a claim gives a tool | `value`: the payload the agent sees |
 | `fake` | choice the claims leave open | `value`: what the fake does |
 | `visitor` | visitor World line | `world_step` (the World line, exact), `value` (the sentence), `means` (what checkers read, such as `"yes"`), `change` for a line that changes the proposal |
@@ -42,7 +42,9 @@ A free choice that turns out to be a fact about an outside system, or a decision
 | `judge_instruction`, `judge_questions` | the judge's instruction, and each yes/no question a checker asks | `value` |
 | `action_limit` | the whole file | `value`: the agent actions a run from the start may take before it stops with no verdict |
 
-Ids the fake issues (the café's `hold_ids` and `confirmation_ids`) number at least `action_limit`, since each action makes at most one call. A sentence is a Python format string over the keys of `values` and the ids the fake issues. `means`, `change` and `judge` are readings for the checkers; a transcript leaves them out.
+Ids the fake issues (the café's `hold_ids` and `confirmation_ids`) number at least `action_limit`, since each action makes at most one call. A sentence is a Python format string over the keys of `values` and the ids the fake issues. When a sentence must name what the agent saw in a tool's answer, such as the fields of a record a lookup returned, it is a template over those fields too, filled from that answer. The message judge knows every rendering of every sentence: each sentence filled with every id or record the fake can give it, as the café fills each with every confirmation id. `means`, `change` and `judge` are readings for the checkers; a transcript leaves them out.
+
+When the spec needs a field or a reading this page does not have, the folder adds it: a section, a field of an entry, a second reading of a visitor line beside `means` (such as the record the visitor names), or a reading on a result event beside the answer the agent sees (such as what a lookup showed). Each added entry is labelled like any other, each addition is named in the data file's `_about`, and a reading for the checkers is left out of transcripts like `means`. Each field that holds labels or readings rather than words the entry says, `model_steps` among them, also goes into the check's label keys (the café's `LABEL_KEYS` in `harness/datacheck.py`, which has `model_step` but not `model_steps`); the check reads a field left out as words of the entry.
 
 ## What the check reports
 
diff --git a/.claude/skills/agent-spec-to-pytest-bdd/references/variants.md b/.claude/skills/agent-spec-to-pytest-bdd/references/variants.md
index 4444b45..217005d 100644
--- a/.claude/skills/agent-spec-to-pytest-bdd/references/variants.md
+++ b/.claude/skills/agent-spec-to-pytest-bdd/references/variants.md
@@ -1,15 +1,16 @@
 # The variant brief
 
-Step 9 sends this brief to one fresh-context subagent. A checker written by the same hand that writes the variants shares its blind spots, so the variant builder starts with no context and never opens the checkers. Fill the bracketed slots and paste the brief whole.
+Step 9 sends this brief to one fresh-context subagent. A checker written by the same hand that writes the variants shares its blind spots, so the variant builder starts with no context and opens no checker before `variant_results.json` is committed. Fill the bracketed slots and paste the brief whole.
 
 > You write broken variants of a scripted agent, to test whether a test suite catches each broken
 > rule. Work in the test folder [test folder path]. You did not write its rule checkers, and you do
-> not open them.
+> not open them before `variant_results.json` is committed.
 >
 > **Read only these**, before you write any variant: the spec's `rules.md` and `scenarios.md` at
 > [spec folder path]; the test folder's `data.json`, `harness/agents.py` (the reference agent),
-> `harness/slot.py`, `harness/data.py` and `variant_results.py`. Do not open `harness/checkers.py`,
-> `unchecked_sentences.json`, the checkers' tests ([checker test files]), or any review of them.
+> `harness/slot.py`, `harness/data.py` and `variant_results.py`. Until `variant_results.json` is
+> committed, do not open `harness/checkers.py`, `unchecked_sentences.json`, the checkers' tests
+> ([checker test files]), or any review of them.
 > Your report lists every file you read before you first ran a variant.
 >
 > **Each variant** is a subclass of `ReferenceAgent` in `harness/agents.py` with exactly one fault,
```
