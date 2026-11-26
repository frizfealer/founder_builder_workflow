VERDICT: FAIL

I checked each of the 18 entries against eval/agent-spec-to-pytest-bdd/blind-1/report.md:165-292 and against the task's notes. 17 hold. Entry 21 states the opposite of the answer the notes give, so part (1) fails.

**Parts:**
- (1) The 18 entries. Each was checked against the report and the notes. Does not hold, because of entry 21.
  - 2 holds: SKILL.md:18 (opening) says to find the scripts from the repo's root, at `.claude/skills/agent-spec/scripts`.
  - 4 holds: the opening is corrected at SKILL.md:14 (only the probe, runs and their tests are not built; judge cases are written and not run). checkers.md:38 is unchanged.
  - 6 holds: SKILL.md:24 ("List, for the report of step 12:") and SKILL.md:134 ("the list of step 1").
  - 9 holds: references/data-file.md:37 adds the `model_steps` list, and data-file.md:47 puts it into the label keys.
  - 10, 12 and 23 hold:
    - data-file.md:47 lets a folder add a section, a field, a second reading or a result-event reading. Each addition is labelled, named in `_about` (the café's data.json has a top-level `_about`), and readings are left out of transcripts.
    - Entry 23 is under step 4 in the report, and SKILL.md:48 points there from step 4.
  - 11 holds: data-file.md:45 allows templates over the fields of a tool's answer, and the judge knows every rendering.
  - 13 holds: data-file.md:24 counts the number word ("two" for 2).
  - 19 and 20 hold: SKILL.md:46 adds a fourth method, `happen`. When the fake's state no longer allows the line, it changes nothing and `happened` records the line as not happened.
  - 21 does NOT hold: see Problems.
  - 25 holds: SKILL.md:54 plays the line through `happen` as soon as it is next, before the agent's next action, and the agent is not told.
  - 27 holds: SKILL.md:64 says the scenario is accepted when every path has the same agent steps, and is otherwise a finding. Also SKILL.md:66 (Done-when) and SKILL.md:90.
  - 29a holds: SKILL.md:62 says the agent raises NotImplementedError wherever it has no branch for a visitor's meaning or a tool's answer, never fails with another error, and need not detect every unreached state. Step 10's Done-when, SKILL.md:92, says where those findings come from.
  - 39 holds: references/variants.md:3, :7 and :11-13 make the "do not open" list hold until `variant_results.json` is committed.
  - 42 holds: SKILL.md:90 adds the finding for a rule sentence that disagrees with its own rows.
  - 44 holds: SKILL.md:90 ("its finding proposes dropping the scenario and offers none") and assets/spec_findings.template.json:14.
- (2) Holds. SKILL.md:14 and references/checkers.md:38 agree: write cases for each new question, and do not run them.
- (3) Holds. I searched the skill's files outside examples/ for Harbor, HG-, refund, cancel, ship, customer and follow-up, case-insensitive, and found nothing. The added examples ("a status that changes on its own", "what a lookup showed", "the record the visitor names") are general.
- (4) Holds. The diff touches only SKILL.md, assets/spec_findings.template.json, references/data-file.md and references/variants.md. No protected path is touched: verify.txt and manage/ are unchanged.
- (5) The verify.txt commands hold: the checks.py verify output shows all 3 exit 0. `tasks.py lint` is not in that output, so it is named below for the manager to run.

**Earlier problems:** none (this is the first review).

**Changed tests:** none. The checks.py verify output says "existing test files the diff changes: 0", and the diff changes no test file.

**Problems:**
- **blocking**: SKILL.md:48, entry 21. The added sentence is: "When a forced World line disagrees with what the fake holds, as after a variant's earlier calls, what the fake holds wins: it answers from its own state, and `happened` records the line as not played."
  - The notes' answer for entry 21 is the opposite: "the World line wins and sets the state". The report's entry 21 (report.md:208) agrees with the notes: "A forced 'lookup shows the order ...' line sets the order to what it shows ('the World fixes what the system holds')".
  - Done_means (1) says to fail the line for an entry with a different answer.
  - The sentence also contradicts the café, which SKILL.md:14 tells builders to copy. In examples/cafe/harness/fake.py:89-97, a forced "booked" books even without an active hold (`self._holds.pop(hold_id, self._slot)`), so there the forced line does win.
  - A builder following the new text would write a fake that ignores forced lines after a variant diverges. The variant outcomes would then differ from the café's way.
  - Fix: say that the forced World line wins and sets what the fake holds. Drop "records the line as not played", since that record belongs only to `happen` (SKILL.md:46).
- **minor**: references/data-file.md:24 now says the check accepts a number written as a word. The café's check does not: examples/cafe/harness/datacheck.py:108-110 matches digits only.
  - Line 47 of the same file does point out the analogous gap ("`LABEL_KEYS` ... has `model_step` but not `model_steps`"). Line 24 does not, so a builder who copies the café's datacheck.py will get the number problem with no hint that the copy lacks this.
  - Fix: add a note like the one on line 47.

**Commands:**
- `uv run python .claude/skills/manage/scripts/tasks.py lint`
  - Tests: (5), tasks.py lint passes.
  - Matches: it lints tasks/ from the worktree root (tasks.py:496, `root = "."`, and :541-545 exit 1 on any problem), including tasks/083.json:1-44.
- `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python generate_features.py --check`
  - Tests: (5), verify.txt line 1.
  - Matches: .claude/skills/agent-spec-to-pytest-bdd/verify.txt:4.
- `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run pytest -q`
  - Tests: (5), verify.txt line 2.
  - Matches: .claude/skills/agent-spec-to-pytest-bdd/verify.txt:5.
- `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python variant_results.py --check`
  - Tests: (5), verify.txt line 3.
  - Matches: .claude/skills/agent-spec-to-pytest-bdd/verify.txt:6.
- `grep -qF 'It does write judge cases' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && grep -qF 'does not run them' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && ! grep -qF 'judge_cases*.json' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && grep -qF 'When a checker asks a new question, add cases for it' .claude/skills/agent-spec-to-pytest-bdd/references/checkers.md && grep -qF 'Do not run them' .claude/skills/agent-spec-to-pytest-bdd/references/checkers.md`
  - Tests: (2), the opening and checkers.md agree on judge cases.
  - Matches: .claude/skills/agent-spec-to-pytest-bdd/SKILL.md:14 and .claude/skills/agent-spec-to-pytest-bdd/references/checkers.md:38. The old `judge_cases*.json` wording is gone from SKILL.md.
- `! git diff 7a797a56db32a572690b4710c835047878696fc7...HEAD -- .claude/skills/agent-spec-to-pytest-bdd | grep -E '^\+' | grep -iE 'Harbor|HG-|FakeHarborGoods|request_staff_followup|refund|customer|SC-(1[89]|[2-9][0-9])|R-1[2-9]'`
  - Tests: (3), no added line names a Harbor Goods file, tool, rule or scenario. The café's ids stop at SC-17 and R-11, so higher ids would be Harbor Goods'.
  - Matches: the added lines at SKILL.md:14, :18, :24, :34, :46, :48, :50, :54, :62, :64, :66, :90, :92 and :134; references/data-file.md:24, :37, :45 and :47; references/variants.md:3, :7 and :11-13; assets/spec_findings.template.json:14. None of them contains these terms.
- `! git diff --quiet 7a797a56db32a572690b4710c835047878696fc7...HEAD && ! git diff --name-only 7a797a56db32a572690b4710c835047878696fc7...HEAD | grep -vE '^\.claude/skills/agent-spec-to-pytest-bdd/(SKILL\.md$|references/|assets/)'`
  - Tests: (4), no file changed outside SKILL.md, references/ and assets/. The first half makes sure the diff is not empty.
  - Matches: the diff's four files, .claude/skills/agent-spec-to-pytest-bdd/SKILL.md, assets/spec_findings.template.json, references/data-file.md and references/variants.md.
- No command for (1): checking each entry against the report is the reviewer's work, and entry 21 fails it, as above.
