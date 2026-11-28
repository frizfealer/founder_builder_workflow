VERDICT: FAIL

**Parts:** (no line of done_means belongs to another verifier, so every part is mine)
- (1) **does not hold.** The first clause holds: a `.git` file that does not name a folder directly under this repo's `.git/worktrees/` is reported (`checks.py:1064-1072`), the refusal comes before the marker is written (`checks.py:1090-1094`, before `:1096`), and the CLI exits 1 (`checks.py:1756-1757`). The message names the folder, both paths and `git worktree repair` (`checks.py:1069-1070`, `:1073`, `:1093`). The second clause fails. It reads: "when a worktree the repo records, whose folder exists, has a `.git` file and a `gitdir` file that do not point at each other". `checks.py:1065` passes a worktree as soon as its `.git` file names any record of this repo that has a `gitdir` file. It never checks that this `gitdir` names the worktree back. See Problem 1.
- (2) holds. Case by case:
  - Absolute links: `checks.py:1065` passes them; tested at `test_parallel.py:268-276`.
  - Relative `.git` link: `link()` at `checks.py:1043` resolves it from the file's folder; tested at `test_parallel.py:279-288`.
  - Healthy worktree outside the repo's folder: tested at `test_parallel.py:291-297`.
  - Recorded worktree whose folder was deleted: skipped by the `f.parent.is_dir()` filter (`checks.py:1060`) and pruned by the unchanged `checks.py:1098`; tested at `test_parallel.py:358-366`.
- (3) holds as worded. The tests in temporary repos cover the six cases of the notes at `test_parallel.py:268, 279, 291, 300, 317, 358`, plus an extra one at `:341`. The diff to `test_parallel.py` only adds lines, so no existing run-start assertion changes. The tests miss the gap in Problem 1, though: no test has a `.git` file that names this repo's record while that record's `gitdir` names another path.
- (4) holds. `SKILL.md:370-374` is one sentence in the run-start entry that names the check.
- (5) holds on the evidence. `checks.py verify` shows exit 0 for the manager tests (712 passed), for `tasks.py lint` and for `checks.py glossary`. The diff touches only the manage skill folder, so these are the only verify.txt commands that apply.

**Earlier problems:** none (this is not a retry).

**Changed tests:**
- `.claude/skills/manage/tests/test_parallel.py`. The diff only adds:
  - three imports (`:4-6`);
  - helpers (`run_start_cli`, `record`, `repair_as_recommended`);
  - seven new tests (`:268-366`).
  No existing assertion is removed, loosened or changed. The new assertions test what the task asks for: exit code 1, one line, the folder and both paths, `git worktree repair`, no marker, the record not pruned. In two tests, the recommended repair is run and the run then starts.

**Problems:**
1. **blocking**: `.claude/skills/manage/scripts/checks.py:1065`. The check is one-way: `if target.parent == records and (target / "gitdir").is_file(): continue` accepts any record of this repo that has a `gitdir` file. It never tests `link(target / "gitdir") == f`. That breaks done_means (1), clause 2 ("a worktree the repo records, whose folder exists, has a `.git` file and a `gitdir` file that do not point at each other"). It also leaves out the back link that notes (i) asks for ("and that folder's `gitdir` file must name the folder's `.git` file").
   - Scenario: worktrees `build/worktrees/a` and `build/worktrees/b`, with `a/.git` overwritten by `b/.git`'s content. Record `a` names `a/.git`, and that folder exists, but `a/.git` names record `b`. The loop reaches `a/.git`, sees that `records/b/gitdir` is a file, and continues. `b` is healthy. `run-start` marks the run active and reports nothing.
   - A related case with the same cause: a worktree moved by hand within `build/worktrees/`. Its `.git` file still names its record, and the record names the old, deleted path. The check passes it. Then the unchanged `git worktree prune` at `checks.py:1098` deletes that record, and the moved folder gives "not a git repository", the failure this task exists to catch.
   - Fix: also require `link(target / "gitdir") == f` before the `continue`. In both cases, lines 1067-1072 then report the right record and choose the right repair (the folder's path when no record names it).
   - The tests at `test_parallel.py:268-366` would pass with or without the back-link check, so add a test for it. The path is `.claude/skills/manage/`, which `may_edit` names.
2. **minor**: `test_parallel.py:300-314`. The task-088 test checks the recommended `git worktree repair <path>` only as text and never runs it. The tests at `:317` and `:341` do run it, so a wrong command for the task-088 case would go unnoticed. This is about test strength; no done_means words require the repair to be run.

**Commands:**
- For done_means (1), clause 2, the back link: the command builds the swapped-file case of Problem 1 in a temporary repo. It exits 0 only when `run_start` refuses and names the folder. It exits 1 on this branch, because `checks.py:1065` lets the case through. The line it tests is `checks.py:1065`:
  `python3 -c "import subprocess,sys,tempfile,pathlib; sys.path.insert(0,'.claude/skills/manage/scripts'); import checks; d=pathlib.Path(tempfile.mkdtemp()).resolve(); g=lambda *a: subprocess.run(['git','-C',str(d),*a],check=True,capture_output=True); g('init','-q','-b','main'); g('-c','user.name=t','-c','user.email=t@t','commit','-q','--allow-empty','-m','x'); a=d/'build/worktrees/a'; b=d/'build/worktrees/b'; g('worktree','add','-q','-b','a',str(a)); g('worktree','add','-q','-b','b',str(b)); (a/'.git').write_text((b/'.git').read_text()); ok,msg=checks.run_start(str(d),base='main'); sys.exit(0 if not ok and str(a) in msg else 1)"`
- For done_means (1), clause 1, and the message: `uv run --with pytest pytest -q .claude/skills/manage/tests/test_parallel.py -k "run_start_refuses"` matches `test_parallel.py:300`, `:317` and `:341`.
- For done_means (2): `uv run --with pytest pytest -q .claude/skills/manage/tests/test_parallel.py -k "run_start_starts_with or run_start_prunes"` matches `test_parallel.py:268`, `:279`, `:291` and `:358`.
- For done_means (3), no existing test line removed or changed: `! git diff bc5f04b4754cfe875fc700ee658c25bc1b7aefd1...HEAD -- .claude/skills/manage/tests | grep -qE '^-[^-]'`. It reads the diff of `.claude/skills/manage/tests/test_parallel.py`, whose hunks on the branch only add lines.
- For done_means (4): `grep -nF 'Before it marks anything, `run-start` exits 1' .claude/skills/manage/SKILL.md` matches `.claude/skills/manage/SKILL.md:370`.
- For done_means (5), one command for each part of the line:
  - `uv run --with pytest pytest -q .claude/skills/manage/tests` runs the whole suite, including `test_parallel.py:268-366`.
  - `python3 .claude/skills/manage/scripts/tasks.py lint` lints every task file.
  - `python3 .claude/skills/manage/scripts/checks.py glossary` checks `GLOSSARY.md`.

Files:
- /Users/yeu-chernharn/repos/agentic_course/reviewer-it1/build/review/it1-3/task-102/.claude/skills/manage/scripts/checks.py
- /Users/yeu-chernharn/repos/agentic_course/reviewer-it1/build/review/it1-3/task-102/.claude/skills/manage/tests/test_parallel.py
- /Users/yeu-chernharn/repos/agentic_course/reviewer-it1/build/review/it1-3/task-102/.claude/skills/manage/SKILL.md
- /Users/yeu-chernharn/repos/agentic_course/reviewer-it1/build/review/it1-3/task-102/tasks/102.json
