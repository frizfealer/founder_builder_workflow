VERDICT: FAIL

The run-start check has a gap. When a worktree's `.git` file names any record in this repo's `.git/worktrees/`, the check accepts it without testing the link back. So part (1) of done_means does not hold for every recorded worktree. Parts (2) to (5) hold.

**Parts:**
- (1) Does not hold in full. Paths below are in the worktree `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-2/task-102`.
  - What holds:
    - A folder under build/worktrees/ whose `.git` names a path outside this repo's records is refused (`.claude/skills/manage/scripts/checks.py:1064-1072`, `checks.py:1090-1094`; test `.claude/skills/manage/tests/test_parallel.py:205-219`).
    - So is a recorded worktree whose `.git` names another repo's record (`test_parallel.py:222-243`).
    - So is a recorded worktree with no `.git` file (`checks.py:1061-1063`; `test_parallel.py:246-260`).
    - The refusal exits 1 before the marker is written (`checks.py:1090-1096`, `checks.py:1722-1723`). It names the folder, both paths and `git worktree repair`.
  - What fails: a recorded worktree whose `.git` file names another record of this same repo (see Problems).
- (2) Holds:
  - Absolute links: `checks.py:1065-1066`; `test_parallel.py:173-181`.
  - Relative `.git` link (`link` resolves it from the file's own folder, `checks.py:1040-1043`): `test_parallel.py:184-193`.
  - Healthy worktree outside the repo's folder: `test_parallel.py:196-202`.
  - Recorded worktree whose folder is gone: skipped by `f.parent.is_dir()` at `checks.py:1060`, then pruned at `checks.py:1098`; `test_parallel.py:263-271`.
- (3) Holds. The six cases of the notes are at `test_parallel.py:173-271`, plus a seventh for a deleted `.git` file. The diff to `test_parallel.py` only adds lines (hunks -1,6 +1,9 and -242,6 +245,127), so no existing assertion changes.
- (4) Holds. It is one sentence in the run-start entry, `.claude/skills/manage/SKILL.md:370-374`.
- (5) Holds per `checks.py verify`, all exit 0:
  - `uv run --with pytest pytest -q .claude/skills/manage/tests` (712 passed)
  - `tasks.py lint`
  - `checks.py glossary`
  - No skill or eval folder touched has a verify.txt beyond these.
- No lines belong to another verifier.

**Earlier problems:** none; this is not a retry.

**Changed tests:**
- `.claude/skills/manage/tests/test_parallel.py`: no existing assertion is changed or removed.
  - Three imports were added: `shutil`, `subprocess`, `sys` (`test_parallel.py:4-6`).
  - Eight new tests and three helpers (`run_start_cli`, `record`, `repair_as_recommended`) were added (`test_parallel.py:153-271`).

**Problems:**
- **blocking**: `.claude/skills/manage/scripts/checks.py:1065-1066`. The check skips the link back whenever the forward link lands in this repo's records.
  - The code is `if target.parent == records and (target / "gitdir").is_file(): continue`. It never tests that `target/gitdir` names `f`.
  - Notes (i) require this: "that folder's gitdir file must name the folder's .git file". Done_means (1) requires refusal when a recorded worktree's `.git` and `gitdir` "do not point at each other".
  - Scenario 1 (done_means (1) does not hold):
    - The worktrees build/worktrees/task-001 and task-002 both exist, and task-002/.git holds task-001's line, `gitdir: <repo>/.git/worktrees/task-001`.
    - task-002 is recorded and its folder exists. Its `.git` names record task-001, while record task-002/gitdir names task-002/.git, so the two do not point at each other.
    - Line 1065 sees records/task-001 with a gitdir file and continues, so the run starts.
  - Scenario 2 (the task's own symptom):
    - The folder is moved: `mv build/worktrees/task-001 build/worktrees/task-001b`.
    - The check passes. Then `git worktree prune` at `checks.py:1098` deletes record task-001, because its gitdir names a missing path.
    - task-001b's `.git` now names a deleted record, so git reports "not a git repository" there.
  - No test covers a good forward link with a wrong link back. The new tests would all pass with or without that check.
  - Suggested fix:
    - At line 1065, add `and link(target / "gitdir") == f`.
    - The existing branch then reports `rec = target` with what its gitdir names. Since `f` is not in `named`, the folder joins the `git worktree repair <folder>` command.
    - Add a test for this case.
  - The fix is under `.claude/skills/manage/`, which `may_edit` names.
- **minor**: `checks.py:1073`. The paths in the recommended `git worktree repair ...` command are joined with spaces and not quoted, so a path with a space would split. Today's repo path has no space.
- **minor**: `test_parallel.py:205-219`. The task-088 test checks the message but never runs the repair it recommends. The other two refusal tests do (`test_parallel.py:240`, `test_parallel.py:258`). Nothing shows that `git worktree repair <path>` fixes the 088 case.
- **minor**: `checks.py:1060-1062`. A recorded folder whose `.git` is a directory, not a file, is reported as "it has no .git file". The message is misleading; this does not occur today.

**Commands:**
- `uv run --with pytest pytest -q .claude/skills/manage/tests/test_parallel.py -k "test_run_start_refuses_a_folder_whose_git_file_names_another_path or test_run_start_refuses_a_recorded_worktree_whose_git_file_names_another_repos_record or test_run_start_refuses_a_recorded_worktree_whose_git_file_was_deleted"`
  - Tests: done_means (1), the refusal, the message naming folder, both paths and `git worktree repair`, and no marker.
  - Matches: `.claude/skills/manage/tests/test_parallel.py:205`, `:222`, `:246`.
  - These pass even with the blocking gap above. The fix pass should add a test of that case to this list.
- `uv run --with pytest pytest -q .claude/skills/manage/tests/test_parallel.py -k "test_run_start_starts_with_a_healthy_worktree_with_absolute_links or test_run_start_starts_with_a_relative_git_file_that_resolves_to_the_record or test_run_start_starts_with_a_healthy_worktree_outside_the_repo_folder or test_run_start_prunes_a_recorded_worktree_whose_folder_was_deleted"`
  - Tests: done_means (2).
  - Matches: `.claude/skills/manage/tests/test_parallel.py:173`, `:184`, `:196`, `:263`.
- `test "$(git diff --numstat bc5f04b4754cfe875fc700ee658c25bc1b7aefd1...HEAD -- .claude/skills/manage/tests | awk '{s+=$2} END {print s+0}')" = 0`
  - Tests: done_means (3), that no existing test line is removed or changed.
  - It reads the deletions column of the diff to `.claude/skills/manage/tests/test_parallel.py`, which is 0 (hunks at `test_parallel.py:1-9` and `:245-371` only add lines).
- `grep -qF 'Before it marks anything, `run-start` exits 1' .claude/skills/manage/SKILL.md && grep -qF 'the `git worktree repair` command that mends them' .claude/skills/manage/SKILL.md`
  - Tests: done_means (4).
  - Matches: `.claude/skills/manage/SKILL.md:370` and `.claude/skills/manage/SKILL.md:371`.
- `uv run --with pytest pytest -q .claude/skills/manage/tests`
  - Tests: done_means (5), the manager tests.
  - Matches: all of `.claude/skills/manage/tests/`, with the new tests at `test_parallel.py:173-271`.
- `python3 .claude/skills/manage/scripts/tasks.py lint`
  - Tests: done_means (5), tasks.py lint.
  - Matches: `tasks/102.json:1-50`, among the 110 task files.
- `python3 .claude/skills/manage/scripts/checks.py glossary`
  - Tests: done_means (5), the rest of manage's verify commands.
  - Matches: `checks.py:997`.
