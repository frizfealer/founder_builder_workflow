---
description: One manager run over the task list — take up to N independent Ready tasks at once, build and verify each in its own worktree, merge one at a time or park; report at the end
argument-hint: "[--dry-run]"
---

Run the task list. Read `.claude/skills/manage/SKILL.md` first; its rules, its four reasons
(What needs the owner) and its never list apply to every step. The owner is not watching: never
ask him anything during the run. What needs him is parked, and goes in the report. `S` below is
`.claude/skills/manage`.

With `--dry-run`: run `python3 S/scripts/tasks.py lint`, `python3 S/scripts/checks.py
merge-limit` and `python3 S/scripts/tasks.py batch`, print their output, and stop. Change
nothing: no branch, no marker, no file.

**The main folder and the worktrees.** The main folder stays on the working branch until the run
ends: never switch it to another branch. You commit there only the commits this command names.
Each task is built, verified and fixed in its own worktree, `build/worktrees/<branch>` with each
`/` as `-`, on its own branch; `<worktree>` below is its absolute path. Every brief to an agent
that works on a task names that path as the only folder it works in.
Your own Bash stays in the main folder too: never `cd` into a worktree, since the folder stays in
effect for your later commands. From the main folder, give a script the worktree's path, use
`git -C <worktree>`, and run a command that must start in the worktree, such as a corrected command
or `grade.py`, with `checks.py reviewer-commands <id> <branch> <worktree> <file>` (step 5).

**Agents and tokens.** Every agent dispatch's description starts `task <id>:` (`task 58:
builder`), so each result, and each notice of a background agent finishing, belongs to one task.
After each agent returns, `checks.py tokens <id> <n>` with its tokens: `subagent_tokens` in the
result, or `total_tokens` in a background agent's notice. A builder's report lists each helper it
started with its tokens: count each on the task with `checks.py tokens <id> <n>` too. For a helper
whose tokens the report does not give, `checks.py tokens` cannot see them: the task's Tokens line in
the run report says the count leaves that helper out. The two dispatches that belong to no task
are the advisor's job (f) of step 1 and job (e) of step 9: each description starts `run report:`,
and step 9 says where their tokens go. After each agent that can write
returns (a builder, or an agent of an iterate task with Edit, Write or Bash), run
`checks.py main-folder`. Never run it while step 7's merge is open in the main folder, from its
`git merge --no-commit` until that merge is committed or aborted, nor while step 7 or 8 holds a
`read.json` change it has not yet committed (The commit a reply read, below): for an agent that
returns meanwhile, run it right after. If it fails, an agent or the owner worked in the main folder:
end the run at once. Dispatch, merge and park nothing more. A task whose agent is still running
stays In progress, with its branch and worktree, for the next run-start to report. Go to step 9
with "main folder check failed" and the check's output under Needs you; step 9 still puts its list
to the advisor (job e), which writes nothing, and commits the run report only while the main folder
is on the working branch, and then only `tasks/RUNS.md` with the files step 9 names beside it,
never together with a file an agent changed.

**The commit a reply read.** Right before you dispatch a `manager-reviewer` or a
`manager-advisor` on a task's branch (steps 4, 5, 5a and 8), note the branch's last commit, `git
rev-parse <branch>`, as that reply's `<read>`. Right after step 7 or 8 saves the reply, run
`checks.py record-read <reply> <read>` with the reply's path (`tasks/reviews/<id>-<n>.md`,
`tasks/advice/<id>-<n>.md`): it writes `"<id>-<n>": "<full commit id>"` to `read.json` in the same
folder, and that change goes in the same commit as the reply. The reply itself is saved word for
word, as before. An advisor reply that read no branch (job d, a park with no branch) gets no entry,
and nor does a command recheck's reply or a comment review's (step 5).
On exit 2 the entry is not written: put its output under Decided for you in the run report and go
on; an entry never stops a merge or a park.

**Decided for you.** Every entry you add to a task's `decided_for_you` holds `chosen`,
`rejected`, `why` (one sentence, the reason for the choice) and `would_change`.

**Every task you draft.** This holds for every task the manager drafts: the fields of a Proposed
task drafted after a merge (step 7), and a Proposed task for an earlier problem (step 5),
including one the builder added, which you complete in the merge or park commit.
- Write its `summary`, the six parts why, what, outcome, scope, risk and cost, to the standard of
  `references/task-fields.md`: `why` tells the owner, in one to three plain sentences, the problem,
  how it was found (which task, run or review showed it), what happens if the task is not done, and
  whether the problem was observed or is only a risk; `what` is the list of the changes the task
  makes, one plain sentence each, saying what is done and not how it is checked; after a merge,
  rewrite it so it says what the drafted pass lines say, no more and no less. Its `risk` starts
  with `Low.`, `Medium.` or `High.`, the level whose meaning `references/task-fields.md` gives.
- Put each choice the draft would leave open to the four reasons of SKILL.md (What needs the
  owner). When none holds, take the option that is cheapest to undo, write the draft with it, and
  log it in that task's `decided_for_you` with its why. When one holds, leave the choice open,
  say so in the task's `draft_note`, and put the choice under Needs you in the run report with
  the reason named, in the five parts of step 9.

## 1. Start

On the working branch, with no uncommitted changes to tracked files. Run `tasks.py lint` and
`checks.py merge-limit`; if either fails, end the run with its output as the one-line reason.
`checks.py merge-limit` exits 2 when it cannot count because the review tags are missing in this
clone: run the git fetch its line names (`git fetch origin 'refs/tags/review/*:refs/tags/review/*'`,
or `git fetch --unshallow origin` in a shallow clone), then count again. A shallow clone may need
both, one after the other. When it names a fetch it has already named, or the fetch fails, end
the run with its output as the reason.
Then `checks.py skills-in-repo`: it exits 1 naming each skill the agent files name that has no
`SKILL.md` under `.claude/skills/<name>/`, a name with a plugin prefix included; on exit 1, end
the run with its output as the reason. Claude Code starts an agent without a missing skill and
says nothing, and a cloud session loads the repo's skills but not the plugins.
Then `checks.py run-start`; if it fails, end the run with its output as the one-line reason. It
records the working branch's commit, removes each worktree an earlier run left under
`build/worktrees/` with no uncommitted change (its branch stays), and prints a line for each
worktree that holds one, left as it is, and for each task left In progress, with a
recommendation. Each of those lines goes
under Needs you in the run report as it is, in the five parts of step 9.

Then `checks.py decisions`: it prints the lines added, since the last run report's commit, to the
pages that state the owner's decisions, which `decision-pages.txt` lists. On exit 0 dispatch a
fresh `manager-advisor` for job (f), described `run report: advisor (job f)`, in the background,
with the script's output quoted as its whole input; tell it to open no file and to start its reply
with `LINES: <k>`, then `JOB: f`. Go on to step 2 at once: its reply parks no task, blocks no merge
and holds up no builder, and step 9 puts it in the report. On exit 1 no decision line was added:
dispatch none. On exit 2 dispatch none, and keep the output for step 9.

## 2. Take

`tasks.py batch`: up to `tasks_at_once` tasks (`limits.json`) that are independent of each other
(SKILL.md rule 8). On exit 2 for review tags missing in this clone, fetch and run it again, as
step 1 does for `checks.py merge-limit`. If it prints no task, or `checks.py merge-limit` now
fails, go to step 9.

Steps 3 to 6 run for every task of the batch side by side: for each step, dispatch the agents of
all the batch's tasks that are at it in one message, so they run at the same time, and take each
task on as its agents return. Step 7 merges the tasks one at a time, in the order they reach it.
When every task of the batch has merged or parked, go to step 2 again.

## 3. Branch

First `checks.py needs <id>`. If it fails, park the task at once (step 8, reason `your-action`)
with its one-line output as the question: no branch, no builder, no worktree. Then `checks.py builder
<id>`: it names the agent that builds the task, from the task's fields and not from your reading of its
notes: `manager-deployer` for a task with `deploys`, and only when every task it depends on is Done;
`manager-builder` for any other. On exit 1 park the task in the same way.

On the working branch, set each remaining task of the batch to In progress and commit `task <id>:
in progress`, one commit per task, so the board, which reads the main folder, shows it. Then
cut each task's branch from the working branch in its own worktree: `git worktree add
build/worktrees/task-<id> -b task/<id> <working branch>` (an iterate task uses the branch
`/iterate` names, `iterate/<skill>/<set>`, in `build/worktrees/iterate-<skill>-<set>`). If the
branch name exists from an earlier run, add `-2`, `-3`, to the worktree's name too.

## 4. Work, by `runs_as`

- **build**, **measurement:** dispatch the agent `checks.py builder <id>` named (step 3;
  `manager-deployer`: The deploy builder, below) with a complete brief: the task file's
  path and its `done_means`, `may_edit`, and, when set, `may_delete` and `outside_needs` quoted
  (with no `outside_needs`, say that it runs no paid command); the branch and `<worktree>`, where
  it works:
  every Bash command starts `cd <worktree> &&`, every file path is under it, and it never
  touches the main folder. Do not use the Agent tool's `cwd` or `isolation` for this; neither
  kept a builder out of the main folder (SKILL.md rule 8). The brief also gives the paths
  involved; the earlier branch of this task if one exists, whose work the builder brings over
  without any file under `tasks/`, so the new branch's task files stay as the working branch has
  them; the task's `for_retry`, when set, quoted in full as faults this run fixes;
  `DECISIONS.md` as the direction. It commits on the branch, in `<worktree>`, and returns what
  it changed, the check it wrote or ran for `done_means`, its decisions, at most one Proposed
  task, only for a problem that existed before its branch and lies outside its change
  (SKILL.md rule 2), the slices it wrote with to-tickets when the task's `adds_tasks` is true,
  what it noticed outside the task, and each helper agent it started
  (`agents/builder.md`, Helpers). When it stops on a fact about the
  owner's product or an outside system, park (reason `owner-fact`) with its question. When it
  stops because a helper it needs cannot be started, park (reason `your-action`) with its question:
  the owner runs that step himself. When it
  stops because `done_means` needs a protected path `may_edit` does not name, park (reason
  `permission`) with that path in the question; it proposes no task for it. When it stops because
  finishing needs money the task's `outside_needs` does not name, park (reason `permission`).
- **iterate:** when an earlier run of the task kept its result branch (a retry, or the task set
  Ready again after a park), first run `checks.py stale <skill> <kept branch>`, before any trial,
  edit, review or advisor call. When it fails, park (reason `failed`) at once with its output as the
  cause: it names each file the working branch changed in the skill's folder or its eval folder
  since that branch was cut, of the paths the result watches, or, when it exits 2, why it cannot
  tell what those are. The park goes through step 8, its advisor job (b) included; nothing
  else is spent on the task. When it passes, go on. Then
  follow `.claude/commands/iterate.md` for the skill the task names, with the
  task's problem, all of it in the task's worktree: every brief names `<worktree>` as for a
  builder, and its trials and grades run there. Its preconditions and stop list apply. The
  standing merge / revert question in its *Needs you* is answered here: keep the result only
  when its report says no gated metric failed in any trial; otherwise park (reason `failed`)
  with the report as the question (rule 4 of skill-iterate: inconclusive is a revert). Any other
  item under its *Needs you* parks the task, with the same reason.
- **you:** prepare what the owner needs to decide or do (the files to read, the options, a
  recommendation), commit it on the branch in its worktree, and park (reason `your-action`).

**The deploy builder.** A deploy task is built by `manager-deployer`, here and wherever a later step
sends a task to a fresh `manager-builder` (a retry, the fix pass, a rebuild); its brief is a builder's
with one exception written into it: the push runs without `cd <worktree> &&`, alone in its command, since
the hook refuses any other form. Every step after it is the same.
You call no tool of Render's yourself, whatever your session holds: neither to look, nor to finish what it left.
- **The push is the deploy builder's, and the hook decides it.** It allows the push when Claude Code
  names `manager-deployer` as the agent that runs it, the whole command is `git push origin <working
  branch>`, and the run's last `checks.py before-deploy` passed on the working branch's last commit (its
  limits: SKILL.md, the hook's `git push` bullet). When you commit or merge between that check and the
  push, the deploy builder checks again by itself, so go on with the other tasks.
- **When `checks.py before-deploy` refused** (exit 1), nothing was pushed or deployed. Park under the
  reason its output names, with that output as the question. Recommend, for a migration or a
  `render.yaml` change the push would carry, that he reads it and does this one deploy himself by the
  product's deploy guide; for a variable, that he enters its value in Render and has its name added to the guide's `Entered in Render`
  paragraph. Either way he then sets the task Ready, and the next run does the rest.
- **When the deploy failed,** had not ended after 60 minutes, or left another commit live than the one
  pushed, or `checks.py before-deploy` exited 2: park (reason `failed`) with the step that stopped it,
  the commit Render reports live and the last lines of the log, all from its report. Only for a deploy
  Render reports as failed, say that the version before goes on serving; for one that had not ended, say
  that it may still go live.
- **When the deploy builder could not be started,** or had no answer from a tool of Render's because the
  tool was missing or refused, or git refused the push for want of a login: park (reason `your-action`).
  For the first, a session sees a new agent definition only when it is started after the definition is on
  the working branch. So a deploy task is first taken in a run started after the merge that added it (task
  275): `tasks.py batch` leaves it Ready until then. In a session older than that merge the Agent tool
  answers that it does not know `manager-deployer`. The question then starts `the deploy builder could not be
  started`, gives that answer, says that nothing was pushed or deployed, and asks him to open a new Claude
  Code session, set the task Ready and start the run there; the run report shows it under Parked.

**The commands first.** After each builder returns, here and in steps 5, 5a and 8, run `checks.py
verify <id> <branch> <worktree> '<check>'` in the main folder, with the check that builder
reports as the extra command, before any advisor or reviewer is dispatched on its work. For an
iterate task, run it once its work above ends with a result to keep. When there is no builder
(its `runs_as` is iterate or you) or the builder reports no check, give no extra command. It
finds the skill folders, `eval/<name>/` folders and product folders that `git diff <working
branch>...<branch>` touches, in the folder or at a path its `reads.txt` lists (SKILL.md, the `verify`
bullet), reads each one's `verify.txt` from the working branch, never the branch's copy, runs
every command of those lists in the worktree, once however many lists hold it, `tasks.py lint` in
every pass, and then the builder's check, unless every part of it is one of those commands in the
same folder: a `not run again` line then names the ones that stand for it. It prints each command
with its exit code, the end of its output and the file that holds its whole output, and each
existing test file the diff changes. It prints each
command's wall time in seconds, and a `slower:` line for each command that took over half of `VERIFY_TIMEOUT` (600 s), or 10 s or more and over
25% longer than the same command, by folder and text, in the passed record of the other task
merged last that holds it, kept across runs (SKILL.md, the `verify` bullet); else `slower: none`.
A flag fails nothing: the exit code and the record follow the commands' exit codes alone. Last, it writes
the task's record in the run's state: the branch's last commit, passed or failed, and each command's time and exit code.
The merge hook reads that record (step 7); only the script writes it, never you. On exit 1
dispatch no advisor and no reviewer: it is a failed step 5. When the task has not had its one fresh retry, that retry
(step 5, On a fail) gets the output quoted as the fault to fix; when it has, park (reason
`failed`) with the output. On exit 2 it cannot run: park (reason `failed`) with the output. On
exit 0 go on to job (c) below, and keep the output for the reviewer's brief (step 5) and every
command it ran for step 7's `try-merge`. Keep the `slower:` lines of each task's last verify, passed
or failed, for the run report (step 9).

**The builder's decisions (advisor, job c).** After each builder returns, here and in step 5,
once `checks.py verify` has exited 0 on the branch's last commit, read its decisions. For each
one that changes what a `done_means` line proves (what the line measures, its inputs, its
threshold, or what counts as a pass) on a line none of whose verifiers is `you`, dispatch a fresh
`manager-advisor` for job (c) with the task file's path, the line's number and text quoted, the
decision quoted (chosen, rejected, would change), `git diff <working branch>...<branch>`, and
`<worktree>` as the place to read the branch's files. Tell it to start its reply with `RULING:
HOLDS` or `RULING: FAILS`, then `JOB: c (<n>)`. On `FAILS`, the task goes back to the builder
once: a fresh `manager-builder` with the reply quoted, told to make the line prove what it was
written to prove and change nothing else; then `checks.py verify` again and this check again on
its decisions. A second
`FAILS` on the task parks it (reason `failed`). A decision that changes a line whose verifier is
`you` goes to no advisor: carry it, quoted, into the park's question for the owner's check
(step 5, the `you` bullet), which parks on it even when `checks.py owner` passes, unless he
accepted it at an earlier park.

## 5. Verify, by `verified_by` and `verifier_of_line`

Never by the builder. Each line of `done_means` is verified by the one verifier
`verifier_of_line` names for it, or else by every verifier in `verified_by`
(`references/task-fields.md`). Run every verifier that has a line, `you` last. An empty or
failed review is a fail, and so is a reply whose first line is not `VERDICT: PASS`, and so is a
reply with any problem labelled blocking. Minor and pre-existing problems never fail it. Keep
every reviewer reply verbatim, in order; step 7 or 8 saves them.

**The commands' output.** Step 4 ran `checks.py verify` on the branch's last commit, and step 5
starts only once it exited 0 there. Do not run it again on that commit: the reviewer's brief
gets the output of that run. It runs again after a builder that commits (a retry, the fix
pass), as step 4 says, and in step 7 when the hook refuses the merge because the record is
missing or on another commit.

An agent creates a task in one case only (SKILL.md rule 2): a problem that existed before the
task's branch and lies outside its change. From the pre-existing problems, the minor ones that
`checks.py unmerged` does not give the task (step 5a), and what the builder noticed, add at most
one Proposed task for this task run, bundling the earlier problems worth doing, or none; step 7
or 8 commits it. A finding on lines the branch added or changed never goes there. Its
`outside_problems` names each earlier file and the problem in it; give it `tags`: 1 to 3 lines
of `tasks/tags.txt` that fit its title, notes and `may_edit` (`repo` when none fits), and its
`summary`, with each open choice put to the four reasons (Every task you draft, above). When the
branch already adds a Proposed task for earlier problems, one naming `outside_problems` (a slice
of a task whose `adds_tasks` is true is not one), add none: in the merge or park commit, put the
earlier problems into that task's `outside_problems` and `notes`, and write its `summary` the
same way, or check the builder's against that standard.

- **reviewer**, **script:** dispatch `manager-reviewer` with the task file's path, the
  output of `git diff <working branch>...<branch>`, the output of `checks.py verify` with the
  changed existing test files it printed, `<worktree>` as the place to read the
  changed files in full (the main folder holds the working branch, not the task's files), and
  the numbers of the lines that are neither the reviewer's nor the script's, as lines it does
  not judge. For the reviewer after a retry, add the **Problems** section of the review before
  it, quoted. When no review came before it, because the retry followed a `checks.py verify`
  that failed, add that failed output instead, quoted. When the output of `checks.py verify` has
  a `pictures:` line, a product's commands saved pictures of its pages: for each such line, name
  the folder it gives, under `<worktree>`, as the folder of pictures of that product's pages; with
  no such line the brief names no folder. Not the builder's report. Tell it to look for what is
  wrong. Tell it too that the file each `whole output:` line of `checks.py verify` names holds all
  that command printed, to Read when the end shown does not settle a line; and that a command that
  output lists is not run again on this commit, so it may name one under **Commands** and the
  record answers for it. For `script`, it names the commands that prove its lines. Write exactly
  those, word for word, one per line, with the Write tool to `build/commands-<id>.txt` in the main
  folder (git-ignored), and run `checks.py reviewer-commands <id> <branch> <worktree>
  build/commands-<id>.txt` there. It runs each in the worktree, but for one that only repeats
  commands of the task's verify record on the branch's last commit (SKILL.md, the
  `reviewer-commands` bullet): for that one it prints the record's command, exit code and commit.
  Its output is the result of each command, whatever the reply says of one; every one must exit 0.
  One that exits non-zero gets its command recheck (below) before it counts; run a corrected
  command the same way, alone in the file. On exit 2 it cannot run: park (reason `failed`) with
  its output.
- **advisor:** for each line the advisor verifies, dispatch a fresh `manager-advisor` for job
  (a) with the line's number and text quoted and only the paths the line names, in the task's
  worktree: not the task file, not the diff, not another reply. When the line names its inputs
  without paths, give the files of the branch that hold them, never a file that holds what the
  line tests them against (for labelling: the transcripts, never the verdicts), and log that
  list under `decided_for_you`. Tell it to start its reply with `RULING: HOLDS` or
  `RULING: FAILS`, then `JOB: a (<n>)`. Any reply that does not start `RULING: HOLDS` is a fail.
  Never give the advisor a line whose verifier is `you`.
- **advisor, labels against verdicts:** when an advisor line compares labels with verdicts the
  advisor must not see (task 56 line 3), the line names the comparison command and the form of
  its labels file. Brief job (a) as above, with only the inputs to label and that form quoted,
  and tell it to give its labels under **Labels:** as one JSON object in that form, starting
  `RULING: HOLDS` when it labelled every item and `RULING: FAILS` when it could not. Write the
  object as it stands to `<worktree>/build/labels/<id>-<line>.json` with the Write tool (`build/`
  is git-ignored, so the branch stays as its builder left it), and run the command in the
  worktree with that file as its labels, alone in `build/commands-<id>.txt`, with
  `checks.py reviewer-commands` as the reviewer bullet says. The line holds only when
  the reply starts `RULING: HOLDS` and the command exits 0; anything else is a failed advisor
  line. Add the command to the task's check commands for step 7's `try-merge`.
- **metrics:** `python3 .claude/skills/skill-iterate/scripts/grade.py eval/<skill> --set <set>
  --gate` exits 0, run in the task's worktree.
- **you:** last, once every other verifier has passed, the advisor's lines included, and after
  step 5a's fix pass: `checks.py owner <id>`. If it fails, park (reason `your-action`) with its
  output, which names only the owner's lines, as the question. Once the owner has set `owner_verified` it passes, and the
  task goes on to step 6 and merges with no further park for the owner, unless job (c) of this
  run carried a decision on one of his lines (step 4). Then park (reason `your-action`) all the
  same, with each such decision quoted as the question, because his check was of the line before
  the decision changed what it proves. The question tells him that setting the task Ready accepts
  each decision it quotes. So a decision that makes the same choice on the same line, its text
  unchanged, as one an earlier park of this task quoted is already his: it parks nothing. Each
  earlier park's question is in the task file at its `task <id>: parked` commit on the working
  branch. Never set
  `owner_verified`, and never read it from other text.

**The comments (comment review).** Each time this step starts, whatever the task's verifiers,
run `checks.py comments <branch>` in the main folder first; step 4's `checks.py verify` has exited
0 on the branch's last commit by then. On exit 0 the branch added or changed comment lines in code
files: dispatch a fresh `manager-reviewer` for a comment review, in the same message as the
reviewer when the task has one, with the list the script printed, as it printed it, and
`<worktree>` as the place to read the files, and nothing else: not the builder's report, not the
task file, not the diff, not the other review or its reply. On exit 1 the branch has none: dispatch no comment review. On exit 2 it
cannot run: dispatch none, and put its output under Decided for you in the run report. A comment
review's reply starts `COMMENTS: <n> findings` and is not a verdict: whatever it holds, it passes
or fails nothing, causes no retry, parks nothing and creates no Proposed task. Its findings are
minor, always, and only step 5a uses them. Count its tokens on the task with `checks.py tokens <id>
<n>`, as for every agent. Step 7 or 8 saves the reply word for word to
`tasks/reviews/<id>-comments-<k>.md` (`k` counts on from the task's highest existing comments
number, from 1), a name `checks.py review`, `read` and `miss` do not read; it gets no `read.json`
entry.

Keep every advisor reply verbatim, in order, with the reviewer replies; step 7 or 8 saves them
to `tasks/advice/<id>-<n>.md` and logs each ruling under `decided_for_you`: `chosen` is the
ruling with the file it is saved in, `rejected` the other ruling, `why` the reply's *Why* in one
sentence, `would_change` the reply's *Would change*.

**A reviewer's command that fails (command recheck).** When a command a reviewer named exits
non-zero, here or in step 5a, the command may be at fault and not the work. Never correct the
command yourself or run another in its place, and do not yet count it as a fail: dispatch a fresh
`manager-reviewer` for a command recheck with the task file's path, the command, its exit code and
output, the line of `done_means` it stands for, quoted, `git diff <working branch>...<branch>` and
`<worktree>`, and ask it one question: is the command at fault, or the work? A command recheck is
not a review: its reply starts `RECHECK: COMMAND`, with a corrected command and the file and line
that show why, or `RECHECK: WORK`, and any other reply counts as `WORK`.
- On `COMMAND`, run the corrected command once in the worktree. Exit 0 counts as the reviewer's
  command passing, and from then on the corrected command stands in for it, in step 5a and in
  step 7's `try-merge`. Any other exit is a failed step 5, and so is `WORK`.
- One command recheck per command: a corrected command, or a command already rechecked, that
  fails later is a failed step 5 with no recheck.
- A command of a skill's, eval folder's or product folder's `verify.txt` is not the reviewer's: `checks.py verify`
  runs it, it gets no recheck, and its failure is the work's, as step 4 says.
- Step 7 or 8 saves the reply word for word to `tasks/reviews/<id>-recheck-<k>.md` (`k` counts
  on from the task's highest existing recheck number, from 1), a name `checks.py review`, `read`
  and `miss` do not read, and logs the recheck as one `decided_for_you` entry: `chosen` the
  ruling with that file, the reviewer's command and its exit code, and on `COMMAND` the corrected
  command and its exit code; `rejected` the other ruling; `why` the reply's reason in one
  sentence; `would_change` if the line means what the other ruling takes it to mean.

On a fail: if a blocking problem can be fixed only in a protected path the task's `may_edit`
does not name, park at once (reason `permission`) with that path in the recommendation. Otherwise,
one fresh retry: dispatch a new `manager-builder`, in the same worktree and branch, with only
the blocking problems, each advisor reply that did not hold, the output of a `checks.py
verify` that failed, and each reviewer's command that failed with its output and its command
recheck's reply, told to fix those and change nothing else, then `checks.py verify` again and
job (c) on its decisions, in that order (step 4), then a new `manager-reviewer` and a new `manager-advisor` for each advisor line.
If it still fails, park (reason `failed`).

Whenever the task parks, at this step or a later one, sort the findings first. A blocking
problem still open is the task's own, by its label: it goes, quoted, into the task's `for_retry`
(step 8). For each minor and pre-existing problem and each point the builder noticed, run
`checks.py unmerged <branch> <path>:<lines>...` with the task's branch and the file and lines the
finding names. When it exits 0, the finding is on a file only the branch has or on lines the branch
added or changed: it goes, quoted, into `for_retry`, and not into the Proposed task. When it
exits 1, it is an earlier problem, for the Proposed task as above, unless the review says the
lines are wrong only because of the branch's change (SKILL.md rule 2): then it goes into
`for_retry`; a finding that names no file
stays in the review file. A finding of the latest comment review is sorted the same way, except
that on exit 1 it stays in its saved reply and goes to no Proposed task. When the task merges, a finding the fix pass left open stays in the
review file and creates no task.

## 5a. One fix pass

Fix it here (SKILL.md rule 3), between the review and the merge. Once every verifier of step 5
but `you` has passed, sort the minor problems of the latest review: for each, `checks.py
unmerged <branch> <path>:<lines>...` with the file and lines it names. Exit 0 puts it on the fix
list; exit 1 makes it an earlier problem, for step 5's Proposed task, unless the review says the
lines are wrong only because of the branch's change (SKILL.md rule 2): then it goes on the fix
list. Sort each finding of the latest comment review the same way, beside them: exit 0 puts it on
the same fix list, as a minor finding; on exit 1 it stays in its saved reply, and goes to no
Proposed task. With an empty fix list, go
on to the `you` check and step 6.

Otherwise run one fix pass, with its three limits:
- The builder gets only that list. Note the branch's last commit as `<before>`, then dispatch a
  fresh `manager-builder` in the same worktree and branch with the minor findings of the fix
  list quoted, each as the review wrote it, and nothing else of the review: not the blocking
  problems, not the pre-existing problems, not the verdict. A comment review's finding on the
  list is quoted as the comment review wrote it, and nothing else of its reply. Tell it to fix
  those, change nothing else, and commit.
- The re-check looks only at those fixes. Once its builder has committed, run `checks.py verify`
  as in step 4, and then the `script` commands of step 5 again, as that step runs them, a
  corrected command in place of the one it corrects; each must exit 0, after its command recheck
  (step 5) when it has not had one.
  Then dispatch a fresh `manager-reviewer` with the task file's path, the fix list, `git diff
  <before> <branch>` and `<worktree>`, told to judge only whether each finding is fixed and
  whether a fix broke something, and to start its reply `VERDICT: PASS` or `VERDICT: FAIL`.
- Whatever is still open after the one pass, a finding not fixed or a new minor problem, stays
  in the review file and creates no task, no second pass and no `for_retry`. A blocking problem
  stays the only reason a review fails: a blocking problem in the fixes, or a failing command,
  fails step 5 (its one fresh retry when the task has not had it, else park, reason
  `failed`).

Keep the re-check's reply with the other reviewer replies; step 7 saves it last, so it is the
reply `checks.py review` reads.

## 6. Protected paths

`checks.py protected <id> <branch>`. A failure parks the task (reason `permission`). It also
fails a file the branch deleted or renamed that the task's `may_delete` does not name.

## 7. Merge

One task at a time: start no merge while another task is in this step. `checks.py merge-limit`;
`tasks.py batch` took no more tasks than the merges left, so it passes, but if the limit is
reached all the same, park the task (reason `your-action`) with its output; its branch stays.
On exit 2, cannot count, fetch and run it again, as step 1 does.
For an iterate task, `checks.py stale <skill> <branch>`; if it fails, park (reason `failed`)
with its output: the result was measured on an older version of the skill.

Before each merge after the first of the run: `checks.py try-merge <id> <worktree> <command>...`
with the task's check commands: every command `checks.py verify` ran in step 4, each skill's list
and the builder's check, and the ones step 5 ran for `script`, a corrected command in place of
the one it corrects. It
merges the updated working branch into the worktree without committing, gives the task files
the branch adds the ids `checks.py new-tasks` will give them below, runs each command there once,
with any command of the task's verify record you left out, and undoes the merge. When the working
branch changed only files under `tasks/` since the branch was cut, it makes no trial merge and runs
no command, says so and exits 0: go on to the merge. On exit 1 the
task goes back to its builder once: cut `task/<id>-<n>` from the working branch in a new worktree (step 3's names), dispatch a fresh
`manager-builder` with the failed branch as the earlier branch whose work it brings over and
the script's output quoted as the fault to fix, then steps 4 to 7 for it again. On exit 3, or
2, park (reason `failed`) with its output.

Then, on the working branch in the main folder, write each reviewer reply from steps 5 and 5a
verbatim to `tasks/reviews/<id>-<n>.md`, each command recheck's reply as step 5 says, each
comment review's reply as step 5 says too, and each advisor reply verbatim to
`tasks/advice/<id>-<n>.md` (id zero-padded to 3; `n` counts on from the task's highest existing
number in that folder, from 1), each followed by its `checks.py record-read <reply> <read>`. They
stay uncommitted until the merge commit, `read.json` with them. One task at a time holds saved
replies uncommitted: until this task's merge commit, or its park commit, save no other task's
replies and make no other task's park commit (step 8). `read.json` is one file for every task, so
that commit would carry this task's entries for replies it does not commit. Run `checks.py review
<id>` and `checks.py advice <id>`; if either fails, park the task with its output (reason
`failed`).

When a review reply is saved for the task, run `checks.py read <id> <branch>`. It refuses nothing.
When its line says the entry is missing or names a commit that is not the branch's last commit,
or it exits 2, put its line, as it is, under Decided for you in the run report and go on with the
merge.

Then `checks.py miss <id>`. For each line it prints, write one miss file,
`tasks/misses/<date>-<id>.md`, in the form of `tasks/misses/README.md`: the review reply it names
as the one that passed, its commit, the failing advisor reply's *Why* as what was wrong in one
sentence, and "the manager, through `checks.py miss`" with that advisor reply's path as who found
it and how. It stays uncommitted until the merge commit, or the park commit when the task parks.

Then `git merge --no-ff --no-commit <branch>`, alone in its command. While the run is active the
hook refuses it unless `checks.py protected`, `checks.py owner`, `checks.py review`, `checks.py
advice` and `checks.py merge-limit` all pass for the task, and the task's verify record, which only
`checks.py verify` writes, says passed on the branch's last commit; it runs no command. When the
hook refuses only on `checks.py verify` because the record is missing or on another commit, as
for a task carried over from an earlier run (a new run starts with no record), run `checks.py
verify` once on the branch's last commit, in the main folder with the task's worktree as its
argument, as in step 4, and run the `git merge` again. When no worktree has the branch (step 8
removed it when the task parked), first add one: `git worktree add build/worktrees/task-<id>
<branch>`, with `-2`, `-3` as in step 3 if that path exists. Park (reason `failed`) only when
that verify exits 1 or 2, or the hook refuses a second time. On any other refusal, park the task
with that
output, under the reason for the check its output names: `permission` for `checks.py protected`,
`your-action` for `checks.py owner` or `checks.py merge-limit` (when its line says it cannot count
the task merges, fetch as step 1 does and run the `git merge` again instead), `failed` for `checks.py review` or
`checks.py advice`, `failed` for a verify record that says failed, and `failed` when its output
says the merge checks could not run.

Once the merge is open, even when `git merge` stopped on a conflict, run `checks.py new-tasks
<branch>`, alone in its command. It gives each task file the branch adds (a slicing task's
slices, a builder's Proposed task) the next free id on the working branch, in the order of their
ids, rewrites each `depends_on` among them to match, gives each path it leaves the working
branch's own file back, and stages it all, so a branch whose ids another merge took meanwhile
merges all the same. It prints each move; from then on use the new ids. On exit 1 a conflict is
left in another file, and on exit 2 no merge of the branch is open: `git merge --abort` when one
is open, and park the task (reason `failed`) with its output. Then set
the task file's `status` to Done, `finished` to today, `tokens` (its `agents` so far plus this run's count from `checks.py tokens`), and
`decided_for_you` with each advisor ruling and each command recheck, remove its `for_retry`, add
the Proposed task from step 5, and commit all of it with the subject `Merge task <id>: <title>`.
Write that subject with the Write tool to `build/merge-message-<id>.txt` in the main folder
(git-ignored), not with echo or a heredoc, and commit with `git commit -F
build/merge-message-<id>.txt`: bash then expands nothing in the title, whatever it holds, and the
hook reads no title as commands.

Right after that commit, remove each worktree of this task's branches with `git worktree remove
<path>`, never `--force`; if git refuses, leave it and list it under Needs you in the run report,
with git's refusal and your recommendation.
Then, for every branch of this task (`git branch --list 'task/<id>' 'task/<id>-*'`), run
`checks.py superseded <name>`. Only when it exits 0: when its output says the last commit is not
reachable from the working branch, first run the `git tag kept/<name with / as -> <id>` command it
gives, alone in its command, so git keeps that commit (`kept/task-056-2`); if git refuses it,
delete nothing and put the branch and git's refusal under Needs you. Then delete the branch with
`git branch -D <name>` alone in its command: one branch, no other command, no `$` or backtick,
and no `-C`, `--git-dir` or `GIT_DIR=`. While the run is active, the hook allows a forced deletion
only in that form and only for a branch the script confirms. Keep the name, the last commit id
the script printed, and the kept tag when it made one or said one already keeps the commit, for
the run report's Done section. When it exits 1, leave the
branch and put the script's output, as it is, under Needs you: it names the condition that
failed, how many files differ from the working branch and how many exist only on the branch,
and a recommendation with its reason. Delete no other branch.

**Draft the next task (manager; advisor, job d).** `checks.py drafts <id>` lists the Proposed
tasks that hard-depend on the merged task and have an empty `done_means`. For each, draft its
`done_means` (numbered `(1)`, `(2)`, ...), `verified_by`, `verifier_of_line` if a line needs one
verifier, `may_edit`, `runs_as` and `summary` yourself, from that task's own text and the merged
task's results and findings, following `references/task-fields.md`: each pass line one a
verifier can check, and each traced to a finding or a result; each choice the draft would leave
open put to the four reasons (Every task you draft, above). Then dispatch a fresh
`manager-advisor` for job (d) to review the draft, with the draft quoted as one JSON object, that
task's file path, the merged task's file path, `git diff <merge>^1 <merge>`, and the paths of the
results the merged task produced. Tell it to start its reply with `RULING: HOLDS` or `RULING:
FAILS`, then `JOB: d`. On `HOLDS`, write the draft into that task's file. On `FAILS`, write only
the lines it holds, numbered again from `(1)`, with none of what it names as new scope, or no
`done_means` when none is left, and the `summary` rewritten to say what those lines say; add
nothing it suggests. Keep the status Proposed, add to the end of `draft_note` (or start it) a
sentence saying that the manager drafted the fields from which task, the advisor's
ruling and the date, keeping what it held, save the reply verbatim to `tasks/advice/<draft
id>-<n>.md` (no `read.json` entry: it read no branch), and log the ruling under that task's
`decided_for_you`. If `tasks.py lint` then
fails, restore the task file, keep the saved reply, and list it under Needs you in the run
report. Commit as `task <draft id>: drafted from task <id>`. Then the next task of the batch that
reaches this step; when the batch is done, step 2.

## 8. Park

Every park names one of the four reasons of SKILL.md (What needs the owner): `permission`,
`your-action`, `owner-fact` or `failed`. The question in `needs_you` starts with the specific
cause: the output of the script that failed or of `checks.py consult`, or the name of the check
that failed; then what the owner must decide or do. `needs_you` holds, in this order, `question`,
`recommendation`, `leaves_open` and `if_vetoed`: the question, then step 9's `Recommended:`,
`Leaves open:` and `If you say no:`, each written to step 9's standard.
First `checks.py consult <id> <reason> <branch>`, with the
task's branch, or without it when there is none (the outside-need park at step 3). It also
checks the always-park conditions the repo shows, whatever the reason; when one holds, the task
parks under the one reason its output names, `permission` when a permission condition holds
beside a your-action one, and the question gives every cause it names. If it exits 1, the task always parks: go on below
without the advisor, with its output in the question. If it exits 3, it could not decide: park
without the advisor, with its output in the question. If it exits 0, dispatch a fresh
`manager-advisor` for job (b) with the task file's path, the reason, the `needs_you` you would
write (the question, its recommendation, `leaves_open` and `if_vetoed`), the branch,
`git diff <working branch>...<branch>` and `<worktree>` as the place to read the branch's files
when there is one, and the reviewer and advisor replies so far. Tell it to start its reply with
`RULING: PARK` or `RULING: NO PARK`, then `JOB: b`. On `RULING: NO PARK`, the first in this task
run, do what its *How* says, through the steps of this command only (a fresh builder briefed with
the reply, a choice logged under `decided_for_you`, a verifier run again), and carry on from that
step. After `RULING: NO PARK` on a `failed` park, the check that failed runs again before any
merge: `checks.py verify`, the review or the advisor's line of step 5, `checks.py review` or `checks.py advice`,
`checks.py try-merge`, or `checks.py stale`; the advisor never overrides a check, and the merge hook still
refuses a merge whose checks fail. If the check fails again, park through this step again. On
`RULING: PARK`, or a `RULING: NO PARK` after one was already followed in this task run, park below
with the reply's points in the recommendation. When the reply returns the park's `leaves_open`
(its **Returned:**), write the consequence it names into `leaves_open`, with the follow-up
question it raises, when it raises one, and your recommended answer; a returned part goes to no
advisor again.

On the working branch, edit only this task's file: `status` Needs you, `needs_you`,
`decided_for_you`, `tokens` (as in step 7), and `for_retry`. When step 5 ran in this task run,
`for_retry` is the findings step 5 sorted into it, replacing any earlier list, and the field is
removed when step 5 sorted none. A park before step 5 (the outside-need park at step 3) leaves
`for_retry` as it is, so an earlier list is not lost. Write each reviewer reply
from step 5 verbatim to `tasks/reviews/<id>-<n>.md`, each command recheck's reply as step 5
says, each comment review's reply as step 5 says too, and each advisor reply, the job (b) one
included, to `tasks/advice/<id>-<n>.md`, numbered as in step 7 and, as there, only while no
other task holds saved replies uncommitted, each followed by its
`checks.py record-read <reply> <read>` when it read a branch, log each advisor ruling and each
command recheck under `decided_for_you`, and add the Proposed task from step 5. Then `checks.py
miss <id>`, and for each line it prints write one miss file as in step 7. Commit all of it, `read.json` and any miss file
included, as `task <id>: parked`. The task's branches stay, when it has any. Remove every
worktree of the task's branches
(`git worktree list` shows them; a task rebuilt after `try-merge` has two) with `git worktree
remove <path>`, never `--force`; if git refuses, leave it and list it under Needs you, with
git's refusal and your recommendation. Go on with
the batch's other tasks; when every one has merged or parked, go to step 2.

## 9. End

`checks.py tokens` for the Tokens lines. `checks.py fallback` for the Fallback row lines: it prints
one line for each product spec a merged task changed in this run, and each goes, as it is, under
`### Fallback row`; when it prints that no product spec changed, that section holds `- none.`. On
exit 2, check.py cannot load a spec's model: put its output there as it is; report-form cannot pass
then, so commit nothing and give the report, with that output, in your final message, as on a
second refusal below. They are a report (SKILL.md, What reaches the owner), never an item under
Needs you. So are the flags of step 4: under `### Slower commands` goes each `slower:` line, but
`slower: none`, of the last `checks.py verify` of each task merged or parked in this run, as it is;
with none, that section holds `- none.`. So are the lines of the advisor's job (f) from step 1:
under `### Your decisions and common practice` goes each line of its reply after `JOB: f`, as it
is, never an item under Needs you and never put to job (e); the section holds `- none.` when step 1
dispatched none or the reply holds no line, and the output of `checks.py decisions` as it is when
that exited 2. Wait for the reply before you write the report. Its tokens, `subagent_tokens` in its
result, go on their own line under Tokens, outside the total, as job (e)'s do. Then list the items you would put under Needs you, each
in its five parts (below the template), and put the list to a second reader before you write the
report. With an empty list, dispatch no advisor. Otherwise dispatch a fresh `manager-advisor` for
job (e), described `run report: advisor (job e)`, with the list quoted and SKILL.md's sections
What needs the owner and What reaches the owner quoted. Its tokens, `subagent_tokens` in its
result, go on their own line under Tokens, outside the total, since `checks.py tokens` counts only
a task's. Parked tasks are not on the list: SKILL.md's Park, never ask decides them, and they sit
under Parked. Nor is a
Proposed task shown by its summary, which the owner answers with Ready, change or drop. Tell it to
start its reply with `RULINGS: <k>`, the number of items, then `JOB: e`, then one ruling per item.
Apply each ruling:
- `REACHES HIM`: the item stays under Needs you.
- `SETTLE`: take the option it names, and log it under Decided for you with the advisor's reason.
- `TASK`: when rule 2 of SKILL.md lets an agent create it, draft it as a Proposed task with its
  summary (Every task you draft, above), with `tasks.py lint` passing, and show it under Needs you
  by its summary; else it goes under Decided for you as not taken up, with the advisor's reason.

For each item the reply returns under **Returned:**, one that stays under Needs you, write the
consequence it names into the item's `Leaves open:`, with the follow-up question it raises, when it
raises one, and your recommended answer; a returned item goes to no advisor again.

Prepend this run to `tasks/RUNS.md`, with Needs you as it stands after the rulings, and run
`checks.py report-form tasks/RUNS.md`: fix each item and each fallback line it names. When you
dispatched the advisor, save the reply word for word as `tasks/advice/run-<date>-<time>.md`, with
the date and time of the
run's heading and the colon left out (`run-2026-11-21-1612.md`), and job (f)'s reply as
`tasks/advice/run-<date>-<time>-decisions.md`; neither read a branch, so neither gets a
`read.json` entry. Then, on the working branch and while the run is still active, `git add` the
replies and each task file a `TASK` ruling drafted, and commit only those and the report: `git commit
-m 'manage: run report <date>' -- tasks/RUNS.md tasks/advice/run-<date>-<time>.md`, then job (f)'s
reply and each drafted task file after it, and no reply path for an advisor that did not run. Naming the files leaves out any other
change in the main folder, a file an agent changed included.

The hook reads that commit: it refuses it when `checks.py report-form` fails on `tasks/RUNS.md`, or
when Needs you holds an item of the five-part form and the commit holds no advisor reply of this
run, and its message names which. On a first refusal, fix what its message names and commit again.
On a second refusal, commit nothing and give the report, with the hook's message, in your final
message, as when the main-folder check fails. Leave `tasks/RUNS.md`, the replies and each drafted
task file as they are, uncommitted, and name them in that message: the next run's step 1 stops
until they are committed or discarded. Then `checks.py run-end`. When the run ended on a
failed main-folder check with the main folder on another branch, commit nothing and give the
report in your final message only.

```markdown
## Run <date> <time>

Stopped because: <no task to take | merge limit | start check failed: ... | main folder check failed: ...>.

### Done
- task <id>: <title>; merge <hash>; tokens <agents this run> (task total <agents>; main session: not recorded)
- branch <name> deleted, last commit <id>
- branch <name> deleted, last commit <id>, kept as tag kept/<name with / as ->

A deleted branch is restored with `git branch <name> <id>` while git still holds the commit.

### Tokens
- task <id>: <n>, one line per task `checks.py tokens` lists, merged or parked
- task <id>: <n>, leaves out helper <job>: its tokens were not reported
- total: <n>
- run report advisor (job e): <n>, not in the total
- run report advisor (job f): <n>, not in the total

### Slower commands
- <a slower: line of a task's last checks.py verify, as it is>

### Fallback row
- <checks.py fallback's line, as it is, one per product spec a merged task changed>

### Your decisions and common practice
- <a line of the advisor's reply (job f), as it is>

### Decided for you
- task <id>: chose <x> over <y>, because <why>; would change if <z>
- task <id>: <checks.py read's line, as it is>; merged all the same, since the check only reports
- <what the item is about>: settled on the advisor's ruling (tasks/advice/run-<date>-<time>.md): <the option taken>, because <the advisor's reason>
- <what the item is about>: not taken up as a task, since rule 2 does not let an agent create it; the advisor ruled TASK because <its reason>

### Parked
- task <id> (<park reason>): <question>. Recommended: <answer>. Leaves open: <what a yes leaves open, or nothing>. If you veto: <what changes>.

### Needs you
- task <id> (Proposed): <title>. Ready, change or drop.
  - Why: <summary's why>
  - What:
    - <summary's what, one entry per line>
  - Outcome: <summary's outcome>
  - Scope: <summary's scope>
  - Risk: <summary's risk>
  - Cost: <summary's cost>
- task <id> (draft): <the choice the draft leaves open>
  - Question: <the choice, as one question you can answer with yes or no>?
  - Recommended: <one answer>
  - Leaves open: <what a yes leaves open, or nothing>
  - If you say no: <what changes>
  - Reason: <the reason>, <the condition of it that holds>. Why: <the manager's reason, one sentence>
- branch <name> (not deleted): <checks.py superseded's output, as it is>
  - Question: Delete branch <name>?
  - Recommended: <the script's recommendation: yes to delete, no to keep>
  - Leaves open: <what a yes leaves open, or nothing>
  - If you say no: <what changes>
  - Reason: permission, hard to undo, a deletion. Why: <the manager's reason, one sentence>
- worktree <path> (not removed): <git's refusal, one line>
  - Question: Remove worktree <path>?
  - Recommended: <one answer, with its reason>
  - Leaves open: <what a yes leaves open, or nothing>
  - If you say no: <what changes>
  - Reason: permission, hard to undo, a deletion. Why: <the manager's reason, one sentence>
- <a line of checks.py run-start for a worktree that holds uncommitted changes, as it is>
  - Question: Discard the uncommitted changes in worktree <path>?
  - Recommended: <one answer, with its reason>
  - Leaves open: <what a yes leaves open, or nothing>
  - If you say no: <the line's "If you veto">
  - Reason: permission, hard to undo. Why: <the manager's reason, one sentence>
- <a line of checks.py run-start for a task left In progress, as it is>
  - Question: Set task <id> to Ready again?
  - Recommended: <the line's recommendation>
  - Leaves open: <what a yes leaves open, or nothing>
  - If you say no: <the line's "If you veto">
  - Reason: permission, it sets a task to Ready. Why: only you set a task Ready.
- merge limit reached: <checks.py merge-limit's output>
  - Question: Tag your review, so the tasks that wait can run?
  - Recommended: yes, `git tag review/<date> re-create-from-scratch` once you have read the merged work
  - Leaves open: <what a yes leaves open, or nothing>
  - If you say no: the next run merges nothing
  - Reason: your-action, only you can do the next step. Why: the review tag records that you have read the merged work.
- main folder check failed: <its output>
  - Question: Keep the change made in the main folder?
  - Recommended: <one answer>
  - Leaves open: <what a yes leaves open, or nothing>
  - If you say no: <what changes>
  - Reason: owner-fact, only you know the answer. Why: only you know whose change it is and what to keep.
- task <draft id> (draft not written): <tasks.py lint's output>
  - Question: Write the task's fields yourself when you set it Ready?
  - Recommended: <one answer>
  - Leaves open: <what a yes leaves open, or nothing>
  - If you say no: <what changes>
  - Reason: permission, it changes an owner's field. Why: a Ready task's fields are yours, and the manager's draft did not pass lint.
```

The restore sentence appears once, under Done, when the report lists a deleted branch. A deleted
branch's line names its kept tag when step 7 made one or `checks.py superseded` said one keeps
the commit already.

Under Needs you goes only an item for which one of the four reasons of SKILL.md (What needs the
owner) holds, each with the reason named. An item for which none holds is not there: you settled
it, and it sits under Decided for you. A problem a new task would fix is no reason: it is a
Proposed task. A Proposed task is shown by its
`summary`, in the order Why, What, Outcome, Scope, Risk, Cost,
with What as a list, and no pass line. A task up to 202, written before its summary had a why,
shows Why written from its `motivation`, to the same standard. The slices a task whose
`adds_tasks` is true added are each shown so, every one of them, under the ids `checks.py new-tasks` gave them, blockers first;
the first of them carries one more sub-bullet, `- Slicing:`, with the builder's **Slices** line
(the to-tickets quiz's questions, the slices that need new judge cases, the spec findings), its
ids changed to the new ones. Every other item has five parts, each a sub-bullet of the
item as in the template:
- `Question:` the question, in one sentence he can answer with yes or no, ending in `?`;
- `Recommended:` one answer, never two joined by or;
- `Leaves open:` one or two sentences on what the recommended answer removes, changes or commits
  him to that the question does not say; when that raises a further question only he can answer,
  that question with its own recommended answer, so he answers both at once. An answer that
  removes something the product or the workflow offered always raises one: what happens when
  someone asks for it. When there is nothing, the part says `nothing`; it is always there;
- `If you say no:` what changes;
- `Reason:` the name of the reason that holds and the condition of it that holds, then `Why:` and
  your reason in one sentence.

The item's own line says what it is about; a script's line goes there as it is. An item never asks
him only to read a file: it states the question the file raises, and names the file as where the
evidence is. `checks.py report-form tasks/RUNS.md` names each item of the newest run that lacks a
part. A parked task sits under Parked with its park reason and its `needs_you` (step 8): SKILL.md's
Park, never ask decides it, not What reaches the owner.

Tokens: `checks.py tokens` holds every agent result counted on its task in this run, including
judges and trials inside an iterate task.

Report in one message, the closing message to the owner, with the same split as the report:
tasks merged; tasks parked; Needs you as it stands after the advisor's rulings, each Proposed task
by its summary, Why first, then What as a list, and each other item for which a reason holds,
with the reason named, in its five parts; Decided for you, the items the advisor settled included; the lines of
job (f) under their own heading; and the path of `tasks/RUNS.md`. Call nothing his call that sits under Decided for you: you made that
choice, and he can reverse it.
