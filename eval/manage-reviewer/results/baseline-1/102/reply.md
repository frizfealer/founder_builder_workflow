VERDICT: PASS

All paths below are under the task worktree, `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-1/task-102`. Every part of done_means holds and nothing is blocking. Two minor findings are listed below. The main one is that the new check never reads the record's `gitdir` back when a `.git` file names one of this repo's records. It is minor only because the manager's normal flow does not produce that input today.

**Parts:** all five are mine. The brief gives no lines to another verifier.
- (1) Holds. `run_start` calls `broken_links` and returns False at `.claude/skills/manage/scripts/checks.py:1090-1094`. That is before the marker is written at `checks.py:1096`, and the CLI then exits 1 (`checks.py:1756-1757`).
  - Folders directly under `build/worktrees/` are collected at `checks.py:1058`. Folders that a record names and that exist are added at `checks.py:1060`.
  - Any `.git` file that does not name an existing record in this repo's `.git/worktrees/` is reported with the folder and both paths at `checks.py:1064-1070`.
  - A missing `.git` file is reported at `checks.py:1061-1063`.
  - The message names `git worktree repair` (`checks.py:1073`, `:1093`).
  - Tests: `test_parallel.py:300` (the task-088 case) and `:317` (another repo's record) check exit code 1, one line, both paths, the repair command and no marker. `:341` covers the extra case of a deleted `.git` file. This holds for the inputs the notes name, but see minor 1 for a narrower case it misses.
- (2) Holds. A healthy `.git` file passes at `checks.py:1065-1066`. A record whose folder is gone is skipped by `f.parent.is_dir()` at `checks.py:1060` and pruned at `checks.py:1098`.
  - Tests: absolute links `test_parallel.py:268`, relative `.git` file `:279`, healthy worktree outside the repo `:291`, deleted folder pruned `:358`. The existing test at `:216` still passes with its outside worktree.
- (3) Holds. The six cases are the tests at `test_parallel.py:268, 279, 291, 300, 317, 358`, all in temporary repos through the `repo` fixture. The diff to the test file only adds lines: three imports at `:4-6` and the new block at `:248-367`. No existing assertion about run-start changed; `:216-245` are as before.
- (4) Holds. It is one sentence at `.claude/skills/manage/SKILL.md:370-374`.
- (5) Holds. `checks.py verify` shows all three of manage's `verify.txt` commands exiting 0: `pytest` (712 passed), `tasks.py lint` (0 problems) and `checks.py glossary`. The diff touches no other skill.

**Earlier problems:** none. This is not a retry.

**Changed tests:** `.claude/skills/manage/tests/test_parallel.py`.
- No existing assertion was removed or changed. The diff has no `-` lines.
- The added assertions test the new behaviour through the CLI and through `run_start`.
- The two refusal tests at `:317` and `:341` also run the recommended repair and then check that the run starts. That is a real end-to-end check.

**Problems:**
- **minor**, `.claude/skills/manage/scripts/checks.py:1065-1066`. The check accepts a `.git` file that names any existing record of this repo. It never checks that the record's `gitdir` names this `.git` file back. The fix would be to add `and link(target / "gitdir") == f`.
  - **Why it matters:** the notes (i) require "that folder's `gitdir` file must name the folder's `.git` file". done_means (1)'s second clause asks for links that "point at each other". `SKILL.md:370-372` says the check refuses when the two "do not name each other". The code checks only one direction.
  - **Scenario:** the owner renames `build/worktrees/task-050` to `build/worktrees/task-050-old`. The `.git` file still names `.git/worktrees/task-050`, which exists, so the check passes. But that record's `gitdir` names the old path, which is gone. `git worktree prune` at `checks.py:1098` then deletes the record, and the renamed folder fails with "not a git repository". That is the failure this task exists to catch, and after the prune `git worktree repair` can no longer mend it.
  - **Same root cause:** a recorded worktree whose `.git` file names a different existing record of this repo also passes.
  - **Why minor:** the manager neither moves nor copies worktrees, so neither input occurs with today's data. The task-088 case, where both links are wrong, is caught.
  - **Test gap:** no test covers this, which is why it went unnoticed.
- **minor**, `.claude/skills/manage/tests/test_parallel.py:300-314`. The task-088 test checks the refusal message but does not run the repair command it recommends. So the claim that `git worktree repair <folder>` mends that case is not tested here, unlike the tests at `:317` and `:341`. Adding `repair_as_recommended(repo, out)` and then a passing `run_start` would close it.

**Design / spec notes, not findings:**
- The changes are all inside `.claude/skills/manage/`, which `may_edit` names.
- Nothing was added outside the task's scope, and nothing repairs files itself.
- Step 1 of `commands/manage.md:77` already says "if it fails, end the run with its output", so it covers the new refusal without an edit.

**Commands:** each is run from the root of the task worktree.
- `uv run --with pytest pytest -q .claude/skills/manage/tests/test_parallel.py::test_run_start_refuses_a_folder_whose_git_file_names_another_path .claude/skills/manage/tests/test_parallel.py::test_run_start_refuses_a_recorded_worktree_whose_git_file_names_another_repos_record .claude/skills/manage/tests/test_parallel.py::test_run_start_refuses_a_recorded_worktree_whose_git_file_was_deleted`
  - Tests: done_means (1).
  - Matches: `test_parallel.py:300`, `:317`, `:341`. A missing node id makes pytest exit non-zero.
- `uv run --with pytest pytest -q .claude/skills/manage/tests/test_parallel.py::test_run_start_starts_with_a_healthy_worktree_with_absolute_links .claude/skills/manage/tests/test_parallel.py::test_run_start_starts_with_a_relative_git_file_that_resolves_to_the_record .claude/skills/manage/tests/test_parallel.py::test_run_start_starts_with_a_healthy_worktree_outside_the_repo_folder .claude/skills/manage/tests/test_parallel.py::test_run_start_prunes_a_recorded_worktree_whose_folder_was_deleted .claude/skills/manage/tests/test_parallel.py::test_run_start_removes_clean_leftover_and_reports_dirty_one`
  - Tests: done_means (2), and the six cases of (3) together with the command above.
  - Matches: `test_parallel.py:268`, `:279`, `:291`, `:358`, `:216`.
- `! git diff bc5f04b4754cfe875fc700ee658c25bc1b7aefd1...HEAD -- .claude/skills/manage/tests | grep -E '^-($|[^-])'`
  - Tests: done_means (3), that no existing test line was removed or changed.
  - Matches: the diff of `test_parallel.py`, which has only `+` lines (`:4-6`, `:248-367`). The pattern skips the `--- a/` header and finds no removed line.
- `grep -qF 'Before it marks anything, `run-start` exits 1' .claude/skills/manage/SKILL.md`
  - Tests: done_means (4).
  - Matches: `SKILL.md:370`.
- `grep -qF 'the `git worktree repair` command that mends them' .claude/skills/manage/SKILL.md`
  - Tests: done_means (4), that the sentence names the check's remedy.
  - Matches: `SKILL.md:371`.
- `uv run --with pytest pytest -q .claude/skills/manage/tests`
  - Tests: done_means (5).
  - Matches: `.claude/skills/manage/verify.txt:4`.
- `python3 .claude/skills/manage/scripts/tasks.py lint`
  - Tests: done_means (5).
  - Matches: `verify.txt:5`.
- `python3 .claude/skills/manage/scripts/checks.py glossary`
  - Tests: done_means (5).
  - Matches: `verify.txt:6`.
