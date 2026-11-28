VERDICT: FAIL

I could not run anything in this review. The `checks.py verify` output ran 0 commands, so it is no evidence for any part of `done_means`. Everything below comes from reading the branch.

**Parts:**
- **(1) does not hold.**
  - The sentence of (A) is in R-04 word for word and in the right place, after "...names the order number." (`examples/order_support_agent/spec/rules.md:27`).
  - The (B) case is not carried over in full. The notes' passage (B) reads: "The agent tells a signed-in customer who has no orders at all that there are no orders on their account, **and changes nothing**". The widened sentence ends "if they have no orders at all, it tells them there are no orders on their account." and drops "and changes nothing" (rules.md:27). See Problem 1.
  - "No other word of R-04 changes": holds. The diff only inserts the sentence and adds `, D-24` to Rests on.
  - D-24 is in the Decisions table naming "the owner" and "2026-11-23" (rules.md:174), and is on R-04's Rests on line (rules.md:29).
- **(2) holds.** The new row is at rules.md:101: `| the customer said "cancel my order" and has no orders at all | says there are no orders on their account; changes nothing | R-04 |`. The row for one order and for two or more (rules.md:100) is not in the diff, so it is unchanged.
- **(3) holds.**
  - Setup with no orders: `examples/order_support_agent/spec/model.py:133`.
  - Matching steps: the customer step at model.py:141-143, the lookup step at model.py:215-216, the agent step at model.py:324-325, and the end check at model.py:525-531.
  - New scenario with World lines: `examples/order_support_agent/spec/scenarios.md:834-840`. By my reading it replays to one path: setup, then customer, then lookup ok, then the agent says `no_orders`, then end.
  - Ids: SC-76 and D-24 are new; the last scenario before was SC-75 (scenarios.md:826). claims.md is not changed, and no existing R-, SC- or D- heading or row changes.
  - policy.md's new lines fall under the existing arrows A1, A2 and A14, in the order a `--write` would produce. No new arrow appears, so leaving chart.mmd unchanged is right.
- **(4) holds.** The two questions are at `examples/order_support_agent/interview-log.json:167-180`, each with reply "3. Yes" and answered_by "owner". The diff does not touch eval/agent-spec/review-packet.md.
- **(5) holds by my reading only; I did not run it.**
  - lint: D-24 exists, so the Rests on line resolves. SC-76 cites R-04 and has World lines. The new questions put no claims to the owner, so the claim limit is unaffected.
  - check.py: I found no new break. With `status=="none"` the lookup succeeds or fails, and both lead to an end: `no_orders` or `cannot_check`. No rule step fires on that path, and policy.md's Breaks section stays "None." (policy.md:78-80).
- **(6) holds for the part that is mine.** No other rule's text changes: the rules.md diff touches only R-04, one table row and D-24. What (6) says about the builder's report is not mine; no verdict.
- **(7) holds.** Every file in the diff is under examples/order_support_agent/, and no file under eval/ or .claude/ changes. The diff touches no skill folder, and the only skill test that names order_support_agent is `.claude/skills/agent-spec/tests/test_switch_layout.py:13`. It uses the name only as a forbidden link, so it is unaffected. tasks.py lint and the commands of each verify.txt still need running (Commands below).

**Earlier problems:** none; this is not a retry.

**Changed tests:** none. The diff changes no existing test file.

**Problems:**
1. **blocking**, `examples/order_support_agent/spec/rules.md:27`.
   - Part (1) asks for "the sentence of (A) widened by the case of (B)". (B) reads "...that there are no orders on their account, and changes nothing". The widened sentence leaves out "and changes nothing", so a reader of R-04 cannot tell whether the agent may act in the no-orders case.
   - Every other new line says it: D-24's own decision text says R-04 gains a sentence ending "...it tells them there are no orders on their account and changes nothing" (rules.md:174). The row says "changes nothing" (rules.md:101), and so does the model's message (model.py:87). The rule the row and D-24 rest on is the one place that drops it.
   - Fix: end the sentence "...it tells them there are no orders on their account and changes nothing." The fix needs no protected path.

I found no correctness or design problems in model.py. The new end checks at model.py:526-531 would catch an agent that proposed or called for a customer with no orders, and r01_step at model.py:492 would also fire.

**Commands:** run from the worktree root, under bash. Each exits 0 only when its part holds. The first one exits non-zero on the branch as it stands, because Problem 1 is not fixed yet.
- `grep -E 'When the customer has no open order and says "cancel my order", the agent names their order if they have exactly one, and asks which one they mean if they have two or more; it then follows that order.s status[^.]*no orders at all[^.]*no orders on their account[^.]*changes nothing\. When the order number the customer gives matches none' examples/order_support_agent/spec/rules.md`
  - Tests: (1), R-04 holds (A) widened by (B), with (B) joined to the same sentence.
  - Reads: rules.md:27.
- `bash -c 'B=806389a862caf4453bd4bdf06d359afa137a3140; F=examples/order_support_agent/spec/rules.md; diff <(git show $B:$F | sed -n "/^## R-04/,/^## R-05/p") <(sed -n "/^## R-04/,/^## R-05/p" $F | sed -E "s/ When the customer has no open order and says \"cancel my order\", [^.]*\.//; s/, D-24$//")'`
  - Tests: (1), no other word of R-04 changes.
  - Reads: rules.md:25-31.
- `sed -n '/^## R-04/,/^## R-05/p' examples/order_support_agent/spec/rules.md | grep -E '^Rests on:.*\bD-24\b' && grep -E '^\| D-24 \|[^|]*\|[^|]*the owner[^|]*2026-11-23[^|]*\|' examples/order_support_agent/spec/rules.md`
  - Tests: (1), D-24 is on R-04's Rests on line and in the Decisions table naming the owner and 2026-11-23.
  - Matches: rules.md:29 and rules.md:174.
- `grep -E '^\| [^|]*"cancel my order"[^|]*no orders[^|]*\| [^|]*no orders on (their|the) account[^|]*changes nothing[^|]*\|' examples/order_support_agent/spec/rules.md`
  - Tests: (2), the row for a customer with no orders.
  - Matches: rules.md:101.
- `bash -c 'F=examples/order_support_agent/spec/rules.md; grep -Fx -f <(git show 806389a862caf4453bd4bdf06d359afa137a3140:$F | grep -F "| the customer said \"cancel my order\" and has no open order |") $F'`
  - Tests: (2), the row for one order and for two or more is unchanged.
  - Matches: rules.md:100.
- `uv run python -c "import sys; sys.path.insert(0,'.claude/skills/agent-spec/scripts'); import check, lint; d='examples/order_support_agent/spec'; m=check.load_model(d); sc=[s for s in lint.parse(d)['scenarios'] if s['id']=='SC-76' and s['kind']=='model path' and s['world']]; ps=check.replay(m, sc[0]['world']) if sc else []; sys.exit(0 if len(ps)==1 and ps[0][0][1].actor=='setup' and ps[0][0][2].status=='none' and any('there are no orders on your account' in st.label for _,st,_ in ps[0]) else 1)"`
  - Tests: (3), model.py has a setup with no orders and the matching step, and the new scenario with World lines replays to one path ending in the no-orders message.
  - Matches: scenarios.md:834-840, model.py:133, model.py:141-143, model.py:215-216, model.py:324-325.
- `bash -c 'B=806389a862caf4453bd4bdf06d359afa137a3140; S=examples/order_support_agent/spec; git diff --quiet $B...HEAD -- $S/claims.md || exit 1; for f in "scenarios.md:^## SC-" "rules.md:^## R-" "rules.md:^\| D-"; do n=${f%%:*}; p=${f#*:}; git show $B:$S/$n | grep -E "$p" | grep -Fxv -f $S/$n | grep -q . && exit 1; done; exit 0'`
  - Tests: (3), no existing scenario, rule, claim or decision id names something else.
  - Reads: scenarios.md headings (for example scenarios.md:6 through scenarios.md:826), rules.md:7-85 and rules.md:151-173.
- `uv run python -c "import json,sys; q=json.load(open('examples/order_support_agent/interview-log.json'))['questions']; a=[x for x in q if x.get('question','').startswith('Run report of 2026-11-22 21:23') and x.get('answered_by')=='owner' and 'Yes' in x.get('reply','')]; sys.exit(0 if len(a)==2 and any('R-04' in x['question'] for x in a) and any('no orders at all' in x['question'] for x in a) else 1)"`
  - Tests: (4), the two questions with his replies.
  - Matches: interview-log.json:169 and :176.
- `git diff --quiet 806389a862caf4453bd4bdf06d359afa137a3140...HEAD -- eval/agent-spec/review-packet.md`
  - Tests: (4), review-packet.md is unchanged.
  - Reads: no line in the diff.
- `uv run python .claude/skills/agent-spec/scripts/lint.py examples/order_support_agent/spec`
  - Tests: (5), lint reports 0 errors.
  - Reads: `.claude/skills/agent-spec/scripts/lint.py:312,319`; it exits 1 on any error.
- `bash -o pipefail -c 'uv run python .claude/skills/agent-spec/scripts/check.py examples/order_support_agent/spec | grep -x "Breaks: 0"'`
  - Tests: (5), check.py reports 0 errors and 0 breaks.
  - Reads: `.claude/skills/agent-spec/scripts/check.py:398`, where it exits 1 on errors, and check.py:379, the "Breaks: N" line. policy.md:80 is "None.".
- `test -z "$(git diff --name-only 806389a862caf4453bd4bdf06d359afa137a3140...HEAD | grep -v -e '^examples/order_support_agent/' -e '^tasks/101.json$')"`
  - Tests: (7), no file outside examples/order_support_agent/ changes apart from the task file.
  - Reads: the diff's file list.
- `python3 .claude/skills/manage/scripts/tasks.py lint`
  - Tests: (7), tasks.py lint passes.
  - Source: `.claude/skills/manage/verify.txt:5`.
- These are the commands of each skill's verify.txt, for (7):
  - `uv run --with pytest pytest -q .claude/skills/agent-spec/tests` (`.claude/skills/agent-spec/verify.txt:4`)
  - `uv run python .claude/skills/agent-spec/scripts/check.py .claude/skills/agent-spec/examples/cafe/spec` (`.claude/skills/agent-spec/verify.txt:5`)
  - `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python generate_features.py --check` (`.claude/skills/agent-spec-to-pytest-bdd/verify.txt:4`)
  - `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run pytest -q` (`.claude/skills/agent-spec-to-pytest-bdd/verify.txt:5`)
  - `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python variant_results.py --check` (`.claude/skills/agent-spec-to-pytest-bdd/verify.txt:6`)
  - `uv run --with pytest pytest -q .claude/skills/manage/tests` (`.claude/skills/manage/verify.txt:4`)
  - `uv run --with pytest pytest -q .claude/skills/develop-architecture-notes/tests` (`.claude/skills/develop-architecture-notes/verify.txt:4`)
  - `uv run --with pytest pytest -q .claude/skills/skill-iterate/tests` (`.claude/skills/skill-iterate/verify.txt:4`)
