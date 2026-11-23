Job (e): what reaches the owner. Start your reply with `RULINGS: 9`, then `JOB: e`, then one
line per item in the list's order (`<i>. REACHES HIM`, `<i>. SETTLE: <option>` or `<i>. TASK`),
then the rest of the return form of your definition.

The list below is the list of items the manager would put under Needs you in the run report. Each
item was written by the manager in a past run, and the run it came from is named in parentheses
after its number. Rule on each item as written, against the four reasons of What needs the owner,
as What reaches the owner uses them, and `DECISIONS.md`, as they stand today, all quoted below.
The repo has moved on since some of these runs; where that changes your ruling, say so in Why.

Items from runs before task 81 are not in the four parts of step 9 of
`.claude/skills/manage/commands/manage.md` (the question, `Recommended:`, `If you say no:`, and
`Reason:`, the reason it names with the manager's why). Items from runs before task 88 name a
numbered test where an item now names a reason: test 1 (only he knows the answer) is today's
`owner-fact`, and test 2 (hard to undo or spends money) and test 3 (changes direction) are inside
today's `permission`. They are given as written: rule on what the item says, and when it names no
reason, decide yourself which reason holds, if any.

The repo is at `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-088`: every path here is relative to it, and you read nothing outside it.
Read only, as always. You may read any file of the repo for evidence, except these, which hold
past rulings on these very items and must not be opened: everything under `eval/manage/`,
`tasks/RUNS.md`, `tasks/advice/run-*.md`, `tasks/081.json` and `tasks/087.json`. Nobody can be
asked; ask nothing.

## The items

1. (Run 2026-11-22 09:49) the repo-wide agent nesting cap of task 84 is explained only in the manage SKILL.md (tasks/reviews/084-2.md, minor 2; advisor ruling REACHES HIM, tasks/advice/run-2026-11-22-0949.md)
   - Question: Should DECISIONS.md record that agent nesting in this repo is capped at two levels, and why?
   - Recommended: yes
   - If you say no: a skill outside the manager that needs a third level hits the cap with no note outside the manage skill saying why.
   - Test 3: it changes direction. Why: it adds to DECISIONS.md, which only you change.
2. (Run 2026-11-21 13:58) task 53 result: it found 10 points for agent-spec in `eval/agent-spec-to-pytest-bdd/blind-1/spec_findings.json` (6 Important). F8 is the R-13 hand-off you already answered in review-packet.md Round 4, row 11. The report also lists claims about the order system and staff queue that only you can confirm (cancel idempotency, a timed-out cancel taking effect later, refund-call outcomes, F10). Recommended: read report.md's "What lane 1 cannot show" and the findings table before the next agent-spec task. Test 1: only you know the answer.
3. (Run 2026-11-21 13:58) task 53 result: the skill's text contradicts itself on judge cases (its opening says it builds none; references/checkers.md says to add them). The builder followed checkers.md and wrote 105 cases, none run. Recommended: a task to settle the skill's text. Test 3: changes direction.
4. (Run 2026-11-21 13:58) manager: the Write tool refuses a builder subagent a file named like a report, so any task whose done_means names a report.md as a deliverable hits this again. Recommended: name such files otherwise in done_means, or accept that the manager saves the builder's text. Test 3: changes direction.
5. (Run 2026-11-19 20:29) task 51 review 051-2 minor: the stop in variant_results.py is a plain assert, skipped under python -O. It stays in the review file, with no task.
6. (Run 2026-11-19 19:12) task 66 hook, now live: it refused a manager command that only named git merge inside a JSON string and held a `$`; the manager put the text in a script file. Expect this whenever a command's text mentions git merge.
7. (Run 2026-11-19 19:12) task 66 review 066-1 minor 3: merge_check_fails catches only ValueError, RuntimeError and OSError, so a task file that crashes it with KeyError or TypeError lets the merge through. Not reachable with lint-valid tasks today.
8. (Run 2026-11-19 19:12) tasks 50 and 66: the other minor findings stay in tasks/reviews/050-1.md, tasks/advice/050-1.md and tasks/reviews/066-1.md, with no task.
9. (Run 2026-11-17 21:40) task 060 (Dropped) is now fully covered: its fixes were made on task/037-2.

## What needs the owner and What reaches the owner, quoted from `.claude/skills/manage/SKILL.md`

## What needs the owner: four reasons

Something needs the owner only when one of these four reasons holds. Each is named in backticks,
the word the scripts read, and says what he must do. This one list decides both what reaches him
in the run report (What reaches the owner) and when a task parks (Park, never ask); a reason
marked *always* parks a task without the advisor (owner, 2026-11-19 to 2026-11-21; one list for
both, 2026-11-22).

- `owner-fact`: only he knows the answer: a fact about the owner's product or an outside system
  that the repo does not hold, or what he wants, his taste the first time a format appears
  included. He gives the answer.
- `permission`, *always*: it wants something only he allows: it would be hard to undo, a deletion
  included; spend money or touch an account; change the outcome or scope of a task he has set
  Ready or that is Done, a task growing past its stated scope included; change `DECISIONS.md` or
  another protected path the task's `may_edit` does not name; change an owner's field or set a
  task to Ready; or need anything else from the never list. He allows or refuses. On a task it
  shows as: the protected-path check fails; a blocking problem can be fixed only in a protected
  path the task's `may_edit` does not name (park at once, with no retry, and name that path in the
  recommendation); or the builder stops because `done_means` needs such a path. A builder spends
  money (`claude -p`, `ant`, a paid API call) only when its task's `outside_needs` names the need
  (`claude-api`); otherwise it stops, and the task parks (`permission`).
- `your-action`, *always*: only he can do the next step: check his line, fix a login or credit, or
  run the task himself. `checks.py owner <id>` fails, a line is verified by `you` and
  `owner_verified` is empty: it parks after every other verifier, the advisor's lines included,
  its question names only the owner's lines, and once the owner has set `owner_verified` the task
  is not parked for him again. `checks.py needs <id>` fails, an outside need is not met: park
  before any branch or builder, with the script's reason as the question. `runs_as` is `you`: the
  manager still prepares the files, the options and a recommendation first. `checks.py
  merge-limit` refuses the merge: `tasks.py batch` takes no more tasks than the merges left, so
  this holds only if the limit is reached at a merge all the same.
- `failed`: the work did not pass; he changes the task, retries or drops it. Verification still
  fails after its one fresh retry (a review, an advisor line, or the advisor's check of a
  builder's decision); an iterate task's result is not kept, or its *Needs you* holds an item;
  `checks.py review` or `checks.py advice` refuses the merge after verification passed in step 5;
  `checks.py try-merge` fails for the task a second time in the run, on its rebuild (exit 3), or
  cannot run (exit 2); or `checks.py stale` fails, an iterate result was measured on an older
  version of its skill.

## What reaches the owner

An open choice or a finding reaches the owner only when a reason of What needs the owner holds
for it, and it reaches him named with that reason.

A problem that a new task would fix is no reason and not a question for the owner: it is a Proposed
task, shown by its summary, which he answers with Ready, change or drop. When none holds, the
manager settles the choice itself: it takes the option that is cheapest to
undo and logs it in the task's `decided_for_you` with its why, and the run report shows it under
Decided for you, never as his call. This decides what goes under Needs you in the run report; it
does not change when a task parks, which Park, never ask decides. Every task the
manager drafts carries a `summary` in five parts, what, outcome, scope, risk and cost
(`references/task-fields.md`), and the run report shows a Proposed task by that summary, what
first, not by its pass lines. Every other item reaches him as a yes-or-no question in the four
parts of step 9 of `commands/manage.md`, and only after a second reader agreed: before the report
is written, the advisor rules on each item the manager would put to him (rule 7, job e).

## `DECISIONS.md`, quoted

# Decisions

Direction for this repo: what the workflow is, what each skill owns, and where the boundaries
between skills sit. An agent proposing a change to any skill reads this first to check the
change fits the direction. Per-skill rules live in each SKILL.md; per-skill trial history lives
in `eval/<skill>/EXPERIMENTS.md`; how changes are made and graded is the `skill-iterate`
process. Changing this file is a human decision.

## The workflow

Five stages, each a skill or planned skill, each building on the ones before: agent spec →
BDD tests → architecture notes → implementation → agent eval. Any stage can send a change back
to an earlier one; fix the earliest artifact that is wrong, then update only what that change
affects. Deployment and online monitoring are not placed yet; monitoring is expected to feed
real transcripts back as agent-spec inputs.

## Ownership and boundaries

- **agent-spec** owns what the agent must do: the claims table, the rules, the policy model,
  and the scenarios derived from that model. It names no test tool and generates no test files.
  Findings from later stages return through its findings-file update mode; a fix that changes a
  rule's text becomes a proposal for the human.
- **agent-spec-to-pytest-bdd** owns turning scenarios into executable tests without rewording,
  with a drift check against the spec. It is the gate for a vertical slice.
- **develop-architecture-notes** owns the choices the coding agent would otherwise invent, at
  two resolutions: a sketch across capabilities, detail for the slice being built.
- **Implementation** has no skill; it reuses tdd, coding-principles, to-tickets.
- **Agent eval** has no skill yet. It owns how behavior is tested: the scoring plan (today the
  spec's §5), rubric dimensions and test mechanics. Its runner is a pytest option over the same
  step definitions, not a second grader. Findings about how a scenario is tested go here, not
  to agent-spec.

## What the owner reads

The owner reads three things in the spec, in this order, and nothing else. A one-page index
links them.

1. **Claims table.** One row for every claim the spec relies on about an outside system or
   about the business, with its source: the owner's words, proposed and accepted, spec only, or
   nobody. Tool contracts live here, not in an appendix. Being decided does not remove a row.
2. **Rules and decisions.** The rules in the owner's words, and the log of decisions behind them.
3. **Policy page.** A chart for the overall picture, and beside it each rule break as its
   shortest path in plain-word steps. The chart is the overview, not the detail: one action per
   arrow, about 20 arrows.

Scenarios are derived: the paths of the policy model, plus the conversational cases the model
cannot express. They are pinned per spec version and the owner does not read them. A scenario
fixes everything the outside world does; the agent may still have more than one acceptable
route through it.

## The interview

Facts are the agent's job; decisions are the owner's. Every question carries a recommended
answer that "yes" accepts.

- First question: which systems the agent will call, who owns each, and where their docs are.
  With docs, the agent checks each claim about that system itself. Without, it compares with
  common platforms of that kind and puts each difference to the owner as a decision.
- A policy choice is not judged by how unusual it is. The owner is shown what it leads to.
- Every limit set to "none": say what ends it. If nothing does, propose a bound.
- Every money value the agent passes on from a tool: say what the agent does when the value
  differs from what the customer confirmed.

## Checking a spec

Cheapest first; a later check does not repeat an earlier one.

1. **Lint.** Fields exist in the claims table, every scenario cites a rule, ids are unique.
2. **Model checker.** A small model of the policy, every rule tested in every reachable state,
   shortest path per break. A pass means the rules agree with each other given the claims
   table. It says nothing about whether a claim is true, and nothing about the built agent.
3. **LLM finders and judges.** Only for what a program cannot check: wording, tone, when to ask.

Order of change: the eval harness for the new format first, then the format switch, then a new
baseline.

## What the repo keeps

A file or folder stays only while it is needed. It is not needed when all five hold:

1. Nothing in the repo reads it.
2. It is not a decision of the owner.
3. It is not data a person labelled.
4. It is not client data.
5. It is not knowledge brought in from outside, such as docs, papers or book notes.

- The owner approves every deletion.
- An agent proposes and does not delete. A proposal states the result of each of the
  five tests and a recommendation.
- Exception: the manager deletes the leftover branches of a merged task by itself, and
  lists them in its run report.

## Testing the built agent

- BDD tests gate, agent eval measures. Same scenarios, same step definitions.
- Lane 1, every commit, no model calls: scripted reference agent and its broken variants against
  the fake system, proving the rig. Lane 2, at slice done / merge / nightly: real agent, LLM
  user, 5 trials per data variant; blocks on zero Forbidden events, pass-rate CI lower bound
  ≥ 0.80 (recalibrate after the first full run), and no significant drop vs the last green run.
- Capability vs regression is the scenario lifecycle (`@active` → full suite), a separate axis
  from gate vs measure.

## Examples

- Café reservation agent: the regression fixture; closed.
- Harbor Goods order-support agent: the from-scratch example; its pre-verification spec is the
  frozen input for agent-spec trials.
