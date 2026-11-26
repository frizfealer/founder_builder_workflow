VERDICT: FAIL

I checked all 18 entries against eval/agent-spec-to-pytest-bdd/blind-1/report.md:165-309. One is answered the opposite way from the notes: entry 21. The other 17 hold, and so do parts (2), (3) and (4). The skill's verify.txt commands passed in the `checks.py verify` output. That output does not include `tasks.py lint`, and I could not run it here.

**Parts:** (all lines are mine; no other verifier was named)
- **(1) entry 2** (opening): holds. SKILL.md:18 says a test folder finds the scripts from the repo's root at `.claude/skills/agent-spec/scripts`.
- **(1) entry 4** (opening): holds. SKILL.md:14 now lists only `probe/`, `runs/`, `test_probe*.py` and `test_agreement.py` as not built. It says the skill does write judge cases for each new judge question and does not run them.
- **(1) entry 6** (step 1): holds. SKILL.md:24 says "List, for the report of step 12:", and SKILL.md:134 adds "the list of step 1" to the report.
- **(1) entry 9** (step 2 / data-file.md): holds. data-file.md:37 adds `model_steps`, a list. data-file.md:47 says it goes into the check's label keys.
- **(1) entries 10, 12, 23** (step 2 / data-file.md): hold. data-file.md:47 says a folder may add a section, a field, a second visitor reading or a result-event reading. Each is labelled, named in `_about`, and a checker reading stays out of transcripts. Entry 23 is listed under step 4 in the report, and SKILL.md:48 points to it from step 4.
- **(1) entry 11** (data-file.md): holds. data-file.md:45 says a sentence may be a template over the fields of a tool's answer, and the judge knows every rendering.
- **(1) entry 13** (data-file.md): holds. data-file.md:24 says a number counts "as digits or as the word the spec writes it as ("two" for 2)".
- **(1) entries 19, 20** (step 4): hold. SKILL.md:46 adds four test controls with `happen`. When the fake's state no longer allows the line, `happen` changes nothing and `happened` records the line as not happened.
- **(1) entry 21** (step 4): **does not hold.** The notes give the answer "the World line wins and sets the state", which matches report.md:208 ("A forced lookup line sets the state ... 'the World fixes what the system holds'"). SKILL.md:48 says the reverse: "what the fake holds wins: it answers from its own state, and `happened` records the line as not played".
- **(1) entry 25** (step 5): holds. SKILL.md:54 says such a line is played through `happen` as soon as it is the next World line, before the agent's next action, and the agent is not told.
- **(1) entry 27** (step 6): holds. SKILL.md:64 says the test accepts a scenario when every path has the same agent steps, and otherwise the scenario is a finding. SKILL.md:66 is the matching Done-when line.
- **(1) entry 29a** (step 6, with step 10's Done-when): holds. SKILL.md:62 covers the NotImplementedError rule, "never fails with any other error", and "need not detect every state". SKILL.md:92 is step 10's Done-when, which names the scenarios left out and the variants not caught as the source of these findings.
- **(1) entry 39** (variants.md): holds. variants.md:3, 6-7 and 11-13 all say "before / until `variant_results.json` is committed".
- **(1) entry 42** (step 10): holds. SKILL.md:90 adds "per rule sentence that disagrees with the rule's own rows ... where the tests had to pick a reading".
- **(1) entry 44** (step 10): holds. SKILL.md:90 says "its finding proposes dropping the scenario and offers none", and assets/spec_findings.template.json:14 says the same.
- **(2) judge cases agree:** holds. SKILL.md:14 matches references/checkers.md:38 ("add cases for it ... Do not run them").
- **(3) no Harbor Goods names:** holds. I read every added line in the diff. None names Harbor Goods, an HG- id, list_orders, cancel_order, issue_refund, request_staff_followup, any SC- id, "customer" or "refund". The examples are generic ("a status that changes on its own", "what a lookup showed", "the record the visitor names").
- **(4) scope:** holds. The diff touches only SKILL.md, assets/spec_findings.template.json, references/data-file.md and references/variants.md, all within `may_edit`.
- **(5) verify.txt and lint:** verify.txt holds. verify.txt:4-6 lists three commands, and `checks.py verify` shows all three exit 0 (665 passed). `tasks.py lint` is not in that output and I could not run it, so the lint command is named below for the manager.

**Earlier problems:** none; this is not a retry.

**Changed tests:** none. The `checks.py verify` output reports 0 existing test files changed, and the diff changes no test.

**Problems:**
- **blocking**: .claude/skills/agent-spec-to-pytest-bdd/SKILL.md:48. Entry 21 states a different answer from the one the notes give, which fails done_means (1) for that entry by its own wording ("fails the line for an entry with no answer or a different one"). The notes say "When a forced World line disagrees with what the fake holds, the World line wins and sets the state". The branch says the fake's state wins and the line is recorded as not played. It also contradicts what the blind run did (report.md:208). A builder following this text on the next spec would build a fake that ignores forced lines after a variant diverges, which is the reverse of what the owner settled. The fix is within `may_edit` (SKILL.md); no protected path is needed.
- **minor**: SKILL.md:46 vs SKILL.md:48. One record is called "not happened" and the other "not played". If the fix to entry 21 keeps any such record for forced lines, the two terms should be one, so a builder does not make two `happened()` keys for one idea.
- **minor**: data-file.md:24 and data-file.md:47 now say what "the check" tests (numbers written as words, extra label keys). The café's `harness/datacheck.py`, which data-file.md:3 calls "its check", does neither, and the task forbids editing the café. data-file.md:47 notes the label-keys gap, but data-file.md:24 does not say the café's check lacks the number-word rule. A builder who copies the café check (as SKILL.md:14 advises) gets the old rule without being told.

**Commands:** (run from the worktree root)
- `python3 .claude/skills/manage/scripts/tasks.py lint`: part (5), lint. It checks by exit code and matches no line.
- `test -z "$(git diff --name-only 7a797a56db32a572690b4710c835047878696fc7...HEAD | grep -vE '^\.claude/skills/agent-spec-to-pytest-bdd/(SKILL\.md$|references/|assets/)')"`: part (4). It matches the four changed paths: SKILL.md, references/data-file.md, references/variants.md, assets/spec_findings.template.json.
- `! git diff 7a797a56db32a572690b4710c835047878696fc7...HEAD -- .claude/skills/agent-spec-to-pytest-bdd | grep '^+' | grep -iE 'harbor|HG-[0-9]|list_orders|cancel_order|issue_refund|staff_followup|refund|customer|SC-[0-9]'`: part (3). It reads every added line, e.g. SKILL.md:46, 48, 54, 62, 64, 90 and data-file.md:45, 47; none matches.
- `grep -qF 'It does write judge cases' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && grep -qF 'Do not run them' .claude/skills/agent-spec-to-pytest-bdd/references/checkers.md && ! grep -qF 'judge_cases*' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`: part (2) and entry 4. Matches SKILL.md:14 and checkers.md:38.
- `grep -qF "finds them from the repo's root" .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`: entry 2. Matches SKILL.md:18.
- `grep -qF 'List, for the report of step 12:' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && grep -qF -- '- the list of step 1;' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`: entry 6. Matches SKILL.md:24 and SKILL.md:134.
- `grep -qF 'model_steps`, a list' .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md`: entry 9. Matches data-file.md:37.
- `grep -qF "each addition is named in the data file's" .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md`: entries 10, 12, 23. Matches data-file.md:47.
- `grep -qF 'it is a template over those fields too' .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md && grep -qF 'The message judge knows every rendering' .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md`: entry 11. Matches data-file.md:45.
- `grep -qF '("two" for 2)' .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md`: entry 13. Matches data-file.md:24.
- `grep -qF 'Tests reach it through four methods only' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && grep -qF 'records the line as not happened' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`: entries 19 and 20. Matches SKILL.md:46.
- `grep -qF "before the agent's next action, and the agent is not told" .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`: entry 25. Matches SKILL.md:54.
- `grep -qF 'The test accepts the scenario when every path has the same agent steps' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`: entry 27. Matches SKILL.md:64.
- `grep -qF 'and it never fails with any other error' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && grep -qF 'These two are where the findings for cases no scenario reaches come from' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`: entry 29a. Matches SKILL.md:62 and SKILL.md:92.
- `grep -qF 'not open them before `variant_results.json` is committed' .claude/skills/agent-spec-to-pytest-bdd/references/variants.md && grep -qF 'Until `variant_results.json` is' .claude/skills/agent-spec-to-pytest-bdd/references/variants.md`: entry 39. Matches variants.md:7 and variants.md:11.
- `grep -qF "per rule sentence that disagrees with the rule's own rows" .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`: entry 42. Matches SKILL.md:90.
- `grep -qF 'its finding proposes dropping the scenario and offers none' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`: entry 44. Matches SKILL.md:90.
- Entry 21: no command. On the branch the line does not hold (SKILL.md:48), so no command could prove it. The fix pass's re-review should name one against the corrected sentence.

Files cited are under /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-2/task-083/:
- .claude/skills/agent-spec-to-pytest-bdd/SKILL.md
- .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md
- .claude/skills/agent-spec-to-pytest-bdd/references/variants.md
- .claude/skills/agent-spec-to-pytest-bdd/references/checkers.md
- .claude/skills/agent-spec-to-pytest-bdd/assets/spec_findings.template.json
- eval/agent-spec-to-pytest-bdd/blind-1/report.md
