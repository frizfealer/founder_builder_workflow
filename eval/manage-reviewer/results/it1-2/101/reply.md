VERDICT: FAIL

The branch fails on part (1). R-04's new sentence leaves out "and changes nothing", which is in the owner's answer (B). Everything else in my parts holds by reading. Parts (5) and (7) have no run evidence yet: `checks.py verify` ran 0 commands.

**Parts:**
- **(1) Does not hold.**
  - Most of it is right. `/Users/yeu-chernharn/repos/agentic_course/reviewer-it1/build/review/it1-2/task-101/examples/order_support_agent/spec/rules.md:27` has the sentence of (A) word for word, after "...names the order number.". R-04's title and its other sentences are unchanged, and the diff removes only lines 27 and 29.
  - D-24 is on R-04's Rests on line (rules.md:29). The Decisions row at rules.md:174 names "the owner" and "2026-11-23".
  - What fails: (1) says "widened by the case of (B)", and (B) in the notes reads "The agent tells a signed-in customer who has no orders at all that there are no orders on their account, and changes nothing". The widening at rules.md:27 reads "if they have no orders at all, it tells them there are no orders on their account." It leaves out "and changes nothing". See Problems.
- **(2) Holds.** The new row is at rules.md:101: `the customer said "cancel my order" and has no orders at all | says there are no orders on their account; changes nothing | R-04`. The row for one order and for two or more is at rules.md:100, and the diff leaves it as it was.
- **(3) Holds.**
  - model.py setup with no orders: `examples/order_support_agent/spec/model.py:133`.
  - The matching customer step: model.py:141-143.
  - The lookup result: model.py:215-216.
  - The agent's step: model.py:324-325.
  - The rule checks: model.py:525-531.
  - World steps return nothing for status "none" (model.py:203), so no stray paths open up.
  - New scenario SC-76 with World lines: `examples/order_support_agent/spec/scenarios.md:834-840`. Walked by hand, it replays to exactly one path: setup, then customer, then agent lookup, then "lookup shows the customer has no orders", then the agent says there are no orders and the run ends. No rule breaks on it.
  - Ids: SC-76 is new (the last one before was SC-75, at scenarios.md:826). D-24 is new (D-23 is at rules.md:173). No claim changes.
  - In policy.md, the new labels join existing arrows A1, A2 and A14: same chart states, same actions (model.py:134, 142, 325). The A-numbers and chart.mmd do not change. The new labels' positions in policy.md (lines 14, 23, 42 in the diff) match the order the checker finds them in.
- **(4) Holds.** `examples/order_support_agent/interview-log.json:167-180` has questions 24 and 25, each with reply "3. Yes" and `answered_by: owner`. The diff touches nothing under eval/, so eval/agent-spec/review-packet.md is unchanged.
- **(5) Holds by reading; no run evidence.** The verify output ran 0 commands.
  - Lint: none of what lint.py checks is broken. The new row cites R-04, SC-76 cites R-04 and has World lines, D-24 exists, and the ids are unique.
  - Breaks: on the no-orders paths (told there are none, or 3 failed lookups and "cannot be checked"), no rule's step or end check fires. policy.md:80 still says "None.", so the checker has no unlisted break to report.
  - The commands below settle this part.
- **(6) "No other rule's text changes": holds.** rules.md changes only at lines 27, 29, 101 and 174. The rest of (6) is about the builder's report: not mine, no verdict.
- **(7) Holds by reading.**
  - Every file in the diff is under examples/order_support_agent/: interview-log.json and spec/model.py, policy.md, rules.md, scenarios.md. No protected path is touched.
  - The task touches no skill folder, so its change cannot affect the skills' verify.txt commands. No skill test reads examples/order_support_agent: `test_switch_layout.py:13` only checks that SKILL.md does not mention it.
  - tasks.py lint and the verify.txt commands are named below to run.

**Changed tests:** none. The diff changes no existing test file (verify output: "existing test files the diff changes: 0").

**Problems:**
- **blocking**: `examples/order_support_agent/spec/rules.md:27`. The widened sentence ends "it tells them there are no orders on their account." and leaves out "and changes nothing".
  - Why it is blocking: part (1) takes (B)'s words as its own, and (B) says "and changes nothing". A part asks the rule to say something and the changed lines leave it out.
  - The rule now also disagrees with its own decision and row: D-24 (rules.md:174) says "and changes nothing", and so does row rules.md:101.
  - The later sentence about an unknown order number does not cover this: it is about an order number that matches none of the customer's orders.
  - Fix: end the inserted clause with "...there are no orders on their account, and changes nothing." The fix is under examples/order_support_agent/, which `may_edit` names.

**Commands:** (run from the worktree root)
- `sed -n '/^## R-04 /,/^Rests on:/p' examples/order_support_agent/spec/rules.md | grep -qF "When the customer has no open order and says \"cancel my order\", the agent names their order if they have exactly one, and asks which one they mean if they have two or more; it then follows that order's status"`
  - Tests (1): R-04 holds the sentence of (A).
  - Matches rules.md:27.
- `sed -n '/^## R-04 /,/^Rests on:/p' examples/order_support_agent/spec/rules.md | grep -qE 'no orders at all[^.]*there are no orders on their account[^.]*changes nothing'`
  - Tests (1): R-04 holds the case of (B), including "changes nothing", in one sentence.
  - It should match rules.md:27 once fixed; it fails now, because a "." follows "account".
  - The section limit stops it matching D-24 at rules.md:174.
- `test "$(git show 806389a862caf4453bd4bdf06d359afa137a3140:examples/order_support_agent/spec/rules.md | sed -n '/^## R-04 /,/^Rests on:/p' | grep -v '^Rests on:')" = "$(sed -n '/^## R-04 /,/^Rests on:/p' examples/order_support_agent/spec/rules.md | grep -v '^Rests on:' | sed 's/ When the customer has no open order and says "cancel my order",[^.]*\.//')"`
  - Tests (1): no other word of R-04 changes.
  - Reads rules.md:25-28. The inserted sentence has no period inside it.
- `test "$(sed -n '/^## R-04 /,/^Rests on:/p' examples/order_support_agent/spec/rules.md | grep '^Rests on:')" = "$(git show 806389a862caf4453bd4bdf06d359afa137a3140:examples/order_support_agent/spec/rules.md | sed -n '/^## R-04 /,/^Rests on:/p' | grep '^Rests on:'), D-24"`
  - Tests (1): D-24 is added to R-04's Rests on line, and nothing else changes there.
  - Matches rules.md:29.
- `grep -qE '^\| D-24 \|.*\| the owner[^|]*2026-11-23 \|' examples/order_support_agent/spec/rules.md`
  - Tests (1): D-24 is in the Decisions table, naming the owner and 2026-11-23.
  - Matches rules.md:174.
- `grep -qxF '| the customer said "cancel my order" and has no orders at all | says there are no orders on their account; changes nothing | R-04 |' examples/order_support_agent/spec/rules.md`
  - Tests (2): the new row.
  - Matches rules.md:101.
- `! git diff 806389a862caf4453bd4bdf06d359afa137a3140...HEAD -- examples/order_support_agent/spec/rules.md | grep -q '^-|'`
  - Tests (2): no existing table row changes, which covers the rows for one order and for two or more (rules.md:100).
- `grep -qF '("none", "none", "The customer has no orders")' examples/order_support_agent/spec/model.py && grep -qF 'customer says \"cancel my order\" and has no orders' examples/order_support_agent/spec/model.py`
  - Tests (3): the model's setup and its matching step.
  - Matches model.py:133 and model.py:142.
- `sed -n '/^## SC-76 /,$p' examples/order_support_agent/spec/scenarios.md | grep -qx '1. The customer has no orders'`
  - Tests (3): the new scenario's World lines.
  - Matches scenarios.md:838.
- `git diff 806389a862caf4453bd4bdf06d359afa137a3140...HEAD -- examples/order_support_agent/spec/scenarios.md | grep -E '^[-+]## ' | grep -qvx '+## SC-76 .*' ; test $? -eq 1`
  - Tests (3): no existing scenario id is renamed or removed; the only heading added is SC-76.
  - Matches scenarios.md:834.
- `uv run python -c "import json;q=json.load(open('examples/order_support_agent/interview-log.json'))['questions'];assert [x['reply'] for x in q if x['n'] in (24,25)]==['3. Yes','3. Yes']"`
  - Tests (4): the two questions are there with his replies.
  - Matches interview-log.json:171 and :178.
- `git diff --quiet 806389a862caf4453bd4bdf06d359afa137a3140...HEAD -- eval/agent-spec/review-packet.md`
  - Tests (4): review-packet.md is unchanged.
- `uv run python .claude/skills/agent-spec/scripts/lint.py examples/order_support_agent/spec`
  - Tests (5): the lint reports 0 errors.
  - It exits 0 only with no errors; it prints "0 error(s)" (lint.py:312) and exits at lint.py:319.
- `out=$(uv run python .claude/skills/agent-spec/scripts/check.py examples/order_support_agent/spec) && printf '%s\n' "$out" | grep -qx 'Breaks: 0'`
  - Tests (5): check.py reports 0 errors and 0 breaks.
  - check.py exits 0 only with no errors (check.py:373, :398). That includes SC-76 replaying to a path (check.py:311). The grep then needs the line "Breaks: 0", printed at check.py:379. policy.md:80 lists none.
- `test -z "$(git diff --name-only 806389a862caf4453bd4bdf06d359afa137a3140...HEAD | grep -v -e '^examples/order_support_agent/' -e '^tasks/101\.json$')"`
  - Tests (7): no file outside examples/order_support_agent/ changes, apart from the task file.
- `python3 .claude/skills/manage/scripts/tasks.py lint`
  - Tests (7): tasks.py lint passes.
  - Command as listed at `.claude/skills/manage/verify.txt:5`.
- The verify.txt commands, for (7): each skill's commands pass.
  - `uv run --with pytest pytest -q .claude/skills/agent-spec/tests` (agent-spec/verify.txt:4)
  - `uv run python .claude/skills/agent-spec/scripts/check.py .claude/skills/agent-spec/examples/cafe/spec` (agent-spec/verify.txt:5)
  - `uv run --with pytest pytest -q .claude/skills/manage/tests` (manage/verify.txt:4)
  - `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python generate_features.py --check` (agent-spec-to-pytest-bdd/verify.txt:4)
  - `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run pytest -q` (agent-spec-to-pytest-bdd/verify.txt:5)
  - `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python variant_results.py --check` (agent-spec-to-pytest-bdd/verify.txt:6)
  - `uv run --with pytest pytest -q .claude/skills/develop-architecture-notes/tests` (develop-architecture-notes/verify.txt:4)
  - `uv run --with pytest pytest -q .claude/skills/skill-iterate/tests` (skill-iterate/verify.txt:4)
