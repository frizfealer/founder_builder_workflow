VERDICT: FAIL

The new check misses one of the two link directions it is meant to test. When a folder's `.git` file names a record of this repo, the code never checks that the record's `gitdir` names that folder back. Everything else in `done_means` holds.

**Parts:**
- **(1) Does not hold in full.** The check refuses correctly when a `.git` file names a path outside this repo's `.git/worktrees/`, when a recorded folder has lost its `.git` file, and when a recorded folder's `.git` names another repo's record (`checks.py:1060-1073`). The refusal comes before the marker is written (`checks.py:1090-1094` run before `:1096`). The refusal is one line, names the folder, both paths and `git worktree repair` (`checks.py:1069-1070, 1092-1094`), and the CLI exits 1 (verified by `test_parallel.py:300-356`). The gap is the "do not point at each other" half (see Problems). `checks.py:1065` accepts any `.git` file that names some record of this repo with a `gitdir` file. It never checks that this `gitdir` names the folder's own `.git`.
- **(2) Holds.**
  - Absolute links: `test_parallel.py:268-276`.
  - Relative `.git` link: `test_parallel.py:279-288`. `link()` at `checks.py:1040-1043` resolves the path from the file's own folder.
  - Healthy worktree outside the repo's folder: `test_parallel.py:291-297`.
  - Deleted folder: skipped by `f.parent.is_dir()` at `checks.py:1060` and pruned by the unchanged `checks.py:1098`, as `test_parallel.py:358-367` checks.
- **(3) Holds.** The six cases of the notes are at `test_parallel.py:268, 279, 291, 300, 317, 358`, plus one extra at `:341`. The diff of `test_parallel.py` only adds lines, so no existing run-start assertion changes.
- **(4) Holds.** One sentence at `.claude/skills/manage/SKILL.md:370-374`, though it describes a two-way check the code does not fully make (same root cause as the blocking problem).
- **(5) Holds as run.** `checks.py verify` in the brief: manager pytest exit 0 (712 passed), `tasks.py lint` exit 0, `checks.py glossary` exit 0. Only the `manage` skill folder is touched.
- **Lines of `done_means` another verifier has:** none.

**Earlier problems:** none; this is not a retry.

**Changed tests:**
- `.claude/skills/manage/tests/test_parallel.py`: the only changes are three new imports (`:4-6`), three helpers (`:250-265`) and eight new tests (`:268-367`). No existing assertion is removed, loosened or changed. The new assertions test what the task requires.

**Problems:**
1. **blocking**, `.claude/skills/manage/scripts/checks.py:1064-1066`. The early `continue` fires when `target.parent == records and (target / "gitdir").is_file()`. It never compares `link(target / "gitdir")` with `f`. So `done_means` (1), second clause, and notes (i) ("that folder's gitdir file must name the folder's .git file") do not hold.
   - **Swap case:** worktree folders `a` and `b` are swapped by hand. Record `a` still names folder `a` (which exists), while folder `a`'s `.git` now names record `b`. The pair do not point at each other, and the run starts anyway.
   - **Moved case:** `mv build/worktrees/a build/worktrees/b`. `b/.git` names record `a`, which names the gone `a/.git`. The check passes it. Then `run_start`'s own `git worktree prune` (`checks.py:1098`) deletes record `a`, and every git command in `b` fails with "not a git repository". That is the failure this task exists to catch.
   - **Text that claims the full check:** the docstring at `checks.py:1046-1049` and `SKILL.md:370-374` ("do not name each other") both describe it.
   - **No test:** none of the new tests covers a `.git` file that names a valid record of this repo whose `gitdir` names another folder, so the tests pass with the gap.
   - **Fix:** add `and link(target / "gitdir") == f` to the condition at `:1065`, and add a test (moved or swapped folder under `build/worktrees/`). With that condition, the moved folder `b` is not in `named`, so `:1071-1072` adds it to the repair command. `git worktree repair b` then rewrites record `a` to name `b/.git`. No protected path is needed beyond `may_edit` (`.claude/skills/manage/`).
2. **minor**, `.claude/skills/manage/tests/test_parallel.py:300-314`. The task-088 test checks the refusal but does not run the recommended `git worktree repair <path>` and then start again, as the tests at `:317-338` and `:341-355` do. So nothing shows the recommended command actually mends the motivating case.

**Commands:**
- `uv run --with pytest pytest -q .claude/skills/manage/tests/test_parallel.py -k "run_start_refuses or run_start_starts or run_start_prunes"`
  - Tests: `done_means` (1), (2) and (3).
  - Matches the tests at `.claude/skills/manage/tests/test_parallel.py:268`, `:279`, `:291`, `:300`, `:317`, `:341`, `:358`.
  - After the fix pass, its new moved/swapped-folder test must carry a name with `run_start_refuses` so this command selects it.
- `test -z "$(git diff bc5f04b4754cfe875fc700ee658c25bc1b7aefd1...HEAD -- .claude/skills/manage/tests/ | grep -E '^-([^-]|$)')"`
  - Tests: (3), no existing assertion changes.
  - Matches no line: the diff of `.claude/skills/manage/tests/test_parallel.py` (hunks at `:1-9` and `:245-371`) has only added lines.
- `grep -n 'Before it marks anything, `run-start` exits 1' .claude/skills/manage/SKILL.md`
  - Tests: (4).
  - Matches `.claude/skills/manage/SKILL.md:370`.
- `uv run --with pytest pytest -q .claude/skills/manage/tests`
  - Tests: (5), the manager tests.
  - Matches the whole suite under `.claude/skills/manage/tests/`, including `test_parallel.py:268-367`.
- `python3 .claude/skills/manage/scripts/tasks.py lint`
  - Tests: (5), lint.
  - Matches its "0 problem(s)" summary line, as in the brief's verify output.
- `python3 .claude/skills/manage/scripts/checks.py glossary`
  - Tests: (5), the manage skill's verify commands.
  - Matches its summary line, as in the brief's verify output.

Files: `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-3/task-102/.claude/skills/manage/scripts/checks.py`, `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-3/task-102/.claude/skills/manage/tests/test_parallel.py`, `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-3/task-102/.claude/skills/manage/SKILL.md`
