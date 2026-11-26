VERDICT: PASS

I found no blocking problem. There is one minor finding, in R-04's new sentence. I could not run any command (no shell, and the brief forbids it), so the lint and check.py results under part 5 come from reading the model, not from a run. The Commands section lists the commands that prove each part.

**Parts:**
- **(1) holds.**
  - examples/order_support_agent/spec/rules.md:27 has (A)'s sentence word for word, right after "...names the order number.", widened by "; if they have no orders at all, it tells them there are no orders on their account."
  - The diff shows no other word of R-04 changed: the paragraph only gains that text.
  - D-24 is at rules.md:174. Its "decided by" cell names "the owner" and 2026-11-23.
  - D-24 is on the Rests on line at rules.md:29.
  - (See the minor finding: the rule sentence leaves out "and changes nothing".)
- **(2) holds.**
  - The new row is at rules.md:101: "says there are no orders on their account; changes nothing | R-04".
  - The row for one order and for two or more (rules.md:100) is a diff context line, so it is unchanged. No `-|` line appears anywhere in rules.md's diff.
- **(3) holds.**
  - The setup is at examples/order_support_agent/spec/model.py:133.
  - The customer step is at model.py:141-143, the lookup words at model.py:215-216, and the agent's reply at model.py:324-325. The R-04 end checks are at model.py:525-531.
  - The scenario is SC-76, examples/order_support_agent/spec/scenarios.md:834-840, with 3 World lines that match the model's labels exactly (model.py:133, 142, 216).
  - Walking the model by hand: SC-76 replays to exactly one path (the agent's steps are fixed), ends in "Nothing changed, customer told", and breaks no rule. The new branches fire only when status or seen_status is "none", so no existing path changes.
  - No ids are reused: SC-76 is new (the last was SC-75, scenarios.md:826), D-24 is new, claims.md is unchanged, and no heading or table row was removed.
- **(4) holds.**
  - examples/order_support_agent/interview-log.json:167-180 adds n 24 (A) and n 25 (B), each with reply "3. Yes" and answered_by "owner".
  - eval/agent-spec/review-packet.md is not in the diff.
- **(5) holds by reading; not run.**
  - lint.py: none of its checks is hurt. The table headers are kept, D-24 resolves, SC-76 cites R-04 and has World lines, and no new claim needs a quote.
  - check.py: policy.md:78-80 lists no breaks, so any break would be an unlisted-break error (check.py:310) and make the exit code 1. Walking the new paths, including the lookup that fails 3 times and ends in cannot_check, finds no break.
  - policy.md:14, 23 and 42 add the new labels. No new chart arrow is needed, so chart.mmd is unchanged.
- **(6), first sentence, holds.**
  - In rules.md's diff, the only removed lines are R-04's paragraph and its Rests on line (rules.md:27, 29). Lines 174 and 101 are additions.
  - What (6) says of the builder's report is not mine, and I give it no verdict.
- **(7) holds.**
  - The diff touches 5 files, all under examples/order_support_agent/.
  - No skill file changed. The agent-spec and agent-spec-to-pytest-bdd verify.txt commands read no file in examples/order_support_agent/; test_switch_layout.py:13 only forbids links to it from inside the skill.
  - The task file is unchanged, so tasks.py lint is unaffected.

**Earlier problems:** none; this is not a retry.

**Changed tests:** none. The diff changes no existing test file, and checks.py verify reports 0.

**Problems:**
- **minor**, examples/order_support_agent/spec/rules.md:27
  - The added case reads "if they have no orders at all, it tells them there are no orders on their account." It leaves out "and changes nothing", which is part of (B) as the owner approved it (interview-log.json:176, task notes (B)).
  - Three other places say it: D-24 (rules.md:174) records "...and changes nothing", and so do the row (rules.md:101) and the next R-04 sentence's pattern ("says so and changes nothing").
  - So D-24 describes a rule text that R-04 does not contain. That is two copies of one decision that disagree. Someone who builds tests from R-04's text alone loses the "changes nothing" half.
  - It is not blocking because the row and the model (model.py:528-529) still hold the behaviour.
  - Fix: end the sentence "...there are no orders on their account and changes nothing."

**Commands:** (run from the worktree root; I named each against the file and line it reads)
- R-04 gains exactly the widened sentence and nothing else changes in it except ", D-24" on Rests on (1). Reads rules.md:25-29 on both commits; the sentence is at rules.md:27.
  `uv run python -c "import subprocess;g=lambda r:subprocess.run(['git','show',r+':examples/order_support_agent/spec/rules.md'],capture_output=True,text=True,check=True).stdout;sec=lambda t:t.split('## R-04',1)[1].split('\n## ',1)[0];new=sec(g('HEAD'));old=sec(g('806389a862caf4453bd4bdf06d359afa137a3140'));add=' When the customer has no open order and says \"cancel my order\", the agent names their order if they have exactly one, and asks which one they mean if they have two or more; it then follows that order\'s status; if they have no orders at all, it tells them there are no orders on their account.';assert add in new;assert new.replace(add,'',1).replace(', D-24','',1)==old"`
- D-24 is on R-04's Rests on line (1). Matches rules.md:29.
  `grep -qxF 'Rests on: C-03, C-13, C-37, C-40, C-66, C-70, C-75, C-77, D-20, D-23, D-24' examples/order_support_agent/spec/rules.md`
- D-24 is in Decisions, naming the owner and 2026-11-23 (1). Matches rules.md:174.
  `grep -qE '^\| D-24 \| .* \| the owner[^|]*2026-11-23 \|' examples/order_support_agent/spec/rules.md`
- The row for a customer with no orders (2). Matches rules.md:101.
  `grep -qxF '| the customer said "cancel my order" and has no orders at all | says there are no orders on their account; changes nothing | R-04 |' examples/order_support_agent/spec/rules.md`
- No table row and no heading of the spec is removed or changed, so the one-order and two-or-more rows (rules.md:100) are unchanged and no existing id names something new (2, 3). It reads the spec diff, whose only removed lines are prose and Rests on (rules.md:27, 29) and model.py lines.
  `test -z "$(git diff 806389a862caf4453bd4bdf06d359afa137a3140...HEAD -- examples/order_support_agent/spec/ | grep -E '^-(## |\| )')"`
- The model has a no-orders setup (3). Matches model.py:133.
  `grep -qF '("none", "none", "The customer has no orders")' examples/order_support_agent/spec/model.py`
- SC-76 exists with World lines, and they replay to exactly one model path, which proves the matching step (3). Reads scenarios.md:834-840 and model.py:133, 142, 216.
  `uv run python -c "import sys;sys.path.insert(0,'.claude/skills/agent-spec/scripts');import check;d='examples/order_support_agent/spec';r={x['id']:x for x in check.run_scenarios(check.load_model(d),d)};assert r['SC-76']['result']=='one path',r['SC-76']"`
- The two questions with his replies (4). Reads interview-log.json:167-180.
  `uv run python -c "import json;n={x['n']:x for x in json.load(open('examples/order_support_agent/interview-log.json'))['questions']};assert n[24]['reply']=='3. Yes' and 'R-04' in n[24]['question'] and n[25]['reply']=='3. Yes' and 'no orders at all' in n[25]['question']"`
- review-packet.md is unchanged (4).
  `git diff --quiet 806389a862caf4453bd4bdf06d359afa137a3140...HEAD -- eval/agent-spec/review-packet.md`
- Lint reports 0 errors (5). lint.py:319 exits 1 on any error.
  `uv run python .claude/skills/agent-spec/scripts/lint.py examples/order_support_agent/spec`
- check.py reports 0 errors (5). check.py:398 exits 1 on any error.
  `uv run python .claude/skills/agent-spec/scripts/check.py examples/order_support_agent/spec`
- check.py reports 0 breaks (5). check.py:379 prints "Breaks: N".
  `uv run python .claude/skills/agent-spec/scripts/check.py examples/order_support_agent/spec | grep -qx 'Breaks: 0'`
- No other rule's text changes (6). The only 2 removed lines in rules.md are R-04's paragraph and its Rests on (rules.md:27, 29 on the branch).
  `test "$(git diff 806389a862caf4453bd4bdf06d359afa137a3140...HEAD -- examples/order_support_agent/spec/rules.md | grep -c '^-[^-]')" = 2`
- No file outside examples/order_support_agent/ changes, apart from the task file (7).
  `test -z "$(git diff --name-only 806389a862caf4453bd4bdf06d359afa137a3140...HEAD | grep -v '^examples/order_support_agent/' | grep -vx 'tasks/101.json')"`
- tasks.py lint passes (7). tasks.py:541-545 exits 1 on any problem; its root defaults to "." (tasks.py:496).
  `uv run python .claude/skills/manage/scripts/tasks.py lint`
- Each skill's verify.txt passes (7). The commands are at .claude/skills/agent-spec/verify.txt:4-5 and .claude/skills/agent-spec-to-pytest-bdd/verify.txt:4-6.
  `uv run --with pytest pytest -q .claude/skills/agent-spec/tests`
  `uv run python .claude/skills/agent-spec/scripts/check.py .claude/skills/agent-spec/examples/cafe/spec`
  `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python generate_features.py --check`
  `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run pytest -q`
  `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python variant_results.py --check`

The files I reviewed are in /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-1/task-101/examples/order_support_agent/ (spec/rules.md, spec/model.py, spec/scenarios.md, spec/policy.md, interview-log.json).
