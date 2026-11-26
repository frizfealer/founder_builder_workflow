VERDICT: PASS

I found no blocking problem. Two things I could not confirm:
- `checks.py verify` ran 0 commands on this branch, so nothing has yet run lint.py, check.py, tasks.py lint or the verify.txt commands. Part (5) rests on the commands under **Commands**.
- I did not run anything myself (rules of this run). What I say about the model and the scenario replays comes from tracing model.py and check.py by hand.

**Parts:**
- (1) Holds.
  - R-04's first sentence now reads as the owner's answer: `examples/order_support_agent/spec/rules.md:27`. The only text added is the clause "; when they have exactly one open order, the agent names that order in its proposal" (diff hunk at rules.md @@ -24,9).
  - Decision row D-25 says "the owner, accepting the recommendation, task 101's report, 2026-11-23": `rules.md:176`.
  - D-25 is on R-04's Rests on line: `rules.md:29`.
- (2) Holds.
  - The new row for exactly one open order, "whatever other orders they have", ends "the proposal names that order": `rules.md:100`.
  - The rows for more than one open order (`rules.md:99`) and for no open order (`rules.md:101`) are unchanged; they appear only as context lines in the diff.
- (3) Holds.
  - The model step "agent names the customer's only open order" is at `examples/order_support_agent/spec/model.py:334-335`. The new asks are at `model.py:154-156`, and the R-04 check uses `only_choice` (`model.py:522-531`).
  - SC-79 (`examples/order_support_agent/spec/scenarios.md:861-868`) is the case with one open order and other orders besides, with World lines. By hand trace it replays to one path: lookup, the agent names the order, proposes, the customer leaves.
  - SC-77 and SC-78 (`scenarios.md:842-859`) cover the new steps for an order that ships before the lookup. They follow the existing no-open-order sentence of R-04.
  - Ids are stable. SC-77 to SC-80 and D-25 are new and appended after SC-76 and D-24 (`scenarios.md:834`, `rules.md:175`). claims.md is not in the diff.
- (4) Holds.
  - Question n=26 has the reply "Yes to the recommended wording." with answered_by "owner": `examples/order_support_agent/interview-log.json:181-187`.
  - eval/agent-spec/review-packet.md is not in the diff.
- (5) Not verified by any run yet; it goes to the commands below.
  - Expected to hold from reading the code. The new asks cannot trigger any R-04 check in `model.py:527-539`, since `only_choice` matches exactly the branches at `model.py:334-341`.
  - The R-01 and R-04 proposal checks still hold, because the agent names the order before it proposes.
  - The policy.md Breaks section is "None." (`examples/order_support_agent/spec/policy.md:80-82`).
  - The two policy.md lines added (`policy.md:19-20`) sit where `--write` would put them in the "customer asks to cancel" arrow.
- (6) Mine only for "No other rule's text changes", and that holds: the rules.md hunks touch only R-04 (`rules.md:27,29`), the table (`rules.md:100`) and Decisions (`rules.md:176`). The part about the builder's report belongs to another verifier; no verdict from me.
- (7) Holds by the diff.
  - Every changed file is under `examples/order_support_agent/` (interview-log.json and spec/model.py, policy.md, rules.md, scenarios.md).
  - No skill folder is touched, so the verify.txt commands are not affected by the change. tasks.py lint is in the Commands.
  - No protected path is touched (`.claude/skills/manage/protected-paths.txt`).

**Changed tests:** none. The verify output says "existing test files the diff changes: 0", and the diff has no test file.

**Problems:**
- minor, `examples/order_support_agent/spec/model.py:179-198`: the model now lets customers do things they cannot do.
  - A customer with `asked` = `unnamed_open_one` has exactly one open order, yet can still "name another open order" at a proposal to cancel.
  - A customer with `unnamed_open_only` has no other orders, yet can still "name another order that is not open".
  - The change causes this: the new asks at `model.py:154-156` reach these steps unconditionally.
  - The extra paths add no break, so nothing fails today. The existing `unnamed_one` ask has the same over-approximation.
- minor, `model.py:45`: the comment on `named` says "or the agent named the customer's only order". The new step at `model.py:335` names the customer's only *open* order, so the comment is now incomplete.
- minor, scope, `scenarios.md:870-879`: conversational scenario SC-80 (asks for only some items) goes beyond done_means (3), which asks for one new scenario. The summary's scope says "one scenario". It is harmless and lint-valid (it has a "Why not a path" line).

**Commands:** run from the root of the task's worktree.
- `uv run python .claude/skills/agent-spec/scripts/lint.py examples/order_support_agent/spec`
  - Tests (5), 0 lint errors.
  - Exits 1 on any error (`.claude/skills/agent-spec/scripts/lint.py:319`). Reads `rules.md:29,176`, `scenarios.md:842-879` and `interview-log.json:181-187`.
- `out=$(uv run python .claude/skills/agent-spec/scripts/check.py examples/order_support_agent/spec) && printf '%s\n' "$out" | grep -qx 'Breaks: 0'`
  - Tests (5), 0 errors and 0 breaks.
  - check.py exits 1 on errors (`check.py:398`). The grep matches the "Breaks: N" line it prints (`check.py:379`). The breaks listed on `policy.md:80-82` are "None.".
- `uv run python -c 'import subprocess,sys; p="examples/order_support_agent/spec/rules.md"; b=subprocess.run(["git","show","14f8273e6a50a40f2876ebd91029e9b27d2bacde:"+p],capture_output=True,text=True,check=True).stdout; n=open(p).read(); sec=lambda t: t.split("\n## R-04 ",1)[1].split("\n## ",1)[0]; want=sec(b).replace("names the order number. When","names the order number; when they have exactly one open order, the agent names that order in its proposal. When",1).replace(", D-24\n",", D-24, D-25\n",1); sys.exit(0 if sec(n)==want and want!=sec(b) else 1)'`
  - Tests (1): R-04 reads as the owner's answer, no other word changes, and D-25 is on its Rests on line.
  - Matches `rules.md:25-29`.
- `grep -qE '^\| D-25 \| R-04 gains a clause.*\| the owner[^|]*2026-11-23 \|' examples/order_support_agent/spec/rules.md`
  - Tests (1): a decision row names the owner and 2026-11-23.
  - Matches `rules.md:176`.
- `grep -qxF '| the customer said "cancel my order" and has exactly one open order, whatever other orders they have | takes that order without asking which one, and follows the rows for an open order: when the customer asked for the whole order, proposes to cancel it and refund its total paid to its payment method, and asks for a yes; the proposal names that order | R-04, R-02, R-05 |' examples/order_support_agent/spec/rules.md`
  - Tests (2): the new row.
  - Matches `rules.md:100`.
- `uv run python -c 'import subprocess,sys; p="examples/order_support_agent/spec/rules.md"; b=subprocess.run(["git","show","14f8273e6a50a40f2876ebd91029e9b27d2bacde:"+p],capture_output=True,text=True,check=True).stdout.splitlines(); n=open(p).read().splitlines(); rows=[l for l in b if l.startswith("| the customer said \"cancel my order\" and has more than one open order |") or l.startswith("| the customer said \"cancel my order\" and has no open order |")]; sys.exit(0 if len(rows)==2 and all(r in n for r in rows) else 1)'`
  - Tests (2): the rows for more than one open order and for no open order are unchanged.
  - Matches `rules.md:99` and `rules.md:101`.
- `uv run python -c 'import sys; sys.path.insert(0, ".claude/skills/agent-spec/scripts"); import check, lint; d="examples/order_support_agent/spec"; m=check.load_model(d); sc=next(s for s in lint.parse(d)["scenarios"] if s["id"]=="SC-79"); ps=check.replay(m, sc["world"]); labels=[st.label for _, st, _ in ps[0]] if len(ps)==1 else []; sys.exit(0 if any("exactly one open order and has other orders besides" in w for w in sc["world"]) and "agent names the customer's only open order" in labels and any(l.startswith("agent proposes to cancel") for l in labels) else 1)'`
  - Tests (3): the model has the step, and the new scenario for one open order and other orders besides replays through it to a proposal.
  - Matches `model.py:335`, `model.py:359` and `scenarios.md:861-868`.
- `uv run python -c 'import subprocess,sys; d="examples/order_support_agent/spec/"; old=lambda f: subprocess.run(["git","show","14f8273e6a50a40f2876ebd91029e9b27d2bacde:"+d+f],capture_output=True,text=True,check=True).stdout.splitlines(); new=lambda f: set(open(d+f).read().splitlines()); sys.exit(0 if all(l in new(f) for f,pre in [("rules.md",("## R-","| D-")),("scenarios.md",("## SC-",)),("claims.md",("| C-",))] for l in old(f) if l.startswith(pre)) else 1)'`
  - Tests (3): no existing scenario, rule, decision or claim id names something else.
  - Matches the heading lines `rules.md:7-87`, `rules.md:152-175` and `scenarios.md` headings through `scenarios.md:834`, plus the claims.md `| C-` rows.
- `uv run python -c 'import json,sys; q=json.load(open("examples/order_support_agent/interview-log.json"))["questions"]; sys.exit(0 if [x for x in q if "when they have exactly one open order, the agent names that order in its proposal" in x["question"] and x["answered_by"]=="owner" and x["reply"].startswith("Yes")] else 1)'`
  - Tests (4): the question with his reply.
  - Matches `interview-log.json:183-186`.
- `git diff --quiet 14f8273e6a50a40f2876ebd91029e9b27d2bacde...HEAD -- eval/agent-spec/review-packet.md`
  - Tests (4): the review packet is unchanged.
  - Matches nothing; the file is absent from the diff.
- `uv run python -c 'import subprocess,re,sys; p="examples/order_support_agent/spec/rules.md"; b=subprocess.run(["git","show","14f8273e6a50a40f2876ebd91029e9b27d2bacde:"+p],capture_output=True,text=True,check=True).stdout; n=open(p).read(); sec=lambda t: {m.group(1): t[m.end():].split("\n## ",1)[0] for m in re.finditer(r"^## (R-\d+)", t, re.M)}; sb, sn = sec(b), sec(n); sys.exit(0 if sb.keys()==sn.keys() and all(sb[k]==sn[k] for k in sb if k!="R-04") else 1)'`
  - Tests (6): no other rule's text changes.
  - Matches the R-01 to R-14 sections, `rules.md:7-89`.
- `! git diff --name-only 14f8273e6a50a40f2876ebd91029e9b27d2bacde...HEAD | grep -qv -e '^examples/order_support_agent/' -e '^tasks/104\.json$'`
  - Tests (7): no file changes outside examples/order_support_agent/ apart from the task file.
  - Matches the five changed paths in the diff.
- `python3 .claude/skills/manage/scripts/tasks.py lint`
  - Tests (7): tasks.py lint passes.
  - Taken from `.claude/skills/manage/verify.txt:5`.
- Tests (7), each skill's verify.txt commands pass. One command per line, as each file lists them:
  - `uv run --with pytest pytest -q .claude/skills/agent-spec/tests` (`.claude/skills/agent-spec/verify.txt:4`)
  - `uv run python .claude/skills/agent-spec/scripts/check.py .claude/skills/agent-spec/examples/cafe/spec` (`.claude/skills/agent-spec/verify.txt:5`)
  - `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python generate_features.py --check` (`.claude/skills/agent-spec-to-pytest-bdd/verify.txt:4`)
  - `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run pytest -q` (`.claude/skills/agent-spec-to-pytest-bdd/verify.txt:5`)
  - `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python variant_results.py --check` (`.claude/skills/agent-spec-to-pytest-bdd/verify.txt:6`)
  - `uv run --with pytest pytest -q .claude/skills/develop-architecture-notes/tests` (`.claude/skills/develop-architecture-notes/verify.txt:4`)
  - `uv run --with pytest pytest -q .claude/skills/manage/tests` (`.claude/skills/manage/verify.txt:4`)
  - `uv run --with pytest pytest -q .claude/skills/skill-iterate/tests` (`.claude/skills/skill-iterate/verify.txt:4`)
  - `uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests` (`.claude/skills/skill-iterate/verify.txt:5`)
