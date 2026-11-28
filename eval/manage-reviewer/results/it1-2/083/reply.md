VERDICT: FAIL

**Parts:** (all lines of done_means are mine; none belong to another verifier)

- **(1) The 18 entries:** does not hold. Entry 21 states the opposite of the answer the notes give. The other 17 hold. I checked each against eval/agent-spec-to-pytest-bdd/blind-1/report.md:165-292.
  - 2 (opening): holds. SKILL.md:18 says "A test folder finds them from the repo's root, at `.claude/skills/agent-spec/scripts`, wherever the folder sits".
  - 4 (opening): holds. SKILL.md:14 now leaves out `judge_cases*.json` from what the skill does not build, and says "It does write judge cases ... for each new judge question, and does not run them".
  - 6 (step 1): holds. SKILL.md:24 says "List, for the report of step 12:", and SKILL.md:134 adds "the list of step 1".
  - 9 (step 2, data-file.md): holds. references/data-file.md:37 adds "`model_steps`, a list". references/data-file.md:47 also tells the builder to add it to the check's label keys.
  - 10, 12, 23 (data-file.md): hold. references/data-file.md:47 lets a folder add a section, a field, a second visitor reading, or a reading on a result event. Each is labelled like any other entry, named in `_about` and left out of transcripts. SKILL.md:48 (step 4) points to it for result-event readings.
  - 11: holds. references/data-file.md:45 says a sentence may be a template over a tool answer's fields, and "The message judge knows every rendering of every sentence".
  - 13: holds. references/data-file.md:24 says "as digits or as the word the spec writes it as ("two" for 2)".
  - 19, 20 (step 4): hold. SKILL.md:46 names four methods, `happen` among them, and says when the state no longer allows the line "it changes nothing and `happened` records the line as not happened".
  - **21 (step 4): does not hold.** The notes say "When a forced World line disagrees with what the fake holds, the World line wins and sets the state." Report entry 21 (report.md:208) says the same: "A forced lookup line sets the state ... the World fixes what the system holds". SKILL.md:48 says the reverse: "what the fake holds wins: it answers from its own state, and `happened` records the line as not played."
  - 25 (step 5): holds. SKILL.md:54 says such a line is "played through `happen` as soon as it is the next World line, before the agent's next action, and the agent is not told".
  - 27 (step 6): holds. SKILL.md:64 accepts a scenario when every path has the same agent steps, and makes it a finding otherwise. SKILL.md:66 is the Done-when line to match, and SKILL.md:90 adds it as a step 10 finding.
  - 29a (step 6 and step 10): holds. SKILL.md:62 says "raises `NotImplementedError` with the reason, and it never fails with any other error" and "need not detect every state no scenario reaches". The Done-when line at SKILL.md:92 says the findings for unreached cases come from scenarios left out and variants not caught.
  - 39 (variants.md): holds. references/variants.md:3, :8 and :12-14 make the list of files not to open hold "until `variant_results.json` is committed".
  - 42 (step 10): holds. SKILL.md:90 adds "per rule sentence that disagrees with the rule's own rows of "What the agent does", where the tests had to pick a reading".
  - 44 (step 10): holds. SKILL.md:90 says "its finding proposes dropping the scenario and offers none". assets/spec_findings.template.json:14 says the same.
- **(2) Judge cases agree:** holds. SKILL.md:14 matches references/checkers.md:38 ("add cases for it ... Do not run them").
- **(3) No Harbor Goods names:** holds. I read every added line of the diff and found no Harbor Goods name: no order, refund, cancel, ship, customer, HG-, SC- or R- ids. The examples used are general ones: "a status that changes on its own", "a record a lookup returned".
- **(4) No file outside the allowed paths:** holds. The diff touches only SKILL.md, assets/spec_findings.template.json, references/data-file.md and references/variants.md. It touches no protected path (.claude/skills/manage/protected-paths.txt) and not verify.txt.
- **(5) The commands pass:** the three verify.txt commands exit 0 in the brief's checks.py verify output (generate_features.py --check, pytest -q with 665 passed, variant_results.py --check). tasks.py lint is not in that output, so it is listed under Commands. The diff touches no tasks/ file.

**Changed tests:** none. The verify output shows "existing test files the diff changes: 0", and the diff changes no test file.

**Problems:**

- **blocking:** .claude/skills/agent-spec-to-pytest-bdd/SKILL.md:48. This breaks entry 21, part (1).
  - The notes' answer is that the World line wins and sets the state. The added sentence makes the fake's state win and records the line as "not played", which is the rule the notes give `happen` (entry 20), not forced lines.
  - It also contradicts step 5 at SKILL.md:54: "a tool call is answered as the next World line says when that line is about the same tool". So the next builder reading steps 4 and 5 would again have to guess, which is the problem this task was meant to remove.
  - Fix: say that a forced World line that disagrees with what the fake holds wins, sets what the fake holds to match, and is answered as it says.
- **minor:** .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md:24.
  - The check rule now accepts a number written as a word. But the café's check, which SKILL.md:34 points builders to copy, accepts only digits (examples/cafe/harness/datacheck.py:108-110).
  - references/data-file.md:47 warns that the café's `LABEL_KEYS` lacks `model_steps`, but nothing warns that the café's number check lacks number words. A builder who copies datacheck.py hits the same failure as blind-1's entry 13.
  - Fix: one clause like the one for `LABEL_KEYS`.

**Commands:** (run from the worktree root)

- `grep -qF 'at `.claude/skills/agent-spec/scripts`, wherever the folder sits' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`
  - Tests (1) entry 2. Matches SKILL.md:18.
- `grep -qF 'It does write judge cases' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && grep -qF 'and does not run them' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && ! grep -qF 'judge_cases*.json' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && grep -qF 'Do not run them' .claude/skills/agent-spec-to-pytest-bdd/references/checkers.md`
  - Tests (1) entry 4 and (2). Matches SKILL.md:14 and references/checkers.md:38.
- `grep -qF 'List, for the report of step 12:' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && grep -qF -- '- the list of step 1;' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`
  - Tests (1) entry 6. Matches SKILL.md:24 and SKILL.md:134.
- `grep -qF '`model_steps`, a list' .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md`
  - Tests (1) entry 9. Matches references/data-file.md:37.
- `grep -qF 'When the spec needs a field or a reading this page does not have, the folder adds it' .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md && grep -qF 'is left out of transcripts like `means`' .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md`
  - Tests (1) entries 10, 12, 23. Matches references/data-file.md:47.
- `grep -qF 'The message judge knows every rendering of every sentence' .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md`
  - Tests (1) entry 11. Matches references/data-file.md:45.
- `grep -qF 'as digits or as the word the spec writes it as' .claude/skills/agent-spec-to-pytest-bdd/references/data-file.md`
  - Tests (1) entry 13. Matches references/data-file.md:24.
- `grep -qF 'Tests reach it through four methods only' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && grep -qF 'it changes nothing and `happened` records the line as not happened' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`
  - Tests (1) entries 19, 20. Matches SKILL.md:46.
- `! grep -qF 'what the fake holds wins' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && grep -qiF 'the World line wins' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`
  - Tests (1) entry 21.
  - It exits 1 on the branch as it stands, because SKILL.md:48 holds "what the fake holds wins". It matches once the fix pass rewrites SKILL.md:48 in the notes' words ("the World line wins").
- `grep -qF 'as soon as it is the next World line, before the agent' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && grep -qF 'and the agent is not told' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`
  - Tests (1) entry 25. Matches SKILL.md:54.
- `grep -qF 'The test accepts the scenario when every path has the same agent steps' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`
  - Tests (1) entry 27. Matches SKILL.md:64.
- `grep -qF 'with the reason, and it never fails with any other error' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md && grep -qF 'These two are where the findings for cases no scenario reaches come from.' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`
  - Tests (1) entry 29a. Matches SKILL.md:62 and SKILL.md:92.
- `grep -qF 'not open them before `variant_results.json` is committed' .claude/skills/agent-spec-to-pytest-bdd/references/variants.md && grep -qF 'Until `variant_results.json` is' .claude/skills/agent-spec-to-pytest-bdd/references/variants.md`
  - Tests (1) entry 39. Matches references/variants.md:8 and :12.
- `grep -qF 'per rule sentence that disagrees with the rule' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`
  - Tests (1) entry 42. Matches SKILL.md:90.
- `grep -qF 'its finding proposes dropping the scenario and offers none' .claude/skills/agent-spec-to-pytest-bdd/SKILL.md`
  - Tests (1) entry 44. Matches SKILL.md:90.
- `! (git diff 7a797a56db32a572690b4710c835047878696fc7...HEAD -- .claude/skills/agent-spec-to-pytest-bdd | grep '^+[^+]' | grep -iqE 'harbor|HG-[0-9]|SC-[0-9]|R-[0-9]|order|refund|cancel|ship|customer|follow-up|staff')`
  - Tests (3). It matches no added line: the added lines are SKILL.md:14, 18, 24, 34, 46, 48, 50, 54, 62, 64, 66, 90, 92, 134; references/data-file.md:24, 37, 45, 47; references/variants.md:3, 8, 12-14; assets/spec_findings.template.json:14.
- `! git diff --name-only 7a797a56db32a572690b4710c835047878696fc7...HEAD | grep -vqE '^\.claude/skills/agent-spec-to-pytest-bdd/(SKILL\.md$|references/|assets/)'`
  - Tests (4). Every path it reads is one of the diff's four files.
- `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python generate_features.py --check`
  - Tests (5). It is verify.txt:4.
- `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run pytest -q`
  - Tests (5). It is verify.txt:5.
- `cd .claude/skills/agent-spec-to-pytest-bdd/examples/cafe && uv run python variant_results.py --check`
  - Tests (5). It is verify.txt:6.
- `uv run python .claude/skills/manage/scripts/tasks.py lint`
  - Tests (5) tasks.py lint. It is the `lint` subcommand at .claude/skills/manage/scripts/tasks.py:541.
