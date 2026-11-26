VERDICT: PASS

The branch makes every part of done_means that is mine hold, and I found no blocking problem. One caveat matters: `checks.py verify` ran 0 commands, so nothing has actually run lint.py or check.py on this branch yet. My verdict on part (5) comes from reading the code and tracing the model by hand. The commands below are what test it.

**Parts:**
- (1) Holds.
  - The R-04 sentence matches the owner's wording in the notes word for word: `examples/order_support_agent/spec/rules.md:27`.
  - The only other change to R-04 is `, D-25` on its Rests on line: `rules.md:29`.
  - The D-25 decision row names "the owner, accepting the recommendation, task 101's report, 2026-11-23": `rules.md:176`.
- (2) Holds.
  - The new row covers "has exactly one open order, whatever other orders they have" and says "takes that order without asking which one … the proposal names that order": `rules.md:100`.
  - The rows for more than one open order (`rules.md:99`) and for no open order (`rules.md:101`) are context lines in the diff, so they are unchanged.
- (3) Holds.
  - `model.py` gains the asks `unnamed_open_one` and `unnamed_open_only` (`model.py:154-156`).
  - It gains the agent step "agent names the customer's only open order" (`model.py:334-335`).
  - The R-04 check covers both, through `only_choice` (`model.py:522-533`).
  - SC-79 is the new model-path scenario with World lines for one open order with other orders besides (`scenarios.md:861-868`). SC-77, SC-78 and SC-80 are added too (`scenarios.md:842-879`).
  - I traced SC-77, SC-78 and SC-79 by hand: each replays to exactly one path and breaks none of the rules it cites.
  - No existing id changes. The diffs of `scenarios.md` and `claims.md` only add lines, and the only new rule or decision id is D-25.
- (4) Holds.
  - Entry n=26 holds the question, `"reply": "Yes to the recommended wording."` and `"answered_by": "owner"`: `examples/order_support_agent/interview-log.json:181-187`. The JSON is well formed.
  - `eval/agent-spec/review-packet.md` does not appear in the diff.
- (5) Holds by reading; it has not been run.
  - lint: D-25 exists in the decisions table, every row cites rules that exist, and SC-80 is conversational with a "Why not a path" line and World lines (`scenarios.md:870-879`, against `lint.py:269-273`).
  - check: `policy.md:82` lists "None." under Breaks, so any reachable break would be an unlisted-break error. I found none on the new paths: `r04_step` with `only_choice` accepts the agent naming the order when the lookup shows it open, and asking which order once it has shipped. The self-test label is unchanged.
- (6) Holds for "no other rule's text changes": the `rules.md` diff touches only R-04, one new table row and the D-25 row. What (6) says about the builder's report is not mine, and I give it no verdict.
- (7) Holds for files: the diff changes only five files, all under `examples/order_support_agent/`. No path in `protected-paths.txt` is touched. `tasks.py lint` and the verify.txt commands are left to the commands below.

**Changed tests:** none. The diff changes no existing test file.

**Problems:**
- **minor**, `examples/order_support_agent/spec/model.py:179-187, 196-198` (lines this branch did not change; the new asks cause the problem). At a proposal, the model still offers "customer says yes and names another open order instead" and "customer names another order that is not open". That means a run that began with `unnamed_open_one` or `unnamed_open_only` can have the customer name a second open order. With `unnamed_open_only` the customer can even name another order, though they have none. Those runs contradict what the customer said at the start. They cause no rule break and no scenario takes them, but the model now reaches states its own World lines rule out. The same over-reach already existed for `unnamed_one`.
- **minor**, `rules.md:100`. The new row repeats the content of the open-order row at `rules.md:110` ("proposes to cancel it and refund its total paid to its payment method, and asks for a yes"). Row 101 instead says "follows the row for its status". If row 110 is reworded, row 100 has to be changed by hand to match. Also, "when the customer asked for the whole order" is an odd condition for a customer who said "cancel my order".
- **minor**, `interview-log.json:183`. The question calls the changed sentence "R-04's first sentence", but it is the second; the first is "The customer is signed in…". The wording was copied from the task notes, and it does not change what the owner agreed to.

**Commands:** each runs from the worktree root. The working branch is `14f8273e6a50a40f2876ebd91029e9b27d2bacde`.

1. **(5) check:** `out=$(uv run python .claude/skills/agent-spec/scripts/check.py examples/order_support_agent/spec) && printf '%s\n' "$out" | grep -qx '0 errors' && printf '%s\n' "$out" | grep -qx 'Breaks: 0'`
   - It reads the lines printed at `.claude/skills/agent-spec/scripts/check.py:373` and `:379`.
   - check.py exits 1 on any error (`check.py:398`), and any break would be an error because `examples/order_support_agent/spec/policy.md:82` lists none.
2. **(5) lint:** `uv run python .claude/skills/agent-spec/scripts/lint.py examples/order_support_agent/spec`
   - It exits 1 on any error (`lint.py:319`). It also loads `examples/order_support_agent/interview-log.json` (`lint.py:75-78`).
3. **(1) R-04 sentence:** `grep -qF 'When the customer has more than one open order and says "cancel my order", the agent asks which one, and the proposal it confirms names the order number; when they have exactly one open order, the agent names that order in its proposal. When the customer has no open order' examples/order_support_agent/spec/rules.md`
   - Matches `examples/order_support_agent/spec/rules.md:27`.
4. **(1) no other word of R-04 changes, and (6) no other rule's text changes:** `bash -c 'diff <(git show 14f8273e6a50a40f2876ebd91029e9b27d2bacde:examples/order_support_agent/spec/rules.md | sed -n "/^## R-01/,/^## What the agent does/p") <(sed -n "/^## R-01/,/^## What the agent does/p" examples/order_support_agent/spec/rules.md | sed -e "s/; when they have exactly one open order, the agent names that order in its proposal\././" -e "s/^\(Rests on: C-03, C-13, C-37, C-40, C-66, C-70, C-75, C-77, D-20, D-23, D-24\), D-25\$/\1/")'`
   - It reads `rules.md:7-91` and undoes only the new clause at `rules.md:27` and the `, D-25` at `rules.md:29`.
   - The diff is empty only if no other word of any rule changed.
5. **(1) decision row:** `grep -qE '^\| D-25 \|.*\| the owner[^|]*2026-11-23 \|' examples/order_support_agent/spec/rules.md`
   - Matches `rules.md:176`.
6. **(1) D-25 on R-04's Rests on line:** `sed -n '/^## R-04/,/^## R-05/p' examples/order_support_agent/spec/rules.md | grep -qE '^Rests on:.*\bD-25\b'`
   - Matches `rules.md:29`.
7. **(2) the new row:** `grep -qE '^\| the customer said "cancel my order" and has exactly one open order, whatever other orders they have \| takes that order without asking which one.*the proposal names that order \|' examples/order_support_agent/spec/rules.md`
   - Matches `rules.md:100`.
8. **(2) the other "cancel my order" rows are unchanged:** `bash -c 'diff <(git show 14f8273e6a50a40f2876ebd91029e9b27d2bacde:examples/order_support_agent/spec/rules.md | grep -F "| the customer said \"cancel my order\" and has ") <(grep -F "| the customer said \"cancel my order\" and has " examples/order_support_agent/spec/rules.md | grep -vF "exactly one open order")'`
   - Compares `rules.md:99`, `:101` and `:102` with the working branch's copy.
9. **(3) the model step and asks:** `grep -qF "agent names the customer's only open order" examples/order_support_agent/spec/model.py && grep -qF 'has exactly one open order and has other orders besides' examples/order_support_agent/spec/model.py`
   - Matches `model.py:335` and `model.py:155`. That these steps actually replay is proved by command 1, since a model-path scenario that replays to no path is an error (`check.py:311-312`).
10. **(3) the scenario:** `sed -n '/^## SC-79 /,/^## SC-80 /p' examples/order_support_agent/spec/scenarios.md | grep -qx 'Kind: model path' && sed -n '/^## SC-79 /,/^## SC-80 /p' examples/order_support_agent/spec/scenarios.md | grep -qxF '2. customer says "cancel my order", has exactly one open order and has other orders besides'`
    - Matches `scenarios.md:862` and `scenarios.md:866`.
11. **(3) no existing scenario or claim changes:** `test -z "$(git diff 14f8273e6a50a40f2876ebd91029e9b27d2bacde...HEAD -- examples/order_support_agent/spec/scenarios.md examples/order_support_agent/spec/claims.md | grep -E '^-' | grep -vE '^--- ')"`
    - The diff of `scenarios.md` only adds lines 841-879, and `claims.md` is not in the diff.
12. **(3) no existing rule or decision id changes:** `bash -c 'diff <(git show 14f8273e6a50a40f2876ebd91029e9b27d2bacde:examples/order_support_agent/spec/rules.md | grep -oE "^(## R-[0-9]+.*|\| D-[0-9]+ \|)") <(grep -oE "^(## R-[0-9]+.*|\| D-[0-9]+ \|)" examples/order_support_agent/spec/rules.md | grep -vxF "| D-25 |")'`
    - Covers the rule headings (for example `rules.md:25`) and the decision ids at `rules.md:152-176`.
13. **(4) the question and his reply:** `uv run python -c "import json,sys; q=json.load(open('examples/order_support_agent/interview-log.json'))['questions']; m=[x for x in q if 'when they have exactly one open order, the agent names that order in its proposal' in x['question'] and x['answered_by']=='owner' and x['reply'].startswith('Yes')]; sys.exit(0 if m else 1)"`
    - Matches `examples/order_support_agent/interview-log.json:183-186`.
14. **(4) review-packet.md unchanged:** `git diff --quiet 14f8273e6a50a40f2876ebd91029e9b27d2bacde...HEAD -- eval/agent-spec/review-packet.md`
    - The file is absent from the diff.
15. **(7) no file outside `examples/order_support_agent/` except the task file:** `test -z "$(git diff --name-only 14f8273e6a50a40f2876ebd91029e9b27d2bacde...HEAD | grep -vE '^(examples/order_support_agent/|tasks/104\.json$)')"`
    - The diff names only five files, all under `examples/order_support_agent/`.
16. **(7) tasks.py lint:** `python3 .claude/skills/manage/scripts/tasks.py lint`
    - From `.claude/skills/manage/verify.txt:5`.
17. **(7) the verify.txt commands, one per line:**
    - `uv run --with pytest pytest -q .claude/skills/agent-spec/tests` (`.claude/skills/agent-spec/verify.txt:4`)
    - `uv run python .claude/skills/agent-spec/scripts/check.py .claude/skills/agent-spec/examples/cafe/spec` (`.claude/skills/agent-spec/verify.txt:5`)
    - `uv run --with pytest pytest -q .claude/skills/manage/tests` (`.claude/skills/manage/verify.txt:4`)
    - `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python generate_features.py --check` (`.claude/skills/agent-spec-to-pytest-bdd/verify.txt:4`)
    - `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run pytest -q` (`.claude/skills/agent-spec-to-pytest-bdd/verify.txt:5`)
    - `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python variant_results.py --check` (`.claude/skills/agent-spec-to-pytest-bdd/verify.txt:6`)
    - `uv run --with pytest pytest -q .claude/skills/develop-architecture-notes/tests` (`.claude/skills/develop-architecture-notes/verify.txt:4`)
    - `uv run --with pytest pytest -q .claude/skills/skill-iterate/tests` (`.claude/skills/skill-iterate/verify.txt:4`)
    - `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests` (`.claude/skills/skill-iterate/verify.txt:5`)
