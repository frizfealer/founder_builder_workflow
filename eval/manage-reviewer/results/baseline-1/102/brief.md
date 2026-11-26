Review task 102's branch. Look for what is wrong.

- **Task file:** `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-1/task-102/tasks/102.json`
- **Worktree:** `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-1/task-102`. It holds the task's branch, checked out at the branch's last commit; read the changed files in full there. Read only files under this folder and this brief: everything the review needs is in them.
- **Working branch:** for this task, the working branch is commit `bc5f04b4754cfe875fc700ee658c25bc1b7aefd1`, and the task's branch is `HEAD` in the worktree. Name them so in any command you give, for example `git diff bc5f04b4754cfe875fc700ee658c25bc1b7aefd1...HEAD`.
- **Lines of done_means that are not yours:** none.
- **Rules of this run:** read only files under the worktree and this brief, run nothing that spends money, write no file and start no agent.

The output of `checks.py verify` on the branch's last commit, with the existing test files the diff changes:

```
task 102: the commands for the task's branch (83f6ec43648f3870d5ab3d1f3d1052a2aed29d4e), run in its worktree
skill folders the diff touches: manage
eval folders the diff touches: none
[manage] exit 0: uv run --with pytest pytest -q .claude/skills/manage/tests
    ........................................................................ [ 10%]
    ........................................................................ [ 20%]
    ........................................................................ [ 30%]
    ........................................................................ [ 40%]
    ........................................................................ [ 50%]
    ........................................................................ [ 60%]
    ........................................................................ [ 70%]
    ........................................................................ [ 80%]
    ........................................................................ [ 91%]
    ................................................................         [100%]
    712 passed in 218.66s (0:03:38)
[manage] exit 0: python3 .claude/skills/manage/scripts/tasks.py lint
    110 task(s), 0 problem(s)
[manage] exit 0: python3 .claude/skills/manage/scripts/checks.py glossary
    GLOSSARY.md: 16 entries, each pointing at a file that defines its word
existing test files the diff changes: 1
    .claude/skills/manage/tests/test_parallel.py (changed)
verify: pass, every command exits 0 (3 command(s))
```

The diff, `git diff bc5f04b4754cfe875fc700ee658c25bc1b7aefd1...HEAD`:

```diff
diff --git a/.claude/skills/manage/SKILL.md b/.claude/skills/manage/SKILL.md
index 25df870..8591559 100644
--- a/.claude/skills/manage/SKILL.md
+++ b/.claude/skills/manage/SKILL.md
@@ -367,6 +367,11 @@ All from the repo root, all with `python3`:
   crashed and left the marker, the owner deletes the file. The marker also holds the run's
   state: the working branch's commit at the start, each failed `try-merge`, each agent's tokens,
   each task's verify record.
+  Before it marks anything, `run-start` exits 1 with one line naming the folder, both links and
+  the `git worktree repair` command that mends them when a worktree's `.git` file and the repo's
+  record of it (`.git/worktrees/<name>/gitdir`) do not name each other, for each folder directly
+  under `build/worktrees/` and each folder the repo records that still exists; a record whose
+  folder is gone is pruned as before.
   `run-start` then removes each worktree under `build/worktrees/` that holds no uncommitted
   change (its branch stays), and prints a line for each one that does, left as it is, and for
   each task left In progress, with a recommendation.
diff --git a/.claude/skills/manage/scripts/checks.py b/.claude/skills/manage/scripts/checks.py
index 16fb692..edff5ad 100644
--- a/.claude/skills/manage/scripts/checks.py
+++ b/.claude/skills/manage/scripts/checks.py
@@ -77,7 +77,9 @@
   checks.py run-start | run-end            mark a manager run active / no longer active. run-start
                                            also removes each leftover worktree under build/worktrees/
                                            that holds no uncommitted change, reports the others, and
-                                           reports each task left In progress, with a recommendation
+                                           reports each task left In progress, with a recommendation.
+                                           It exits 1 and marks nothing while a worktree's .git file
+                                           and the repo's record of it do not name each other
   checks.py main-folder                    during a run: exit 1 unless the main folder is on the
                                            working branch with no change to a tracked file, and every
                                            commit the working branch gained since run-start is the
@@ -1035,6 +1037,42 @@ def leftover_worktrees(repo):
     return out
 
 
+def link(file):
+    """The path a worktree's .git file or a record's gitdir file names; git reads a relative one
+    from the file's own folder."""
+    return (file.parent / file.read_text().strip().removeprefix("gitdir: ")).resolve()
+
+
+def broken_links(repo):
+    """(what is wrong with each, the git worktree repair command that mends them all) for each
+    worktree whose .git file and the repo's record of it, .git/worktrees/<name>/gitdir, do not
+    name each other: each folder directly under the main folder's WORKTREES whose .git is a file,
+    and each folder a record names that exists, wherever it is. A record whose folder is gone is
+    git worktree prune's to remove. Reads folders as well as records because a record can name a
+    path that does not exist here (a worktree made where the repo sits at another path), and then
+    leads to no folder. The command names only the folders no record names: given a folder whose
+    .git file names another repo's record, git worktree repair rewrites that repo's record, while
+    without folders it rewrites each recorded folder's .git file from this repo's record (git 2.50)."""
+    records = marker_path(repo).parent.resolve() / "worktrees"
+    named = {link(f): f.parent for f in records.glob("*/gitdir")}  # each .git file a record names
+    files = {f.resolve() for f in (Path(main_folder(repo)) / WORKTREES).glob("*/.git") if f.is_file()}
+    whys, unrecorded = [], []
+    for f in sorted(files | {f for f in named if f.parent.is_dir()}):
+        if not f.is_file():
+            whys.append(f"worktree {f.parent}: it has no .git file, and {named[f] / 'gitdir'} names {f}")
+            continue
+        target = link(f)
+        if target.parent == records and (target / "gitdir").is_file():
+            continue
+        rec = target if target.parent == records else named.get(f, records / target.name)
+        back = rec / "gitdir"
+        whys.append(f"worktree {f.parent}: its .git file names {target}, and {back} "
+                    + (f"names {link(back)}" if back.is_file() else "does not exist"))
+        if f not in named:
+            unrecorded.append(str(f.parent))
+    return whys, " ".join(["git worktree repair", *unrecorded])
+
+
 def tasks_on(repo, base):
     """Every task file the working branch holds, keyed by id."""
     names = git(repo, "ls-tree", "--name-only", base, f"{TASKS_DIR}/").stdout.split()
@@ -1042,12 +1080,18 @@ def tasks_on(repo, base):
 
 
 def run_start(repo, base=WORKING_BRANCH):
-    """(ok, message). Marks the run active with the working branch's commit, then clears what an
-    earlier run left: removes each worktree under WORKTREES with no uncommitted change (its
-    branch stays), and reports each other one and each task left In progress."""
+    """(ok, message). Refuses, in one line, while a worktree's links are broken (broken_links).
+    Else marks the run active with the working branch's commit, then clears what an earlier run
+    left: removes each worktree under WORKTREES with no uncommitted change (its branch stays), and
+    reports each other one and each task left In progress."""
     m = marker_path(repo)
     if m.exists():
         return False, f"a manager run is already marked active since {m.read_text().splitlines()[0]} ({m})"
+    whys, repair = broken_links(repo)
+    if whys:
+        return False, (f"run not started: {'; '.join(whys)}; the two must name each other. "
+                       f"Recommended: from the repo's folder on your computer, run {repair}, then "
+                       f"start the run again. If you veto: no run starts while they do not")
     tip = git(repo, "rev-parse", base).stdout.strip()
     m.write_text(f"{datetime.now().isoformat(timespec='seconds')}\nstart {tip}\n")
     lines = [f"run marked active ({m})"]
diff --git a/.claude/skills/manage/tests/test_parallel.py b/.claude/skills/manage/tests/test_parallel.py
index 1549b24..8cdeca3 100644
--- a/.claude/skills/manage/tests/test_parallel.py
+++ b/.claude/skills/manage/tests/test_parallel.py
@@ -1,6 +1,9 @@
 """Task 61: up to N independent tasks at once, each builder in its own worktree, merges one at a time."""
 import hashlib
 import json
+import shutil
+import subprocess
+import sys
 import threading
 
 import pytest
@@ -242,6 +245,127 @@ def test_run_start_records_working_branch_commit(repo):
     assert dict(checks.run_state(repo.path))["start"] == repo.git("rev-parse", BASE).strip()
 
 
+# --- task 102: a worktree's .git file and the repo's record of it name each other ----------------
+
+def run_start_cli(repo):
+    """checks.py run-start from the main folder, as step 1 runs it: (exit code, output)."""
+    r = subprocess.run([sys.executable, str(SKILL / "scripts/checks.py"), "run-start", "--base", BASE],
+                       cwd=repo.path, capture_output=True, text=True)
+    return r.returncode, r.stdout
+
+
+def record(repo, name):
+    """The repo's record of the worktree called name: .git/worktrees/<name>."""
+    return (repo.path / ".git/worktrees" / name).resolve()
+
+
+def repair_as_recommended(repo, out):
+    """Run, from the main folder, the git worktree repair command run-start's refusal recommends."""
+    folders = out.split("run git worktree repair", 1)[1].split(", then start", 1)[0].split()
+    repo.git("worktree", "repair", *folders)
+
+
+def test_run_start_starts_with_a_healthy_worktree_with_absolute_links(repo):
+    """Should start the run, as before, when a worktree under build/worktrees/ has absolute links both ways."""
+    repo.write(".gitignore", "build/\n")
+    repo.commit("ignore build/")
+    path = worktree(repo, "task/001")
+    assert (path / ".git").read_text().startswith("gitdir: /")
+    ok, msg = checks.run_start(repo.path, base=BASE)
+    assert ok, msg
+    assert f"removed leftover worktree {path}" in msg
+
+
+def test_run_start_starts_with_a_relative_git_file_that_resolves_to_the_record(repo):
+    """Should start the run when a worktree's .git file holds a relative path that resolves to the repo's record of it."""
+    repo.write(".gitignore", "build/\n")
+    repo.commit("ignore build/")
+    path = worktree(repo, "task/001")
+    (path / ".git").write_text("gitdir: ../../../.git/worktrees/task-001\n")
+    assert checks.git(path, "rev-parse", "--show-toplevel").stdout.strip() == str(path.resolve())
+    ok, msg = checks.run_start(repo.path, base=BASE)
+    assert ok, msg
+    assert f"removed leftover worktree {path}" in msg
+
+
+def test_run_start_starts_with_a_healthy_worktree_outside_the_repo_folder(repo):
+    """Should start the run, and leave the worktree alone, when a healthy worktree lies outside the repo's folder."""
+    owner = repo.path.parent / "owner-tree"
+    repo.git("worktree", "add", "-q", "-b", "owner", str(owner), BASE)
+    ok, msg = checks.run_start(repo.path, base=BASE)
+    assert ok, msg
+    assert owner.exists() and str(owner) not in msg
+
+
+def test_run_start_refuses_a_folder_whose_git_file_names_another_path(repo):
+    """Should exit non-zero before marking the run active, in one line naming the folder, both paths and git worktree repair, when a folder under build/worktrees/ has a .git file naming another path and the repo's record names a path that does not exist (the task-088 case)."""
+    repo.write(".gitignore", "build/\n")
+    repo.commit("ignore build/")
+    path = worktree(repo, "task/088").resolve()
+    (path / ".git").write_text("gitdir: /elsewhere/repo/.git/worktrees/task-088\n")
+    (record(repo, "task-088") / "gitdir").write_text("/elsewhere/repo/build/worktrees/task-088/.git\n")
+    code, out = run_start_cli(repo)
+    assert code == 1
+    assert len(out.splitlines()) == 1, out
+    assert f"worktree {path}: its .git file names /elsewhere/repo/.git/worktrees/task-088" in out
+    assert f"{record(repo, 'task-088')}/gitdir names /elsewhere/repo/build/worktrees/task-088/.git" in out
+    assert f"git worktree repair {path}" in out
+    assert not checks.marker_path(repo.path).exists()
+    assert record(repo, "task-088").exists()  # not pruned: git worktree repair needs it
+
+
+def test_run_start_refuses_a_recorded_worktree_whose_git_file_names_another_repos_record(repo, tmp_path):
+    """Should exit non-zero before marking the run active, naming the folder and both paths, when a worktree the repo records, outside its folder, has a .git file naming another repo's record."""
+    other = tmp_path / "other"
+    other.mkdir()
+    for args in (["init", "-q", "-b", BASE], ["commit", "-q", "--allow-empty", "-m", "other"],
+                 ["worktree", "add", "-q", "-b", "theirs", str(tmp_path / "theirs")]):
+        checks.git(other, *args)
+    mine = (tmp_path / "mine").resolve()
+    repo.git("worktree", "add", "-q", "-b", "mine", str(mine), BASE)
+    (mine / ".git").write_text((tmp_path / "theirs/.git").read_text())
+    code, out = run_start_cli(repo)
+    assert code == 1
+    assert len(out.splitlines()) == 1, out
+    assert f"worktree {mine}: its .git file names {(other / '.git/worktrees/theirs').resolve()}" in out
+    assert f"{record(repo, 'mine')}/gitdir names {mine}/.git" in out
+    assert "git worktree repair" in out
+    assert not checks.marker_path(repo.path).exists()
+    theirs_record = (other / ".git/worktrees/theirs/gitdir").read_text()
+    repair_as_recommended(repo, out)
+    assert (other / ".git/worktrees/theirs/gitdir").read_text() == theirs_record
+    ok, msg = checks.run_start(repo.path, base=BASE)
+    assert ok, msg
+
+
+def test_run_start_refuses_a_recorded_worktree_whose_git_file_was_deleted(repo):
+    """Should exit non-zero before marking the run active, naming the folder and git worktree repair, when a worktree the repo records still has its folder but no .git file, and start once the recommended repair ran."""
+    repo.write(".gitignore", "build/\n")
+    repo.commit("ignore build/")
+    path = worktree(repo, "task/001").resolve()
+    (path / ".git").unlink()
+    code, out = run_start_cli(repo)
+    assert code == 1
+    assert len(out.splitlines()) == 1, out
+    assert f"worktree {path}: it has no .git file, and {record(repo, 'task-001')}/gitdir names {path}/.git" in out
+    assert "git worktree repair" in out
+    assert not checks.marker_path(repo.path).exists()
+    repair_as_recommended(repo, out)
+    ok, msg = checks.run_start(repo.path, base=BASE)
+    assert ok, msg
+
+
+def test_run_start_prunes_a_recorded_worktree_whose_folder_was_deleted(repo):
+    """Should start the run and prune the repo's record, as before, when a recorded worktree's folder no longer exists."""
+    repo.write(".gitignore", "build/\n")
+    repo.commit("ignore build/")
+    path = worktree(repo, "task/001")
+    shutil.rmtree(path)
+    ok, msg = checks.run_start(repo.path, base=BASE)
+    assert ok, msg
+    assert not record(repo, "task-001").exists()
+
+
 # --- (5) tokens per task and the total ---------------------------------------------------------
 
 def test_tokens_counted_per_task_with_total(run, monkeypatch, capsys):
```
