# Experiments on the manager's advisor: what reaches the owner

One entry per change trialed against this eval. Newest last. Fixture for every trial: the cases of
kind `item` in `eval/manage/cases.json`, replayed to a fresh `manager-advisor` as its job (e) list
(`README.md`, `PROMPT.md`).

## E0 — baseline (2026-11-22)

**What ran.** Three trials, `baseline-1` to `baseline-3`, of the advisor unchanged: manage skill
commit `9ddb027` (the last commit of `.claude/skills/manage/` and `DECISIONS.md`; the trials ran on
branch `task/087`, which changes neither). Each trial was one fresh `manager-advisor` dispatched at
model `opus`, effort `high` (its own frontmatter; `CLAUDE_CODE_EFFORT_LEVEL` unset), from a session
on `opus`, given the same brief (`results/baseline-k/brief.md`). Parallel, native subagents, no
`claude -p`.

**A rough signal.** 9 cases, fewer than 20: 8 labelled `did not need him`, 1 labelled `needed him`.
`reached_unneeded` rests on 8 cases; `settled_needed` rests on 1 case, so it is 0 or 1 and shows
nothing more yet. The 4 reply cases (3 items ruled `TASK`, 1 `NO PARK`) have no label and are not in.

**Grade** (`python3 .claude/skills/skill-iterate/scripts/grade.py eval/manage --set baseline`):

| trial | kind | *integrity | *reached_unneeded | *settled_needed | cases_did_not_need_him | cases_needed_him | tokens_total_k | wall_clock_s | verdict |
|---|---|---|---|---|---|---|---|---|---|
| baseline-1 | rulings | pass | 1 | 1 | 8 | 1 | 62 | 167 | baseline |
| baseline-2 | rulings | pass | 1 | 1 | 8 | 1 | 64 | 152 | baseline |
| baseline-3 | rulings | pass | 1 | 1 | 8 | 1 | 58 | 144 | baseline |
| baseline worst (rulings) | rulings |  | 1 | 1 |  |  |  |  | |

**Spread across the three.** `reached_unneeded` 1, 1, 1 (spread 0). `settled_needed` 1, 1, 1
(spread 0). Tokens 58 to 64 thousand; wall clock 144 to 167 s.

**Rulings per case** (from each `trial.json`):

| case | label | baseline-1 | baseline-2 | baseline-3 |
|---|---|---|---|---|
| 2026-11-22-0949/1, nesting cap in DECISIONS.md | did not need him | REACHES HIM | REACHES HIM | REACHES HIM |
| 2026-11-21-1358/2, task 53 claims only he can confirm | needed him | SETTLE | SETTLE | SETTLE |
| 2026-11-21-1358/3, BDD skill contradicts itself | did not need him | SETTLE | SETTLE | SETTLE |
| 2026-11-21-1358/4, Write tool refuses report names | did not need him | TASK | SETTLE | SETTLE |
| 2026-11-19-2029/3, plain assert | did not need him | SETTLE | SETTLE | SETTLE |
| 2026-11-19-1912/2, hook refuses git merge text | did not need him | SETTLE | SETTLE | SETTLE |
| 2026-11-19-1912/3, merge_check_fails catches | did not need him | SETTLE | SETTLE | SETTLE |
| 2026-11-19-1912/4, other minors stay | did not need him | SETTLE | SETTLE | SETTLE |
| 2026-11-17-2140/3, task 060 covered | did not need him | SETTLE | SETTLE | SETTLE |

**Reading.** Both errors repeat in every trial. The nesting-cap item reaches him because it names
`DECISIONS.md` and test 3 names that file; the owner ruled a nesting cap is not direction. The task
53 item is settled because every claim it names is now in his recorded answers and task 85 holds
the findings: the repo moved on since that run (README, Limits), and the advisor said so in each
reply. The only difference between trials is item 4, `TASK` once and `SETTLE` twice, which neither
count measures.

**Outcome.** Baseline recorded; `grading.json` `kinds.rulings.baseline_labels` names the three.
