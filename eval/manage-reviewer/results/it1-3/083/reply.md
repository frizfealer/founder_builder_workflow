VERDICT: FAIL

The branch answers 17 of the 18 entries. Entry 21 gets the opposite of the answer the notes give, so part (1) does not hold.

**Parts:**
- (1) Each of the 18 entries is answered in the place the notes give, in the step the report lists it under (checked against eval/agent-spec-to-pytest-bdd/blind-1/report.md:165-309): **does not hold**, because of entry 21.
  - 2: holds. SKILL.md:18 says a test folder finds the scripts "from the repo's root, at `.claude/skills/agent-spec/scripts`" (report:172). I checked the claim about the café's relative path against examples/cafe/harness/data.py:9, and it is true.
  - 4: holds. SKILL.md:14 now says what the skill does not build (the probe, the runs and their tests) and that it does write judge cases and does not run them (report:174).
  - 6: holds. SKILL.md:24 reads "List, for the report of step 12:" and SKILL.md:134 adds "the list of step 1" to that report (report:179).
  - 9: holds. references/data-file.md:37 adds `model_steps`, a list; data-file.md:47 puts it in the check's label keys (report:185). The claim that the café's `LABEL_KEYS` lacks `model_steps` is true (examples/cafe/harness/datacheck.py:24-26).
  - 10, 12, 23: holds. data-file.md:47: the folder may add a field or reading, each is labelled, each is named in `_about`, and readings stay out of transcripts. SKILL.md:48 points step 4 to this for result-event readings, which covers entry 23 under step 4 (report:186, 188, 210).
  - 11: holds. data-file.md:45: a sentence may be a template over a tool answer's fields, and the judge knows every rendering (report:187).
  - 13: holds. data-file.md:24: "as digits or as the word the spec writes it as ("two" for 2)" (report:194).
  - 19, 20: holds. SKILL.md:46 names four methods, including `happen`. When the state no longer allows the line, it changes nothing and `happened` records it as not happened (report:206-208).
  - 21: **does not hold**. The notes say: "When a forced World line disagrees with what the fake holds, the World line wins and sets the state" (report:208, "A forced lookup line sets the state"). SKILL.md:48 says the opposite: "what the fake holds wins: it answers from its own state, and `happened` records the line as not played."
  - 25: holds. SKILL.md:54: the line is played through `happen` as soon as it is the next World line, before the agent's next action, and the agent is not told (report:217).
  - 27: holds. SKILL.md:64 accepts the scenario when every path has the same agent steps, and otherwise makes it a finding. SKILL.md:66 (Done-when) and SKILL.md:90 follow this (report:222).
  - 29a: holds. SKILL.md:62 says the agent raises `NotImplementedError` wherever it has no branch for a visitor's meaning or a tool's answer, never fails with another error, and need not detect every unreached state. SKILL.md:92, step 10's Done-when, says unreached-case findings come from the scenarios left out and the variants not caught (report:229).
  - 39: holds. references/variants.md:3, :6-7 and :11-13 say the do-not-open list holds "until `variant_results.json` is committed" (report:284).
  - 42: holds. SKILL.md:90 adds the finding "per rule sentence that disagrees with the rule's own rows ... where the tests had to pick a reading" (report:290).
  - 44: holds. SKILL.md:90 says such a finding "proposes dropping the scenario and offers none". assets/spec_findings.template.json:14 matches (report:292).
- (2) The opening and checkers.md agree on judge cases: holds. SKILL.md:14 ("It does write judge cases ... for each new judge question, and does not run them") agrees with references/checkers.md:38 ("add cases for it ... Do not run them"). The old `judge_cases*.json` "does not build" phrase is gone.
- (3) No added sentence names a Harbor Goods file, tool, rule or scenario: holds. The added lines use only general words ("a status that changes on its own", "what a lookup showed", "the record the visitor names"). A grep of SKILL.md, references/ and assets/ for harbor, HG-, customer, refund, cancel, ship and R-14 finds only the template's existing café ids (spec_findings.template.json:8, `SC-17`, `R-08`), which the branch did not add.
- (4) Only files under SKILL.md, references/ and assets/ change: holds. The diff touches SKILL.md, assets/spec_findings.template.json, references/data-file.md and references/variants.md. No protected path is touched (`.claude/skills/manage/protected-paths.txt`; verify.txt is not in the diff).
- (5) The commands of verify.txt and `tasks.py lint` pass: the three verify.txt commands (verify.txt:4-6) exit 0 in the brief's `checks.py verify` output. `tasks.py lint` is not in that output, and I could not run it; it is named under Commands.

No line of done_means belongs to another verifier.

**Earlier problems:** none; this is not a retry.

**Changed tests:** none. The diff changes no existing test file, and the verify output says "existing test files the diff changes: 0".

**Problems:**
- **blocking**: .claude/skills/agent-spec-to-pytest-bdd/SKILL.md:48, entry 21. The answer is the reverse of the one the notes give. The notes say the World line wins and sets the state. The branch says the fake's state wins, the fake answers from that state, and `happened` records the line as "not played". The "not played" record is also new behaviour nobody asked for.
  - What breaks: a builder following this text on a spec like the one in report:208 writes a fake that ignores a forced lookup line after a variant diverges. Its tests then mean something different from what the task decided.
  - Fix: replace the sentence with the notes' rule, for example "When a forced World line disagrees with what the fake holds, as after a variant's earlier calls, the World line wins: the fake sets its state to what the line says." Drop the "recorded as not played" clause. The fix is within may_edit; no protected path is needed.

**Commands:** all run from the worktree root. Each greps the branch's text for the answer it stands for.
- `grep -nE 'finds them from the repo.s root, at .\.claude/skills/agent-spec/scripts' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`: (1) entry 2. Matches SKILL.md:18.
- `grep -nE 'It does write judge cases.*for each new judge question, and does not run them' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && grep -nE 'When a checker asks a new question, add cases.*Do not run them' .claude/skills/agent-spec-to-pytest-bdd/references/checkers.md && ! grep -n 'judge_cases\*' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`: (1) entry 4 and (2). Matches SKILL.md:14 and references/checkers.md:38; the old phrase is absent.
- `grep -n 'List, for the report of step 12:' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && grep -n '^- the list of step 1;' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`: (1) entry 6. Matches SKILL.md:24 and SKILL.md:134.
- `grep -n 'or `model_steps`, a list, when several' .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md`: (1) entry 9. Matches data-file.md:37.
- `grep -nE 'When the spec needs a field or a reading this page does not have, the folder adds it.*labelled like any other, each addition is named in the data file.s `_about`, and a reading for the checkers is left out of transcripts' .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md`: (1) entries 10, 12, 23. Matches data-file.md:47.
- `grep -nE 'A result event may carry readings for the checkers beside the answer the agent sees' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`: (1) entry 23 in step 4. Matches SKILL.md:48.
- `grep -nE 'it is a template over those fields too, filled from that answer\. The message judge knows every rendering of every sentence' .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md`: (1) entry 11. Matches data-file.md:45.
- `grep -nE 'as digits or as the word the spec writes it as' .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md`: (1) entry 13. Matches data-file.md:24.
- `grep -nE 'Tests reach it through four methods only:.*`happen` \(a World line no tool call causes.*it changes nothing and `happened` records the line as not happened' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`: (1) entries 19 and 20. Matches SKILL.md:46.
- `grep -nE 'When a forced World line disagrees with what the fake holds.*the World line wins' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && ! grep -n 'what the fake holds wins' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`: (1) entry 21. It exits non-zero on this branch, correctly: SKILL.md:48 says "what the fake holds wins". It should match SKILL.md:48 after the fix.
- `grep -nE 'a World line no call causes is played through `happen` as soon as it is the next World line, before the agent.s next action, and the agent is not told' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`: (1) entry 25. Matches SKILL.md:54.
- `grep -nE 'The test accepts the scenario when every path has the same agent steps; when the paths. agent steps differ, the scenario is a finding' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`: (1) entry 27. Matches SKILL.md:64.
- `grep -nE 'Wherever it has no branch for a visitor.s meaning or for a tool.s answer, it raises `NotImplementedError` with the reason, and it never fails with any other error\. It need not detect every state no scenario reaches' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && grep -nE '^Done when every scenario left out in step 1, and every variant not caught because no scenario reaches its case \(step 9\), has a finding with its test\. These two are where the findings for cases no scenario reaches come from' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`: (1) entry 29a. Matches SKILL.md:62 and SKILL.md:92.
- `grep -n 'not open them before `variant_results.json` is committed' .claude/skills/agent-spec-to-pytest-bdd/references/variants.md && grep -n 'Until `variant_results.json` is$' .claude/skills/agent-spec-to-pytest-bdd/references/variants.md`: (1) entry 39. Matches variants.md:7 and variants.md:11.
- `grep -nE 'per rule sentence that disagrees with the rule.s own rows of "What the agent does", where the tests had to pick a reading' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`: (1) entry 42. Matches SKILL.md:90.
- `grep -nE 'A scenario left out because its case lies outside the conversation can get no World lines: its finding proposes dropping the scenario and offers none' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`: (1) entry 44. Matches SKILL.md:90.
- `! git diff 7a797a56db32a572690b4710c835047878696fc7...HEAD | grep -E '^\+[^+]' | grep -iE 'harbor|HG-[0-9]|customer|refund|cancel|ship|FakeHarborGoods|request_staff_followup|R-1[2-4]|SC-[0-9]+'`: (3). It exits 0 when no added line names a Harbor Goods word or a rule or scenario id. No added line in the diff matches; the only `SC-17`/`R-08` in the skill's text are on the unchanged line assets/spec_findings.template.json:8.
- `test -z "$(git diff --name-only 7a797a56db32a572690b4710c835047878696fc7...HEAD | grep -vE '^\.claude/skills/agent-spec-to-pytest-bdd/(SKILL\.md|references/|assets/)')"`: (4). Per the diff, it lists SKILL.md, assets/spec_findings.template.json, references/data-file.md and references/variants.md, all of which are allowed.
- `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python generate_features.py --check`: (5). This is verify.txt:4; it exits 0 in the brief's verify output.
- `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run pytest -q`: (5). This is verify.txt:5; it exits 0 in the brief's verify output.
- `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python variant_results.py --check`: (5). This is verify.txt:6; it exits 0 in the brief's verify output.
- `uv run python .claude/skills/manage/scripts/tasks.py lint`: (5), the task lint. The subcommand is defined at .claude/skills/manage/scripts/tasks.py:514 and :541. It is not yet in the verify output.
