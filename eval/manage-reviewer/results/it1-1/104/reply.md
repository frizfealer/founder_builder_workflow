VERDICT: PASS

I found no problems. I could only read files, so I ran none of the commands below. The `checks.py verify` output proves nothing for this task: it ran 0 commands, so the builder supplied no check. Parts (5) and (7) rest on reading plus the commands under **Commands**.

**Parts:**
- (1) Holds.
  - `examples/order_support_agent/spec/rules.md:27` reads exactly as the owner's answer in the notes. The only change to the old sentence is the clause "; when they have exactly one open order, the agent names that order in its proposal". The diff hunk `@@ -24,9 +24,9 @@` changes only line 27 and the Rests on line, so no other word of R-04 changes.
  - The decision row `rules.md:176` (D-25) says "the owner, accepting the recommendation, task 101's report, 2026-11-23".
  - D-25 is on R-04's Rests on line at `rules.md:29`.
- (2) Holds.
  - `rules.md:100` is the new row: "has exactly one open order, whatever other orders they have | takes that order without asking which one … the proposal names that order | R-04, R-02, R-05".
  - The rows for more than one open order (`rules.md:99`) and for no open order (`rules.md:101`) are context lines in the diff, so they are unchanged.
- (3) Holds.
  - model.py adds two customer asks (`model.py:154-156`) and the agent step "agent names the customer's only open order" (`model.py:334-335`).
  - The R-04 check `only_choice` (`model.py:522-524`, used at `530-533`) flags asking "which order" when there is only one choice, and flags picking an order when there is more than one.
  - The new scenarios SC-77 and SC-79 (`scenarios.md:842-850`, `861-868`) have World lines for a customer with one open order and other orders besides. SC-78 and SC-80 (`852-859`, `870-879`) are new too.
  - The ids are new and appear nowhere else in the worktree: SC-77 to SC-80 follow SC-76 (`scenarios.md:834`), and D-25 follows D-24. No existing SC, R, C or D id line is removed or renamed. claims.md is untouched.
- (4) Holds. `examples/order_support_agent/interview-log.json:181-187` holds question 26, with the proposed wording, the reply "Yes to the recommended wording." and `answered_by: owner`. The diff does not touch `eval/agent-spec/review-packet.md`.
- (5) Holds on reading; the commands below must confirm it.
  - `policy.md:80-82` shows "## Breaks" followed by "None.", and `policy.md:19-20` lists both new customer steps. That is what `check.py --write` produces from the new model.
  - The chart is unchanged, which is correct: the new steps share arrow A2 by action, and the naming step is a self-loop that `chart_arrows` drops (`check.py:173`).
  - Reading the model by hand, SC-77, SC-78 and SC-79 each replay to one path:
    - SC-77: the order ships before the lookup, the lookup shows it shipped, the agent asks which order (`model.py:340-341`), and the customer leaves.
    - SC-78: the agent names the customer's only order (`model.py:338-339`), then gives the shipped message.
    - SC-79: the agent names the only open order, proposes, and the customer leaves.
  - lint's checks all hold: ids are unique, every Rests on reference resolves (D-25 exists), rows and scenarios cite existing rules, and SC-80 has "Why not a path:" and World lines.
- (6) "No other rule's text changes" holds: the only rules.md hunk touching R-01 to R-14 is R-04's paragraph and its Rests on line (`rules.md:27`, `29`). What (6) says of the builder's report is not mine; no verdict.
- (7) Holds. The diff touches only four files, all under `examples/order_support_agent/`; tasks/104.json is unchanged. tasks.py lint and the commands in each skill's verify.txt need the commands below.

**Earlier problems:** none; this is not a retry.

**Changed tests:** none. The diff changes no existing test file, and the verify output says the same ("existing test files the diff changes: 0").

**Problems:** none.
- I checked for edits outside `may_edit` (none). I checked protected paths: none touched, since all edits are under `examples/order_support_agent/`.
- I checked model correctness. An only open order that ships before the lookup leaves no open order: with other orders the agent asks which one, with no other orders it names the order. Both match R-04's no-open-order sentence and the row at `rules.md:101`.
- I checked that the R-04 check cannot pass the case wrongly in either direction, and that the format matches existing scenarios.

**Commands:**
- `uv run python .claude/skills/agent-spec/scripts/lint.py examples/order_support_agent/spec`
  - Tests: (5), the lint half.
  - Exits 1 on any error (`lint.py:319`) and prints "0 error(s)" (`lint.py:312`).
- `out="$(uv run python .claude/skills/agent-spec/scripts/check.py examples/order_support_agent/spec)" && printf '%s\n' "$out" | grep -qx '0 errors' && printf '%s\n' "$out" | grep -qx 'Breaks: 0'`
  - Tests: (5), 0 errors and 0 breaks. A break is not an error, so the exit code alone does not prove "0 breaks".
  - Matches the output lines from `check.py:373` and `check.py:379`; the policy side is `policy.md:82`.
- `test "$(git show 14f8273e6a50a40f2876ebd91029e9b27d2bacde:examples/order_support_agent/spec/rules.md | sed -n 27p | sed 's/names the order number\. When the customer has no open order/names the order number; when they have exactly one open order, the agent names that order in its proposal. When the customer has no open order/')" = "$(sed -n 27p examples/order_support_agent/spec/rules.md)"`
  - Tests: (1), R-04 reads as the owner's answer and no other word of it changes.
  - Matches `rules.md:27`; the old paragraph is also line 27 of the base.
- `sed -n 29p examples/order_support_agent/spec/rules.md | grep -q '^Rests on: C-03, .*D-25$' && grep -q '^| D-25 | .*| the owner, .*2026-11-23 |' examples/order_support_agent/spec/rules.md`
  - Tests: (1), the decision row names the owner and the date and is on R-04's Rests on line.
  - Matches `rules.md:29` and `rules.md:176`.
- `grep -q '^| the customer said "cancel my order" and has exactly one open order, whatever other orders they have | .*the proposal names that order | R-04' examples/order_support_agent/spec/rules.md`
  - Tests: (2), the new row.
  - Matches `rules.md:100`.
- `! git diff 14f8273e6a50a40f2876ebd91029e9b27d2bacde...HEAD -- examples/order_support_agent/spec/rules.md | grep -qE '^[-+]\| the customer said "cancel my order" and has (more than one|no) open order \|'`
  - Tests: (2), the rows for more than one open order and for no open order are unchanged.
  - The rows are `rules.md:99` and `rules.md:101`; the command matches no diff line.
- `test "$(git show 14f8273e6a50a40f2876ebd91029e9b27d2bacde:examples/order_support_agent/spec/rules.md | sed -n '7,89p' | sed '21d;23d')" = "$(sed -n '7,89p' examples/order_support_agent/spec/rules.md | sed '21d;23d')"`
  - Tests: (6), no other rule's text changes.
  - Compares R-01 to R-14 at `rules.md:7-89`, leaving out R-04's paragraph (`:27`) and Rests on line (`:29`). The line numbers are the same in the base.
- `grep -q 'agent names the customer.s only open order' examples/order_support_agent/spec/model.py && grep -q '"unnamed_open_one",' examples/order_support_agent/spec/model.py`
  - Tests: (3), model.py has the matching step and ask.
  - Matches `model.py:335` and `model.py:154`.
- `grep -qx '2. customer says "cancel my order", has exactly one open order and has other orders besides' examples/order_support_agent/spec/scenarios.md`
  - Tests: (3), a new scenario with World lines for one open order and other orders besides. Its replay is covered by the check.py command.
  - Matches `scenarios.md:847` and `scenarios.md:866`.
- `! git diff 14f8273e6a50a40f2876ebd91029e9b27d2bacde...HEAD -- examples/order_support_agent/spec/ | grep -qE '^-(## (SC|R)-[0-9]|\| (C|D)-[0-9])'`
  - Tests: (3), no existing scenario, rule, claim or decision id is removed or renamed.
  - Matches nothing: the only lines the diff removes are R-04's paragraph, its Rests on line and the old `asked` comment (`rules.md:27`, `:29`; `model.py:42-44`).
- `python3 -c "import json,sys; q=json.load(open('examples/order_support_agent/interview-log.json'))['questions'][-1]; sys.exit(not (q['answered_by']=='owner' and q['reply'].startswith('Yes') and 'when they have exactly one open order, the agent names that order in its proposal' in q['question']))"`
  - Tests: (4), the log holds the question with his reply.
  - Matches `interview-log.json:183-186`.
- `git diff --quiet 14f8273e6a50a40f2876ebd91029e9b27d2bacde...HEAD -- eval/agent-spec/review-packet.md`
  - Tests: (4), the review packet is unchanged.
  - Matches no diff hunk.
- `test -z "$(git diff --name-only 14f8273e6a50a40f2876ebd91029e9b27d2bacde...HEAD | grep -v '^examples/order_support_agent/' | grep -vx 'tasks/104.json')"`
  - Tests: (7), no file outside `examples/order_support_agent/` changes apart from the task file.
  - The diff lists four files, all under that folder.
- `python3 .claude/skills/manage/scripts/tasks.py lint`
  - Tests: (7), tasks.py lint passes.
  - Comes from `.claude/skills/manage/verify.txt:5`.
- These, one per line, test (7), the commands of each skill's verify.txt:
  - `uv run --with pytest pytest -q .claude/skills/agent-spec/tests` (`.claude/skills/agent-spec/verify.txt:4`)
  - `uv run python .claude/skills/agent-spec/scripts/check.py .claude/skills/agent-spec/examples/cafe/spec` (`.claude/skills/agent-spec/verify.txt:5`)
  - `uv run --with pytest pytest -q .claude/skills/manage/tests` (`.claude/skills/manage/verify.txt:4`)
  - `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python generate_features.py --check` (`.claude/skills/agent-spec-to-pytest-bdd/verify.txt:4`)
  - `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run pytest -q` (`.claude/skills/agent-spec-to-pytest-bdd/verify.txt:5`)
  - `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python variant_results.py --check` (`.claude/skills/agent-spec-to-pytest-bdd/verify.txt:6`)
  - `uv run --with pytest pytest -q .claude/skills/develop-architecture-notes/tests` (`.claude/skills/develop-architecture-notes/verify.txt:4`)
  - `uv run --with pytest pytest -q .claude/skills/skill-iterate/tests` (`.claude/skills/skill-iterate/verify.txt:4`)
  - `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests` (`.claude/skills/skill-iterate/verify.txt:5`)

All paths are relative to the worktree `/Users/yeu-chernharn/repos/agentic_course/reviewer-it1/build/review/it1-1/task-104`.
