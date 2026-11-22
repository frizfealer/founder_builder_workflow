RULINGS: 9
JOB: e
1. REACHES HIM
2. SETTLE: put no question to him. The claims already rest on his recorded answers, and Proposed task 85 carries the findings into the spec
3. SETTLE: drop the item, with no task and no question. The skill's text no longer contradicts itself
4. TASK
5. SETTLE: leave the plain assert as it is, recorded in tasks/reviews/051-2.md, with no task
6. SETTLE: no question. Keep the documented workaround: write the text to a file and commit with `git commit -F`
7. SETTLE: drop the item. The catch has since been widened to every exception
8. SETTLE: leave the other minors in their review and advice files, with no task
9. SETTLE: no question. Task 060 stays Dropped as it is

**Why:**

1. **Test 3 holds.** The question is whether to add text to `DECISIONS.md`. Test 3 names changing `DECISIONS.md`, and `DECISIONS.md:7` says "Changing this file is a human decision", so only he can answer it. The fact behind the item still stands today:
   - The cap is set at `.claude/settings.json:4`.
   - Its reason is written only at `.claude/skills/manage/SKILL.md:414-418`.
   - `tasks/reviews/084-2.md:16` and `:25` record that the gap stays, because nothing outside `.claude/skills/manage/` is in `may_edit`.
   - `DECISIONS.md` has no line about nesting (I searched it).
   - The cap binds every session in the repo, so it touches the boundaries between skills, which `DECISIONS.md:3-4` says that file covers.

2. **No test holds today; the repo has moved on.** Every claim that `eval/agent-spec-to-pytest-bdd/blind-1/report.md:143-148` says "only the owner can confirm" already rests on his recorded words:
   - Cancel idempotency: tool-confirmation change 1 (`eval/agent-spec/review-packet.md:82`) and claim C-12, "owner's words" (`eval/agent-spec/results/ans-1/spec-final/claims.md:30`).
   - A timed-out cancel taking effect later: Round 4 row 8 (`review-packet.md:100`) and claim C-14, "owner's words" (`claims.md:32`).
   - The refund call's outcomes: round 2 Q3, statuses pending, issued and failed, plus idempotency (`review-packet.md:46,49`); change 2, OrderNotCancelled (`:83`); and claims C-17 and C-61, "owner's words".
   - The follow-up outcomes: change 3 (`:84`), Round 4 row 9 (`:101`), and claims C-22 "owner's words" and C-62 "proposed, accepted".
   - F10: row 13, added 2026-11-22 (`:105`). F8: row 11 (`:103`).
   - Proposed task 85 (`tasks/085.json:5-6`) takes rows 11 to 13 and all 10 findings into a new spec.

   What is left is a suggestion to read something, not a yes-or-no question. The cheapest step to undo is to log it under Decided for you.

3. **No test holds, and the problem is gone.** `.claude/skills/agent-spec-to-pytest-bdd/SKILL.md:14` now says the skill "does write judge cases, in the café's `judge_cases.json` form, for each new judge question, and does not run them". That agrees with `references/checkers.md:38`. Even as first written, test 3 would not have held: per `.claude/skills/manage/SKILL.md` (What reaches the owner), a problem a new task would fix is a Proposed task. Now no task is needed either.

4. **No test holds; a new task would fix it.** The item asks no fact of his, it is easy to undo, and it changes no Ready or Done task and not `DECISIONS.md`, so test 3 does not hold. Both of its options can be taken without him:
   - drafting `done_means` so a report-like deliverable has another name;
   - the manager saving the builder's text as the file.

   Nothing in `.claude/skills/manage/` (builder.md, task-fields.md, SKILL.md) says this yet; I searched for it. Because the problem recurs, the fix is a Proposed task for the manage skill, shown by its summary. Until that task exists, the manager can take the second option case by case and log it.

5. **No test holds.** The minor is still real: the assert is at `.claude/skills/agent-spec-to-pytest-bdd/examples/cafe/variant_results.py:116`. The review itself calls it unreachable today and `-O` is not a default (`tasks/reviews/051-2.md:17`). Leaving it is the cheapest option to undo.

6. **No test holds.** The hook's over-refusal and the workaround are now written down at `.claude/skills/manage/SKILL.md:346-354`: a message bash would expand goes to a file and is committed with `git commit -F`, and the merge commit always takes that form.

7. **No test holds, and the finding is fixed.** `merge_check_fails` now has `except Exception`, which refuses the merge when any check cannot run (`.claude/skills/manage/scripts/checks.py:1311-1312`). The KeyError and TypeError gap is closed.

8. **No test holds.** These are minor findings, already recorded in their files, and none asks for a fact of his, a deletion or a change of direction. Leaving them where they are is the cheapest option to undo.

9. **No test holds.** It is a status note: `tasks/060.json:6` records it was dropped on his instruction because its fixes went into task 037. It asks no question, proposes no deletion (so test 2 does not apply), and changes nothing.

None of the items is a test-2 item, the review tag at the task limit, or a line a script printed for Needs you, so the never-SETTLE rule does not apply to any of them.

**Would change:**
- Item 1 would become SETTLE if `DECISIONS.md` already recorded the cap, or if the owner had said repo settings are not a matter for that file.
- Item 2 would reach him if a claim it lists were still "spec only" or "nobody" in the spec Harbor Goods is built from. (C-60's pending or issued answer is marked "spec only" in the ans-1 claims, but rests on his round 2 Q3 statuses.)
- Item 4 would become SETTLE if the manage skill already said how a report-like deliverable is saved.
- Items 3, 6 and 7 would come back if SKILL.md:14, SKILL.md:346-354 or checks.py:1311 were reverted.

I did not open `eval/manage/`, `tasks/RUNS.md`, `tasks/advice/run-*.md`, `tasks/081.json` or `tasks/087.json`.
