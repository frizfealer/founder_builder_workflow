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

For a product with no agent the stages are: a spec page (vision, use cases, rules, outside systems,
roadmap) → scenarios as sentences → architecture notes → a tracer cut by hand → to-tickets for each
later step of the roadmap that is more than one slice → code → deploy. (Owner, 2026-12-10: the
habit tracker's first slice planned to-tickets and skipped it.)

**A change to a spec names what follows it.** A task that changes a product's spec updates the
scenario tests in the same task. Before it merges, it states two things. (a) Architecture pass
needed: yes or no. Yes only when a driver or a decision changes, and that pass is the owner's.
(b) The build: nothing, shown by a test that the built agent already meets the new spec; one
slice, written as a Proposed task; or several, as one Proposed task that cuts them with
to-tickets, run by the manager. The owner sets each follow-up Ready. (Owner, 2026-11-30, after
task 144 changed the café spec and no task existed to build it.)

**A change is done when it is live.** Each feature change has tasks from the first code to the
live check. The first deployment of a product is the owner's. Whatever must be created, paid for
or entered as a secret is his whenever it comes, and is a task file with `runs_as: you`, never a
note in a chat or in another task. A redeploy of an existing service and its live check are one
task for the deploy builder, after the review. A product whose deploy guide is not yet ready for
the deploy builder, the café today, keeps its redeploys as tasks of the owner's (owner,
2026-12-19). The tasks cut for a roadmap step end with the deploy
and the live check. (Owner, 2026-12-12: sign-in merged in tasks 224 and 225 and was not live,
because no task named its deploy. Owner, 2026-12-19: the rule that every deploy and every step on
his accounts is his was too broad; only what is created, paid for or entered as a secret is.)

**A question to the owner says where it looked.** Whoever cuts tasks (a builder running
to-tickets, or Claude in chat) answers a product question from the spec first, then from the
product's gap rule. A question goes to the owner only when both are silent, and it names the
places it looked. (Owner, 2026-12-12: of task 234's six questions, one needed him.)

**The owner's answer goes on the working branch.** When the owner answers a question about a
page that states his decisions (a product's spec, this file), the answer is
written into that page on the working branch, in a commit of its own, marked with his name and
the date. It is not written on a task's branch. A task that waits on the answer takes it from
the working branch. (Owner, 2026-12-08, after task 215 failed review 215-4: his answers had been
written on its branch into a page its `done_means` said the task does not change.)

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

**A token guess starts from what finished tasks cost.** The guess in a task's cost is the middle
half of the agent tokens of finished tasks of the same kind, read from `tasks/` when the task is
drafted, and it says how many tasks it comes from. It is not guessed from the size of the change:
every task pays for a builder, a review and the verify commands, and often a retry. On 2026-12-10
that gave 320,000 to 850,000 for a task of the usual kind (the 50 finished tasks from 150 on,
median 530,000) and 200,000 to 400,000 for a small change to text; no guess goes lower. A task
that is the first of its kind, or has a line the owner verifies, takes the top of its range.
(Owner, 2026-12-10: of 29 finished tasks with a guess, 16 ended above its top, 8 inside and 5
below, and only 1 of 139 finished tasks cost under 150,000.)

**The owner verifies a line only when it needs him.** A line of a task's `done_means` is verified
by `you` only when it needs his taste (does this look and read right), his accounts or his money,
or a choice about the product. A line a command or a reviewer can check goes to them, with
`verifier_of_line` naming `you` on his lines alone, so a task waits on him for those lines and
no others. (Owner, 2026-12-10: all ten lines of task 217 waited on him, and only line (4), the
live address, needed him.)

**A task is checked against what a builder can do before it is set Ready.** Whoever drafts a
task or advises the owner to set it Ready first reads what a builder started by the manager may
do: its tools (`.claude/skills/manage/agents/builder.md`: files and commands, and no MCP server,
whatever the owner has added to his own session), the rule that it spends no money unless
`outside_needs` names the need, and the protected paths the task's `done_means` would touch. A
thing found that will stop the builder is told to the owner as "this will stop", with the way
round it, before Ready, and is not written into the task as a risk. Work that creates something
on the owner's accounts, spends his money or enters a secret is done in a session of his own, and
the task holds only what a builder can then check; a redeploy of an existing service is not such
work (owner, 2026-12-19; see "A change is done when it is live"). (Owner, 2026-12-10, after task 220: Claude in chat had read both limits, wrote
them into the task as risks, and advised Ready; the run parked before any work.)

**No agent writes to anyone outside without the owner's word.** An agent, whether the manager, a
builder, a reviewer or Claude in a session or chat of the owner's, sends no message to a person or
a company outside this repo unless the owner asked for that message: no feedback or bug report to
a tool's maker, no issue, comment, email, post or form. What it would have sent goes into its
report to the owner, who sends it or not. A call a task needs for its own work, such as a deploy,
a package install or reading a page, is not a message. (Owner, 2026-12-10, after the run that
merged task 220 tried to send Render a report about its create tools; Render's limit refused it.)

**Code changes only inside a task.** Claude in a chat, or in a session outside the manager,
proposes, and may change pages of text: a task file, a page of decisions, notes. It does not change
the code or the tests of a product or a skill. A code change is a task: a builder's, or one that
runs as `you` in a session of the owner's. The rare exception is a change the owner asks for by
name, and its report says which tests were run. (Owner, 2026-12-10, after commit 10b8b71: Claude in
chat removed comments in 13 code files; the tests passed on a cloud copy, but no task recorded the
change and no reviewer read it.)

**A later slice does not change what an earlier scenario promises.** A slice may change how a
scenario reaches its starting state, as sign-in changes "a signed-in user". It changes no sentence
of a scenario an earlier slice made `@active` and no check behind its Then steps. Then steps and the checks
they call are kept in a folder the manager's protected list marks `append-only`, so a task adds its own and changes none; only the owner changes an earlier one. (Owner, 2026-12-10, at the sign-in slice, the first to touch earlier
scenarios.)

## What enforces each rule

A rule that only its text enforces depends on an agent remembering it. When such a rule has been
broken twice, it gets a check that fails on the past case, and its row here changes. (Owner,
2026-12-10, after the review of the habit tracker's first slice.)

| Rule | Broken | Enforced by |
|---|---|---|
| The owner's answer goes on the working branch | once (task 215) | `checks.py protected`, for a product's spec: `examples/*/spec.md` is a protected path (task 231); text only for this file's other pages |
| A token guess starts from what finished tasks cost | 16 of 29 tasks | `tasks.py lint`: a new task needs `token_guess`, low at least 200,000; `tasks.py guess <tag>` computes it (task 229) |
| The owner verifies a line only when it needs him | once (task 217) | lint checks the field's form, not the choice |
| A task is checked against what a builder can do before Ready | 3 times (tasks 189, 217, 220) | `tasks.py lint` on a Ready task, proved on tasks 220 and 189; no rule catches 217's case without a false alarm, which stays with the text (task 229) |
| No agent writes to anyone outside | once (task 220's run) | text only |
| A later slice does not change what an earlier scenario promises | never | the manager's protected list (`append-only` on the folder of Then steps), from task 225 on; task 221 (mutation) after slice 1 of build step 3 (owner, 2026-12-12) |
| A change is done when it is live | once (sign-in, tasks 224 and 225) | text: slicing rule 7 of `docs/agents/issue-tracker.md`, which a test holds in place; nothing checks a set of slices against it |
| A question to the owner says where it looked | once (task 234) | text: slicing rule 6 of `docs/agents/issue-tracker.md`, which a test holds in place; the reviewer opens the places a question names |
| Code changes only inside a task | once (commit 10b8b71) | text only; the habit tracker's GitHub Actions run tests every push and shows a breach, and does not block it (task 227) |

## The interview

Facts are the agent's job; decisions are the owner's. Every question carries a recommended
answer that "yes" accepts.

- First question: which systems the agent will call, who owns each, and where their docs are.
  With docs, the agent checks each claim about that system itself. Without, it compares with
  common platforms of that kind and puts each difference to the owner as a decision.
- A policy choice is not judged by how unusual it is. The owner is shown what it leads to.
  Where it differs from common practice in a way that changes an outcome, the owner is also
  told how common systems do it, in one line, without a verdict.
- During a /manage run the advisor reads the owner's decisions added since the last run. Where
  one differs from common practice so far that the owner should weigh it now, because work
  built on it would likely have to be redone, the advisor says in one line in the run report how
  products of that kind usually do it and what would have to be redone, without a verdict. It
  is trusted to judge which differences are that significant; no count limits its lines.
  Builders and reviewers add no such line.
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

### What a product's tests run against

- A system the product owns, and that can run locally, is tested for real. The agent's scenario
  tests run against it, and the failures a scenario needs are forced by switches on it.
- A system that belongs to someone else, or cannot run locally, is replaced by a stand-in at
  the boundary. A few integration checks cover the real chain.
- A stand-in forces answers. It does not re-implement the other system's logic.
- In a product built from the ground up, the systems the agent needs are part of the product.
  A stand-in may lead the real system by one slice, and no more.
- For a system the product owns, lane 1 runs against that system itself, on a store of its own
  that starts empty and is thrown away after the test. Its switches only force a failure, such
  as a call that gets no answer or a hold that has expired. They never replace the system's own
  logic. "The fake system" of lane 1 is the stand-in for a system that is someone else's.
- Only the store is new for each test. What does not change during a run, such as a build, an
  install or a downloaded browser, is made once per run (owner, 2026-12-13).

## Examples

- Café reservation agent: the active build; its agent slices and its booking system are being
  built.
- Harbor Goods order-support agent: the from-scratch example; its pre-verification spec is the
  frozen input for agent-spec trials.
