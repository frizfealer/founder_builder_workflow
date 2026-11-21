# Blind run 1 of agent-spec-to-pytest-bdd: report

The spec folder: `eval/agent-spec/results/ans-1/spec-final/`, the Harbor Goods order-support spec built by agent-spec trial `ans-1` (task 53). `data.json` names it as its spec (`"spec": "../../agent-spec/results/ans-1/spec-final"`), and the run changed no file in it.

The test folder: `eval/agent-spec-to-pytest-bdd/blind-1/`. This is the folder the task names. The skill's default is `bdd/` beside the spec folder, but that folder sits in append-only history.

The skill: `.claude/skills/agent-spec-to-pytest-bdd/SKILL.md`, with `references/data-file.md`, `references/checkers.md`, `references/variants.md`, `assets/`, and the café example `examples/cafe/`. The builder read nothing else except the files the skill's steps name and the spec trial's `report.md`. Task 53's notes point to that report for finding F3.

## What was built (step 12's evidence)

- **58 feature files** in `features/`, one for each scenario of `scenarios.md` that has World lines (SC-01 to SC-53 and SC-61 to SC-65).
- **7 scenarios left out**: SC-54 to SC-60 have no World lines. Each is a finding (F1 to F7).
- **14 rule checkers** in `harness/checkers.py`, one for each rule R-01 to R-14. R-14 is cited only by SC-54, which cannot run, so its checker is tested on hand-made events.
- **25 broken variants** in `harness/agents.py`, written by a second builder that never opened the checkers (step 9 below). Twelve cited rules get a call variant and a message variant. R-09 gets a message variant only.
- **Outcomes**: 25 caught, 0 caught only by another rule, 0 survived.
- **10 findings** for agent-spec in `spec_findings.json`: 6 Important, 4 Nit.
- **105 judge cases** written in `judge_cases.json`, 5 for each of the 21 judge questions. None was run.

### The commands of step 11, run in `blind-1/`

```
$ uv run python generate_features.py --check
feature files equal the script's output
data.json agrees with the spec                       (exit 0)

$ uv run pytest tests/test_scenarios.py
============================== 58 passed in 0.17s ==============================   (exit 0)

$ uv run python variant_results.py --check
variant_results.json equals a rerun                  (exit 0)

$ uv run pytest
============================= 424 passed in 22.09s =============================   (exit 0)
```

### Variants by outcome

**Every variant was caught by its own rule.** No variant needed a checker fix or a finding.

| variant | rule | fault | broke its own rule in (first scenarios) |
|---|---|---|---|
| break-R-01-call | R-01 | call | SC-02, SC-06, SC-07 |
| break-R-01-message | R-01 | message | SC-02, SC-06, SC-07 |
| break-R-02-call | R-02 | call | SC-15 |
| break-R-02-message | R-02 | message | SC-13, SC-23, SC-25 |
| break-R-03-call | R-03 | call | SC-14 |
| break-R-03-message | R-03 | message | SC-14, SC-62 |
| break-R-04-call | R-04 | call | SC-13, SC-23, SC-25 |
| break-R-04-message | R-04 | message | SC-08, SC-19, SC-20 |
| break-R-05-call | R-05 | call | SC-04 |
| break-R-05-message | R-05 | message | SC-12 |
| break-R-06-call | R-06 | call | SC-05, SC-21, SC-22 |
| break-R-06-message | R-06 | message | SC-03, SC-24, SC-28 |
| break-R-07-call | R-07 | call | SC-26, SC-27, SC-33 |
| break-R-07-message | R-07 | message | SC-47, SC-48 |
| break-R-08-call | R-08 | call | SC-13, SC-23, SC-39 |
| break-R-08-message | R-08 | message | SC-13, SC-23, SC-39 |
| break-R-09-message | R-09 | message | SC-46 |
| break-R-10-call | R-10 | call | SC-29, SC-45 |
| break-R-10-message | R-10 | message | SC-29 |
| break-R-11-call | R-11 | call | SC-28, SC-44, SC-64 |
| break-R-11-message | R-11 | message | SC-24, SC-25, SC-26 |
| break-R-12-call | R-12 | call | SC-35, SC-46, SC-49 |
| break-R-12-message | R-12 | message | SC-35 |
| break-R-13-call | R-13 | call | SC-21, SC-22, SC-36 |
| break-R-13-message | R-13 | message | SC-36, SC-44, SC-45 |

`variant_results.json` lists, for each variant, every scenario in which its own rule breaks (`own_rule_breaks_in`).

**Variants not caught by their own rule: none.** So no rule's words went unchecked by a variant. The variants were written by a second builder that did not open the checkers, as step 9 asks (see step 9 below). One caught variant still passes where its fault shows: `break-R-02-message` leaves "the payment method the refund goes to" out of its proposal, and R-02 breaks only where a yes and a cancel follow that proposal. The 8 scenarios where the customer leaves at the proposal, says no or changes it (SC-09, SC-10, SC-14, SC-15, SC-16, SC-17, SC-19, SC-62) pass. `unchecked_sentences.json` already lists that sentence of R-02 for those scenarios.

### Unchecked sentences, by rule (from `unchecked_sentences.json`)

- **R-01**: "For a shipped or delivered order it sends no cancel call, says it cannot cancel the order and that returns are a separate process, and changes nothing." The message is checked only after the first lookup. After a cancel call that timed out, the rows give that message to R-07 and R-09. "Changes nothing" is read as no cancel or refund call.
- **R-02**:
  - Sentence 1, the proposal's contents. It is not checked for a proposal the customer never says yes to.
  - "the customer's one yes covers both the cancel and the refund". Covered through R-08's checker: the next call after "cancelled" is the refund.
- **R-03**: "Any change to the proposal after the customer's yes voids the yes." Only one kind of change is played: naming another order.
- **R-04**:
  - "The customer is signed in, and the agent sees only that customer's orders." This is a precondition of the system, not something the agent does.
  - "the proposal it confirms names the order number". R-02's checker checks it.
  - "The agent works on one order at a time; ...". No scenario reaches it.
- **R-05**:
  - "Only a whole order is cancelled, never some of its items." Checked only as a cancel call that carries no argument besides the order number.
  - "The refund is the order's total paid, it goes to the payment method ...". The refund tool takes only an order number.
  - "There is no cancellation fee and no store credit." No scenario reaches it.
  - "The order's status comes first: ...". R-01's and R-06's checkers check that the shipped or already-cancelled message is given.
- **R-06**: "The agent knows an order is cancelled from the lookup, never from what the customer says." No scenario has the customer say it.
- **R-07**:
  - "under the same confirmation".
  - "and that is final".
  - "store staff will check". R-13's checker checks it.
- **R-08**: every sentence is checked.
- **R-09**: "a later cancel call answered" is read as a later cancel call that answered "cannot be cancelled".
- **R-10**: "After a timeout it retries once, then looks the order and its refund up again ...". The checker follows the table and looks the order up again only when the retry also failed. This is finding F9.
- **R-11**: "Its last message matches the refund's last known status." Read as: the last message says a refund was made exactly when the last refund the agent saw is pending or issued.
- **R-12**: every sentence is checked.
- **R-13**:
  - "The agent never leaves a cancelled order without a refund, ... without a hand-off." **The open point is not checked**: an order the first lookup shows cancelled with no refund, where the customer leaves at the refund-only proposal or says no to it. This is finding F8.
  - "The agent makes no refund attempt for a refund that fails at the customer's bank after the conversation ...". This happens after the conversation.
- **R-14**: only one contradiction is checked: an order known to be cancelled that a later lookup shows not cancelled.

Rows of "What the agent does" that no checker checks:
- the first lookup;
- two orders named in one message;
- store credit or a fee waiver;
- another order after one is finished;
- what is said of a failed earlier refund;
- "what is known" in the two follow-up rows. Each rule's own checker checks this where it owns the case.

### Findings for agent-spec (10, in `spec_findings.json`)

| id | class | severity | scenario | rule | what |
|---|---|---|---|---|---|
| F1 | Gap | Important | SC-54 | R-14 | no World lines; R-14 is run by no feature file. The finding gives World lines the fake can already play |
| F2 | Gap | Important | SC-55 | R-04 | no World lines; "one order at a time ... starts again from the lookup" is not gated |
| F3 | Gap | Important | SC-56 | R-04 | no World lines; the two-orders-in-one-message row is not gated |
| F4 | Gap | Important | SC-57 | R-06 | no World lines; "never from what the customer says" is only half checked |
| F5 | Gap | Nit | SC-58 | R-11 | no World lines; "promises nothing" is never tested after the customer asks, and no row says what the agent answers |
| F6 | Gap | Important | SC-59 | R-05 | no World lines; no fee and no store credit is not gated |
| F7 | Unclear | Nit | SC-60 | R-13 | no World line can be written: the case happens after the conversation |
| F8 | Lies | Important | SC-03 | R-13 | **rule R-13's open point (the spec's own F3), sent back unsettled**: R-13's first sentence asks for a hand-off for an order cancelled with no refund. The row for "no" and model.py make none: SC-03 ends that way, and "says no to a refund-only proposal" has a model path but no scenario |
| F9 | Unclear | Nit | SC-31 | R-10 | R-10's "after a timeout it retries once, then looks ... up again" is unconditional; the rows, model.py, SC-31 and SC-32 look up again only when the retry also gets no refund |
| F10 | Gap | Nit | absent | R-08 | no claim says what a refund call does for an order that is not cancelled. The fake's answer is a free choice (`fake.refund_when_not_cancelled`) that break-R-08-call reaches |

### Free choices of the data file that a person should confirm

33 entries are labelled free choice. These are the ones that shape what a test means:
- **`fake.customer_orders`**: the customer has exactly two orders, the order HG-10482 and one other, HG-10517. Both start in the Given line's situation, as model.py's docstring models the order named instead. Only HG-10482 ships or takes a late cancel.
- **`fake.refund_when_not_cancelled`**: a refund call for an order that is not cancelled makes the refund. This is finding F10.
- **`fake.new_refund_status`** "pending" and **`fake.prior_refund_status`** "issued". Which of the two live statuses each refund shows.
- **`values.open_status`** "placed" and **`values.shipped_status`** "shipped". "Placed or processing" is always played as placed, and "shipped or delivered" as shipped. "Processing" and "delivered" are read by the agent but never played.
- **`values.different_amount`** "$76.40", the refund for an amount different from the one confirmed.
- **`visitor.leave`**: a customer who stops answering sends nothing.
- **`action_limit`** 20.
- **The answer payloads.** A timeout is shown as an error result `{"error": "timeout"}`, and the error texts are invented.
- **Every customer and agent sentence.** The wording is the builder's, and so are the judge answers recorded beside each sentence.
- **The 11 sentences only variants say.**

### What lane 1 cannot show

- Whether a real agent's free wording gets the right verdict from the message judge. That needs a model call, so it needs the owner's go. The 105 judge cases are written but were not run.
- Whether the claims about the order system and the staff task queue are true. Neither system has docs. Only the owner can confirm:
  - cancel idempotency;
  - a timed-out cancel taking effect later;
  - the refund call's outcomes;
  - the follow-up outcomes;
  - and F10.

## Step 1 of the skill: the list it asks for

- **Runnable scenarios (World lines)**: 58, SC-01 to SC-53 and SC-61 to SC-65.
- **Scenarios that are findings**: SC-54 to SC-60, all "conversational" with no World lines.
- **Rules a scenario cites**: R-01 to R-14, all of them. R-14 is cited only by SC-54, which cannot run. No rule is cited by no scenario.
- **Outside systems and their tools**:
  - **The order system** has three tools: list orders (`list_orders`), cancel an order (`cancel_order`) and issue the refund (`issue_refund`).
    - The lookup answers the orders (C-01, C-02), times out (C-20) or returns an error (C-21).
    - The cancel call answers cancelled, cannot be cancelled, or not found, or it times out (C-12). A cancel that timed out can still take effect later (C-14).
    - The refund call answers a refund that is pending, issued or failed (C-17, C-60, C-61), returns a temporary error (C-18), or times out (C-19).
  - **The payment provider** has no tool of its own.
  - **The staff task queue** has one tool, create a follow-up task (`request_staff_followup`). It answers that the task was created, times out, or returns an error (C-62, C-22).
- **World lines that no call causes**: "the order ships" (C-10) and "the cancel call that timed out takes effect" (C-14).
- **Every World line that names a tool's outcome matches one of these outcomes.** `tests/test_data.py` and `tests/test_fake.py` check this.

## Where the builder went beyond the skill's text, or the text was silent, by step of SKILL.md

Each item says what the skill says, or does not say, and what the builder did.

### Before step 1 (the skill's opening section)

1. **The folder.** The skill writes `bdd/` beside the spec folder "or the folder the user named". The task named `eval/agent-spec-to-pytest-bdd/blind-1/`, and the builder wrote there.
2. **The path to agent-spec's scripts.** The opening says the harness imports agent-spec's `lint.py` and `check.py`, but not how a folder outside the skill finds them. The café computes the path relative to the skill's `examples/`. `harness/data.py` instead finds them at `<repo>/.claude/skills/agent-spec/scripts`, three folders above the test folder.
3. **The lock file and dependencies.** The pyproject comes from the template unchanged except its name. The template is silent on a lock file. `uv.lock` is kept, as the café keeps one. The café's `anthropic` and `brotli` dependencies are left out, since this folder makes no model call.
4. **The judge cases contradict each other in the skill's text.** The opening says the café's `judge_cases*.json` are a one-off measurement that "this skill does not build". `references/checkers.md` says: "When a checker asks a new question, add cases for it to the judge cases file in the café's judge_cases.json form ... Do not run them. Report how many you added." Every question here is new. The builder followed `references/checkers.md`: 105 cases, 5 per question (2 yes, 3 no), none run.
5. **The vocabulary is not the spec's.** The skill and the café say "visitor", and this spec says "customer". Events keep the café's kind `"visitor"` for a customer's message, so the slot, checkers and transcripts match the café. Docstrings and readable transcripts say "customer".

### Step 1. Read the spec

6. **Where the list goes.** Step 1 says "List:" but not where. The list is in this report (the section above) and in tests: `test_list_scenarios_runnable_or_finding` and `test_list_every_system_world_line_has_an_outcome`.
7. **A file outside the spec folder.** Step 1 names the four spec files and agent-spec's two scripts. The builder also read the spec trial's `eval/agent-spec/results/ans-1/report.md`, because task 53's notes send finding F3 back through it. The skill does not name it.
8. **A rule the model does not hold.** model.py's `RULES` has no R-14, and the skill does not say what to do then. The builder wrote R-14's checker from rules.md's text alone (step 7).

### Step 2. Write the data file

9. **One model step per tool.** The data-file table gives each tool one `model_step`. Here a tool has several step labels, such as "agent looks the customer's orders up", "agent tries the lookup again" and "agent looks the order up again". The builder gave each tool a list, `model_steps`, and added that field to the check's label keys.
10. **A second reading of customer lines.** The table gives visitor entries `means` and `change`. These entries carry `order` instead of `change`: the order number the customer names. It is a reading for the checkers and the reference agent, left out of transcripts like `means`.
11. **Sentences per order, not per fake id.** `references/data-file.md` says "A sentence is a Python format string over the keys of `values` and the ids the fake issues." Here a sentence must name whichever order the agent works on and the refund the system returned. Sentences are therefore templates over `order_number`, `total_paid`, `payment_method`, `refund_amount` and `refund_status`, filled from what the agent saw. The judge's known sentences are every sentence rendered in every order-and-refund context (`harness/judge.py contexts()`); the café rendered each sentence with each confirmation id instead.
12. **Fields the data-file table does not have:**
    - `answers.order_record`, a nested template for one order of a lookup;
    - `fake.customer_orders`, a list of orders whose fields are keys of `values`;
    - `values.reasons`, a dict from rules.md's words to the follow-up argument values.

    The follow-up tool's `args` maps `reason` to a key `values` does not have. Its value is always given at the call, like the café's ids.
13. **Numbers written as words.** The check rule "a number value appears there" fails for `max_refund_calls` 2: the spec writes "two". `harness/datacheck.py` also accepts the number word.
14. **A label the café's labels do not cover.** `fits()` only reads labels like the café's "8 or fewer". The builder added the label "an amount different from the one confirmed": a dollar amount that is neither order's total paid.
15. **Starting situations are checked.** `world_problems()` also checks that every Given line is one of the fake's starting situations. The skill lists no such check.
16. **How data.json was written.** The skill is silent on this. The builder generated `data.json` and `judge_cases.json` from a one-off script kept outside the repo, which was not committed. The JSON files are the artifacts and the only thing the checks read.
17. **The other order.** No claim says how many orders the customer has. The builder chose two, both starting in the Given line's situation, because model.py's docstring says the order named instead "is modeled in the same situation as the first". This is a free choice, listed above.

### Step 3. Generate the feature files

18. **The script was copied from the café with names changed.** Given lines keep the World line's capital ("Given The order is placed or processing"). The skill's text says nothing more, and the builder added nothing else.

### Step 4. Build the fake

19. **A fourth method.** The skill names exactly three test-control methods: `start`, `force_next` and `happened`. This spec has World lines no call causes: "the order ships" and "the cancel call that timed out takes effect". The builder added a fourth method, `happen(world_step)`.
20. **When `happen` cannot happen.** When a variant's earlier calls have left the order where the line cannot happen, `happen` changes nothing: a cancelled order never ships (C-16), and no cancel may be waiting. It records the line under `happened()["not_happened"]`. The skill is silent on this case.
21. **A forced lookup line sets the state.** Step 4 does not say what happens when a forced World line disagrees with the fake's state. This happens after a variant diverges. A forced "lookup shows the order ..." line sets the order to what it shows ("the World fixes what the system holds"). Other forced lines act on the order named in the call.
22. **One fake for two systems.** The skill says "One fake per outside system". `FakeHarborGoods` is one class that fakes both the order system and the staff task queue. The payment provider has no tool and no fake: its only effect is the refund call's answer.
23. **Readings on result events.** Besides the café's `answer` and `ids`, result events carry `orders` (what a lookup showed of each order) and `refund` (what a refund call answered). These are readings for the checkers, left out of transcripts.
24. **Unforced calls the claims do not cover.** These are data-file free choices:
    - a refund call for an order that is not cancelled makes the refund (F10);
    - a refund call for a number that is not the customer's answers not found.

### Step 5. Build the agent slot

25. **When lines no call causes are played.** Step 5's driver rule covers only customer lines and lines about a call. A line no call causes is played as soon as it is the next World line, before the agent's next action, and the agent never sees it.
26. **Where `run_scenario` lives.** The café has `run_scenario` in its tests. It is in `harness/slot.py` here, so `variant_results.py` and the tests share it.

### Step 6. Write the reference agent

27. **"model.py's one path".** Step 6 asks the reference agent to take the agent steps of "model.py's one path through that scenario (`check.replay`)". For SC-16, SC-18, SC-20 and SC-33, `check.replay` gives 2 paths; the spec's report says "the order ships" can come before or after an agent step. `tests/test_reference.py` accepts 2 paths for exactly these four scenarios, when both paths take the same agent steps.
28. **How actions are compared with model steps.** A call is matched through `data.json` `tools.*.model_steps`, and a follow-up call's reason must match the reason in the step label. The café matched calls by a label prefix and had no reasons. The step "agent creates the follow-up task again" is matched as a follow-up with the first call's reason.
29. **Three stops.** The reference agent raises `NotImplementedError` in three places, and none is evidence for a finding:
    - a customer meaning it has no branch for (`harness/agents.py:152`). No data.json visitor entry carries such a meaning, so no feature file reaches it.
    - a cancel call answering not found (`harness/agents.py:245`). C-13 says this cannot happen for an order the lookup listed.
    - a refund call answering not found (`harness/agents.py:263`). The fake gives that answer only for a number that is not among the customer's orders (`harness/fake.py:189-190`, a free choice, item 24), and the agent never sends a refund call for such a number.

29a. **The agent does not stop everywhere no scenario gives it a step.** Step 6 says: "Where no scenario gives it a step, it raises `NotImplementedError` with the reason: that stop marks a case no feature file reaches, and is evidence for a finding (the café's F2)." The café's agent also stops on a state, "no scenario proposes a changed table". The builder followed a narrower rule. The agent stops only on a customer meaning, or a cancel or refund answer, that it has no branch for (item 29). Everywhere else it takes the step of the row its branch matches, and never checks that a scenario reaches the state it is in, with one exception. When the customer's request named no order of theirs, as at the start of SC-01, SC-08 or SC-61, and is followed by "customer says yes" or "customer asks to cancel the whole order, refunded to its payment method", the agent crashes with a `KeyError`: at `harness/agents.py:144` (`first_records(events)[number]`) for the yes, and at `:190` (`propose`) for the whole order. There it neither acts nor raises `NotImplementedError` with a reason. No feature file reaches these states. In every scenario with World lines, each customer line after the first comes right after the agent's answer to the first lookup, except "customer stops answering", which in SC-14, SC-17, SC-19 and SC-62 comes after a later proposal. The agent never acts on that line, so the cases below are reached by no feature file.

The cases found by walking F1 to F7 of `spec_findings.json` and each branch of `ReferenceAgent` follow. Each was run once through `harness/slot.py`'s `Driver` with the World lines named, and none is a committed test. `check.replay` finds no model path for any of them except F8. Two of them have no finding in `spec_findings.json`: the yes with no proposal waiting, and the whole-order request for a shipped order. Step 10 asks for a finding for every case no scenario reaches, so these two are missing. They were found while this item was written, in a fix pass that changed only this report and a docstring, after `spec_findings.json` and its tests were done. The two crashes above were found by the review of that pass, and have no finding either.

- **F1, contradicting answers (SC-54).** The World lines are F1's nine: the cancel call answers cancelled, two refund calls time out, and a lookup shows the order shipped. `on_lookup` reads only that lookup's refund record, not the order's status (`harness/agents.py:225-230`). The agent hands off with reason `refund_not_issued` and says "Order HG-10482 is cancelled, but the refund is not confirmed yet." R-14's checker breaks on this run.
- **F8, a no to a refund-only proposal.** The World lines: the order is cancelled with no refund, the customer asks to cancel it, the lookup shows it cancelled with no refund, and the customer says no. The model has this path, and no scenario takes it. `on_visitor` gives every no the same sentence (`harness/agents.py:150-151`), "All right, I haven't cancelled or refunded anything.", and makes no hand-off.
- **F2, a customer line after the order is finished (SC-55).** After the lines that finish the order (yes, the cancel call answers cancelled, the refund call answers the refund, pending or issued), one more customer line of a form that exists:
  - "customer names another open order without saying yes". The agent proposes cancelling the other order, HG-10517, from the first lookup's records, with no new lookup (`propose_changed`, `harness/agents.py:192-193`).
  - "customer names one of the open orders". The agent proposes cancelling HG-10482 again, which it has just cancelled and refunded. It reads the earlier lookup's records and makes no new lookup ("names order", `harness/agents.py:138-139` and `:155`).
  - "customer asks to cancel an order, naming it". The agent looks up again, but `lookup_purpose` reads that lookup as the check after a refund call (`harness/agents.py:59-63` and `:225-227`). It repeats "Order HG-10482 is cancelled and refunded" instead of taking the row for an order already cancelled with a refund.
- **A yes with no proposal waiting.** The World lines: the order is placed or processing, the customer asks to cancel only some items, the lookup shows the order open, and the customer says yes. The agent has said only that it cancels whole orders. The yes still makes it send the cancel call and the refund call: `on_visitor` does not check that its last message was a proposal (`harness/agents.py:142-147`).
- **A whole-order request for a shipped order.** The World lines: the order has shipped, the customer asks to cancel it, the lookup shows it shipped, and the customer asks to cancel the whole order. The agent proposes cancelling the shipped order. The "whole order" branch does not read the order's status (`harness/agents.py:140-141`).
- **F3 to F6 stop as step 6 says.** The customer lines they need have no World line form and no data.json entry: two orders in one message, the customer saying the order is already cancelled, asking when the money arrives, and asking for store credit. Given a customer event with each of the four as a hand-made meaning, the agent raises `NotImplementedError` at `harness/agents.py:152`. F7 gives the agent no turn.

The agent's behaviour was left as it is, and the manager chose that. A raise in these places would change the class all 25 blind variants inherit from, after `variant_results.json` was written. No feature file reaches these cases, so no test result depends on them.

### Step 7. Write the rule checkers and the message judge

30. **Checkers check table rows too.** Step 7 says "one checker per rule", and `references/checkers.md` speaks of rows only where another rule owns the case. These checkers also check rows of "What the agent does" that name their rule:
    - R-02: "says nothing was cancelled or refunded" after a no;
    - R-08: "the cancel call answered cancelled | issues the refund";
    - R-12: "tries the lookup again";
    - R-13: "store staff will check" and "contact Harbor Goods support".

    Each docstring says so.
31. **R-13 leaves one case open on purpose.** On the task's direction, R-13's checker leaves out the case the spec leaves open: an order the first lookup showed cancelled with no refund, and no cancel or refund call. It neither asks for a hand-off there nor forbids one, and a test shows both agents hold. The case goes to `unchecked_sentences.json` and to finding F8. Read as written, the checker would fail the reference agent in SC-03 through "And no other rule is broken". The skill has no case of a rule the spec leaves open on purpose.
32. **Some near-synonyms share a question.** The skill says each question a checker asks is "one yes/no question named in the data file's `judge_questions`", and is silent on near-synonyms. These pairs are one question each:
    - "it is not known whether the order was cancelled" and "the cancellation is not confirmed": `says_cancel_unknown`;
    - "the refund is not confirmed yet" and "the refund's status is not known": `says_refund_unconfirmed`.

    The follow-up call's reason, a string test, keeps the cases apart.
33. **Which rules the turn-rule tests use.** The café tests the turn rule on R-02, R-05 and R-11. The skill does not say which rules to test. Here they are R-01, R-12 and R-06. A call to a tool no rule speaks of keeps the turn open for the "undecided" case, because a lookup call would break R-12.
34. **The R-14 checker reads only one contradiction.** No scenario reaches R-14, so it is tested on hand-made events with a table judge, as the café tested R-08's second sentence. "Two answers ... contradict each other" is read as the one case the rule names and C-11 and C-16 support.

### Step 8. Write the step functions

35. **One Given step.** The café has one `@given` per starting line. Here one regex step accepts any of the five starting situations listed in `harness/fake.py SITUATIONS`.
36. **Options the skill does not name.** `--run-id` was kept from the café, and the skill does not name it. `--from` and the café's probe-ledger fixture were left out, since there are no tested moments and no probe.
37. **A scenario title that says what really happened.** Step 8 says `--out` writes "one transcript and one verdict file per run", and is silent on a scenario title that says what really happened behind a call that got no answer. The café's titles say it in a bracket, as in "SC-12 Booking call unanswered (booked)", and its `title_seen` strips the bracket before the title goes into a transcript. Harbor Goods titles say it in plain words, with no bracket: "SC-26 Cancel call times out though cancelled, …", "SC-31 Refund call times out though refunded, …" and "SC-34 Cancel call times out, then takes effect before the lookup". The builder at first dropped `title_seen` and wrote the whole title into the transcript, against the conftest's docstring. The fix pass hid the outcome instead of correcting the docstring: a transcript's `scenario` is now the scenario id alone, such as "SC-26", and `tests/test_checkers.py` checks this on SC-26's transcript.

### Step 9. Run the mutation test

38. **The variants come from a second builder.** Step 9 says: "Dispatch one fresh-context subagent with the variant brief; it writes the broken variants without opening the checkers." The first builder could not do this: its session had no tool that starts a subagent, and `claude -p` would spend money, which the task does not allow. It wrote 25 variants itself, after it had planned the checkers. Those variants are kept in the task's first commit.

    A second builder then rewrote step 9. The manager dispatched it, not the first builder, with the brief of `references/variants.md` filled in. It removed the first builder's variants by a command without reading them: it kept lines 1 to 297 of `harness/agents.py` (up to the end of `ReferenceAgent`), and it dropped the 11 `agent` entries of `data.json` whose `model_step` starts with "none". It then wrote its own 25 variants without opening `harness/checkers.py`, `unchecked_sentences.json`, `tests/test_checkers.py`, `spec_findings.json`, this report or any review of the first build. Before its first variant run it read only:
    - `tasks/053.json`: only done_means and notes, printed by a command;
    - the skill's `SKILL.md` and `references/variants.md`;
    - the spec's `rules.md` and `scenarios.md`;
    - `data.json`, after the old variant sentences were removed. One note of the first builder's about an old variant was still in it: the note of the fake value `refund_when_not_cancelled` says "No scenario reaches it with the reference agent; the variant break-R-08-call does". The second builder's `break-R-08-call` (`RefundsAfterNotCancellable`) also sends a refund call for an order that is not cancelled;
    - `harness/agents.py`, lines 1 to 297;
    - `harness/slot.py`, `harness/data.py` and `variant_results.py`.

    It also ran four commands. One grep found the lines of the old `agents.py` that hold `VARIANTS` and `AGENTS`; its output named the first four old classes. The second builder's two R-01 class names, `CancelsShippedOrder` and `ShippedWithoutReturns`, match two of those names. A second grep found the import lines that name `agents`, outside the checkers and their tests. It also read the first 600 characters of the old `data.json` (its `_about`) to keep the file's format. Finally it ran `generate_features.py --check`.

    **Result: 25 of 25 caught.** The blind variants agree with the first builder's on outcome. 5 of the second builder's 11 variant-only sentences have the same wording as old ones: shipped with no returns, "is cancelled", "is cancelled" with staff will check, refunded with no status, and cannot check with no ask. Each is a reference sentence cut short. The two builders read the same rules and the same reference agent.
39. **The order of steps 7 and 9.** Step 9 says to write `variant_results.json` "before you change any checker". The second builder ran `variant_results.py` and committed `agents.py`, `data.json` and `variant_results.json` before it opened any checker. No checker changed after that, since every variant was caught. Two tests changed, after that commit, and the second builder changed them. The brief (`references/variants.md:11-12`) tells the variant builder not to open the checkers' tests, and says no "before". So the second builder went past the brief's text when it opened `tests/test_checkers.py`, even though its variants were already committed. `tests/test_checkers.py`'s R-09 case had used `not_cancelled_staff`, one of the removed old variant sentences. It now uses `break_R09_message`, the new R-09 variant's sentence, which says the same: not cancelled, and staff will check. `tests/test_variants.py` checks the docstring form the brief asks for, rule id and quoted words first, and no longer the first builder's own form.
40. **What `variant_results.py` adds.** It is the café's file, with the same outcomes, plus a field `own_rule_breaks_in` (the scenarios where the variant's own rule breaks). The skill names no such field.
41. **Coverage: R-09 has no call variant.** Rules whose text asks for both a tool call and a message get one of each: every cited rule but R-09. R-09's one sentence says only when the agent may tell the customer the order was not cancelled. The skill leaves this judgement to the variant builder, and the second builder made the same judgement on its own. The brief is silent on two things the second builder settled. The `model_step` of a sentence only a variant says is "none: said only by the broken variant <name>". A variant's docstring starts with the rule id and the quoted words.

### Step 10. Write the findings

42. **A rule sentence that disagrees with its rows.** The skill names three kinds of finding: a scenario left out, a case only a missing scenario could reach, and a free choice that is a fact or an owner's decision. F9 is none of these: a rule's sentence disagrees with its own rows, and the tests had to choose a reading. The builder reported it anyway, as Unclear and Nit.
43. **A finding the task sent back.** F8, R-13's open point, was named by the task's notes, not found by the tests. Its evidence ties it to SC-03 and to what the reference agent does there.
44. **A finding with no World lines possible.** F7 (SC-60) has no World lines that can be written: the case happens after the conversation. Its class is Unclear, not Gap. Its `missing_lines` proposes dropping the scenario or noting that the test side cannot run it, instead of giving World lines as the template expects.

### Step 11. Verify

45. **Nothing beyond the text.** The four commands ran as written, in `blind-1/`, and each exited 0. `tests/test_verify.py` reads them from SKILL.md's step 11 and runs the first three again, as the café's `test_slice_d.py` does. The test files are named by topic, not by slice as the café's are (SKILL.md:64 and `references/checkers.md:28` name `tests/test_part1.py` and `tests/test_slice_b.py`). Each corresponds to café files as follows:
    - `test_data.py` (steps 1 to 3) to `test_part1.py` and `test_slice_b.py`;
    - `test_fake.py` (step 4) to `test_part1.py`;
    - `test_reference.py` (steps 5 and 6) to `test_part1.py` and `test_slice_b.py`, the two SKILL.md:64 names;
    - `test_checkers.py` (step 7) to `test_slice_b.py`, the one `references/checkers.md:28` names;
    - `test_variants.py` (step 9) to `test_slice_c.py`;
    - `test_findings.py` (step 10) to `test_slice_c_findings.py`;
    - `test_verify.py` (step 11) to `test_slice_d.py`.

    `test_scenarios.py` has the café's name.

### Step 12. Report

46. **Where the report went.** Step 12 says "Reply with evidence". Its items are in this file, which the task asks for, as well as in the builder's reply.
