# Issue tracker: the task list

Tickets for this repo are task files in `tasks/`. This is the "Other" tracker of
`/setup-matt-pocock-skills`: there is no GitHub tracker and no `.scratch/` folder. The fields
and their rules are in `.claude/skills/manage/references/task-fields.md`; read it before you
write a ticket.

## One ticket

- **File:** one ticket is one file, `tasks/<id>.json`, the id zero-padded to 3
  (`tasks/118.json`). The id is one more than the highest id in `tasks/`; a set of tickets takes
  consecutive ids, blockers first.
- **Status:** `Proposed`. Only the owner sets `Ready`, so never write `Ready`, and apply no
  `ready-for-agent` label: Proposed is this repo's word for a ticket waiting for the owner.
- **Blocked by:** the tickets that block it go in `depends_on`, each as a hard dependency,
  `{"id": <id>, "soft": false}`. A ticket with no blockers has `[]`.
- **Acceptance criteria:** go in `done_means` as numbered lines, `(1) ... (2) ...`, each an
  end state a script or a reviewer can check.
  No line asks for `tasks.py lint` or for a folder's `verify.txt` commands in general:
  `checks.py verify` runs both for every task.
- **Title and what to build:** the title goes in `title`; "what to build" goes in `item`, one
  sentence of the behaviour the ticket makes work.
- **Summary:** it carries the six-part `summary` (why, what, outcome, scope, risk, cost) to the
  standard of task-fields.md: `why` one to three plain sentences for the owner on the problem the
  ticket solves, how it was found (the spec, the architecture notes or the run that showed it),
  what happens if the task is not done, and whether the problem was observed or is only a risk;
  `what` a list of 1 to 6 plain sentences; and `risk` starting `Low.`, `Medium.` or `High.`.
- **Runs as:** `runs_as` is `build`, or `you` for a step only the owner can do (rule 7). A ticket that
  redeploys a product's existing service is `build` too, and names the product's folder in `deploys`,
  which sends it to the deploy builder.
- **Notes:** `notes` name the architecture notes the tickets were cut from, and say the builder
  follows them and the coding-principles skill.
- **Every other field** that task-fields.md lists as required is present, with a value that
  `python3 .claude/skills/manage/scripts/tasks.py lint` accepts: `added` is today's date,
  `finished` is `""`, `tokens` is `null`, and `tags` are 1 to 3 lines of `tasks/tags.txt`.
  Fields the owner sets (`priority`, `verified_by`, `may_edit`) are drafts until he sets Ready.

Every ticket passes `tasks.py lint`. A task whose `adds_tasks` is `true` writes its tickets
straight into `tasks/`; when it merges, the manager gives them the next free ids, in their order,
and rewrites the `depends_on` among them to match. So number them from the next free id in your
worktree; the merge settles a clash with ids another branch took meanwhile. A task may name another
folder for a draft set of tickets (task 93 wrote its slices to `docs/cafe-slices/`); the files
there are the same, named `<id>.json` as their task files would be.

## Slicing rules

Learned from the café run (task 93) and the booking-system run (task 126). They hold for every
set of slices, beside to-tickets' own rules.

1. **No slice of test plumbing alone.** A slice that only builds test plumbing (a harness, a
   stand-in, a fixture) delivers no behaviour; fold that work into the first slice that needs it.
   The first café run put such a slice first.
2. **A slice with paid runs carries its cap.** A slice whose gate runs the real agent or an LLM
   judge has, in its `notes`, a cap of 5 US dollars of Claude API calls for the slice, past which
   it stops and parks with what it spent; `outside_needs` is `["claude-api"]`; and its pass line
   asks for 3 passes in 3 runs with the real agent.
3. **Two slices that change the same file are ordered.** The later one names the earlier in
   `depends_on` as a hard dependency, `{"id": <id>, "soft": false}` (task 132 waits on 140 and
   task 148 on 149, since each pair changes the same file), so two builders never change it at
   the same time.
4. **Name each slice that needs new judge cases.** The builder's report that goes with the slices
   lists every slice whose scenarios need judge cases the owner has not approved yet, so he
   approves them in one batch.
5. **A spec change is a spec finding, not a slice.** When a slice would need the spec to change,
   report the change as a spec finding in the builder's report, and write no slice that changes
   the spec.
6. **A question to the owner says where it looked.** Answer a product question from the
   product's spec first, then from its gap rule (for the habit tracker: copy the reference app,
   reference-flows.md). Put a question to the owner only when both are silent, and name the
   places you looked. Of task 234's six questions, one needed him.
7. **A set of slices ends live.** Whatever must be created, paid for or entered as a secret is its own
   ticket with `runs_as` `you`, and so is a product's first deployment. The set ends with the deploy and
   the live check: a redeploy of the existing service and its live check are one ticket for the deploy
   builder, with `runs_as` `build`, `deploys` naming the product's folder (`examples/habit_tracker`), and
   `depends_on` every ticket whose work it puts live and every ticket of the owner's it needs (owner,
   2026-12-19; root `DECISIONS.md`, **A change is done when it is live.**). Sign-in (tasks 224, 225) merged with
   no ticket for its deploy and was not live.
8. **A slice that adds a check may fix what the check finds.** Its done lines say what must not
   change for a user, never which files must not change, and its report names each fix. This
   covers a ticket whose main job is a new check on things already built; within a slice the
   product code and the step code stay separate tickets, so the tests are written by a builder
   who did not write the code. Task 253 forbade any change to the product's screens and parked
   on a one-line fix its own check called for (owner, 2026-12-14).

## Triage labels

Statuses stand for the labels: `needs-triage` is `Proposed`, `needs-info` is `Needs you`,
`ready-for-agent` is `Ready`, which only the owner sets, `ready-for-human` is a task whose
`runs_as` is `you`, and `wontfix` is `Dropped`.

## When a skill says "publish to the issue tracker"

Write the ticket files, blockers first. Step 4 of to-tickets, the quiz, is the owner's reading
of the Proposed tickets: he sets Ready on a ticket, or asks for it to be merged, split or
changed. So publish the breakdown as Proposed tickets without waiting for an answer, and list
the quiz's questions with the breakdown in the report or result note that goes with them.

## When a skill says "fetch the relevant ticket"

Read `tasks/<id>.json`.
