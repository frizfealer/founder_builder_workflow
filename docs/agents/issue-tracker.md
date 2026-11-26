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
- **Title and what to build:** the title goes in `title`; "what to build" goes in `item`, one
  sentence of the behaviour the ticket makes work.
- **Summary:** it carries the five-part `summary` (what, outcome, scope, risk, cost) to the
  standard of task-fields.md: `what` a list of 1 to 6 plain sentences, and `risk` starting
  `Low.`, `Medium.` or `High.`.
- **Runs as:** `runs_as` is `build`.
- **Notes:** `notes` name the architecture notes the tickets were cut from, and say the builder
  follows them and the coding-principles skill.
- **Every other field** that task-fields.md lists as required is present, with a value that
  `python3 .claude/skills/manage/scripts/tasks.py lint` accepts: `added` is today's date,
  `finished` is `""`, `tokens` is `null`, and `tags` are 1 to 3 lines of `tasks/tags.txt`.
  Fields the owner sets (`priority`, `verified_by`, `may_edit`) are drafts until he sets Ready.

Every ticket passes `tasks.py lint`. A task may name another folder for a draft set of tickets
(task 93 wrote its slices to `docs/cafe-slices/`); the files there are the same, named
`<id>.json` as their task files would be.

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
