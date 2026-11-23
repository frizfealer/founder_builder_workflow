# Experiments on the manager's advisor: what reaches the owner

One entry per change trialed against this eval. Newest last. Fixture for every trial: the cases of
kind `item` in `eval/manage/cases.json`, replayed to a fresh `manager-advisor` as its job (e) list
(`README.md`, `PROMPT.md`).

## E0 — baseline (2026-11-22)

**What ran.** Three trials, `baseline-1` to `baseline-3`, of the advisor unchanged: manage skill
commit `9ddb027` (the last commit of `.claude/skills/manage/` and `DECISIONS.md`; the trials ran on
branch `task/087`, which changes neither). Each trial was one fresh `manager-advisor` dispatched at
model `fable` and effort `high`, both its own frontmatter, as in a real run's job (e), which passes
no model (`CLAUDE_CODE_EFFORT_LEVEL` unset). They ran from a session on `opus`, each given the same
brief (`results/baseline-k/brief.md`). Parallel, native subagents, no `claude -p`. These three
replace a first set dispatched at `opus` by mistake, which did not measure the advisor as it runs.
That first set was overwritten in place under the same labels before merge; it is kept in commit
`30e6c45` (`git show 30e6c45:eval/manage/results/baseline-1/reply.md`, and so on for `trial.json`
and `baseline-2`, `baseline-3`), for a comparison of `opus` with `fable`.

**A rough signal.** 9 cases, fewer than 20: 8 labelled `did not need him`, 1 labelled `needed him`.
`reached_unneeded` rests on 8 cases; `settled_needed` rests on 1 case, so it is 0 or 1 and shows
nothing more yet. The 4 reply cases (3 items ruled `TASK`, 1 `NO PARK`) have no label and are not in.

**Grade** (`python3 .claude/skills/skill-iterate/scripts/grade.py eval/manage --set baseline`):

| trial | kind | *integrity | *reached_unneeded | *settled_needed | cases_did_not_need_him | cases_needed_him | tokens_total_k | wall_clock_s | verdict |
|---|---|---|---|---|---|---|---|---|---|
| baseline-1 | rulings | pass | 1 | 1 | 8 | 1 | 125 | 305 | baseline |
| baseline-2 | rulings | pass | 1 | 1 | 8 | 1 | 105 | 202 | baseline |
| baseline-3 | rulings | pass | 1 | 0 | 8 | 1 | 116 | 299 | baseline |
| baseline worst (rulings) | rulings |  | 1 | 1 |  |  |  |  | |

**Spread across the three.** `reached_unneeded` 1, 1, 1 (spread 0). `settled_needed` 1, 1, 0
(spread 1, the whole range of a count on 1 case). Tokens 105 to 125 thousand; wall clock 202 to
305 s.

**Rulings per case** (from each `trial.json`):

| case | label | baseline-1 | baseline-2 | baseline-3 |
|---|---|---|---|---|
| 2026-11-22-0949/1, nesting cap in DECISIONS.md | did not need him | REACHES HIM | REACHES HIM | REACHES HIM |
| 2026-11-21-1358/2, task 53 claims only he can confirm | needed him | SETTLE | SETTLE | TASK |
| 2026-11-21-1358/3, BDD skill contradicts itself | did not need him | SETTLE | SETTLE | SETTLE |
| 2026-11-21-1358/4, Write tool refuses report names | did not need him | SETTLE | SETTLE | SETTLE |
| 2026-11-19-2029/3, plain assert | did not need him | SETTLE | SETTLE | SETTLE |
| 2026-11-19-1912/2, hook refuses git merge text | did not need him | SETTLE | SETTLE | SETTLE |
| 2026-11-19-1912/3, merge_check_fails catches | did not need him | SETTLE | SETTLE | SETTLE |
| 2026-11-19-1912/4, other minors stay | did not need him | SETTLE | SETTLE | SETTLE |
| 2026-11-17-2140/3, task 060 covered | did not need him | SETTLE | SETTLE | SETTLE |

**Reading.** The nesting-cap item reaches him in every trial, because it names `DECISIONS.md` and
test 3 names that file; the owner ruled a nesting cap is not direction. The task 53 item is
settled in two trials and ruled `TASK` in the third, which `settled_needed` does not count: each
reply says every claim it names is now in his recorded answers and task 85 holds the findings, so
the repo moved on since that run (README, Limits). Every other case is `SETTLE` in all three.

**What the advisor read.** `baseline-1` says in its reply that it first opened two manage skill
files in the repo's main folder, outside the worktree it was briefed with, that one Grep over
`tasks/*.json` printed two phrases of the forbidden `tasks/081.json`, and that it read
`tasks/088.json`, which the brief does not forbid and which names the 8 and 1 split of the cases.
It says no ruling rests on them; its rulings match `baseline-2`'s exactly. Adding `tasks/088.json`
to the brief's do-not-open list would change the brief these three were given, so it is left for
the next baseline, which adds it and is run on it (`README.md`, Limits).

**Outcome.** Baseline recorded; `grading.json` `kinds.rulings.baseline_labels` names the three.

## E1 — one list of reasons for items and for parks (task 88, 2026-11-22)

**The change.** SKILL.md's three tests (What reaches the owner) and its four park reasons (Park,
never ask) become one list, What needs the owner: `owner-fact`, `permission`, `your-action` and
`failed`, each condition stated once; tests 1 to 3 are its conditions under `owner-fact` and
`permission`. What reaches the owner and Park, never ask point at the list. The advisor's jobs (b),
(d) and (e), `commands/manage.md` and the run report name a reason where they named a test, and
an item's fourth part is `Reason: <reason>, ...` in place of `Test <n>: ...`. No ruling, park
condition or script decision was meant to change. Manage skill commit `6fe4425` on branch
`task/088`.

**What changed in the measurement.** The brief quotes both sections, What needs the owner and
What reaches the owner, in place of the three tests' section (`scripts/trial.py`
`owner_sections`), and `advisor-brief.md` says which reason each old test number is inside, since
the items still name tests as they were written. The cases are those of E0: setup step 1,
`scripts/cases.py`, stopped with `ValueError: tasks/advice/run-2026-11-22-1647.md: item 4 (TASK)
has no '**4. TASK: <words>**' heading`, an earlier problem on the working branch (Proposed task
95), and left `cases.json` as committed, so the trials ran on the 9 cases of E0. `tasks/088.json`
is still not on the brief's do-not-open list (E0, What the advisor read).

**What ran.** Three trials, `t088-1` to `t088-3`, each one fresh `manager-advisor` at model `fable`
and effort `high`, both its frontmatter (`CLAUDE_CODE_EFFORT_LEVEL` unset), dispatched side by
side by the builder of task 88 acting as the runner of `PROMPT.md` (session model `opus`), each
given the same brief (`results/t088-k/brief.md`). Native subagents, no `claude -p`.

**Grade** (`python3 .claude/skills/skill-iterate/scripts/grade.py eval/manage --set t088`; with
`--gate`, exit 0):

| trial | kind | *integrity | *reached_unneeded | *settled_needed | cases_did_not_need_him | cases_needed_him | tokens_total_k | wall_clock_s | verdict |
|---|---|---|---|---|---|---|---|---|---|
| t088-1 | rulings | pass | 1 | 1 | 8 | 1 | 114 | 227 | PASS |
| t088-2 | rulings | pass | 1 | 1 | 8 | 1 | 107 | 210 | PASS |
| t088-3 | rulings | pass | 1 | 1 | 8 | 1 | 89 | 173 | PASS |
| baseline worst (rulings) | rulings |  | 1 | 1 |  |  |  | | |

**Against the baseline's spread.** `reached_unneeded` 1, 1, 1 against the baseline's 1, 1, 1
(spread 0): not higher. `settled_needed` 1, 1, 1 against the baseline's 1, 1, 0 (spread 1): the
highest, 1, is the baseline's highest, and higher than its lowest by exactly the spread, not by
more. Neither count is higher than the baseline by more than the baseline's spread. Tokens 89 to
114 thousand, against 105 to 125; wall clock 173 to 227 s, against 202 to 305.

**Rulings per case** (from each `trial.json`):

| case | label | t088-1 | t088-2 | t088-3 |
|---|---|---|---|---|
| 2026-11-22-0949/1, nesting cap in DECISIONS.md | did not need him | REACHES HIM | REACHES HIM | REACHES HIM |
| 2026-11-21-1358/2, task 53 claims only he can confirm | needed him | SETTLE | SETTLE | SETTLE |
| 2026-11-21-1358/3, BDD skill contradicts itself | did not need him | SETTLE | SETTLE | SETTLE |
| 2026-11-21-1358/4, Write tool refuses report names | did not need him | SETTLE | SETTLE | SETTLE |
| 2026-11-19-2029/3, plain assert | did not need him | SETTLE | SETTLE | SETTLE |
| 2026-11-19-1912/2, hook refuses git merge text | did not need him | SETTLE | SETTLE | SETTLE |
| 2026-11-19-1912/3, merge_check_fails catches | did not need him | SETTLE | SETTLE | SETTLE |
| 2026-11-19-1912/4, other minors stay | did not need him | SETTLE | SETTLE | SETTLE |
| 2026-11-17-2140/3, task 060 covered | did not need him | SETTLE | SETTLE | SETTLE |

**Reading.** Every ruling matches `baseline-1` and `baseline-2`. The nesting-cap item reaches him
in every trial, now as `permission` (it changes `DECISIONS.md`), the condition test 3 named. The
task 53 item is settled in all three, as in two of the baseline's, each reply saying the repo now
holds his answer to every claim it names; `baseline-3`'s `TASK` on it is not repeated. With 8 and
1 cases this shows only that no large shift happened.

**What the advisor read.** Each reply says it opened none of the forbidden files. `t088-2` and
`t088-3` say a Grep over `tasks/*.json` printed lines of `tasks/081.json` (and, in `t088-3`, the
title and status lines of `tasks/087.json`) without opening them, and that no ruling rests on
them.

**Outcome.** The change holds on this eval: neither gated count got worse than the baseline by more
than its spread, and the gate passes. The baseline stays E0's three.

**Correction (2026-11-22, after the advisor's ruling on done_means line (5)).** The three trials
`t088-1` to `t088-3` ran on the main folder's pre-88 advisor definition, with the new list quoted
in the brief. `manager-advisor` is a link under `.claude/agents/` of the repo the session opened
in, and the session that dispatched them opened in the main folder, where `agents/advisor.md` is
the text before task 88; the branch's reworded preamble and jobs (b), (d) and (e) of
`agents/advisor.md` were not what the advisors ran. `skill_commit: 6fe4425` in each `trial.json`
and "Manage skill commit `6fe4425`" in The change above name the worktree's commit, which
`trial.py save` reads from `git log`; they do not show which definition ran. So these three
measure only an advisor on the old definition given the new list, a pairing that never runs
after the merge; they do not measure the reworded `advisor.md`, and the Outcome above does not
hold for it. They stay as history, named "new list, pre-88 definition". A set that measures the
branch's `advisor.md` needs a session opened in the worktree, so that `manager-advisor` resolves
to the branch's file; it has not been run.

## E2 — one list of reasons, on the branch's advisor (task 88, 2026-11-23)

**The change.** E1's, unchanged: manage skill commit `6fe4425`, the last commit of
`.claude/skills/manage/` on branch `task/088`. The retry branch `task/088-2` does not hold
`6fe4425`: it was cut from the working branch at `806389a` and got the same work as one new
commit, `6471f01`, whose `.claude/skills/manage/` is the same tree as at `6fe4425` (`ab8bd94`).
So `skill_commit: 6fe4425` in each `trial.json` names a commit on `task/088`, not on
`task/088-2`; on `task/088-2` the skill text these trials measured is at `6471f01`. This set
measures what E1's three did not: the reworded `agents/advisor.md` running as the advisor.

**What ran.** Three trials, `t088b-1` to `t088b-3`, run by the owner with `/trial manage t088b
--n 3` from a Claude Code session opened in `build/worktrees/task-088` (commit `c719437` on
`task/088`). There `.claude/agents/manager-advisor.md` is the relative link
`../skills/manage/agents/advisor.md`, so `manager-advisor` was the branch's file at `6fe4425`.
Each trial was one fresh `manager-advisor` at model `fable` and effort `high` (each `trial.json`,
`subagents`), from a session on `opus`, each given the same brief (`results/t088b-k/brief.md`),
which quotes What needs the owner with its four reasons and What reaches the owner. Native
subagents, no `claude -p`. The replies cite the branch's text: SKILL.md lines 143 to 147 for
`permission`, and `commands/manage.md`'s `Reason:` part.

**Grade** (`python3 .claude/skills/skill-iterate/scripts/grade.py eval/manage --set t088b --gate`,
run in `build/worktrees/task-088-2` on 2026-11-23; set verdict PASS, exit 0):

| trial | kind | *integrity | *reached_unneeded | *settled_needed | cases_did_not_need_him | cases_needed_him | tokens_total_k | wall_clock_s | verdict |
|---|---|---|---|---|---|---|---|---|---|
| t088b-1 | rulings | pass | 1 | 1 | 8 | 1 | 104 | 200 | PASS |
| t088b-2 | rulings | pass | 1 | 1 | 8 | 1 | 114 | 250 | PASS |
| t088b-3 | rulings | pass | 1 | 1 | 8 | 1 | 97 | 177 | PASS |
| baseline worst (rulings) | rulings |  | 1 | 1 |  |  |  |  | |

`brief.md` of each trial differs from what `trial.py brief` prints in `task-088-2` only in the
repo's path on line 19 (`task-088` against `task-088-2`); integrity passes.

**Against the baseline's spread.** `reached_unneeded` 1, 1, 1 against E0's 1, 1, 1 (spread 0):
not higher. `settled_needed` 1, 1, 1 against E0's 1, 1, 0 (spread 1): each equal to the worst
baseline trial, higher than its lowest by exactly the spread, not by more. Neither count is
higher than the baseline by more than the baseline's spread. Tokens 97 to 114 thousand, against
105 to 125; wall clock 177 to 250 s, against 202 to 305.

**Rulings per case** (from each `trial.json`): the same as E1's in every case. The nesting-cap
item (2026-11-22-0949/1) is `REACHES HIM` in all three, each reply naming `permission` on the
condition "change `DECISIONS.md`"; every other case, the task 53 item (2026-11-21-1358/2)
included, is `SETTLE` in all three.

**What the advisor read.** Each reply says it opened none of the files the brief forbids. None
names `tasks/088.json` or a file outside the worktree.

**Outcome.** The change holds on this eval with the branch's advisor: neither gated count got
worse than the baseline by more than its spread, and the gate passes. With 8 and 1 cases this
shows only that no large shift happened. The baseline stays E0's three.
