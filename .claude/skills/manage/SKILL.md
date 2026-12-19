---
name: manage
description: Run the repo's task list unattended. Takes up to N independent Ready tasks at once, builds or iterates each on its own branch in its own worktree, has another agent verify it, and merges them into the working branch one at a time, parking what needs the owner.
argument-hint: "[--dry-run]"
disable-model-invocation: true
---

# manage

The owner commits to tasks by setting them Ready; the manager takes up to N of them at a time,
independent of each other, builds them side by side, and runs them without asking what is next.
It never interrupts the owner during a run. What needs him is *parked*: the task is set to
"Needs you" with the question in its file, and the manager goes on to another task. He reads one
report at his review.

While a run is active, your own commit on the working branch, or your edit to a tracked file in
the main folder, ends that run at the next `checks.py main-folder`: the manager dispatches,
merges and parks nothing more. Nothing is lost: every task branch and worktree stays, and the
next run reports them. To work meanwhile, use a worktree of your own on another branch, outside
`build/worktrees/` (`git worktree add ../my-work -b my-work`), or another clone; a run leaves both
alone.

## Terms

- **Task:** one file `tasks/<id>.json` (id zero-padded to 3). Field meanings and who sets each:
  `references/task-fields.md`.
- **Working branch:** `re-create-from-scratch`. Each task gets its own branch, cut from it.
- **Protected path:** a pattern in `protected-paths.txt`. A task may change it only when the
  task's `may_edit` names it; history paths are append-only whatever `may_edit` says.
- **Review tag:** `review/<date>`, set by the owner on the working branch after each review
  (`git tag review/2026-11-20 re-create-from-scratch`; add `-2` for a second review that day).
- **Kept tag:** `kept/<branch with / as ->` (`kept/task-056`), set by the manager on a deleted task
  branch's last commit when the working branch cannot reach it, so git keeps the commit. It never
  matches `review/*`, so the task limit does not read it.
- **Task merge:** a merge commit on the working branch whose subject starts `Merge task <id>:`.
- **Main folder:** the repo's own folder. It stays on the working branch for the whole run.
- **Worktree:** a task's own git worktree, `build/worktrees/<branch>` with each `/` as `-`
  (`build/worktrees/task-058`), on its task branch. `build/` is git-ignored, so the main folder
  shows no change, and the folder is inside the project, so agents need no extra permission.
- **Deploy task:** a task whose field `deploys` names a product: it puts the working branch live on the
  service that product already has, and checks it there. The deploy builder takes it.
- **Batch:** the tasks a run takes together, at most `tasks_at_once` in `limits.json` (the owner
  sets it; 1 gives one task at a time).

## Rules

1. Only the owner sets Ready. Once a task is Ready its `done_means`, `verified_by`,
   `verifier_of_line`, `may_edit`, `deploys`, `may_delete`, `adds_tasks`, `runs_as`, `priority`,
   `depends_on` and `tags` are his; the manager drafts them only before then.
2. An agent creates a task in one case only: a problem that existed before the task's branch and
   lies outside its change. Such a task is Proposed, and its `outside_problems` names each
   earlier file and the problem in it. A task run adds at most one, the builder's and the
   manager's together; `checks.py protected` fails a branch that adds one without
   `outside_problems` naming a file that existed when the branch left, or adds two. The one other
   case is a slicing task, whose owner's field `adds_tasks` is true: its builder cuts a build
   into slices with to-tickets, and its branch may add several Proposed tasks, each passing
   `tasks.py lint`; the slices do not count toward the run's one task for earlier problems,
   which stays a task of its own beside them and never goes into a slice; at the merge `checks.py new-tasks` gives them the next free ids. A problem in
   lines the task's own branch added or changed is the task's to fix (rule 3), in its fix pass
   or, when it parks, through its `for_retry`, and never becomes a task. A line the branch did
   not change that is wrong only because of this task's change is this task's own problem too;
   it goes to the fix pass and never to a Proposed task. A problem counts as earlier only when it
   was a problem before the branch. A builder that needs a
   protected path its task may not edit does not propose a task either: the task parks
   (`permission`) with that path in the question. A rule of this skill that is broken with no script
   to check it is an earlier problem too, and the manager proposes a task to build that check.
3. The builder never verifies its own work. The reviewer gets a fresh context, read-only tools,
   and a brief written from the task file, the diff and the output of `checks.py verify`, which
   runs the cheap checks before it, not from the builder's report. It
   labels each problem blocking, minor or pre-existing; `agents/reviewer.md` defines the
   labels. The manager runs the commands the reviewer names and never edits one: when one fails,
   a fresh reviewer is asked once whether the command or the work is at fault, and a corrected
   command it gives runs once in its place, while a failed command of a skill's, eval folder's or
   product folder's `verify.txt` is the work's (step 5 of `commands/manage.md`). Only a blocking
   problem fails the review. A fail gets one fresh retry, whose builder fixes the blocking problems
   and changes nothing else.
   If the retry fails too, the park that follows consults the advisor (rule 7, job b), and one
   `RULING: NO PARK` from it per task run can send one more fresh builder briefed with its reply.
   Fix it here: the minor problems on lines the task's own branch added or changed
   (`checks.py unmerged`) are fixed before the merge, in one fix pass. Its builder gets only
   that list, and its re-check looks only at those fixes. A blocking problem stays the only
   reason a review fails, and whatever is still open after the one pass stays in the review
   file and creates no task. A branch that adds or changes comment lines in code files
   (`checks.py comments`) also gets a comment review: a second, fresh reviewer that judges only
   those lines and gives findings, not a verdict. Its findings are minor, always: they join the
   review's minor findings on the one fix pass's list, and none fails a review, causes a retry,
   parks a task or creates a Proposed task. Every reviewer reply is saved verbatim in
   `tasks/reviews/`, in the task's merge commit or, when the task is parked, its park commit.
4. One merge commit per task. The task file shows Done, `finished` and `tokens` in that merge.
5. Inside an iterate task, skill-iterate's `references/escalation.md` applies as well. Outside
   it, this skill's stop list is the only one. `DECISIONS.md` is the direction every brief
   points to; the manager does not restate it.
6. A stop or choice that can be decided mechanically is decided by a script, not by the
   manager reading text. Two cases came from task 49: whether a task's outside needs are met is
   checked before its builder starts (`checks.py needs`), not found after the build; and whether
   a review or builder finding belongs to the task itself is decided from the file and lines it
   names (`checks.py unmerged`): a finding on a file only the branch has, or on lines the branch
   added or changed since it left the working branch, is the task's own, for its fix pass or its
   `for_retry`, and not for a Proposed task. Whether the owner has done
   his check is a field the owner sets, `owner_verified`, read by `checks.py owner`; the manager
   never sets it and never infers it from other text. Whether a task's leftover branch may be
   deleted is decided by `checks.py superseded`, not by git's `-d`, which refuses an earlier
   attempt whose work the retry copied as a new commit (tasks 28, 36 and 49).
7. The advisor (`agents/advisor.md`) gets a fresh context and read-only tools, like the reviewer,
   and has six jobs: (a) verify the `done_means` lines assigned to it, given only the paths the
   line names (its Read tool can open any file in the repo, so only the brief keeps a blind check
   blind; no tool enforces it); for a line that compares labels with verdicts it must not see, it
   gives the labels, and the manager writes them to a labels file and runs the comparison command
   the line names; (b) before a park, say whether the task can go on without the owner,
   and how, ruling `RULING: PARK` or `RULING: NO PARK`; (c) when a builder's decision changes
   what a line proves, say whether the line still
   proves what it was written to prove, asked only once `checks.py verify` has passed on the
   builder's work, so no ruling is spent on work whose commands fail; (d) after a merge, review the manager's draft of the
   fields of a Proposed task that hard-depends on the merged one and has an empty `done_means`:
   it rules HOLDS or FAILS on whether each pass line can be checked and traces back to a finding
   or a result, whether every instruction in the draft's notes has a line that fails if the
   instruction is ignored, whether a rename or removal has a line saying the old thing is
   left nowhere, and whether the summary agrees with the pass lines; a line that leaves a choice
   to the owner fails only when a reason of What needs the owner holds for the choice; and it
   lists anything in the draft that is new scope, which it names and
   does not add. The advisor writes no field; the task stays Proposed; (e) before the run report is
   written, rule on each item the manager would put under Needs you: `REACHES HIM`, `SETTLE` with
   the option the manager takes, or `TASK`, a Proposed task the manager drafts when rule 2 allows;
   (f) at the start of a run, read the lines added since the last run report to the pages that
   state the owner's decisions (`checks.py decisions`) and, for each decision that differs from how
   products of that kind are usually built so far that work built on it would likely have to be
   redone, give one line on how they usually do it and what would be redone, with no verdict and no
   count limit; its lines go in a section of their own in the run report, never under Needs you,
   park nothing and block nothing, and a run with no added line dispatches none.
   What it never decides is decided by a script, `checks.py consult`: the always-park cases
   below. Every advisor reply is saved verbatim in `tasks/advice/<id>-<n>.md` and its ruling is logged under
   `decided_for_you` with why and what would change it; job (e)'s reply is saved verbatim in
   `tasks/advice/run-<date>-<time>.md` and job (f)'s in `tasks/advice/run-<date>-<time>-decisions.md`,
   both committed with the run report.
8. Tasks run side by side only when `tasks.py batch` finds them independent: no hard dependency
   between them in either direction, no protected path named in both `may_edit`, and at most
   one iterate task per skill (another task may run beside an iterate task). Tags are not part
   of the test. A task whose `may_edit` names a path in a skill's folder or its eval folder waits
   while an iterate task on that skill is Ready, In progress, or Needs you with its result branch
   kept, since its merge would make that result stale; a chain of hard dependencies between the
   two orders them instead, and the iterate task itself never waits for this. Of a skill's
   folder, only what its trials read counts, here and in `checks.py stale`: an iterate result is
   measured on its eval's folder and, of the skill that eval's `grading.json` names, the paths its
   `reads.txt` lists, or the whole skill folder when it lists none; so a result of
   `eval/manage-reviewer/` watches `agents/reviewer.md`, and a task on the rest of the manager
   does not wait for it. Each task's builder and verifiers work only in its worktree, on its
   branch. Only the manager commits in the main folder, and only on the working branch;
   `checks.py main-folder` checks that after every agent that can write returns. Merges stay
   one at a time.
   Before each merge after the first of a run, `checks.py try-merge` runs the task's checks on
   its branch merged with the updated working branch, unless that branch changed only files under
   `tasks/` since the task's branch was cut; a conflict or a failing check sends the
   task back to its builder once, on a branch cut from the updated working branch, and a second
   failure parks it. An iterate result parks when a task that merged meanwhile changed what it
   was measured on (`checks.py stale`), since it was measured on an older version. An iterate
   task with a result branch an earlier run kept runs `checks.py stale` on that branch before any
   other work on it, and parks at once when it fails. Claude Code's Agent
   `cwd` parameter and `isolation: "worktree"` do not keep a subagent's Bash in a folder. On
   2026-11-17 (`tasks/advice/061-1.md`), with `cwd` the builders' Bash ran in the main folder;
   with `isolation: worktree` the builders worked in their own worktree, and their Bash still
   wrote to the main folder when told to. So the manager makes each worktree itself, and the
   brief and `checks.py main-folder` keep the builder in it.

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
  task to Ready; or need anything else from the never list. He allows or refuses. Its conditions
  are about going on: a change outside the task's scope that a review finds on the branch is a
  review finding like any other, not `permission`. On a task it shows as: the protected-path check
  fails; a blocking problem can be fixed only in a protected path the task's `may_edit` does not
  name (park at once, with no retry, and name that path in the recommendation); or the builder
  stops because `done_means` needs such a path. A builder spends money
  (`claude -p`, `ant`, a paid API call) only when its task's `outside_needs` names the need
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
manager drafts carries a `summary` in six parts, why, what, outcome, scope, risk and cost
(`references/task-fields.md`), and the run report shows a Proposed task by that summary, why
first, not by its pass lines. The why tells him the problem, how it was found, what happens if the
task is not done, and whether the problem was observed or is only a risk. Every other item
reaches him as a yes-or-no question in the five parts of step 9 of `commands/manage.md`, and only after a second reader agreed: before the report
is written, the advisor rules on each item the manager would put to him (rule 7, job e).
Every question put to him, a park's `needs_you` and an item under Needs you alike, says after its
recommended answer what that answer leaves open (`leaves_open`, `Leaves open:`): what it removes,
changes or commits him to, with the follow-up question that raises and its own recommended answer,
or `nothing`.

The run report's lines under `### Fallback row` (step 9 of `commands/manage.md`) are a report, never
a question for the owner: each gives, for a product spec a merged task changed, the number of chart
states in which the spec's fallback row is the agent's only step, before and after the run, and the
states the run added. A case no row matches falls to the fallback row with no question to him
(owner, 2026-12-02), and no count puts an item under Needs you until he sets a threshold for one.

## Park, never ask

Park the task when a reason of What needs the owner holds for it, and name that reason. Before
every park the manager runs `checks.py consult <id> <reason> [<branch>]`: for a reason marked
*always* it exits 1 and the task parks without the advisor; for the other two it exits 0 and the
advisor (job b) is consulted first. The script also checks for itself each always-park condition
of the list that the repo shows, and when one holds the task always parks under that condition's
reason, whatever reason was given, and the script's output names the cause. Money, accounts,
owner's fields, Ready and the never list have no state to read, so for them the reason alone
decides. The advisor cannot override a check: after `RULING: NO PARK` on a `failed` park the
check that failed runs again before any merge, and the merge hook still refuses a merge whose
checks fail.

A parked task's `needs_you` holds the question, which starts with the specific cause (the
script's output or the name of the check that failed), a recommended answer the owner can veto,
what that answer leaves open, and what changes if he vetoes.

## Never

Push, except the deploy builder's one push of the working branch, which the hook decides (`git push`,
under What the scripts enforce). Call a tool of Render's, except as the deploy builder. Delete a
branch, except with `git branch -D` a branch of the merged task that `checks.py
superseded` has just confirmed (step 7 of `commands/manage.md`). Run `git clean`. Delete or
rename a file the working branch held when the task's branch left it, unless the task's
`may_delete` names it. Delete anything outside the task's own branch. Change a protected path the
task's `may_edit` does not name. Set a task to Ready, or change the owner's fields on a Ready
task. Start a task whose hard dependency is not Done. Let the builder verify its own work.
Switch the main folder to another branch during a run. Remove a worktree with `--force`, or one
outside `build/worktrees/`.

## What the scripts enforce

All from the repo root, all with `python3`:

- `scripts/tasks.py lint | list | next`: field validity, and no Proposed, Backlog or Ready task
  whose `done_means` holds one of the two wordings `references/task-fields.md` lists (**The commands
  a done line names.**); the task to take (Ready, every hard dependency Done, and for a
  deploy task every soft one too; then priority, then most open dependents, then lowest id).
- `scripts/tasks.py batch [<n>]`: the batch, in `next`'s order: a task joins when it is
  independent (rule 8) of every task already taken, up to `n`, which defaults to `tasks_at_once`
  in `limits.json`. An iterate task's skill is the one folder of `.claude/skills/` its title or
  item names as a whole name; one that names none, or two, counts as iterating every skill. For
  the wait, a folder of `eval/` counts as well, so `eval/manage-reviewer` names that eval. Its
  result branch is kept when a branch `iterate/<skill>/<set>` of that skill exists that the
  working branch has not merged; any such branch counts, an older attempt's too, so a Needs-you
  iterate task with no branch of its own still holds tasks on its skill while one is left. It
  also takes no more tasks than the task merges left under the task limit: `task_merges_per_review`
  in `limits.json` minus the task merges since the latest review tag, so nothing is built that
  cannot merge. Its `why:` line names each takeable task left out and the reason.
- `scripts/checks.py protected <id> <branch>`: the branch's changes since it left the working
  branch, against `protected-paths.txt` and the working branch's copy of the task's `may_edit`.
  In `tasks/`, a task branch may change only `status`, `finished`, `tokens`, `needs_you` and
  `decided_for_you` of its own task file, read against that file's copy at the fork point, so a
  field the owner set on the working branch since then is not the branch's change; it cannot set
  `owner_verified` or `for_retry`. It may add one Proposed task, whose `outside_problems` names,
  for each problem, a file that existed when the branch left and the problem (rule 2); when the
  working branch's copy of the task's `adds_tasks` is true, any number of Proposed tasks, which
  together pass `tasks.py lint` against the working branch's tags and tasks. The whole
  skill folder and
  its five links in `.claude/` are protected, and so is each skill's, eval folder's and product
  folder's `verify.txt` and `reads.txt`, and so are `tasks/reviews/` and `tasks/advice/`:
  only the manager writes there, on the working branch. It also fails each file the branch
  deletes or renames that existed on the working branch at the fork point, unless the working
  branch's copy of the task's `may_delete` names it; it reads git's record of the change, so it
  does not matter which command deleted it. A file the branch added itself may go freely.
- `scripts/checks.py decisions [<since>]`: each line the working branch added since `<since>`, by
  default the newest commit whose subject starts `manage: run report`, to a page that
  `decision-pages.txt` lists, the one list of the pages that state the owner's decisions, read
  from the working branch: as `<path>:<line>: <text>`, a changed line counted as added, a blank
  line left out, and every line of a page new since then, a renamed one included. It is job (f)'s
  input (rule 7). Exit 0 when there is such a line, 1 when there is none, so no advisor runs for
  it, 2 when it cannot run: `<since>` names no commit, the working branch has no run report
  commit, or it holds no `decision-pages.txt`. A line a task merges during a run comes after that
  run's start and before its report, so no run reads it.
- `scripts/checks.py superseded <branch>`: exits 0 when the branch is superseded, so the manager
  may delete it with `git branch -D`: its name is `task/<id>` or `task/<id>-<n>`; task `<id>` is
  Done on the working branch and its task merge is on it; and no worktree, the main folder
  included, has it checked out. It prints the branch's last commit id, which restores it with
  `git branch <name> <id>` while git still holds the commit, and says which case holds: the
  working branch reaches that commit, so it needs no tag; its kept tag already holds it; or
  neither, and it gives the `git tag kept/<name with / as -> <id>` command the manager runs before
  the deletion. Otherwise it exits 1 with one line
  for the run report: each condition that failed, how many files differ from the working branch
  and how many exist only on the branch, and a recommendation, delete or keep, with its reason.
  Exit 2 when the name is not a branch. A branch of a task that is not Done, or one not named
  for a task, never passes.
- `scripts/checks.py merge-limit`: task merges since the latest review tag, against
  `limits.json`. `tasks.py batch` takes no more tasks than the merges left, and none at the
  limit, so nothing is built that cannot merge; a limit reached at a merge all the same parks the
  task as `your-action`. Both exit 2, cannot count, never 1, when the review tags are missing in
  this clone: it holds none while origin does (or origin cannot be reached to tell), or it is
  shallow and its history stops before them; a count there would start at the clone's cut. The
  line names the fetch: `git fetch origin 'refs/tags/review/*:refs/tags/review/*'`, or `git fetch
  --unshallow origin` for the history. The run then runs that fetch and counts again; a repo with
  no review tag anywhere counts every task merge once origin answers that it holds none, and
  exits 2 while origin cannot be reached.
- `scripts/checks.py review <id>`: the task's highest-numbered reply in
  `tasks/reviews/<id>-<n>.md`, in the working tree during the merge. It refuses the merge when
  no reply is saved or the latest's first line is not `VERDICT: PASS`. A task verified by
  neither `reviewer` nor `script` has no reviewer and passes.
- `scripts/checks.py record-read <reply> <commit>`: writes the commit a saved reply read, as a full
  id, under the reply's `<id>-<n>` in `read.json` beside it, in the working tree. Exit 2, writing
  nothing, when the reply is not a saved `tasks/reviews/<id>-<n>.md` or `tasks/advice/<id>-<n>.md`
  reply (a command recheck's `<id>-recheck-<k>.md` is not, nor a comment review's
  `<id>-comments-<k>.md`), the commit is not one, or the key
  already holds another commit.
- `scripts/checks.py read <id> <branch>`: one line for the task's highest-numbered review reply,
  in the working tree during the merge: its `read.json` entry is missing, or names a commit that is
  not the branch's last commit (both named), or names that commit. It reports and refuses nothing:
  exit 0 in all three cases, 2 when it cannot run (no such branch, no review reply, a `read.json`
  that is not an object of commits).
- `scripts/checks.py miss <id>`: one line per review reply of the task starting `VERDICT: PASS`
  whose recorded commit an advisor reply starting `RULING: FAILS` also read, naming both replies
  and the commit; nothing when there is none, or when one file in `tasks/misses/` already names
  that review reply and one of those advisor replies.
- `scripts/checks.py needs <id>`: runs one check per entry of the task's `outside_needs` and
  exits 1 with a one-line reason at the first that fails. For `claude-api` the check is one
  call with one output token to the smallest model through the ant CLI, with the credentials a
  builder would use; it costs under 0.01 USD and prints no credential.
- `scripts/checks.py builder <id>`: the agent that builds the task, from its file on the working
  branch: `manager-deployer` when it has `deploys`, else `manager-builder`. Exit 1 for a deploy task that
  depends, softly too, on a task not Done, or when `.claude/agents/manager-deployer.md` was not on the
  working branch as the run started; `tasks.py batch` leaves such a task out, so it stays Ready.
- `scripts/checks.py before-deploy <id> <live commit>`: run by the deploy builder before its push, with
  the commit Render reports live. It compares that commit with the working branch's last one, and exits 1
  with the park reason and each cause when:
  - a migration added since (an added file under a `migrations/` folder of the product) does anything but
    create a table, add a column or add an index (`permission`). It judges the part a deploy runs, and
    knows the plain forms of the three, so it also refuses a harmless statement of another kind, an
    `INSERT` into a new table say, and a file that is not `.sql`;
  - a `render.yaml` of the product names an environment variable that the guide, `DEPLOY.md` in the
    product's folder, does not record as entered (`your-action`). The record is the guide's paragraph that
    starts `Entered in Render`, with each name in backticks; a name anywhere else in the guide does not
    count. A variable the Blueprint sets is recorded there too, since a redeploy does not apply it;
  - the push would carry a change to a `render.yaml` that `origin` does not hold yet (`permission`), since
    Render applies a Blueprint that syncs by itself, as the café's does, at the push, and that can create
    something or cost money. It refuses this for another product's `render.yaml` always, and for the
    product's own unless the guide has a line that starts `Blueprint sync: manual`, as the habit tracker's
    does.

  Exit 2 when it cannot tell: not a deploy task in progress, one `checks.py builder` refuses, no run, no
  guide or no `render.yaml`, or a live commit that is not the full id of one the working branch holds. On
  exit 0 and 1 it records its verdict on the commit in the run's state, where the hook reads it.
- `scripts/checks.py unmerged <branch> <path>[:<line>[-<line>]]...`: one argument per finding,
  with the lines it names in the branch's copy. Exits 0 when every finding is the task's own: its
  file did not exist when the branch left the working branch, or a line it names is one the
  branch added or changed (its diff against the fork point; a deletion counts the lines on either
  side). Those go to the task's fix pass, or its `for_retry` when it parks. Exits 1 otherwise: a
  finding on lines the branch left as they were, or on an earlier file with no line named, is an
  earlier problem, unless the review says those lines are wrong only because of the branch's
  change (rule 2).
- `scripts/checks.py comments <branch>`: each comment line of a code file the branch added or
  changed since it left the working branch, as `<path>:<line>: <text>`, the list a comment review
  judges (step 5 of `commands/manage.md`). A code file is one of the suffixes its
  `COMMENT_SYNTAX` names, or `.py`, whose docstrings count; a text page (`.md`, `.json`, `.txt`,
  `.feature`) is none. Exit 0 when there is such a line, 1 when there is none, so no comment
  review runs, 2 when the branch names no commit.
- `scripts/checks.py owner <id>`: exits 1 while a line of `done_means` is verified by `you`
  (`verified_by` and `verifier_of_line`) and `owner_verified` is empty on the working branch. Its
  output names only the owner's lines.
- `scripts/checks.py advice <id>`: for each line the advisor verifies and `you` does not, the
  highest-numbered reply in `tasks/advice/<id>-<n>.md` whose second line is `JOB: a (<line>)`, in
  the working tree during the merge. It refuses the merge when a line has none or the latest's
  first line is not `RULING: HOLDS`.
- `scripts/checks.py consult <id> <reason> [<branch>]`: exits 1 for `permission` or
  `your-action`, or when an always-park condition the repo shows holds, whatever the reason, and
  then its output names the condition's reason and its cause; 0 for `owner-fact` or `failed`,
  when the advisor is consulted first; 2 for any other word; 3 when it cannot decide, because
  the working branch holds no file for the task or the branch does not exist. `<branch>` is the
  task's branch, left out when there is none. For a task whose `outside_needs` names
  `claude-api`, it re-runs the paid check of `checks.py needs` on every park, under 0.01 USD each.
- `scripts/checks.py drafts <id>`: the Proposed tasks that hard-depend on the task and have an
  empty `done_means`, one id per line, whose fields the manager drafts and the advisor reviews
  (job d).
- `scripts/checks.py skills`: every skill the files in `agents/` name, one per line: each
  frontmatter `skills` list, which Claude Code loads into the agent at its start, and each
  instruction to invoke a skill with the Skill tool.
- `scripts/checks.py skills-in-repo`: exits 1 naming each skill `checks.py skills` prints that has
  no `SKILL.md` under the repo's `.claude/skills/<name>/`, and 0 when each has one. A name with a
  plugin prefix (`plugin:skill`) always counts as missing: a cloud session loads the repo's
  `.claude/skills/` but not the plugins, so the agents name the repo's copies, each folder with a
  `SOURCE` file naming where it was copied from. Step 1 ends the run on its exit 1.
- `scripts/checks.py report-form <file>`: the newest run of a run report, the first `## Run <date>
  <time>` heading. It exits 1 naming each item under its Needs you that lacks one of the five parts
  of step 9 of `commands/manage.md` (`Question:` ending in `?`, `Recommended:`, `Leaves open:`,
  `If you say no:`, `Reason:` naming a reason of What needs the owner, with its `Why:`), or whose Recommended holds
  two answers joined by ` or `; a
  Proposed task shown by its summary needs no question, and in a run after 2026-12-04 13:52 needs
  its `Why:` as its first part, whatever its id. While a run is active it also
  names each product spec whose line the newest run lacks, as it is, under `### Fallback row`: the
  line `checks.py fallback` gives for each product spec a merged task changed. It exits 0 otherwise,
  a Needs you with no item included, and 2 when it cannot read the file or a run in it, a newest run
  with no `### Needs you` heading included, or check.py cannot load a spec's model.
- `scripts/checks.py fallback [<spec> <from> <to>]`: for a spec folder (any folder that holds a
  `model.py`) at two commits, the number of chart states in which the fallback step is the agent's
  only step at each, or, where its `model.py` names no `FALLBACK`, that check.py counts none, and
  the chart states the second adds, or `no change`. The states are
  agent-spec's `check.py` `fallback_states`, from the script in this checkout; `reads.txt` lists it,
  so a change to it runs the manager's tests. With no argument, during a run: that line for each
  product spec (a folder that holds a `model.py` and a `rules.md`, not under `eval/` or a `tests/`
  folder) changed since `run-start`. Exit 2 when neither commit holds `<spec>/model.py`, when
  check.py cannot load a model, or with no argument when no run is active.
- `scripts/checks.py run-start | run-end`: mark a run active with `.git/manage-run-active`.
  While it exists, the `PreToolUse` hook in `.claude/settings.json` (`checks.py push-hook`)
  reads the text of every Bash command, for the main session and every subagent, and refuses
  with exit 2:
  - `git clean`;
  - `git push`, except the deploy builder's, when all three hold: Claude Code's own hook input names
    `manager-deployer` as the agent that runs the command (`agent_type`, which Claude Code sets and not the
    agent: https://code.claude.com/docs/en/hooks, Common input fields, read 2026-12-19; no run here has
    shown it yet, and without it every deploy stops at the push); the whole command is `git push origin
    <working branch>`, so no other branch or place, no force and nothing beside it; and the run's last
    `checks.py before-deploy` passed on the commit that is the working branch's last one now. One pass allows one commit: after any later commit it must pass again;
  - a forced branch deletion (`git branch -D`, `--delete --force`, `-d -f`, `-df`, and git's
    abbreviations of the long options, such as `--del --forc`), except the manager's cleanup
    step: `git branch -D <name>` alone in its command, once `checks.py superseded <name>`
    passes. So it refuses one whose text holds `$` or a backtick, that runs anything besides the
    one `git branch` call, or that points git at another repository (`-C`, `--git-dir`, a
    `GIT_DIR=` prefix), even for a confirmed branch;
  - a `git merge` of a task branch (`task/<id>`, `task/<id>-<n>`) unless `checks.py protected`,
    `checks.py owner`, `checks.py review`, `checks.py advice` and `checks.py merge-limit` all pass
    for its task, read in the main folder, and the task's verify record says passed and names the
    branch's last commit (`checks.py verify`, below). It reads the record and runs no command; its
    refusal says whether the record is missing, failed, or on another commit, naming both commits,
    and any `git merge` whose text holds `$` or a backtick;
  - the run report's commit, a `git commit` that names `tasks/RUNS.md`, when `checks.py
    report-form` fails on the main folder's `tasks/RUNS.md`, or when the newest run's Needs you
    holds an item of the five-part form and the commit does not name this run's saved advisor reply,
    `tasks/advice/run-<date>-<time>.md`; its refusal names which. Step 9 commits before `run-end`, so
    the run is still active;
  - `claude -p` (`--print`) or `ant`, unless the command's text or its folder names the worktree
    of a task (`build/worktrees/task-<id>`, a rebuild's `-<n>` included) whose file on the
    working branch has `claude-api` in `outside_needs`. The refusal tells the agent to stop and
    report it, and the task parks (`permission`).

  When a refused command also runs `git commit`, the refusal ends by saying that a message that
  only names the refused command goes in single quotes or in a file given with `-F`.
  The largest limit of the push's three conditions: they guard the push alone, and no script stands in
  front of `trigger_deploy`, since the hook reads Bash commands only. When `origin` already holds the
  working branch's last commit, because the owner pushed it, say, only the order of the steps in
  `agents/deployer.md` puts `before-deploy` before the deploy.
  What the three conditions do not show: that the live commit given to `before-deploy` is the one
  Render reports, which no script here can ask, so a wrong one hides the migrations before it; that the
  guide's record is true; and what the deploy runs beside the migration files, such as a changed
  pre-deploy command, which the review before the merge answers for.
  It reads command text, so it is an early stop, not proof. It misses an alias, a script, an SDK
  call or `gh`, any of which can push, merge or spend money; a program that another program
  starts (`find -exec`); a merge written as a commit id or as `git pull`, and the merge of an
  iterate branch, whose name holds no task id; a run report committed without naming
  `tasks/RUNS.md` in the `git commit` (after a `git add`, say); and a `-m` that sits inside
  another quoted string, a heredoc body or a comment, or `bash -cm`, the three forms recorded in
  `tasks/advice/058-2.md`, which can hide a command after them. It does not try to stop `rm`,
  which builders use on their own temporary files. It over-refuses too: a heredoc or other text
  that only quotes a push or a paid command is refused like the command itself, and so is
  `claude -p` or `ant` in an iterate worktree. A `-m` or `--message` argument that bash runs
  nothing in is a message, not commands: a single-quoted argument, or a double-quoted one with no
  backtick and no `$(`. Any other message, a heredoc's included, is read as commands like the
  rest; write such a message to a file and commit with `git commit -F <file>`. The task merge's
  commit always takes that form: its subject, `Merge task <id>: <title>`, is written with the
  Write tool to `build/merge-message-<id>.txt` and committed with `git commit -F
  build/merge-message-<id>.txt`, so bash expands nothing in the title. If a run
  crashed and left the marker, the owner deletes the file. The marker also holds the run's
  state: the working branch's commit at the start, each failed `try-merge`, each agent's tokens,
  each task's verify record.
  Before it marks anything, `run-start` exits 1 with one line naming the folder, both links and
  the `git worktree repair` command that mends them when a worktree's `.git` file and the repo's
  record of it (`.git/worktrees/<name>/gitdir`) do not name each other, for each folder directly
  under `build/worktrees/` and each folder the repo records that still exists; a record whose
  folder is gone is pruned as before.
  `run-start` then removes each worktree under `build/worktrees/` that holds no uncommitted
  change (its branch stays), and prints a line for each one that does, left as it is, and for
  each task left In progress, with a recommendation.
- `scripts/checks.py main-folder`: exits 1 unless the main folder is on the working branch with
  no change to a tracked file, and every commit the working branch gained since `run-start` is
  a task merge or a `task <id>: in progress | parked | drafted from task <id>` commit that changes
  only files under `tasks/`. It does not see a new untracked file.
- `scripts/checks.py try-merge <id> <worktree> [<command>...]`: in the task's worktree, merges
  the working branch with `--no-commit`, gives the task files the branch adds their ids as
  `new-tasks` does, runs each command there, and undoes the merge. It runs every command of the
  task's verify record on the branch's last commit, given or not, and then each given one that
  repeats none of them, compared as `reviewer-commands` does, so each runs once. When `git diff
  --name-only` shows that the working branch changed only files under `tasks/` since the branch was
  cut, or nothing, it makes no trial merge and runs no command, says so and exits 0; the merge hook
  still wants the task's verify record. Otherwise exit 0 when it merges and every command passes.
  On a conflict or a failing command: exit 1 the first time for the task in the run (rebuild once) and 3 after that (park); exit 2 when it cannot run.
- `scripts/checks.py new-tasks <branch>`: in step 7, in the main folder's open merge of the
  branch: each task file the branch adds takes the next free id on the working branch, in the
  order of their ids, with each `depends_on` among them rewritten to match; a path it leaves
  gets the working branch's file back; all of it staged. So two builders that wrote the same ids
  do not collide. Exit 1 when a conflict is left in another file, 2 when no merge of the branch
  is open.
- `scripts/checks.py verify <id> <branch> <worktree> [<command>...]`: in step 4, after each
  builder returns and before any advisor or reviewer; step 5 uses its output and does not run it
  again on the same commit. It finds the skill folders, the `eval/<name>/` folders and the
  product folders (a folder under `examples/` that holds a `verify.txt`) that
  `git diff <working branch>...<branch>` touches, in the folder or at a path its `reads.txt` lists, so a
  change to an eval folder alone runs that folder's list, and reads each one's `verify.txt` from
  the working branch with git, never from the worktree's files, and each `reads.txt` too, so a
  task cannot shorten the list that judges it; a change to a `verify.txt`
  takes effect for the tasks after it. A `verify.txt` holds one command per line, run from the
  worktree's root; a line starting `#` is a comment, and no command calls a model. A `reads.txt`
  says what else a folder's checks answer to, one path per line, a path ending in `/` covering the
  folder, `#` a comment, and comes in two forms:
  - beside a skill's or a product's `verify.txt`: the paths outside the folder its commands read,
    relative to the repo's root, so a change to the café spec alone runs the BDD skill's list and
    the café product's;
  - in an eval folder: the paths of its skill its trials read, relative to the folder of the
    skill its `grading.json` names, which `checks.py stale` and `tasks.py batch` watch too (rule
    8), a folder covered with or without its `/`; `verify` runs that eval's list when one of them
    changes.
  The script prints one line for each path of a skill's or a product's list the branch does not
  hold as written, and, for an eval's list that names a path its skill's folder does not hold on
  the working branch, one line naming every such path, that list then adding no path to watch. It runs every
  command of those lists in the worktree, once however many lists hold it, `tasks.py lint` in every
  pass, also when no list holds it, then each command given (the builder's check) but one whose
  every part is one of those commands, compared as `reviewer-commands` does: for that one the output
  has a `not run again` line and the record an entry, both naming the listed commands that stand for
  it. It prints each with its exit code, the end of its output and a `whole output:` line naming
  the file that holds all of it, `build/verify/<nn>.txt` of the worktree, which the next `verify` there
  replaces; a `pictures:` line for each product
  whose folder `build/pages/<product>/` of the worktree holds files after its commands ran, which
  the reviewer's brief names (step 5 of `commands/manage.md`), one line for a touched folder with
  no `verify.txt` on the working branch, which does not fail, and each file the diff changes or
  deletes that the working branch held and that is a test (under a `tests/` folder, or named
  `test_*.py`). Exit 0 when every command exits 0, 1 when one fails, 2 when it cannot run: no
  task file on the working branch, no such branch, or the worktree not at the branch's last
  commit or holding uncommitted changes. On exit 0 or 1, during a run, it last writes the task's
  verify record in the run's state, the branch's last commit and passed or failed, replacing the
  task's earlier record and leaving every other task's; the
  merge hook reads it. Only the script writes it, and a new run starts with none.
  It also prints each command's wall time in seconds, and the record holds the same times and each
  command's exit code; every record is kept, too, in `.git/manage-verify-history`, which no run clears. A `slower:` line flags
  each command that took over half of `VERIFY_TIMEOUT` (600 s), whatever its earlier time, or 10 s
  or more and over 25% longer than its earlier time: the same command, by its folder and its text,
  in the kept, passed record of the other task merged last that holds it, so each command may
  compare with a different task. A
  command with no earlier time is flagged only for the timeout; with no flag the line is `slower:
  none`. A flag is a report for the owner, under `### Slower commands` in the run report: it
  changes neither the exit code, nor the record's passed or failed, nor the merge hook's decision.
- `scripts/checks.py reviewer-commands <id> <branch> <worktree> <file>`: in steps 5 and 5a, runs
  in the worktree the commands a reviewer named for `script`, one per line of `<file>`, but for
  each one that repeats the task's verify record: the record is on the branch's last commit, the
  worktree holds no uncommitted changes to tracked files, every command in the record exited 0, and
  every part of the command is a command the record holds with exit 0, run in the same folder. For
  that one it prints the recorded commands, exit codes and commit, read from the record and never
  from the reviewer's reply. Parts are what `&&` joins, each `cd` followed as the folder of the
  parts after it, a closing `>/dev/null` or `2>&1` left out. A command that holds a pipe, a `;`, a
  bracket, a `$` or another character that makes the shell do more than run its parts in turn is
  compared whole, since its exit code is not its parts'; so is a recorded command of several
  parts, which stands for all of them together and for no single one. A command with one part the
  record does not hold runs whole, and every command runs when one in the record failed or timed
  out. A command the hook above refuses is not run and counts as failed. Exit 0 when every
  command passes, run or recorded, 1 when one fails, 2 when it cannot run: no active run, no
  such file, no command in it, no such branch, or the worktree not at its last commit.
- `scripts/checks.py stale <skill> <branch>`: exits 1 when the working branch changed, since the
  branch left it, what a result of `eval/<skill>/` watches: that folder, and of the skill its
  `grading.json` names (else `<skill>`) the paths its `reads.txt` lists, relative to that skill's
  folder, or the whole folder when it lists none; all read from the working branch. Exits 2 when
  `<skill>` is neither a skill folder nor an eval whose `grading.json` names its skill, or
  `reads.txt` lists a path that folder does not hold; `tasks.py batch` exits 2 on such an eval
  folder too.
- `scripts/checks.py tokens [<id> <n>]`: adds an agent's tokens to its task's count for the run;
  with no arguments, prints each task's count and the total.

Tests: `uv run --isolated --with pytest --with pytest-xdist pytest -q -n 4 .claude/skills/manage/tests`.
They run in temporary git repos.

Every other rule here is prose until it is broken once.

## Commands and agents

- `/manage [--dry-run]`: one run, `commands/manage.md`.
- `manager-builder` (`agents/builder.md`), `manager-reviewer` (`agents/reviewer.md`),
  `manager-advisor` (`agents/advisor.md`) and `manager-deployer` (`agents/deployer.md`), the deploy
  builder. Of the four, only the deploy builder's tools line names tools of Render's, six of its 59, none of
  which creates a service or changes an environment variable (`measurements/render-tools-2026-12-19.md`): a
  builder of product code works before any review, so with them it could put live what no reviewer has
  read. A helper such a builder starts could still hold them, so `agents/builder.md` (Helpers) forbids it
  to start the deploy builder and forbids it and its helpers a tool of Render's; only that text
  enforces this. Only the builder has the Agent tool: it may start helper
  agents, one level below it, by the rules in `agents/builder.md` (Helpers); the reviewer and the
  advisor stay read-only.

## Installing in a repo

Link the command and agents (the skill folder stays the source), then open a new session:

```
ln -s ../skills/manage/commands/manage.md   .claude/commands/manage.md
ln -s ../skills/manage/agents/builder.md    .claude/agents/manager-builder.md
ln -s ../skills/manage/agents/reviewer.md   .claude/agents/manager-reviewer.md
ln -s ../skills/manage/agents/advisor.md    .claude/agents/manager-advisor.md
ln -s ../skills/manage/agents/deployer.md   .claude/agents/manager-deployer.md
```

The deploy builder's tools come from Render's plugin for Claude Code, `render@claude-plugins-official`
under `enabledPlugins` in `.claude/settings.json`, signed in to Render once by the owner.

Set `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` to `"2"` under `env` in `.claude/settings.json`: it
holds a builder's helper at level 2, the level rule in `agents/builder.md` (Helpers). The cap binds
every session in the repo, not only the manager's, and lowers Claude Code's default of 3. A skill
that needs a third level raises it there and changes that level rule with it; Claude Code's refusal
at the cap names the setting, not this reason.

## Records

- Each task's file: `decided_for_you` (one entry per decision made without the owner: chosen,
  rejected, why, what would change it), `needs_you` when parked, `for_retry` when parked with
  findings on files or lines only its branch has, `tokens`. With tasks side by side, every agent's
  description starts `task <id>:`, so each result, its tokens and its decisions belong to one
  task; `checks.py tokens` counts the tokens per task.
- `tasks/reviews/<id>-<n>.md`: each reviewer reply verbatim, in the task's merge or park commit;
  a command recheck's reply goes to `tasks/reviews/<id>-recheck-<k>.md` and a comment review's to
  `tasks/reviews/<id>-comments-<k>.md`, names `checks.py review`, `read` and `miss` do not read.
- `tasks/advice/<id>-<n>.md`: each advisor reply verbatim, in the task's merge or park commit,
  or for job (d) in the drafted task's commit.
- `tasks/advice/run-<date>-<time>.md`: job (e)'s reply verbatim, `<date>` and `<time>` those of
  the run's heading with the colon left out (`run-2026-11-21-1612.md`), in the run report's
  commit; job (f)'s beside it, as `run-<date>-<time>-decisions.md`. `checks.py advice` and
  `checks.py miss` read neither, and neither has a `read.json` entry.
- `tasks/reviews/read.json` and `tasks/advice/read.json`: one JSON object per folder,
  `{"<id>-<n>": "<full commit id>"}`, the branch's last commit when the manager dispatched the
  agent of reply `<id>-<n>.md` beside it, written by `checks.py record-read` in the same commit
  as the reply. A reply that read no branch (job d, a park with no branch) has none, and nor do
  a command recheck's reply, a comment review's, or the replies saved before task 74. `checks.py read` and `checks.py
  miss` read them.
- `tasks/misses/<date>-<id>.md`: one file per miss, a problem in what a task added or changed
  found after a review of that commit passed, in the form of `tasks/misses/README.md`;
  append-only. The manager writes one for each line `checks.py miss` prints, in the merge or park
  commit; the owner, or Claude in chat, adds every other.
- `tasks/RUNS.md`: one report per run, newest first, in the form of the template in step 9 of
  `commands/manage.md`. It lists each branch the manager deleted with its last commit id and its
  kept tag when it has one, makes
  the case for each leftover task branch it kept, and recommends what to do with each worktree
  git refused to remove.
