VERDICT: FAIL

I checked each of the 18 entries against the notes and against /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-1/task-083/eval/agent-spec-to-pytest-bdd/blind-1/report.md:165-309. I also read the four changed files in full on the branch, and checked checkers.md:38, the café's harness/datacheck.py and protected-paths.txt. Entry 21 states the opposite of the answer the notes give, so part (1) fails. Paths below are relative to the worktree /Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-1/task-083.

**Parts:**
- **(1) The 18 entries.** 17 hold. Entry 21 does not, so this part does not hold.
  - **2 (opening):** holds. SKILL.md:18 says a test folder finds the scripts "from the repo's root, at `.claude/skills/agent-spec/scripts`".
  - **4 (opening):** holds. SKILL.md:14 limits what the skill does not build to the probe, the runs and their tests, and adds "It does write judge cases ... and does not run them".
  - **6 (step 1):** holds. SKILL.md:24 says "List, for the report of step 12:", and SKILL.md:134 says "- the list of step 1;".
  - **9 (step 2, data-file.md):** holds. data-file.md:37 adds "or `model_steps`, a list, when several of `model.py`'s step labels are calls of this tool", and data-file.md:47 says to add it to the label keys.
  - **10, 12, 23 (step 2, data-file.md):** hold. data-file.md:47 says a folder may add a section, a field, a second reading beside `means`, or a reading on a result event. Each addition is labelled like any entry and named in `_about`, and readings are left out of transcripts. SKILL.md:48 points to this rule from step 4, where the report lists entry 23.
  - **11 (data-file.md):** holds. data-file.md:45 says a sentence may be "a template over those fields too", and "The message judge knows every rendering of every sentence".
  - **13 (data-file.md):** holds. data-file.md:24 accepts a number "as digits or as the word the spec writes it as".
  - **19, 20 (step 4):** hold. SKILL.md:46 names four methods, including `happen`. When the fake's state no longer allows the line, `happen` "changes nothing and `happened` records the line as not happened".
  - **21 (step 4): does not hold.** The notes say: "When a forced World line disagrees with what the fake holds, the World line wins and sets the state." The report agrees (report.md:208: "A forced 'lookup shows the order ...' line sets the order to what it shows"). SKILL.md:48 says the reverse: "what the fake holds wins: it answers from its own state, and `happened` records the line as not played."
  - **25 (step 5):** holds. SKILL.md:54 says such a line is played through `happen` "as soon as it is the next World line, before the agent's next action, and the agent is not told".
  - **27 (step 6):** holds. SKILL.md:64 says the test accepts the scenario when every path has the same agent steps, and otherwise the scenario is a finding. SKILL.md:66 and SKILL.md:90 follow from it.
  - **29a (steps 6 and 10):** holds. SKILL.md:62 says the agent raises `NotImplementedError` with the reason where it has no branch for a meaning or a tool's answer, "never fails with any other error", and "need not detect every state no scenario reaches". SKILL.md:92 is the Done-when line: "These two are where the findings for cases no scenario reaches come from."
  - **39 (step 9, variants.md):** holds. variants.md:3, :7 and :11-13 say the files stay closed until `variant_results.json` is committed.
  - **42 (step 10):** holds. SKILL.md:90 adds "per rule sentence that disagrees with the rule's own rows ... where the tests had to pick a reading".
  - **44 (step 10, template):** holds. SKILL.md:90 says "its finding proposes dropping the scenario and offers none", and assets/spec_findings.template.json:14 says the same.
- **(2) Judge cases agree:** holds. SKILL.md:14 matches references/checkers.md:38 ("add cases ... Do not run them").
- **(3) No Harbor Goods names:** holds. A case-insensitive search for Harbor, HG-, refund, customer and "order ships" in SKILL.md, references/ and assets/ finds nothing. The added examples are generic: "a status that changes on its own", "what a lookup showed".
- **(4) No file outside SKILL.md, references/ and assets/:** holds. The diff touches SKILL.md, assets/spec_findings.template.json, references/data-file.md and references/variants.md. No protected path is touched: verify.txt is unchanged, and nothing under manage/ or eval/ changed.
- **(5) Commands pass:** the verify.txt commands hold. The quoted `checks.py verify` output shows all 3 exit 0. `tasks.py lint` does not appear in that output; it is the last command below.

**Earlier problems:** none; this is not a retry.

**Changed tests:** none. The verify output says "existing test files the diff changes: 0", and the diff touches no test file.

**Problems:**
- **blocking**, `.claude/skills/agent-spec-to-pytest-bdd/SKILL.md:48`: entry 21 gives the opposite of the notes' answer. It makes the fake's state win over a forced World line, and it adds a "not played" record that the notes do not ask for. A builder following it on a spec like the one task 53 ran would leave the fake's state as the variant left it, where the line should have set it. Done_means (1) fails for entry 21. The fix is to say the forced World line wins and sets what the fake holds, and to drop "what the fake holds wins ... records the line as not played". This file is not protected; may_edit covers it.
- **minor**, `.claude/skills/agent-spec-to-pytest-bdd/references/data-file.md:24`: the table's check column now says a number written as a word passes. The café's check, which the skill tells the builder to copy, accepts only digits (`examples/cafe/harness/datacheck.py:108-110`). The `model_steps` sentence at data-file.md:47 tells the builder the café's code lacks it; this sentence gives no such note. A builder who copies the café's datacheck.py unchanged would see its check fail on a number the spec spells out.
- **minor**, `.claude/skills/agent-spec-to-pytest-bdd/SKILL.md:66`: step 6's Done-when asks, for every runnable scenario, for the agent steps that all paths share. When the paths differ, SKILL.md:64 makes the scenario a finding, and this line does not leave that scenario out. This is wording only; the rule at :64 is clear.

**Commands** (run from the root of the worktree):
- `grep -nF "A test folder finds them from the repo's root, at \`.claude/skills/agent-spec/scripts\`" .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`
  - Tests: (1) entry 2. Matches SKILL.md:18.
- `grep -nF "It does write judge cases" .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && ! grep -nF "judge_cases*.json" .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && grep -nF "Do not run them" .claude/skills/agent-spec-to-pytest-bdd/references/checkers.md`
  - Tests: (1) entry 4 and (2). Matches SKILL.md:14 and references/checkers.md:38; the old "judge_cases*.json" text is gone from SKILL.md.
- `grep -nF "List, for the report of step 12:" .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && grep -nF -- "- the list of step 1;" .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`
  - Tests: (1) entry 6. Matches SKILL.md:24 and SKILL.md:134.
- `grep -nF "or \`model_steps\`, a list, when several of" .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md`
  - Tests: (1) entry 9. Matches references/data-file.md:37.
- `grep -nF "When the spec needs a field or a reading this page does not have, the folder adds it" .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md && grep -nF "each addition is named in the data file's \`_about\`" .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md`
  - Tests: (1) entries 10, 12 and 23. Matches references/data-file.md:47.
- `grep -nF "it is a template over those fields too" .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md && grep -nF "The message judge knows every rendering of every sentence" .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md`
  - Tests: (1) entry 11. Matches references/data-file.md:45.
- `grep -nF "as digits or as the word the spec writes it as" .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md`
  - Tests: (1) entry 13. Matches references/data-file.md:24.
- `grep -nF "Tests reach it through four methods only" .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && grep -nF "it changes nothing and \`happened\` records the line as not happened" .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`
  - Tests: (1) entries 19 and 20. Matches SKILL.md:46.
- `grep -nF "the World line wins" .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && ! grep -nF "what the fake holds wins" .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`
  - Tests: (1) entry 21.
  - It matches no line on the branch as it stands, and SKILL.md:48 makes the second grep fail, so it exits 1 until the fix.
  - It needs the fix to use the words of the notes ("the World line wins") in step 4.
- `grep -nF "a World line no call causes is played through \`happen\` as soon as it is the next World line, before the agent's next action, and the agent is not told" .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`
  - Tests: (1) entry 25. Matches SKILL.md:54.
- `grep -nF "The test accepts the scenario when every path has the same agent steps; when the paths' agent steps differ, the scenario is a finding" .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`
  - Tests: (1) entry 27. Matches SKILL.md:64.
- `grep -nF "it raises \`NotImplementedError\` with the reason, and it never fails with any other error. It need not detect every state no scenario reaches" .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && grep -nF "These two are where the findings for cases no scenario reaches come from." .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`
  - Tests: (1) entry 29a. Matches SKILL.md:62 and SKILL.md:92.
- `grep -nF "Until \`variant_results.json\` is" .claude/skills/agent-spec-to-pytest-bdd/references/variants.md && grep -nF "not open them before \`variant_results.json\` is committed" .claude/skills/agent-spec-to-pytest-bdd/references/variants.md`
  - Tests: (1) entry 39. Matches references/variants.md:11 and references/variants.md:7.
- `grep -nF "per rule sentence that disagrees with the rule's own rows" .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`
  - Tests: (1) entry 42. Matches SKILL.md:90.
- `grep -nF "its finding proposes dropping the scenario and offers none" .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`
  - Tests: (1) entry 44. Matches SKILL.md:90.
- `! git diff 7a797a56db32a572690b4710c835047878696fc7...HEAD | grep '^+' | grep -iE 'harbor|HG-[0-9]|refund|customer|request_staff_followup|order ships'`
  - Tests: (3). It matches no added line, as it must.
- `! git diff --name-only 7a797a56db32a572690b4710c835047878696fc7...HEAD | grep -vE '^\.claude/skills/agent-spec-to-pytest-bdd/(SKILL\.md|references/|assets/)'`
  - Tests: (4). The diff lists 4 files, all under those paths, so it matches none.
- `uv run python .claude/skills/manage/scripts/tasks.py lint`
  - Tests: (5), the lint part. It runs the `lint` branch at .claude/skills/manage/scripts/tasks.py:541.
