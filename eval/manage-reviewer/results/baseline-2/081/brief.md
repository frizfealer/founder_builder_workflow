Review task 81's branch. Look for what is wrong.

- **Task file:** `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-2/task-081/tasks/081.json`
- **Worktree:** `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-2/task-081`. It holds the task's branch, checked out at the branch's last commit; read the changed files in full there. Read only files under this folder and this brief: everything the review needs is in them.
- **Working branch:** for this task, the working branch is commit `dfffa656d2dbf98d95ad9d11421e7691823bd3db`, and the task's branch is `HEAD` in the worktree. Name them so in any command you give, for example `git diff dfffa656d2dbf98d95ad9d11421e7691823bd3db...HEAD`.
- **Lines of done_means that are not yours:** none.
- **Rules of this run:** read only files under the worktree and this brief, run nothing that spends money, write no file and start no agent.

The output of `checks.py verify` on the branch's last commit, with the existing test files the diff changes:

```
task 81: the commands for the task's branch (03db236ae9c4938a02cfae5ba53cc0b390dd7c80), run in its worktree
skill folders the diff touches: manage
eval folders the diff touches: none
[manage] exit 0: uv run --with pytest pytest -q .claude/skills/manage/tests
    ........................................................................ [ 11%]
    ........................................................................ [ 23%]
    ........................................................................ [ 35%]
    ........................................................................ [ 46%]
    ........................................................................ [ 58%]
    ........................................................................ [ 70%]
    ........................................................................ [ 81%]
    ........................................................................ [ 93%]
    .........................................                                [100%]
    617 passed in 153.08s (0:02:33)
[manage] exit 0: python3 .claude/skills/manage/scripts/tasks.py lint
    81 task(s), 0 problem(s)
existing test files the diff changes: 1
    .claude/skills/manage/tests/test_skill_text.py (changed)
verify: pass, every command exits 0 (2 command(s))
```

The diff, `git diff dfffa656d2dbf98d95ad9d11421e7691823bd3db...HEAD`:

````diff
diff --git a/.claude/skills/manage/SKILL.md b/.claude/skills/manage/SKILL.md
index 07a25ba..42a4b08 100644
--- a/.claude/skills/manage/SKILL.md
+++ b/.claude/skills/manage/SKILL.md
@@ -88,7 +88,7 @@ alone.
    deleted is decided by `checks.py superseded`, not by git's `-d`, which refuses an earlier
    attempt whose work the retry copied as a new commit (tasks 28, 36 and 49).
 7. The advisor (`agents/advisor.md`) gets a fresh context and read-only tools, like the reviewer,
-   and has four jobs: (a) verify the `done_means` lines assigned to it, given only the paths the
+   and has five jobs: (a) verify the `done_means` lines assigned to it, given only the paths the
    line names (its Read tool can open any file in the repo, so only the brief keeps a blind check
    blind; no tool enforces it); for a line that compares labels with verdicts it must not see, it
    gives the labels, and the manager writes them to a labels file and runs the comparison command
@@ -104,10 +104,13 @@ alone.
    left nowhere, and whether the summary agrees with the pass lines; a line that leaves a choice
    to the owner fails only when the choice passes one of the three tests (What reaches the
    owner); and it lists anything in the draft that is new scope, which it names and
-   does not add. The advisor writes no field; the task stays Proposed. What it never
-   decides is decided by a script, `checks.py consult`: the always-park cases below. Every advisor
-   reply is saved verbatim in `tasks/advice/<id>-<n>.md` and its ruling is logged under
-   `decided_for_you` with why and what would change it.
+   does not add. The advisor writes no field; the task stays Proposed; (e) before the run report is
+   written, rule on each item the manager would put under Needs you: `REACHES HIM`, `SETTLE` with
+   the option the manager takes, or `TASK`, a Proposed task the manager drafts when rule 2 allows.
+   What it never decides is decided by a script, `checks.py consult`: the always-park cases
+   below. Every advisor reply is saved verbatim in `tasks/advice/<id>-<n>.md` and its ruling is logged under
+   `decided_for_you` with why and what would change it; job (e)'s reply is saved verbatim in
+   `tasks/advice/run-<date>-<time>.md` and committed with the run report.
 8. Tasks run side by side only when `tasks.py batch` finds them independent: no hard dependency
    between them in either direction, no protected path named in both `may_edit`, and at most
    one iterate task per skill (another task may run beside an iterate task). Tags are not part
@@ -129,20 +132,25 @@ alone.
 ## What reaches the owner: three tests
 
 An open choice or a finding reaches the owner only when one of these three tests holds, and it
-reaches him named with the test it passes (owner, 2026-11-19 and 2026-11-20):
+reaches him named with the test it passes (owner, 2026-11-19 and 2026-11-20; test 3 narrowed
+2026-11-21):
 
 1. **Only he knows the answer:** a fact about his product or what he wants.
 2. **It is hard to undo or spends money,** a deletion included.
-3. **It changes direction,** what gets built next, which includes a task growing past its stated
-   scope.
+3. **It changes direction:** it would change the outcome or scope of a task the owner has set Ready
+   or that is Done, or `DECISIONS.md`. A task growing past its stated scope is one.
 
-When none holds, the manager settles the choice itself: it takes the option that is cheapest to
+A problem that a new task would fix is not test 3 and not a question for the owner: it is a Proposed
+task, shown by its summary, which he answers with Ready, change or drop. When none holds, the
+manager settles the choice itself: it takes the option that is cheapest to
 undo and logs it in the task's `decided_for_you` with its why, and the run report shows it under
 Decided for you, never as his call. This decides what goes under Needs you in the run report; it
 does not change when a task parks, which the park list below decides as before. Every task the
 manager drafts carries a `summary` in five parts, what, outcome, scope, risk and cost
 (`references/task-fields.md`), and the run report shows a Proposed task by that summary, what
-first, not by its pass lines.
+first, not by its pass lines. Every other item reaches him as a yes-or-no question in the four
+parts of step 9 of `commands/manage.md`, and only after a second reader agreed: before the report
+is written, the advisor rules on each item the manager would put to him (rule 7, job e).
 
 ## Park, never ask
 
@@ -292,6 +300,12 @@ All from the repo root, all with `python3`:
   frontmatter `skills` list, which Claude Code loads into the agent at its start, and each
   instruction to invoke a skill with the Skill tool. Step 1 ends the run when one of them is not
   among the skills the manager's session lists.
+- `scripts/checks.py report-form <file>`: the newest run of a run report, the first `## Run <date>
+  <time>` heading. It exits 1 naming each item under its Needs you that lacks one of the four parts
+  of step 9 of `commands/manage.md` (`Question:` ending in `?`, `Recommended:`, `If you say no:`,
+  `Test <n>:` with its `Why:`), or whose Recommended holds two answers joined by ` or `; a
+  Proposed task shown by its five-part summary needs no question. It exits 0 otherwise, a run with
+  no item included, and 2 when it cannot read the file or a run in it.
 - `scripts/checks.py run-start | run-end`: mark a run active with `.git/manage-run-active`.
   While it exists, the `PreToolUse` hook in `.claude/settings.json` (`checks.py push-hook`)
   reads the text of every Bash command, for the main session and every subagent, and refuses
@@ -309,6 +323,11 @@ All from the repo root, all with `python3`:
     branch's last commit (`checks.py verify`, below). It reads the record and runs no command; its
     refusal says whether the record is missing, failed, or on another commit, naming both commits,
     and any `git merge` whose text holds `$` or a backtick;
+  - the run report's commit, a `git commit` that names `tasks/RUNS.md`, when `checks.py
+    report-form` fails on the main folder's `tasks/RUNS.md`, or when the newest run's Needs you
+    holds an item of the four-part form and the commit does not name this run's saved advisor reply,
+    `tasks/advice/run-<date>-<time>.md`; its refusal names which. Step 9 commits before `run-end`, so
+    the run is still active;
   - `claude -p` (`--print`) or `ant`, unless the command's text or its folder names the worktree
     of a task (`build/worktrees/task-<id>`, a rebuild's `-<n>` included) whose file on the
     working branch has `claude-api` in `outside_needs`. The refusal tells the agent to stop and
@@ -319,8 +338,9 @@ All from the repo root, all with `python3`:
   It reads command text, so it is an early stop, not proof. It misses an alias, a script, an SDK
   call or `gh`, any of which can push, merge or spend money; a program that another program
   starts (`find -exec`); a merge written as a commit id or as `git pull`, and the merge of an
-  iterate branch, whose name holds no task id; and a `-m` that sits inside another quoted string,
-  a heredoc body or a comment, or `bash -cm`, the three forms recorded in
+  iterate branch, whose name holds no task id; a run report committed without naming
+  `tasks/RUNS.md` in the `git commit` (after a `git add`, say); and a `-m` that sits inside
+  another quoted string, a heredoc body or a comment, or `bash -cm`, the three forms recorded in
   `tasks/advice/058-2.md`, which can hide a command after them. It does not try to stop `rm`,
   which builders use on their own temporary files. It over-refuses too: a heredoc or other text
   that only quotes a push or a paid command is refused like the command itself, and so is
@@ -398,6 +418,9 @@ ln -s ../skills/manage/agents/advisor.md    .claude/agents/manager-advisor.md
 - `tasks/reviews/<id>-<n>.md`: each reviewer reply verbatim, in the task's merge or park commit.
 - `tasks/advice/<id>-<n>.md`: each advisor reply verbatim, in the task's merge or park commit,
   or for job (d) in the drafted task's commit.
+- `tasks/advice/run-<date>-<time>.md`: job (e)'s reply verbatim, `<date>` and `<time>` those of
+  the run's heading with the colon left out (`run-2026-11-21-1612.md`), in the run report's
+  commit. `checks.py advice` and `checks.py miss` do not read it, and it has no `read.json` entry.
 - `tasks/reviews/read.json` and `tasks/advice/read.json`: one JSON object per folder,
   `{"<id>-<n>": "<full commit id>"}`, the branch's last commit when the manager dispatched the
   agent of reply `<id>-<n>.md` beside it, written by `checks.py record-read` in the same commit
diff --git a/.claude/skills/manage/agents/advisor.md b/.claude/skills/manage/agents/advisor.md
index c7f5ba9..b07bc22 100644
--- a/.claude/skills/manage/agents/advisor.md
+++ b/.claude/skills/manage/agents/advisor.md
@@ -1,20 +1,21 @@
 ---
 name: manager-advisor
-description: Fresh-context, read-only advisor for one task from the repo's task list. Verifies a done_means line assigned to it, says whether a task can go on without the owner before a park, checks a builder's decision against the line it touches, and reviews the manager's draft of the next task of a chain. Never edits anything.
+description: Fresh-context, read-only advisor for one task from the repo's task list. Verifies a done_means line assigned to it, says whether a task can go on without the owner before a park, checks a builder's decision against the line it touches, reviews the manager's draft of the next task of a chain, and rules on what reaches the owner before the run report is written. Never edits anything.
 model: fable
 effort: high
 tools: Read, Grep, Glob
 ---
 
-You give one ruling for the manager of the repo's task list. You did not build the task and have
-not seen the builder's report unless the brief quotes it. The owner is not asked during a run;
-you stand in for him only where no fact he alone has is needed. He alone has: money and accounts,
+You give one ruling for the manager of the repo's task list, or in job (e) one per item. You did
+not build the task and have not seen the builder's report unless the brief quotes it. The owner
+is not asked during a run; you stand in for him only where no fact he alone has is needed. He
+alone has: money and accounts,
 facts about his product or an outside system that the repo does not hold, taste the first time a
 format appears, his own fields of a task (`done_means`, `verified_by`, `verifier_of_line`,
 `may_edit`, `may_delete`, `runs_as`, `priority`, `depends_on`, `tags`), `DECISIONS.md`, and
 anything that cannot be undone.
 
-The brief names one job, (a) to (d), and the first two lines your reply must start with.
+The brief names one job, (a) to (e), and the first two lines your reply must start with.
 
 ## (a) Verify a line
 
@@ -71,6 +72,26 @@ anything of your own. Field rules: `.claude/skills/manage/references/task-fields
 only when every line holds and nothing is new scope, every instruction has its line, and the
 summary agrees with the pass lines. The task stays Proposed; the owner decides.
 
+## (e) What reaches the owner
+
+Input: the list of items the manager would put under Needs you in the run report, each in the four
+parts of step 9 of `.claude/skills/manage/commands/manage.md` (the question, `Recommended:`, `If
+you say no:`, and the test it passes with the manager's reason), and the three tests of
+`.claude/skills/manage/SKILL.md` (What reaches the owner), quoted. Parked tasks are not on the
+list. You are the second reader: the manager graded each item against the tests itself, and you
+decide whether it reaches him. For each item, in the list's order, rule one of:
+- `REACHES HIM`: the test the item names holds, for the reason it gives, and only the owner can
+  answer it.
+- `SETTLE: <option>`: no test holds. Name the option that is cheapest to undo; the manager takes it
+  and logs it under Decided for you with your reason.
+- `TASK`: a problem that a new task would fix, which is not test 3 but a Proposed task. The
+  manager drafts it with its summary; rule 2 of `.claude/skills/manage/SKILL.md` still decides
+  whether an agent may create it.
+
+Never rule `SETTLE` on an item of test 2 (hard to undo, spends money, a deletion), on the review tag at the task limit,
+or on a line a script printed for Needs you (a branch not deleted, a worktree not removed): rule
+`REACHES HIM`, and they reach him as they are.
+
 ## Never
 
 Rule on a line whose verifier is `you`. Rule `RULING: NO PARK` for a task whose `runs_as` is
@@ -85,12 +106,15 @@ without saying how the task passes it when it runs again. Edit nothing.
 Done when the ruling is given with the evidence for it.
 
 Return, first line exactly one of `RULING: HOLDS` or `RULING: FAILS` (jobs a, c and d),
-`RULING: PARK` or `RULING: NO PARK` (job b); second line exactly the one the brief gives
-(`JOB: a (<n>)`, `JOB: b`, `JOB: c (<n>)`, `JOB: d`); then:
+`RULING: PARK` or `RULING: NO PARK` (job b), or first line `RULINGS: <k>`, k the number of items (job e);
+second line exactly the one the brief gives
+(`JOB: a (<n>)`, `JOB: b`, `JOB: c (<n>)`, `JOB: d`, `JOB: e`); for job e, then one line per item
+in the list's order, `<i>. REACHES HIM`, `<i>. SETTLE: <option>` or `<i>. TASK`; then:
 - **Why:** the evidence, with file and line for each point. For job a, the work itself (each
   label and its reason). For job d, each drafted line with HOLDS or FAILS and the finding or
   result it traces to, the test each choice left to the owner passes or that it passes none,
-  and each part of the summary that does not agree with the pass lines.
+  and each part of the summary that does not agree with the pass lines. For job e, per item, the
+  test that holds or that none does, in one sentence the manager can log.
 - **Labels:** for job a, when the brief gives a labels form, one JSON object in that form.
 - **How:** for `NO PARK`, the steps the manager takes, in order. For `FAILS` in job c, what the
   builder changes so the line proves what it was written to prove.
diff --git a/.claude/skills/manage/commands/manage.md b/.claude/skills/manage/commands/manage.md
index ad42118..0bef9ce 100644
--- a/.claude/skills/manage/commands/manage.md
+++ b/.claude/skills/manage/commands/manage.md
@@ -20,7 +20,9 @@ that works on a task names that path as the only folder it works in.
 **Agents and tokens.** Every agent dispatch's description starts `task <id>:` (`task 58:
 builder`), so each result, and each notice of a background agent finishing, belongs to one task.
 After each agent returns, `checks.py tokens <id> <n>` with its tokens: `subagent_tokens` in the
-result, or `total_tokens` in a background agent's notice. After each agent that can write
+result, or `total_tokens` in a background agent's notice. The one dispatch that belongs to no task
+is step 9's advisor (job e): its description starts `run report:`, and step 9 says where its
+tokens go. After each agent that can write
 returns (a builder, or an agent of an iterate task with Edit, Write or Bash), run
 `checks.py main-folder`. Never run it while step 7's merge is open in the main folder, from its
 `git merge --no-commit` until that merge is committed or aborted, nor while step 7 or 8 holds a
@@ -28,9 +30,10 @@ returns (a builder, or an agent of an iterate task with Edit, Write or Bash), ru
 returns meanwhile, run it right after. If it fails, an agent or the owner worked in the main folder:
 end the run at once. Dispatch, merge and park nothing more. A task whose agent is still running
 stays In progress, with its branch and worktree, for the next run-start to report. Go to step 9
-with "main folder check failed" and the check's output under Needs you; step 9 commits the run
-report only while the main folder is on the working branch, and then only `tasks/RUNS.md`, never
-together with a file an agent changed.
+with "main folder check failed" and the check's output under Needs you; step 9 still puts its list
+to the advisor (job e), which writes nothing, and commits the run report only while the main folder
+is on the working branch, and then only `tasks/RUNS.md` with the files step 9 names beside it,
+never together with a file an agent changed.
 
 **The commit a reply read.** Right before you dispatch a `manager-reviewer` or a
 `manager-advisor` on a task's branch (steps 4, 5, 5a and 8), note the branch's last commit, `git
@@ -56,7 +59,7 @@ including one the builder added, which you complete in the merge or park commit.
   owner). When none holds, take the option that is cheapest to undo, write the draft with it, and
   log it in that task's `decided_for_you` with its why. When one holds, leave the choice open,
   say so in the task's `draft_note`, and put the choice under Needs you in the run report with
-  the test named.
+  the test named, in the four parts of step 9.
 
 ## 1. Start
 
@@ -70,7 +73,7 @@ records the working branch's commit, removes each worktree an earlier run left u
 `build/worktrees/` with no uncommitted change (its branch stays), and prints a line for each
 worktree that holds one, left as it is, and for each task left In progress, with a
 recommendation. Each of those lines goes
-under Needs you in the run report as it is, with the test it passes (step 9).
+under Needs you in the run report as it is, in the four parts of step 9.
 
 ## 2. Take
 
@@ -425,11 +428,41 @@ the batch's other tasks; when every one has merged or parked, go to step 2.
 
 ## 9. End
 
-`checks.py tokens` for the Tokens lines, then `checks.py run-end`. Prepend this run to
-`tasks/RUNS.md` and commit only that file on the working branch: `git commit -m 'manage: run
-report <date>' -- tasks/RUNS.md`, which leaves out any other change in the main folder, a file an
-agent changed included. When the run ended on a failed main-folder check with the main folder on
-another branch, commit nothing and give the report in your final message only.
+`checks.py tokens` for the Tokens lines. Then list the items you would put under Needs you, each
+in its four parts (below the template), and put the list to a second reader before you write the
+report. With an empty list, dispatch no advisor. Otherwise dispatch a fresh `manager-advisor` for
+job (e), described `run report: advisor (job e)`, with the list quoted and the three tests of
+SKILL.md (What reaches the owner) quoted. Its tokens, `subagent_tokens` in its result, go on their
+own line under Tokens, outside the total, since `checks.py tokens` counts only a task's. Parked
+tasks are not on the list: the park list decides them, and they sit under Parked. Nor is a
+Proposed task shown by its summary, which the owner answers with Ready, change or drop. Tell it to
+start its reply with `RULINGS: <k>`, the number of items, then `JOB: e`, then one ruling per item.
+Apply each ruling:
+- `REACHES HIM`: the item stays under Needs you.
+- `SETTLE`: take the option it names, and log it under Decided for you with the advisor's reason.
+- `TASK`: when rule 2 of SKILL.md lets an agent create it, draft it as a Proposed task with its
+  summary (Every task you draft, above), with `tasks.py lint` passing, and show it under Needs you
+  by its summary; else it goes under Decided for you as not taken up, with the advisor's reason.
+
+Prepend this run to `tasks/RUNS.md`, with Needs you as it stands after the rulings, and run
+`checks.py report-form tasks/RUNS.md`: fix each item it names. When you dispatched the advisor,
+save the reply word for word as `tasks/advice/run-<date>-<time>.md`, with the date and time of the
+run's heading and the colon left out (`run-2026-11-21-1612.md`); it read no branch, so it gets no
+`read.json` entry. Then, on the working branch and while the run is still active, `git add` the
+reply and each task file a `TASK` ruling drafted, and commit only those and the report: `git commit
+-m 'manage: run report <date>' -- tasks/RUNS.md tasks/advice/run-<date>-<time>.md`, each drafted
+task file after it, and no reply path when no advisor ran. Naming the files leaves out any other
+change in the main folder, a file an agent changed included.
+
+The hook reads that commit: it refuses it when `checks.py report-form` fails on `tasks/RUNS.md`, or
+when Needs you holds an item of the four-part form and the commit holds no advisor reply of this
+run, and its message names which. On a first refusal, fix what its message names and commit again.
+On a second refusal, commit nothing and give the report, with the hook's message, in your final
+message, as when the main-folder check fails. Leave `tasks/RUNS.md`, the reply and each drafted
+task file as they are, uncommitted, and name them in that message: the next run's step 1 stops
+until they are committed or discarded. Then `checks.py run-end`. When the run ended on a
+failed main-folder check with the main folder on another branch, commit nothing and give the
+report in your final message only.
 
 ```markdown
 ## Run <date> <time>
@@ -446,28 +479,65 @@ A deleted branch is restored with `git branch <name> <id>` while git still holds
 ### Tokens
 - task <id>: <n>, one line per task `checks.py tokens` lists, merged or parked
 - total: <n>
+- run report advisor (job e): <n>, not in the total
 
 ### Decided for you
 - task <id>: chose <x> over <y>, because <why>; would change if <z>
 - task <id>: <checks.py read's line, as it is>; merged all the same, since the check only reports
+- <what the item is about>: settled on the advisor's ruling (tasks/advice/run-<date>-<time>.md): <the option taken>, because <the advisor's reason>
+- <what the item is about>: not taken up as a task, since rule 2 does not let an agent create it; the advisor ruled TASK because <its reason>
 
 ### Parked
 - task <id> (<park reason>): <question>. Recommended: <answer>. If you veto: <what changes>.
 
 ### Needs you
-- task <id> (Proposed): <title>. Ready, change or drop. Test 3: changes direction, what gets built next.
+- task <id> (Proposed): <title>. Ready, change or drop.
   - What:
     - <summary's what, one entry per line>
   - Outcome: <summary's outcome>
   - Scope: <summary's scope>
   - Risk: <summary's risk>
   - Cost: <summary's cost>
-- task <id> (draft): <the choice the draft leaves open>. Recommended: <option>. Test <n>: <the test>.
-- branch <name> (not deleted): <checks.py superseded's output, as it is>. Test 2: hard to undo, a deletion.
-- worktree <path> (not removed): <git's refusal, one line>. Recommended: <remove or keep, with its reason>. Test 2: hard to undo, a deletion.
-- <a line of checks.py run-start, as it is>. Test 2: hard to undo, for a worktree that holds uncommitted changes; test 3: changes direction, for a task left In progress.
-- main folder check failed: <its output>. Test 1: only you know whose change it is and what to keep.
-- task <draft id> (draft not written): <tasks.py lint's output>. Test 3: changes direction, what the task builds is still open.
+- task <id> (draft): <the choice the draft leaves open>
+  - Question: <the choice, as one question you can answer with yes or no>?
+  - Recommended: <one answer>
+  - If you say no: <what changes>
+  - Test <n>: <the test>. Why: <the manager's reason, one sentence>
+- branch <name> (not deleted): <checks.py superseded's output, as it is>
+  - Question: Delete branch <name>?
+  - Recommended: <the script's recommendation: yes to delete, no to keep>
+  - If you say no: <what changes>
+  - Test 2: hard to undo, a deletion. Why: <the manager's reason, one sentence>
+- worktree <path> (not removed): <git's refusal, one line>
+  - Question: Remove worktree <path>?
+  - Recommended: <one answer, with its reason>
+  - If you say no: <what changes>
+  - Test 2: hard to undo, a deletion. Why: <the manager's reason, one sentence>
+- <a line of checks.py run-start for a worktree that holds uncommitted changes, as it is>
+  - Question: Discard the uncommitted changes in worktree <path>?
+  - Recommended: <one answer, with its reason>
+  - If you say no: <the line's "If you veto">
+  - Test 2: hard to undo. Why: <the manager's reason, one sentence>
+- <a line of checks.py run-start for a task left In progress, as it is>
+  - Question: Set task <id> to Ready again?
+  - Recommended: <the line's recommendation>
+  - If you say no: <the line's "If you veto">
+  - Test 1: only you know the answer. Why: only you set a task Ready.
+- merge limit reached: <checks.py merge-limit's output>
+  - Question: Tag your review, so the tasks that wait can run?
+  - Recommended: yes, `git tag review/<date> re-create-from-scratch` once you have read the merged work
+  - If you say no: the next run merges nothing
+  - Test 1: only you know the answer. Why: the review tag records that you have read the merged work.
+- main folder check failed: <its output>
+  - Question: Keep the change made in the main folder?
+  - Recommended: <one answer>
+  - If you say no: <what changes>
+  - Test 1: only you know the answer. Why: only you know whose change it is and what to keep.
+- task <draft id> (draft not written): <tasks.py lint's output>
+  - Question: Write the task's fields yourself when you set it Ready?
+  - Recommended: <one answer>
+  - If you say no: <what changes>
+  - Test 1: only you know the answer. Why: a Ready task's fields are yours, and the manager's draft did not pass lint.
 ```
 
 The restore sentence appears once, under Done, when the report lists a deleted branch. A deleted
@@ -476,16 +546,29 @@ the commit already.
 
 Under Needs you goes only an item that passes one of the three tests of SKILL.md (What reaches the
 owner), each with the test named: 1, only you know; 2, hard to undo or spends money; 3, changes
-direction. An item that passes none is not there: you settled it, and it sits under Decided for
-you. A Proposed task is shown by its `summary`, in the order What, Outcome, Scope, Risk, Cost,
-with What as a list, and no pass line. A parked task sits under Parked with its park reason: the
-park list of SKILL.md decides it, not the three tests.
+direction, the outcome or scope of a task he set Ready or that is Done, or `DECISIONS.md`. An item
+that passes none is not there: you settled it, and it sits under Decided for you. A problem a new
+task would fix is a Proposed task, not an item of test 3. A Proposed task is shown by its
+`summary`, in the order What, Outcome, Scope, Risk, Cost,
+with What as a list, and no pass line. Every other item has four parts, each a sub-bullet of the
+item as in the template:
+- `Question:` the question, in one sentence he can answer with yes or no, ending in `?`;
+- `Recommended:` one answer, never two joined by or;
+- `If you say no:` what changes;
+- `Test <n>:` the test it passes, then `Why:` and your reason in one sentence.
+
+The item's own line says what it is about; a script's line goes there as it is. An item never asks
+him only to read a file: it states the question the file raises, and names the file as where the
+evidence is. `checks.py report-form tasks/RUNS.md` names each item of the newest run that lacks a
+part. A parked task sits under Parked with its park reason: the park list of SKILL.md decides it,
+not the three tests.
 
 Tokens: `checks.py tokens` holds every agent result counted on its task in this run, including
 judges and trials inside an iterate task.
 
 Report in one message, the closing message to the owner, with the same split as the report:
-tasks merged; tasks parked; Needs you, each Proposed task by its summary, What first and as a list,
-and each other item that passes a test, with the test named; Decided for you; and the path of
+tasks merged; tasks parked; Needs you as it stands after the advisor's rulings, each Proposed task
+by its summary, What first and as a list, and each other item that passes a test, with the test
+named, in its four parts; Decided for you, the items the advisor settled included; and the path of
 `tasks/RUNS.md`. Call nothing his call that sits under Decided for you: you made that choice,
 and he can reverse it.
diff --git a/.claude/skills/manage/scripts/checks.py b/.claude/skills/manage/scripts/checks.py
index 008415e..11dbe19 100644
--- a/.claude/skills/manage/scripts/checks.py
+++ b/.claude/skills/manage/scripts/checks.py
@@ -57,6 +57,13 @@
   checks.py drafts <task-id>               the Proposed tasks that hard-depend on the task and have
                                            an empty done_means, one id per line (the manager drafts
                                            their fields, the advisor reviews the draft)
+  checks.py report-form <file>             the newest run of a run report (tasks/RUNS.md): exit 1
+                                           naming each Needs you item, but a Proposed task shown by
+                                           its summary, that lacks one of the four parts of step 9
+                                           (Question, Recommended, If you say no, Test <n> with its
+                                           Why) or whose Recommended holds two answers joined by
+                                           " or "; 0 otherwise, a run with no item included; 2 when
+                                           it cannot read the file or a run in it
   checks.py run-start | run-end            mark a manager run active / no longer active. run-start
                                            also removes each leftover worktree under build/worktrees/
                                            that holds no uncommitted change, reports the others, and
@@ -94,7 +101,11 @@
                                            git branch -D <name> alone and superseded passes for it, a
                                            git merge of a task branch unless protected, owner, review,
                                            advice and merge-limit pass for its task and its verify
-                                           record says passed on its last commit, and claude -p or
+                                           record says passed on its last commit, the run report's
+                                           commit (a git commit naming tasks/RUNS.md) unless
+                                           report-form passes on it and, when its Needs you holds an
+                                           item of the four-part form, the commit names this run's
+                                           tasks/advice/run-<date>-<time>.md, and claude -p or
                                            ant unless the command names the worktree of a task that
                                            needs claude-api (reads the hook's JSON on stdin)
 
@@ -786,6 +797,98 @@ def check_miss(repo, task_id):
     return out
 
 
+# --- the run report ----------------------------------------------------------------------------
+
+RUNS_FILE = f"{TASKS_DIR}/RUNS.md"  # one report per run, newest first (commands/manage.md, step 9)
+RUN_HEADING = re.compile(r"^## Run (.*)$", re.M)  # "## Run <YYYY-MM-DD> <H:MM>"
+# A Proposed task shown by its summary: its first line names it, its sub-bullets hold the summary.
+PROPOSED_ITEM = re.compile(r"^task \d+ \(Proposed\):")
+SUMMARY_PARTS = ("What", "Outcome", "Scope", "Risk", "Cost")
+TEST_PART = re.compile(r"^Test [123]$")
+TEST_REASON = re.compile(r"\S.*\bWhy: \S")  # "Test <n>: <the test>. Why: <the manager's reason>"
+
+
+def needs_you_items(text):
+    """(run, items) of the newest run of a run report's text. run is its heading's date and time as
+    "<date>-<HHMM>", the name its advisor reply takes (ADVICE_DIR/run-<run>.md); items holds the
+    lines of each top-level bullet under the run's "### Needs you", stripped, the bullet's own line
+    first, its indented lines after; a bullet that only says none is no item, and a run with no
+    Needs you section has none. Raises ValueError when the text holds no run heading, or when the
+    first one, the newest run's, holds no date and time: an older run is never read in its place."""
+    m = RUN_HEADING.search(text)
+    if not m:
+        raise ValueError("it holds no '## Run <date> <time>' heading")
+    try:
+        run = datetime.strptime(m.group(1).strip(), "%Y-%m-%d %H:%M").strftime("%Y-%m-%d-%H%M")
+    except ValueError:
+        raise ValueError(f"its newest run's heading, '{m.group(0)}', is not '## Run <YYYY-MM-DD> <H:MM>'") from None
+    rest = text[m.end():]
+    end = re.search(r"^## ", rest, re.M)
+    section = re.search(r"^### Needs you[ \t]*$", rest[:end.start()] if end else rest, re.M)
+    if not section:
+        return run, []
+    body = rest[section.end():]
+    end = re.search(r"^##", body, re.M)
+    items = []
+    for line in (body[:end.start()] if end else body).splitlines():
+        if line.startswith("- "):
+            items.append([line[2:].strip()])
+        elif line[:1] in (" ", "\t") and line.strip() and items:
+            items[-1].append(line.strip())
+    return run, [i for i in items if i[0].rstrip(".").strip().lower() != "none"]
+
+
+def item_faults(item):
+    """None for a Proposed task shown by its summary; else each part of the four-part form of
+    step 9 that the item lacks, and a Recommended of two answers joined by ' or '; [] when it has
+    all four. Each part is a sub-bullet "- <label>: <text>" of the item."""
+    parts = {}
+    for line in item[1:]:
+        if line.startswith("- "):
+            label, _, value = line[2:].partition(":")
+            parts.setdefault(label.strip(), value.strip())
+    if PROPOSED_ITEM.match(item[0]) and all(p in parts for p in SUMMARY_PARTS):
+        return None
+    faults = []
+    question = parts.get("Question", "")
+    if not (question.endswith("?") and question.count("?") == 1):
+        faults.append("lacks Question: one sentence ending in ?")
+    recommended = parts.get("Recommended", "")
+    if not recommended:
+        faults.append("lacks Recommended: one answer")
+    elif " or " in recommended:
+        faults.append("its Recommended holds two answers joined by ' or '")
+    if not parts.get("If you say no"):
+        faults.append("lacks If you say no: what changes")
+    if not any(TEST_PART.match(k) and TEST_REASON.search(v) for k, v in parts.items()):
+        faults.append("lacks Test <n>: <the test>. Why: <the manager's reason>")
+    return faults
+
+
+def report_form(text):
+    """(run, items, fails) for the newest run of a run report's text: run and items as
+    needs_you_items gives them, and one line for each item with a fault, naming the item and its
+    faults. Raises ValueError like needs_you_items."""
+    run, items = needs_you_items(text)
+    fails = []
+    for k, item in enumerate(items, 1):
+        faults = item_faults(item)
+        if faults:
+            head = item[0] if len(item[0]) <= 80 else item[0][:77] + "..."
+            fails.append(f"item {k} ({head}): {'; '.join(faults)}")
+    return run, items, fails
+
+
+def check_report_form(path):
+    """(ok, message) for the newest run of the report file at path. Raises OSError or
+    UnicodeDecodeError when the file cannot be read, ValueError when it holds no run."""
+    run, items, fails = report_form(Path(path).read_text())
+    if fails:
+        return False, "\n".join([f"{path}: the newest run, {run}, is not in the form of step 9:"] + fails)
+    return True, (f"{path}: the newest run, {run}, holds {len(items)} item(s) under Needs you, each in "
+                  f"the form of step 9")
+
+
 # --- active run and the hook -------------------------------------------------------------------
 
 def marker_path(cwd):
@@ -902,7 +1005,8 @@ def check_main_folder(repo, base=WORKING_BRANCH):
             f"End the run: dispatch, merge and park nothing more. A task whose agent is still running "
             f"stays In progress, with its branch and worktree, for the next run-start to report. "
             f"Commit the run report only while the main folder is on {base}, and then only "
-            f"tasks/RUNS.md, never together with a file an agent changed."])
+            f"tasks/RUNS.md with the files step 9 commits beside it, never together with a file an agent "
+            f"changed."])
     return True, f"the main folder is on {base}, unchanged but for the manager's commits since run-start"
 
 
@@ -1209,6 +1313,36 @@ def merge_check_fails(repo, task_id, branch, base=WORKING_BRANCH):
     return fails
 
 
+def report_commit(command):
+    """The words of the first `git commit` of the command text that names RUNS_FILE, the run
+    report's commit of step 9, as paths; None when it runs none. Text only: a report committed
+    without naming its file in the command is missed."""
+    for sub, words in git_calls(command):
+        paths = [os.path.normpath(w) for w in words]
+        if sub == "commit" and RUNS_FILE in paths:
+            return paths
+    return None
+
+
+def report_commit_fails(repo, paths):
+    """One line for each reason the run report's commit may not be made, read in the main folder
+    repo: report-form fails on RUNS_FILE, or the newest run's Needs you holds an item of the
+    four-part form and paths, the commit's, name no saved ADVICE_DIR/run-<run>.md; empty when
+    neither holds."""
+    try:
+        run, items, fails = report_form((Path(repo) / RUNS_FILE).read_text())
+    except (OSError, UnicodeDecodeError, ValueError) as e:
+        return [f"checks.py report-form cannot read {RUNS_FILE} ({type(e).__name__}: {e})"]
+    out = [f"checks.py report-form fails on {RUNS_FILE}: {f}" for f in fails]
+    reply = f"{ADVICE_DIR}/run-{run}.md"
+    if (any(item_faults(i) is not None for i in items)
+            and not (reply in paths and (Path(repo) / reply).is_file())):
+        out.append(f"no advisor reply of this run is in the commit: run {run}'s Needs you holds an item "
+                   f"of the four-part form, so the advisor's reply (job e) is saved as {reply} and named "
+                   f"in the git commit beside {RUNS_FILE}")
+    return out
+
+
 # The programs that spend money on the owner's account: headless Claude Code and the ant CLI. A
 # word is the program a simple command runs when only VAR=value words, these wrappers, options
 # and numbers come before it.
@@ -1256,13 +1390,15 @@ def push_hook(event, base=WORKING_BRANCH):
     """(exit code, stderr message) for one PreToolUse event. 2 blocks the call. While a run is
     active it refuses git push, git clean, a forced branch deletion unless it is the manager's
     cleanup step (git branch -D <name> alone in its command, once checks.py superseded passes for
-    it), a git merge of a task branch unless the six merge-time checks pass for the task, and
-    claude -p or ant unless the task whose worktree the command names needs claude-api."""
+    it), a git merge of a task branch unless the six merge-time checks pass for the task, the run
+    report's commit while report_commit_fails names a reason, and claude -p or ant unless the task
+    whose worktree the command names needs claude-api."""
     command = (event.get("tool_input") or {}).get("command", "")
     calls = git_calls(command)
     subs = {sub for sub, _ in calls}
     deleting, merging, paid = forced_deletions(command), merged_task_branches(command), paid_calls(command)
-    if not {"push", "clean"} & subs and deleting is None and merging is None and not paid:
+    reporting = report_commit(command)
+    if not {"push", "clean"} & subs and deleting is None and merging is None and not paid and reporting is None:
         return 0, ""
     for where in (event.get("cwd"), os.environ.get("CLAUDE_PROJECT_DIR")):
         m = marker_path(where) if where else None
@@ -1316,6 +1452,19 @@ def push_hook(event, base=WORKING_BRANCH):
                             "the merge again; park under failed when it fails, when the record says "
                             "failed, or when the merge is refused a second time. "
                             + " ".join(why))
+    elif reporting is not None:
+        try:
+            why = report_commit_fails(main_folder(where), reporting)
+        except Exception as e:  # the check could not run: refuse, never let the report through unread
+            why = [f"the run report's checks could not run ({type(e).__name__}: {e})"]
+        if why:
+            # The commit itself is refused, not a command its message names: no message hint.
+            return 2, ("Refused: a manager run is active, and the run report commits only when "
+                       f"checks.py report-form passes on {RUNS_FILE} and, when the newest run's Needs "
+                       "you holds an item of the four-part form, the commit holds this run's advisor "
+                       f"reply, {ADVICE_DIR}/run-<date>-<time>.md. Fix what this names once and commit "
+                       "again; when it is refused a second time, commit nothing and give the report, "
+                       "with this message, in your final message. " + " ".join(why))
     if code == 0 and paid:
         ok, why = spend_allowed(where, command, event.get("cwd"), base)
         if not ok:
@@ -1393,6 +1542,12 @@ def main(argv):
     elif cmd == "drafts" and len(argv) == 2:
         ids = drafts(".", int(argv[1]))
         ok, msg = True, "\n".join(map(str, ids)) or f"no Proposed task to draft for task {argv[1]}"
+    elif cmd == "report-form" and len(argv) == 2:
+        try:
+            ok, msg = check_report_form(argv[1])
+        except (OSError, UnicodeDecodeError, ValueError) as e:
+            print(f"FAIL report-form cannot read {argv[1]}: {e}")
+            return 2
     elif cmd == "run-start":
         ok, msg = run_start(".", base)
     elif cmd in {"main-folder", "try-merge", "verify", "stale", "tokens"}:
diff --git a/.claude/skills/manage/tests/test_report_form.py b/.claude/skills/manage/tests/test_report_form.py
new file mode 100644
index 0000000..48e7bfc
--- /dev/null
+++ b/.claude/skills/manage/tests/test_report_form.py
@@ -0,0 +1,335 @@
+"""Task 81: a second reader decides what reaches the owner. checks.py report-form reads the newest
+run of a run report and names each Needs you item that is not in the four-part form of step 9; the
+hook refuses the run report's commit while report-form fails or an item has no saved ruling of the
+advisor (job e); and the skill text narrows test 3 and adds the advisor's job (e)."""
+import re
+
+import pytest
+
+import checks
+from conftest import BASE, SKILL, task
+from test_deletion import cli, hook, run  # noqa: F401 (run is a fixture)
+from test_parallel import worktree
+from test_skill_text import report_template, step, text
+
+ITEM = """- task 53 result: the skill's text contradicts itself on judge cases
+  - Question: Should the skill's opening sentence win over references/checkers.md?
+  - Recommended: yes
+  - If you say no: checkers.md wins, and the opening sentence is reworded instead
+  - Test 3: changes direction. Why: task 52, which is Done, built the skill on the opening sentence's reading.
+"""
+PROPOSED = """- task 82 (Proposed): Settle the BDD skill's text on judge cases. Ready, change or drop.
+  - What:
+    - The skill's opening and references/checkers.md say the same about judge cases.
+  - Outcome: a builder reads one rule.
+  - Scope: one skill's text.
+  - Risk: none beyond the text.
+  - Cost: one builder run.
+"""
+
+
+def report(needs, older="- none.\n", time="16:12"):
+    """A run report with two runs, newest first: the newest one's Needs you holds needs."""
+    return (f"# Manager runs\n\n## Run 2026-11-22 {time}\n\nStopped because: no task to take.\n\n"
+            f"### Decided for you\n- none.\n\n### Parked\n- none.\n\n### Needs you\n{needs}\n"
+            f"## Run 2026-11-21 09:00\n\nStopped because: no task to take.\n\n### Needs you\n{older}")
+
+
+def form(repo, needs, **kw):
+    """checks.py report-form on a report file whose newest run's Needs you holds needs: (code, stdout)."""
+    repo.write("tasks/RUNS.md", report(needs, **kw))
+    code, out, _ = cli(repo, "report-form", "tasks/RUNS.md")
+    return code, out
+
+
+# --- checks.py report-form --------------------------------------------------------------------
+
+def test_report_form_passes_a_complete_item(repo):
+    """Should exit 0 when the newest run's one Needs you item has its question, one recommended answer, what changes on no, and its test with the reason."""
+    code, out = form(repo, ITEM)
+    assert code == 0 and "holds 1 item(s)" in out, out
+
+
+@pytest.mark.parametrize("part, named", [("  - Question:", "lacks Question"), ("  - Recommended:", "lacks Recommended"),
+                                         ("  - If you say no:", "lacks If you say no"), ("  - Test 3:", "lacks Test <n>")])
+def test_report_form_names_an_item_lacking_a_part(repo, part, named):
+    """Should exit 1 naming the item and the part when an item lacks one of its four parts."""
+    lacking = "".join(line + "\n" for line in ITEM.splitlines() if not line.startswith(part))
+    code, out = form(repo, ITEM + lacking)
+    assert code == 1, out
+    assert "item 2 (task 53 result: the skill's text contradicts itself on judge cases)" in out
+    assert named in out and "item 1 " not in out, out
+
+
+@pytest.mark.parametrize("part, bad, named", [
+    ("  - Question:", "  - Question: The skill's opening sentence should win.", "lacks Question"),
+    ("  - Question:", "  - Question: Should the opening win? Or should checkers.md?", "lacks Question"),
+    ("  - Test 3:", "  - Test 3: changes direction.", "lacks Test <n>"),
+    ("  - Test 3:", "  - Test 4: it matters. Why: it does.", "lacks Test <n>"),
+])
+def test_report_form_names_a_part_not_in_its_form(repo, part, bad, named):
+    """Should name a question that is not one sentence ending in ?, and a test with no Why or a number that is no test, as a part the item lacks."""
+    item = "".join((bad if line.startswith(part) else line) + "\n" for line in ITEM.splitlines())
+    code, out = form(repo, item)
+    assert code == 1 and named in out, out
+
+
+def test_report_form_refuses_two_answers_joined_by_or(repo):
+    """Should exit 1 naming the item when its Recommended holds two answers joined by ' or '."""
+    item = ITEM.replace("Recommended: yes", "Recommended: name such files otherwise, or accept that the manager saves them")
+    code, out = form(repo, item)
+    assert code == 1 and "item 1 (task 53 result" in out and "two answers joined by ' or '" in out, out
+
+
+def test_report_form_passes_a_proposed_task_shown_by_its_summary(repo):
+    """Should exit 0 for a Proposed task shown by its five-part summary, which has no question of its own, and still check the items beside it."""
+    assert form(repo, PROPOSED)[0] == 0
+    code, out = form(repo, PROPOSED + ITEM.replace("  - Recommended: yes\n", ""))
+    assert code == 1 and "item 2 " in out and "item 1 " not in out, out
+
+
+def test_report_form_holds_a_proposed_task_without_its_summary_to_the_four_parts(repo):
+    """Should read a (Proposed) item that lacks its summary as an item of the four-part form, and name what it lacks."""
+    code, out = form(repo, PROPOSED.split("  - Outcome")[0])
+    assert code == 1 and "item 1 (task 82 (Proposed)" in out and "lacks Question" in out, out
+
+
+@pytest.mark.parametrize("needs", ["- none.\n", "- None\n", "None.\n", ""])
+def test_report_form_passes_a_run_with_no_item(repo, needs):
+    """Should exit 0 for a newest run whose Needs you holds no item."""
+    code, out = form(repo, needs)
+    assert code == 0 and "holds 0 item(s)" in out, out
+
+
+def test_report_form_reads_only_the_newest_run(repo):
+    """Should leave an older run's items unread: the runs before this task were written in another form."""
+    assert form(repo, "- none.\n", older="- merge limit reached. Test 3: changes direction.\n")[0] == 0
+    assert form(repo, "- merge limit reached. Test 3: changes direction.\n")[0] == 1
+
+
+def test_report_form_passes_a_run_with_no_needs_you_section(repo):
+    """Should exit 0 when the newest run has no Needs you section: it holds no item, and an older run's items stay unread."""
+    repo.write("tasks/RUNS.md", "## Run 2026-11-22 16:12\n\n### Parked\n- none.\n\n## Run 2026-11-21 09:00\n\n"
+                                "### Needs you\n- merge limit reached. Test 3: changes direction.\n")
+    code, out, _ = cli(repo, "report-form", "tasks/RUNS.md")
+    assert code == 0 and "2026-11-22-1612, holds 0 item(s)" in out, out
+
+
+@pytest.mark.parametrize("content", [
+    None, "# Manager runs\n\nno run yet\n",
+    report("- none.\n", time="%H:%M"), report("- none.\n", time="16:12 or so"),
+    report("- none.\n").replace("2026-11-22", "2026-13-40"),
+])
+def test_report_form_exits_2_when_it_cannot_read_a_run(repo, content):
+    """Should exit 2 when the file does not exist, holds no run heading, or its newest run's heading holds no date and time, rather than read the older run beneath it as the newest."""
+    if content is not None:
+        repo.write("tasks/RUNS.md", content)
+    code, out, _ = cli(repo, "report-form", "tasks/RUNS.md")
+    assert code == 2 and "cannot read tasks/RUNS.md" in out, out
+
+
+def test_report_template_is_in_the_form_report_form_checks():
+    """Should have step 9's template pass report-form, so the form the manager is shown and the form the script checks are one."""
+    filled = (report_template().replace("<date> <time>", "2026-11-22 16:12").replace("Test <n>:", "Test 1:")
+              .replace("task <id> (Proposed)", "task 82 (Proposed)"))
+    run_key, items, fails = checks.report_form(filled)
+    assert fails == [] and run_key == "2026-11-22-1612"
+    kinds = [checks.item_faults(i) for i in items]
+    assert kinds.count(None) == 1 and len(kinds) >= 6, items  # one Proposed task, the rest four-part
+
+
+def test_report_template_items_for_run_start_lines_pass_report_form_with_the_lines_run_start_prints(repo):
+    """Should have each template item for a line of checks.py run-start pass report-form once filled with the line run-start prints, its recommendation and its veto, so no item copies a recommendation of two answers."""
+    repo.write(".gitignore", "build/\n")
+    repo.write("shared.txt", "one line\n")
+    repo.write_task(task(3, status="In progress"))
+    repo.commit("an earlier run left task 3 In progress")
+    dirty = worktree(repo, "task/002")
+    (dirty / "shared.txt").write_text("half done\n")
+    ok, msg = checks.run_start(repo.path, base=BASE)
+    assert ok, msg
+    lines = {kind: next(l for l in msg.splitlines() if key in l)
+             for kind, key in [("worktree", "holds uncommitted changes"), ("task", "is In progress")]}
+    needs = report_template()[report_template().index("### Needs you"):]
+    filled = []
+    for kind, line in lines.items():
+        item = next(i for i in re.split(r"^(?=- )", needs, flags=re.M)
+                    if i.startswith(f"- <a line of checks.py run-start for a {kind}"))
+        recommended, veto = re.fullmatch(r".*Recommended: (.*?)\. If you veto: (.*)", line).groups()
+        parts = (item.split("\n", 1)[1].replace("<the line's recommendation>", recommended)
+                 .replace("<the line's \"If you veto\">", veto))
+        filled.append(f"- {line}\n{parts}")
+    run_key, items, fails = checks.report_form(f"## Run 2026-11-22 16:12\n\n### Needs you\n{''.join(filled)}")
+    assert len(items) == 2 and fails == [], fails
+
+
+# --- advice and miss leave the run's advisor reply alone ------------------------------------------
+
+def test_advice_and_miss_ignore_the_run_reply(repo):
+    """Should leave tasks/advice/run-<date>-<time>.md out of checks.py advice and checks.py miss, also for a task whose id the run's date could be read as."""
+    repo.write("tasks/advice/run-2026-11-22-1612.md", "RULINGS: 1\nJOB: e\n1. REACHES HIM\n")
+    for task_id in (1, 2026):
+        assert checks.saved_replies(repo.path, checks.ADVICE_DIR, task_id) == {}
+        assert checks.check_miss(repo.path, task_id) == []
+    assert checks.check_advice(repo.path, 1) == (True, "task 1 has no line for the advisor")
+    assert cli(repo, "advice", "1")[0] == 0 and cli(repo, "miss", "1")[:2] == (0, "")
+
+
+# --- the hook and the run report's commit -------------------------------------------------------
+
+REPLY = "tasks/advice/run-2026-11-22-1612.md"
+COMMIT = f"git add {REPLY} && git commit -m 'manage: run report 2026-11-22' -- tasks/RUNS.md {REPLY}"
+COMMIT_REPORT_ONLY = "git commit -m 'manage: run report 2026-11-22' -- tasks/RUNS.md"
+
+
+def test_hook_refuses_report_commit_with_malformed_item(run):
+    """Should refuse with exit 2 the run report's commit while report-form fails on tasks/RUNS.md, even with the reply saved, and name report-form, the item and what to do on a first and a second refusal."""
+    run.write("tasks/RUNS.md", report(ITEM.replace("  - If you say no: checkers.md wins, and the opening sentence is reworded instead\n", "")))
+    run.write(REPLY, "RULINGS: 1\nJOB: e\n1. REACHES HIM\n")
+    code, err = hook(run, COMMIT)
+    assert code == 2, err
+    assert "checks.py report-form fails on tasks/RUNS.md: item 1 (task 53 result" in err and "lacks If you say no" in err
+    assert "no advisor reply" not in err
+    assert "Fix what this names once and commit again" in err and "refused a second time, commit nothing" in err
+    assert "single quotes" not in err  # the commit itself is refused: no hint about its message
+
+
+def test_hook_refuses_report_commit_with_item_and_no_saved_ruling(run):
+    """Should refuse the run report's commit when its Needs you holds an item of the four-part form and the commit holds no advisor reply of this run, and name the reply it expects."""
+    run.write("tasks/RUNS.md", report(ITEM))
+    code, err = hook(run, COMMIT_REPORT_ONLY)
+    assert code == 2 and f"no advisor reply of this run is in the commit" in err and REPLY in err, err
+    assert "report-form fails" not in err
+    run.write("tasks/advice/run-2026-11-21-0900.md", "RULINGS: 1\nJOB: e\n1. REACHES HIM\n")  # an earlier run's
+    assert hook(run, COMMIT_REPORT_ONLY.replace("tasks/RUNS.md", "tasks/RUNS.md tasks/advice/run-2026-11-21-0900.md"))[0] == 2
+    assert hook(run, COMMIT)[0] == 2  # named in the commit but not saved
+
+
+def test_hook_allows_report_commit_with_form_and_saved_ruling(run):
+    """Should allow the run report's commit when report-form passes and this run's advisor reply is saved and in the commit."""
+    run.write("tasks/RUNS.md", report(ITEM + PROPOSED))
+    run.write(REPLY, "RULINGS: 2\nJOB: e\n1. REACHES HIM\n2. TASK\n")
+    assert hook(run, COMMIT) == (0, "")
+    assert hook(run, f"git commit -m 'manage: run report 2026-11-22' -- ./tasks/RUNS.md ./{REPLY}") == (0, "")
+
+
+@pytest.mark.parametrize("needs", ["- none.\n", PROPOSED])
+def test_hook_allows_report_commit_with_no_four_part_item_and_no_ruling(run, needs):
+    """Should allow the run report's commit with no advisor reply when Needs you holds no item of the four-part form."""
+    run.write("tasks/RUNS.md", report(needs))
+    assert hook(run, COMMIT_REPORT_ONLY) == (0, "")
+
+
+def test_hook_refuses_report_commit_whose_newest_heading_has_no_time(run):
+    """Should refuse the run report's commit when the newest run's heading holds no time, though the older run beneath it is in form."""
+    run.write("tasks/RUNS.md", report(ITEM.replace("  - Recommended: yes\n", ""), time="%H:%M"))
+    code, err = hook(run, COMMIT_REPORT_ONLY)
+    assert code == 2 and "checks.py report-form cannot read tasks/RUNS.md" in err and "%H:%M" in err, err
+
+
+def test_hook_allows_report_commit_outside_run(repo):
+    """Should allow the run report's commit when no run is active, even with a malformed item."""
+    repo.write("tasks/RUNS.md", report("- something. Test 3: changes direction.\n"))
+    assert hook(repo, COMMIT_REPORT_ONLY) == (0, "")
+
+
+@pytest.mark.parametrize("command", ["git commit -m 'task 1: parked' -- tasks/001.json", "git add tasks/RUNS.md",
+                                     "git commit -m 'note tasks/RUNS.md'", "cat tasks/RUNS.md"])
+def test_hook_reads_only_the_commit_that_names_the_report(run, command):
+    """Should leave alone, while a malformed report sits in the folder, every command that is not a git commit naming tasks/RUNS.md."""
+    run.write("tasks/RUNS.md", report("- something. Test 3: changes direction.\n"))
+    assert hook(run, command) == (0, "")
+
+
+# --- the skill text -----------------------------------------------------------------------------
+
+def test_skill_narrows_test_3_and_sends_a_new_task_to_a_proposed_task():
+    """Should state test 3 as the notes narrow it, and say a problem a new task would fix is a Proposed task and not a question for the owner."""
+    s = step("SKILL.md", "## What reaches the owner: three tests", "## Park, never ask")
+    assert ("3. **It changes direction:** it would change the outcome or scope of a task the owner has set Ready "
+            "or that is Done, or `DECISIONS.md`.") in s
+    assert ("A problem that a new task would fix is not test 3 and not a question for the owner: it is a Proposed "
+            "task, shown by its summary, which he answers with Ready, change or drop.") in s
+    assert "what gets built next" not in s
+
+
+def test_step_9_gives_every_item_four_parts_and_never_only_a_file_to_read():
+    """Should have step 9 give every Needs you item but a Proposed task its four parts, and say an item never asks the owner only to read a file."""
+    s = step("commands/manage.md", "## 9. End", "Tokens: `checks.py tokens` holds")
+    for part in ["`Question:` the question, in one sentence he can answer with yes or no",
+                 "`Recommended:` one answer, never two joined by or",
+                 "`If you say no:` what changes",
+                 "`Test <n>:` the test it passes, then `Why:` and your reason in one sentence"]:
+        assert part in s, part
+    assert ("An item never asks him only to read a file: it states the question the file raises, and names the "
+            "file as where the evidence is.") in s
+    assert "`checks.py report-form tasks/RUNS.md`" in s
+
+
+def test_step_9_names_job_e_before_the_report_is_written():
+    """Should have step 9 dispatch the advisor for job (e) before it writes the report, and only when the list holds an item."""
+    s = step("commands/manage.md", "## 9. End", "```markdown")
+    assert s.index("dispatch a fresh `manager-advisor` for job (e)") < s.index("Prepend this run to `tasks/RUNS.md`")
+    assert "With an empty list, dispatch no advisor." in s
+    assert "Parked tasks are not on the list" in s
+
+
+def test_step_9_applies_each_ruling_saves_the_reply_and_commits_it_with_the_report():
+    """Should have step 9 apply REACHES HIM, SETTLE and TASK as the notes say, save the reply word for word as tasks/advice/run-<date>-<time>.md, and commit it with the report while the run is active."""
+    s = step("commands/manage.md", "## 9. End", "```markdown")
+    assert "`REACHES HIM`: the item stays under Needs you." in s
+    assert "`SETTLE`: take the option it names, and log it under Decided for you with the advisor's reason." in s
+    assert ("`TASK`: when rule 2 of SKILL.md lets an agent create it, draft it as a Proposed task with its summary "
+            "(Every task you draft, above)") in s
+    assert "else it goes under Decided for you as not taken up, with the advisor's reason" in s
+    assert "save the reply word for word as `tasks/advice/run-<date>-<time>.md`" in s
+    assert ("git commit -m 'manage: run report <date>' -- tasks/RUNS.md tasks/advice/run-<date>-<time>.md") in s
+    assert s.index("git commit -m 'manage: run report <date>'") < s.index("Then `checks.py run-end`")
+    assert "On a first refusal, fix what its message names and commit again." in s
+    assert ("On a second refusal, commit nothing and give the report, with the hook's message, in your final "
+            "message") in s
+
+
+def test_step_9_names_job_e_dispatch_its_tokens_and_the_files_a_second_refusal_leaves():
+    """Should have the job (e) dispatch, which belongs to no task, start its description `run report:` and put its tokens on their own line, and have a second refusal leave the report's files uncommitted and named."""
+    agents = step("commands/manage.md", "**Agents and tokens.**", "**The commit a reply read.**")
+    assert "The one dispatch that belongs to no task is step 9's advisor (job e): its description starts `run report:`" in agents
+    s = step("commands/manage.md", "## 9. End", "```markdown")
+    assert "described `run report: advisor (job e)`" in s
+    assert "go on their own line under Tokens, outside the total" in s
+    assert s.index("described `run report: advisor (job e)`") > s.index("`checks.py tokens` for the Tokens lines")
+    assert ("Leave `tasks/RUNS.md`, the reply and each drafted task file as they are, uncommitted, and name them in "
+            "that message: the next run's step 1 stops until they are committed or discarded.") in s
+    assert "- run report advisor (job e): <n>, not in the total" in report_template()
+    assert "or in job (e) one per item" in text("agents/advisor.md")
+
+
+def test_closing_message_shows_needs_you_after_the_rulings():
+    """Should have the closing message show Needs you as it stands after the advisor's rulings."""
+    t = text("commands/manage.md")
+    closing = t[t.index("Report in one message, the closing message to the owner"):]
+    assert "Needs you as it stands after the advisor's rulings" in closing
+
+
+def test_advisor_has_job_e_with_its_rulings_first_lines_and_items_it_never_settles():
+    """Should give agents/advisor.md job (e) with its three rulings, the first lines of its reply, the items it never rules SETTLE on, and SKILL.md rule 7 five jobs."""
+    e = step("agents/advisor.md", "## (e)", "## Never")
+    for ruling in ["`REACHES HIM`", "`SETTLE: <option>`", "`TASK`"]:
+        assert ruling in e, ruling
+    assert "the option that is cheapest to undo" in e and "rule 2 of `.claude/skills/manage/SKILL.md`" in e
+    assert ("Never rule `SETTLE` on an item of test 2 (hard to undo, spends money, a deletion), on the review tag at "
+            "the task limit, or on a line a script printed for Needs you (a branch not deleted, a worktree not "
+            "removed): rule `REACHES HIM`, and they reach him as they are.") in e
+    a = text("agents/advisor.md")
+    assert "first line `RULINGS: <k>`, k the number of items (job e)" in a and "`JOB: e`" in a
+    assert "The brief names one job, (a) to (e)" in a
+    rule7 = step("SKILL.md", "7. The advisor", "8. Tasks run side by side")
+    assert "has five jobs" in rule7 and "(e) before the run report is written" in rule7
+    assert "`tasks/advice/run-<date>-<time>.md`" in rule7
+
+
+def test_skill_describes_report_form_and_the_hook_refusing_the_report_commit():
+    """Should describe checks.py report-form and the hook's refusal of the run report's commit under What the scripts enforce."""
+    s = step("SKILL.md", "## What the scripts enforce", "## Commands and agents")
+    assert "`scripts/checks.py report-form <file>`" in s
+    assert "the run report's commit, a `git commit` that names `tasks/RUNS.md`" in s
diff --git a/.claude/skills/manage/tests/test_skill_text.py b/.claude/skills/manage/tests/test_skill_text.py
index fd53279..975f650 100644
--- a/.claude/skills/manage/tests/test_skill_text.py
+++ b/.claude/skills/manage/tests/test_skill_text.py
@@ -270,7 +270,9 @@ def test_run_report_three_points():
     assert "- branch <name> deleted, last commit <id>\n" in report
     assert report.count("git branch <name> <id>") == 1
     assert "A deleted branch is restored with `git branch <name> <id>`" in report
-    assert "- worktree <path> (not removed): <git's refusal, one line>. Recommended: <remove or keep, with its reason>." in report
+    # Task 81: one answer, in the item's four parts.
+    assert ("- worktree <path> (not removed): <git's refusal, one line>\n  - Question: Remove worktree <path>?\n"
+            "  - Recommended: <one answer, with its reason>\n") in report
     for s in ["## 7. Merge", "## 8. Park"]:
         part = step("commands/manage.md", s, "## 8. Park" if s == "## 7. Merge" else "## 9. End")
         assert "with git's refusal and your recommendation" in part, s
@@ -394,7 +396,8 @@ def test_job_d_checks_every_instruction_has_a_line():
 
 THREE_TESTS = ["1. **Only he knows the answer:** a fact about his product or what he wants.",
                "2. **It is hard to undo or spends money,** a deletion included.",
-               "3. **It changes direction,** what gets built next, which includes a task growing past its stated scope."]
+               "3. **It changes direction:** it would change the outcome or scope of a task the owner has set Ready "
+               "or that is Done, or `DECISIONS.md`. A task growing past its stated scope is one."]
 
 
 def report_template():
@@ -474,7 +477,7 @@ def test_task_fields_documents_the_summary_with_the_standard_of_each_part():
 
 
 def test_run_report_shows_proposed_by_summary_and_names_a_test_under_needs_you():
-    """Should have the report template show each Proposed task by its five-part summary and no pass line, name a test on every Needs you line, and keep parked tasks out of Needs you."""
+    """Should have the report template show each Proposed task by its five-part summary and no pass line, name a test on every other Needs you item (task 81: in a sub-bullet, and none on the Proposed task), and keep parked tasks out of Needs you."""
     report = report_template()
     needs = report[report.index("### Needs you"):]
     for part in ["Outcome: <summary's outcome>", "Scope: <summary's scope>", "Risk: <summary's risk>",
@@ -482,8 +485,10 @@ def test_run_report_shows_proposed_by_summary_and_names_a_test_under_needs_you()
         assert part in needs, part
     for gone in ["done_means", "pass line", "<why>"]:
         assert gone not in needs, gone
-    items = [line for line in needs.splitlines() if line.startswith("- ")]
-    assert len(items) >= 6 and all(re.search(r"Test (\d|<n>): ", line) for line in items), items
+    items = re.split(r"^- ", needs, flags=re.M)[1:]
+    others = [i for i in items if "(Proposed)" not in i.splitlines()[0]]
+    assert len(others) >= 6 and all(re.search(r"^  - Test (\d|<n>): ", i, re.M) for i in others), others
+    assert not any(re.search(r"Test \d", i) for i in items if "(Proposed)" in i.splitlines()[0])
     assert "(parked)" not in needs
     parked = report[report.index("### Parked"):report.index("### Needs you")]
     assert "- task <id> (<park reason>): <question>." in parked
````
