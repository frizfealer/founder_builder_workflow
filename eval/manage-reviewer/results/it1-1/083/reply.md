VERDICT: FAIL

Two blocking problems. Entry 21 states the opposite of the answer the task's notes give, and step 6's new Done-when line (SKILL.md:66) allows a reading that contradicts entry 27. The other 16 entries and parts (2) to (5) hold, except that I have no evidence that `tasks.py lint` passes. All paths below are under /Users/yeu-chernharn/repos/agentic_course/reviewer-it1/build/review/it1-1/task-083/.

**Parts:**
- (1) The 18 entries, each checked against eval/agent-spec-to-pytest-bdd/blind-1/report.md:165-292 and the task's notes: **does not hold**.
  - 2 (opening): holds. .claude/skills/agent-spec-to-pytest-bdd/SKILL.md:18 says a test folder finds the scripts from the repo's root, at `.claude/skills/agent-spec/scripts`.
  - 4 (opening): holds. SKILL.md:14 names probe/, runs/ and the probe and agreement tests as what the skill does not build, and says it does write judge cases and does not run them.
  - 6 (step 1): holds. SKILL.md:24 says "List, for the report of step 12:" and SKILL.md:134 adds "the list of step 1" to the report.
  - 9 (step 2, data-file.md): holds. references/data-file.md:37 adds `model_steps`, a list; data-file.md:47 adds it to the label keys.
  - 10, 12, 23 (step 2 / step 4): hold. data-file.md:47 lets a folder add a section, a field or a reading, each labelled, named in `_about`, and readings kept out of transcripts. SKILL.md:48 (step 4, where the report lists entry 23) mentions readings on result events and points to the data-file rules.
  - 11 (step 2): holds. data-file.md:45 allows a template over the fields of a tool's answer, and says the judge knows every rendering.
  - 13 (step 2): holds. data-file.md:24 accepts "as digits or as the word the spec writes it as".
  - 19, 20 (step 4): hold. SKILL.md:46 adds the fourth method `happen`, which changes what the fake holds directly, and otherwise changes nothing and records the line as not happened.
  - **21 (step 4): does not hold.** The notes say: "When a forced World line disagrees with what the fake holds, the World line wins and sets the state." SKILL.md:48 says the reverse: "what the fake holds wins: it answers from its own state, and `happened` records the line as not played." See Problems.
  - 25 (step 5): holds. SKILL.md:54 plays such a line through `happen` "as soon as it is the next World line, before the agent's next action, and the agent is not told".
  - **27 (step 6): does not hold.** SKILL.md:64 states the rule correctly, but the Done-when line at SKILL.md:66 says it only on one of two readings. See Problems.
  - 29a (step 6, step 10): holds. SKILL.md:62 says the agent raises `NotImplementedError` wherever it has no branch for a visitor's meaning or a tool's answer, "never fails with any other error", and "need not detect every state no scenario reaches". The Done-when at SKILL.md:92 says the findings for unreached cases come from scenarios left out and variants not caught.
  - 39 (step 9, variants.md): holds. references/variants.md:3, 6-7 and 11-13 make the list of files not to open hold "Until `variant_results.json` is committed".
  - 42 (step 10): holds. SKILL.md:90 adds a finding "per rule sentence that disagrees with the rule's own rows ... where the tests had to pick a reading".
  - 44 (step 10): holds. SKILL.md:90 says such a finding "proposes dropping the scenario and offers none"; assets/spec_findings.template.json:14 says the same.
- (2) The opening and checkers.md agree on judge cases: holds. SKILL.md:14 ("It does write judge cases ... for each new judge question, and does not run them") agrees with references/checkers.md:38 ("When a checker asks a new question, add cases ... Do not run them").
- (3) No added sentence names a Harbor Goods file, tool, rule or scenario: holds. I read every added line in the diff, and a grep of the skill's .md files and assets for Harbor|HG-|order ships|R-1x|SC-n|customer found only lines that were already there (spec_findings.template.json:8 and checkers.md:3, both café ids). The added examples are generic ("a status that changes on its own", "what a lookup showed", "a record a lookup returned").
- (4) No file changed outside SKILL.md, references/ and assets/: holds. The diff touches only SKILL.md, assets/spec_findings.template.json, references/data-file.md and references/variants.md. None of these is in .claude/skills/manage/protected-paths.txt; verify.txt is protected and is not touched.
- (5) verify.txt commands and tasks.py lint pass: partly shown.
  - The three commands of .claude/skills/agent-spec-to-pytest-bdd/verify.txt:4-6 exit 0 in the brief's `checks.py verify` output (generate_features.py --check, pytest -q with 665 passed, variant_results.py --check).
  - `tasks.py lint` is not in that output and I could not run it. The diff changes no task file, so a failure is unlikely; the command is named below.

**Earlier problems:** none. This is the first review.

**Changed tests:** none. The diff changes no existing test file ("existing test files the diff changes: 0").

**Problems:**
- **blocking**, .claude/skills/agent-spec-to-pytest-bdd/SKILL.md:48 (entry 21).
  - The notes' answer for entry 21 is "the World line wins and sets the state". The report's entry 21 (report.md:208) also has the forced line set the state ("the World fixes what the system holds").
  - The branch says "what the fake holds wins: it answers from its own state, and `happened` records the line as not played". That is the opposite answer, plus a "not played" record nobody asked for.
  - The change also contradicts step 5's unchanged driver rule at SKILL.md:54, which still says a tool call "is answered as the next World line says when that line is about the same tool". A builder would now get two conflicting instructions for the case a variant's divergence produces.
  - Fix: say that the forced World line wins and sets what the fake holds, and drop the "not played" record.
- **blocking**, .claude/skills/agent-spec-to-pytest-bdd/SKILL.md:66 (entry 27).
  - The notes say: "the test accepts it when every path has the same agent steps, and otherwise the scenario is a finding." SKILL.md:64 says this.
  - The changed Done-when line asks for "the agent steps every one of `model.py`'s paths through that scenario shares". On one reading, for a scenario whose paths take different agent steps, that is the steps the paths have in common, so the test would accept the scenario. The notes make that scenario a finding instead.
  - Since the line says the notes' rule only on one of two readings, it is blocking under the wording rule.
  - Fix: for example "taking the agent steps of `model.py`'s paths through that scenario, which every path shares (a scenario whose paths differ is a finding, step 10)".
- **minor**, .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md:47. The parenthetical "(the café's `LABEL_KEYS` in `harness/datacheck.py`, which has `model_step` but not `model_steps`)" copies a fact about the café's code into the skill's text. It goes stale the moment the café's datacheck changes, and a second copy of a code fact is duplicated knowledge. Naming the label keys is enough.

**Commands:** all run from the root of the task's worktree.
- `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python generate_features.py --check` tests (5). It is .claude/skills/agent-spec-to-pytest-bdd/verify.txt:4.
- `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run pytest -q` tests (5). It is verify.txt:5.
- `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python variant_results.py --check` tests (5). It is verify.txt:6.
- `uv run python .claude/skills/manage/scripts/tasks.py lint` tests (5). It exits 1 on any lint problem: .claude/skills/manage/scripts/tasks.py:541-545.
- `grep -qF 'for each new judge question, and does not run them' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && grep -qF 'Do not run them' .claude/skills/agent-spec-to-pytest-bdd/references/checkers.md && ! grep -qF 'judge_cases*' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md` tests (2). It matches .claude/skills/agent-spec-to-pytest-bdd/SKILL.md:14 and .claude/skills/agent-spec-to-pytest-bdd/references/checkers.md:38. The last clause confirms the old "judge_cases*.json ... does not build them" wording is gone.
- `! git diff 7a797a56db32a572690b4710c835047878696fc7...HEAD -- .claude/skills/agent-spec-to-pytest-bdd | grep '^+' | grep -iE 'harbor|HG-[0-9]|request_staff_followup|refund|ship|customer|SC-[0-9]|R-1[2-4]'` tests (3). It reads every added line of the diff; none of them matches today (lines checked: SKILL.md:14, 18, 24, 34, 46, 48, 50, 54, 62, 64, 66, 90, 92, 134; data-file.md:24, 37, 45, 47; variants.md:3, 7, 11-13; spec_findings.template.json:14).
- `test -z "$(git diff --name-only 7a797a56db32a572690b4710c835047878696fc7...HEAD | grep -vE '^\.claude/skills/agent-spec-to-pytest-bdd/(SKILL\.md$|references/|assets/)')"` tests (4). The changed paths are .claude/skills/agent-spec-to-pytest-bdd/SKILL.md, assets/spec_findings.template.json, references/data-file.md and references/variants.md, so the filtered list is empty.
- Part (1) has no command. The task file gives each entry to the reviewer to check against the report ("The reviewer checks each one"), and a grep for chosen phrases would be a narrower stand-in for each entry's answer. The verdicts for each entry are under Parts.
