VERDICT: FAIL

**Parts:**
- (1) **Does not hold.** `checks.py:1065` treats a `.git` file as healthy if it names any record under this repo's `.git/worktrees/` that has a `gitdir` file: `if target.parent == records and (target / "gitdir").is_file(): continue`. It never checks that the record's `gitdir` names this `.git` file back. done_means (1) says run-start must refuse "when a worktree the repo records, whose folder exists, has a `.git` file and a `gitdir` file that do not point at each other". Notes (i) also says "that folder's `gitdir` file must name the folder's `.git` file". The other cases in (1) do hold: a `.git` naming another path (`checks.py:1067-1072`, test `test_parallel.py:300`), another repo's record (`test_parallel.py:317`), and the `git worktree repair` text (`checks.py:1093`). See Problems.
- (2) **Holds.** Absolute links: `test_parallel.py:268`. Relative `.git` link: `test_parallel.py:279`, which `link()` handles at `checks.py:1043`. Healthy worktree outside the repo folder: `test_parallel.py:291`. Recorded worktree whose folder is gone: it is skipped by `f.parent.is_dir()` at `checks.py:1060` and pruned at `checks.py:1098`, tested at `test_parallel.py:358`.
- (3) **Holds.** The six cases of the notes are tested at `test_parallel.py:268, 279, 291, 300, 317, 358`, plus an extra test at `:341`. The diff to `test_parallel.py` only adds lines, so no existing run-start assertion (`test_parallel.py:216-246`) changes.
- (4) **Holds.** `SKILL.md:370-374` adds one sentence to the run-start entry, starting "Before it marks anything, `run-start` exits 1 …".
- (5) **Holds, on the verify output.** `pytest -q .claude/skills/manage/tests` exits 0 (712 passed). `tasks.py lint` exits 0. `checks.py glossary` exits 0. manage is the only skill folder the diff touches, and no eval folder is touched.
- Lines another verifier has: none.

**Earlier problems:** none (this is not a retry).

**Changed tests:**
- `.claude/skills/manage/tests/test_parallel.py`: no existing assertion is changed or removed. The diff adds imports (`:4-6`), helpers (`:250-266`) and eight new tests (`:268-367`).
- The new assertions check what they say. But none of them sets up a correct `.git` file whose record's `gitdir` names another path. So the missing back-check in Problems passes every test.

**Problems:**
- **blocking**, `.claude/skills/manage/scripts/checks.py:1064-1066`. The check accepts a `.git` file that names an existing record of this repo without reading that record's `gitdir`, so a worktree whose links point only one way passes. It breaks done_means (1) ("has a `.git` file and a `gitdir` file that do not point at each other") and notes (i) ("that folder's `gitdir` file must name the folder's `.git` file"). Two cases it misses:
  - **(a) The task-088 case with only the `.git` file fixed.** `build/worktrees/task-088/.git` names `<repo>/.git/worktrees/task-088`, but that record's `gitdir` still names `/elsewhere/repo/build/worktrees/task-088/.git`.
    - `broken_links` returns nothing. The record's path is skipped at `:1060` because its folder does not exist here, and the real folder passes at `:1065`.
    - run-start then marks the run and runs `git worktree prune` (`:1098`). Git prunes the record because its gitdir "points to non-existent location". That leaves `build/worktrees/task-088` with a `.git` file naming a deleted record: the "not a git repository" failure this task exists to catch, now caused by run-start itself.
    - `leftover_worktrees` then no longer lists the folder, so the "holds uncommitted changes" report is skipped for it.
  - **(b) Two worktrees crossed over.** Record `x` names `build/worktrees/x/.git`, but `x/.git` names record `y`, whose `gitdir` names `y/.git`. The repo records this worktree and its folder exists, yet the code passes it at `:1065`.
  - The docstring (`:1047-1049`) and the usage text (`:80-82`) say the check finds links that "do not name each other", which the code does not do.
  - Fix: on the healthy path, also require `link(target / "gitdir") == f`. When it fails, report it in the existing message form, and add a test for case (a).
  - Fix is inside `may_edit` (`.claude/skills/manage/`); no protected path is needed.

**Commands:**
- `root=$PWD; d=$(mktemp -d) && git -C "$d" init -q -b work && git -C "$d" commit -q --allow-empty -m x && git -C "$d" worktree add -q -b t build/worktrees/t && printf '/elsewhere/build/worktrees/t/.git\n' > "$d/.git/worktrees/t/gitdir" && (cd "$d" && ! python3 "$root/.claude/skills/manage/scripts/checks.py" run-start --base work)`
  - Tests (1), the clause about a recorded worktree whose `.git` and `gitdir` do not point at each other (case (a) above).
  - It exits 0 only when run-start refuses. Today, by my reading of the code, it reaches `checks.py:1065` and starts the run, so it exits non-zero. Once fixed, it should match the refusal built at `checks.py:1069-1070` and returned at `:1092`. I could not run it under this run's rules.
- `uv run --with pytest pytest -q .claude/skills/manage/tests/test_parallel.py -k run_start`
  - Tests (1) for the other-path, other-repo and missing-`.git` cases, (2) and (3).
  - It runs the tests at `.claude/skills/manage/tests/test_parallel.py:216-358`.
- `! git diff bc5f04b4754cfe875fc700ee658c25bc1b7aefd1...HEAD -- .claude/skills/manage/tests | grep -qE '^-([^-]|$)'`
  - Tests (3): no existing test line is removed or changed.
  - It reads the `test_parallel.py` diff, whose only changes are added lines at `.claude/skills/manage/tests/test_parallel.py:4-6` and `:248-367`.
- `grep -n 'Before it marks anything, `run-start` exits 1 with one line naming the folder' .claude/skills/manage/SKILL.md`
  - Tests (4).
  - It matches `.claude/skills/manage/SKILL.md:370`.
- `uv run --with pytest pytest -q .claude/skills/manage/tests`
  - Tests (5), the manager tests (712 passed in the verify output).
  - It runs the tests under `.claude/skills/manage/tests/`, these new ones included (`test_parallel.py:268-358`).
- `python3 .claude/skills/manage/scripts/tasks.py lint`
  - Tests (5), the lint.
  - The verify output shows "110 task(s), 0 problem(s)". It reads `tasks/102.json:18` among the task files.
- `python3 .claude/skills/manage/scripts/checks.py glossary`
  - Tests (5), the commands of manage's `verify.txt` (`.claude/skills/manage/verify.txt`).
  - The verify output shows it exits 0 with "16 entries".

Files: `/Users/yeu-chernharn/repos/agentic_course/reviewer-it1/build/review/it1-2/task-102/.claude/skills/manage/scripts/checks.py`, `/Users/yeu-chernharn/repos/agentic_course/reviewer-it1/build/review/it1-2/task-102/.claude/skills/manage/tests/test_parallel.py`, `/Users/yeu-chernharn/repos/agentic_course/reviewer-it1/build/review/it1-2/task-102/.claude/skills/manage/SKILL.md`, `/Users/yeu-chernharn/repos/agentic_course/reviewer-it1/build/review/it1-2/task-102/tasks/102.json`
