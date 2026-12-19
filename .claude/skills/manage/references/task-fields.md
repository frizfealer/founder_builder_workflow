# Task fields

One JSON object per file, `tasks/<id>.json`, id zero-padded to 3 (`tasks/020.json`).
`scripts/tasks.py lint` checks every rule below that a script can check.

| Field | Values | Who sets it |
| --- | --- | --- |
| `id` | positive integer, equal to the file name | Owner; the manager for a Proposed task (one more than the highest id) |
| `title`, `item`, `motivation`, `notes`, `source_chat` | text | Owner |
| `added` | `YYYY-MM-DD` | Owner, or the manager for a Proposed task |
| `finished` | `YYYY-MM-DD` when Done or Dropped, else `""` | Manager |
| `status` | Proposed, Backlog, Ready, In progress, Needs you, Done, Dropped | Owner sets Ready. Manager sets In progress, Needs you, Done, and creates Proposed |
| `done_means` | the observable end state | Owner; manager may draft |
| `verified_by` | list of `script`, `metrics`, `reviewer`, `advisor`, `you`. Never the agent that built the task. Each verifies every line of `done_means` that `verifier_of_line` leaves out. `tasks.py lint` rejects `advisor` and `you` together while a line is left out, since that line would be both theirs and the advisor never rules on the owner's line | Owner; manager may draft |
| `verifier_of_line` | optional; object from the number of a `done_means` line, written `(n)` where the line starts, to one verifier from the list above: `{"3": "advisor"}`. That line is verified by that verifier alone; a line not in the object by every verifier in `verified_by`. `tasks.py lint` rejects a key not written `(n)` in `done_means` and a value that is not a verifier | Owner; manager may draft |
| `may_edit` | protected paths this task may change; a trailing `/` names a folder. Empty for most | Owner; manager may draft |
| `may_delete` | optional; list of paths this task may delete or rename, matched like `may_edit`. `checks.py protected` fails a branch that deletes or renames a file the working branch held when the branch left it and this does not name; a file the branch added itself needs no entry. `tasks.py lint` rejects anything but a list of paths | Owner; manager may draft |
| `adds_tasks` | optional; `true` or `false`, false when absent. `true` makes the task a slicing task: its builder cuts a build into slices with to-tickets, and its branch may add several Proposed tasks, which together pass `tasks.py lint` and need no `outside_problems` (`checks.py protected`); at the merge `checks.py new-tasks` gives them the next free ids on the working branch and rewrites the `depends_on` among them. Without it a branch adds at most one Proposed task. `tasks.py lint` rejects a value that is not `true` or `false` | Owner; manager may draft |
| `deploys` | optional; the folder of one product, written `examples/<name>`, whose existing service the task redeploys. It makes the task a deploy task: `checks.py builder` gives it to the deploy builder (`agents/deployer.md`) once every task it depends on, softly too, is Done, and that builder does the push, the deploy and the live check in this one task. The task runs as `build`. Without the field an ordinary builder takes the task, whatever its tags or notes say, and that one cannot deploy. A first deployment, and anything to create, pay for or enter as a secret, is a task that runs as `you` instead. `tasks.py lint` rejects a value of any other form, and one on a task that does not run as `build` | Owner; manager may draft |
| `runs_as` | `build`, `iterate`, `measurement`, `you` | Owner; manager may draft |
| `priority` | `high`, `medium`, `low` | Owner |
| `tags` | list of 1 to 3 tags, each a line of `tasks/tags.txt` | Owner; the manager or builder for a Proposed task |
| `depends_on` | list of `{"id": <int>, "soft": <bool>}`; hard unless `soft` is true | Owner; manager may draft |
| `tokens` | `null`, or `{"agents": <int>, "main_session": "not recorded"}` | Manager |
| `draft_note` | text, optional | Whoever drafted the fields |
| `summary` | optional; `{"why", "what", "outcome", "scope", "risk", "cost"}`: `what` a list of 1 to 6 non-empty texts, the other four each non-empty text, `why` non-empty text, what the owner reads to say Ready, change or drop. The standard of each part is below the table. `tasks.py lint` rejects a summary that lacks one of the other four parts or holds an empty one, and a Proposed or Ready task with an id above 71 that has none; a task up to 71 passes with or without one. It rejects a `what` that is not a list, is empty, holds more than 6 entries or holds an entry that is not non-empty text, and a Proposed or Ready task with an id above 73 whose summary has no `what`; a task up to 73 passes with or without one. It rejects a Proposed or Ready task with an id above 99 whose summary `risk` starts with none of `Low.`, `Medium.` and `High.`; a task up to 99 passes with or without one. It rejects a `why` that is not non-empty text, and a Proposed or Ready task with an id above 202 whose summary has no `why`; a task up to 202 passes with or without one | Whoever drafts the task: the owner, the manager or the builder for a Proposed task |
| `token_guess` | optional; `{"low": <int>, "high": <int>}`, the agent tokens the task is guessed to cost: the range the summary's cost states, made as **Cost** below says, in the field lint reads. `tasks.py lint` rejects any other shape and a low above its high; for a Proposed or Ready task, a low under the floor, `TOKEN_GUESS_FLOOR` in `scripts/tasks.py`; and a Proposed or Ready task that runs as build, iterate or measurement, was added after 2026-12-10, and has none. A task added up to 2026-12-10, the day task 229 merged, passes with or without it | Whoever drafts the task: the owner, the manager or the builder for a Proposed task |
| `needs_you` | optional; `{"question", "recommendation", "leaves_open", "if_vetoed"}`, each non-empty text, required when status is Needs you. `leaves_open` is what the recommended answer leaves open, or `nothing`, to the standard of `Leaves open:` in step 9 of `commands/manage.md`. `tasks.py lint` rejects a `needs_you` without it, but for tasks 106 and 110, which a run that started before task 111 merged could park in the form before it | Manager |
| `decided_for_you` | optional; list of `{"chosen", "rejected", "why", "would_change"}`, each text; `why` is one sentence, the reason for the choice. The manager writes `why` in every new entry; an entry written before task 68 has none, so `tasks.py lint` accepts an entry without it and rejects a `why` that is not non-empty text | Manager |
| `outside_needs` | optional; list of distinct values from a fixed set, today only `claude-api`. `checks.py needs` runs one check per value before a builder starts; a failure parks the task | Owner; manager may draft |
| `outside_problems` | optional; for a Proposed task, a non-empty list of `{"file", "problem"}`: each file that existed before the branch that adds the task, and the problem in it the task is about. A task branch adds a Proposed task only with it (`checks.py protected`) | Whoever proposes the task, builder or manager |
| `for_retry` | optional; list of findings, each quoted, on files that exist only on the task's branch or on lines it added or changed (`checks.py unmerged`). Written when the task parks, on the working branch only; the retry builder's brief quotes it | Manager |
| `owner_verified` | optional; `YYYY-MM-DD` the owner checked his lines of `verified_by`, or `""`. May be set while the task is Ready or Needs you. While a line is verified by `you` and this is empty, `checks.py owner` parks the task | Owner, or on his instruction; never the manager, never inferred from other text |

A line of `done_means` is the text after `(n)`, where `(n)` starts a line: at the start of the
text or of a text line, or after the `.`, `:`, `;`, `!` or `?` that ends the line before. A
`(n)` inside a line is text, not a line number, and so is one after an abbreviation that never
ends a sentence (`e.g.`, `i.e.`, `cf.`, `vs.`, `viz.`). A `done_means` that numbers no line is one
line, line 1. `advisor` is the `manager-advisor` agent: for each of its lines the manager saves
its reply in `tasks/advice/<id>-<n>.md`, and `checks.py advice` refuses the merge until the
latest reply on each line starts `RULING: HOLDS`; a line `you` verifies too is the owner's and
needs no reply. A line for `you` waits for `owner_verified`.

A line of `done_means` is verified by `you` only when it needs the owner's taste (does this look
and read right), his accounts or his money, or a choice about the product. A line a command or a
reviewer can check goes to them. `verifier_of_line` names `you` on his lines alone, so a task
waits on him for his lines and no others (owner, 2026-12-10; root `DECISIONS.md`, **The owner
verifies a line only when it needs him.**).

`summary` has six parts, shown in this order wherever a summary is shown: why, what, outcome,
scope, risk, cost. Why is one to three sentences; what is a list; the other four are each one or
two sentences (owner, 2026-11-20; why, owner, 2026-12-04):

- **Why:** why the task is needed, in plain words for the owner: the problem, how it was found
  (which task, run or review showed it), and what happens if the task is not done. It says whether
  the problem was observed or is only a risk: a problem seen in a run is said to be seen, and one
  nobody has seen happen is called a risk. The task's `motivation` is written for a builder, in the
  code's words; the why is written for the owner. Example, task 201's:
  The run report of 2026-12-04 showed task 200 by its what, outcome, scope, risk and cost, and the
  owner could not tell from them why the task existed. Seen, not only feared: without a why he
  decides Ready, change or drop blind, or has to ask.

  A Proposed or Ready task with an id above 202 needs it; a task up to 202, written before task
  201 merged, passes with or without it. The id marks a task as later, not its `added` date: the
  manager gives each task its id, one above the highest, and 202 was the highest when task 201
  merged.
- **What:** the changes the task makes, one plain sentence each, 1 to 6 of them, in the order a
  reader would follow (task 73). It holds the same standard as scope: words the owner already
  knows, no file name or field name unless the same sentence explains it. It says what is done,
  not how it is checked; a sentence that restates a pass line's test is badly written. Example,
  task 72's list:
  - Each skill gets a short list of the commands that must pass for any change to it.
  - A script runs those lists, and the builder's own check, before any reviewer.
  - The reviewer is given the results, the existing tests the task changed, and on a retry the
    earlier review's problems.

  A Proposed or Ready task with an id above 73 needs it; a task up to 73 passes with or without
  it.
- **Outcome:** what is true when the task is done.
- **Scope:** what it changes and what it leaves alone, in words the owner already knows, with no
  file name or field name unless the same sentence explains it; a scope line that needs
  explaining is badly written.
- **Risk:** starts with its level, `Low.`, `Medium.` or `High.`, then the worst outcome if it goes
  wrong, and what guards against it. The three meanings are the owner's (2026-11-22):
  - `Low.` A check would catch the worst case, or reverting one merge undoes it; nothing the owner
    decided or measured changes.
  - `Medium.` It changes how a skill or the manager decides, or a product rule; a wrong result
    could pass review unnoticed, and reverting one merge still undoes it.
  - `High.` It changes a protected measuring file, a baseline or the owner's recorded answers,
    spends money with no cap or above a cap the owner set, or cannot be undone by reverting one
    merge. Spending under a cap the owner set is stated in cost, not here (owner, 2026-11-27).

  When more than one meaning holds, the level is the highest of them. That rule is the
  manager's (task 99), and the owner may change it.

  A Proposed or Ready task with an id above 99 needs the level; a task up to 99 passes with or
  without it.
- **Cost:** builder runs, and a guess of agent tokens. The guess is the middle half (first to
  third quartile) of the `tokens.agents` of finished tasks of the same kind, read from `tasks/`
  when the task is drafted, and it says how many tasks it comes from. It comes from what those
  tasks cost, not from the size of the change: every task pays for a builder, a review and the
  verify commands, and often a retry. `python3 scripts/tasks.py guess <tag>` reads it from the
  record: of the tasks from id 150 on that are Done, ran as build, iterate or measurement,
  have `tokens` and carry the tag, it prints how many they are, their middle half and their
  median, and the `token_guess` they give, its low raised to the floor when the middle half
  starts under it. A task that is the first of its kind, or has a line verified by `you`, takes
  the top of its range. The sentence in cost is for the owner; the same range goes in
  `token_guess`, which lint reads. The numbers of 2026-12-10 are in the paragraph **A token guess
  starts from what finished tasks cost.** of root `DECISIONS.md`, with the floor no guess goes
  below (owner, 2026-12-10); the scripts hold that floor in one place, `TOKEN_GUESS_FLOOR` in
  `scripts/tasks.py`.

A Ready task must have `done_means`, `verified_by`, `runs_as` and `priority`. A draft counts
only when the owner sets the task to Ready; after that the manager changes none of the owner's
fields.

**The Ready check.** `tasks.py lint` also checks every Ready task that does not run as `you`
against what a builder started by the manager can do (`agents/builder.md`), from the task's text,
so a Ready task a builder cannot do fails the lint the manager runs at its start. It fails a task
whose `done_means` names an MCP server, since a builder has none (task 220), and one whose title,
item or notes have the task run, start, invoke or use to-tickets, or cut a build into slices, while
`adds_tasks` is not true, since `checks.py protected` would refuse its slices (task 189); each
message says what to change in the task. A mention of an MCP server forbids one and passes when a
negation opens its clause, as "No slice has a builder use an MCP server" (task 226), or stands at
most three words before it, as "does not use an MCP server"; so does a deploy task, whose builder
holds six tools of Render's server; a clause ends at a comma, colon,
semicolon, full stop, numbered line, or a word such as until or when that opens another clause. A
task that runs as `you` is done in the owner's own session, and the check leaves it. Each
rule is fixed by a past case and passes the tasks built without trouble: `tests/test_ready_check.py`
replays both on the task files as they stood when set Ready. The check catches only those shapes
of text; whoever drafts a task or advises Ready still reads it against what a builder can do
(root `DECISIONS.md`, **A task is checked against what a builder can do before it is set
Ready.**).

**The commands a done line names.** A line that wants the checks to pass says "the commands
`checks.py verify` runs for the task's branch pass", or names one folder's list or one command.
`tasks.py lint` rejects a Proposed, Backlog or Ready task whose `done_means` holds one of two
wordings, compared without backticks, in any case and with each run of spaces as one space:

- "the commands of each skill's, eval folder's and product folder's verify.txt"
- "every command of every verify.txt"

An agent that reads one runs the lists of folders the task does not touch (13 commands in task 261,
about 16 minutes), while `checks.py verify` picks the lists from the diff. Lint passes every other
line; a wording joins the two only after a run shows it did harm (owner, 2026-12-16).

`tokens.agents` is the sum of what Claude Code reports for each agent run on the task, a builder's
helpers included as its report gives them (`subagent_tokens` in the Agent result, or `total_tokens`
in a background agent's notice). During
a run the manager counts each one on its task with `checks.py tokens`, and adds the run's count to
the field when the task merges or parks. The main session's own use is not available yet
(task 30); write `"not recorded"` until it is.
