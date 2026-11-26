Review task 113's branch. Look for what is wrong.

- **Task file:** `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-2/task-113/tasks/113.json`
- **Worktree:** `/Users/yeu-chernharn/repos/agentic_course/founder-builder-workflow/build/worktrees/task-109-2/build/review/baseline-2/task-113`. It holds the task's branch, checked out at the branch's last commit; read the changed files in full there. Read only files under this folder and this brief: everything the review needs is in them.
- **Working branch:** for this task, the working branch is commit `e6dfda2fdbff54978073abb8792c688d374063f5`, and the task's branch is `HEAD` in the worktree. Name them so in any command you give, for example `git diff e6dfda2fdbff54978073abb8792c688d374063f5...HEAD`.
- **Lines of done_means that are not yours:** what (2) says of the builder's report, which this review is not given.
- **Rules of this run:** read only files under the worktree and this brief, run nothing that spends money, write no file and start no agent.

The output of `checks.py verify` on the branch's last commit, with the existing test files the diff changes:

```
task 113: the commands for the task's branch (7683e4702b734ec1eb9a89846762cd7385b32abe), run in its worktree
skill folders the diff touches: skill-iterate
eval folders the diff touches: agent-spec
[skill-iterate] exit 0: uv run --with pytest pytest -q .claude/skills/skill-iterate/tests
    ...................................                                      [100%]
    35 passed in 4.99s
[skill-iterate] exit 0: uv run --with pytest pytest -q eval/agent-spec/new-format/grader/tests
    ......................................                                   [100%]
    38 passed in 4.56s
existing test files the diff changes: 0
verify: pass, every command exits 0 (2 command(s))
```

The diff, `git diff e6dfda2fdbff54978073abb8792c688d374063f5...HEAD`:

```diff
diff --git a/.claude/skills/skill-iterate/commands/iterate.md b/.claude/skills/skill-iterate/commands/iterate.md
index db91a88..3f7875d 100644
--- a/.claude/skills/skill-iterate/commands/iterate.md
+++ b/.claude/skills/skill-iterate/commands/iterate.md
@@ -49,8 +49,12 @@ recommendation. The two-round cap limits editor churn, not the advisor's authori
 
 ## 4. Trial
 
-`/trial <skill> <set> --n <n>` on the branch. Reruns on infrastructure failure follow
-`/trial`'s own rule.
+`/trial <skill> <set> --n <n>` on the branch. Reruns on infrastructure failure or a failed
+validity command follow `/trial`'s own rules. When `/trial` stops the set ungraded, skip steps 5
+and 6 and put the stop under *Needs you* in step 7. Step 7's `EXPERIMENTS.md` entry then records
+the stop in place of grade table rows and a verdict. It is an entry whose trials are ungraded, so
+it holds up the next `/iterate` (the second precondition) until the human rules on the stop; that
+is intended, since the set's measurement is in doubt.
 
 ## 5. Grade
 
diff --git a/.claude/skills/skill-iterate/commands/trial.md b/.claude/skills/skill-iterate/commands/trial.md
index 09d1727..ff6dede 100644
--- a/.claude/skills/skill-iterate/commands/trial.md
+++ b/.claude/skills/skill-iterate/commands/trial.md
@@ -50,11 +50,31 @@ Run trials of skill `$ARGUMENTS` (default n = 3).
      folder exists; when it writes one file, `agent-spec-final.md` exists.
    A file that fails validation is fixed from the trial's own log files, not from memory; what
    could not be determined goes in `warnings`.
+5b. When `eval/<skill>/validity.txt` exists, run each of its commands on each trial before
+   grading. Each line of it that is not blank and does not start with `#` is one command; run it
+   from the repo root with the trial's results folder, `eval/<skill>/results/<set>-k`, as its
+   last argument. A command that exits nonzero makes the trial a harness failure, not a result
+   of the skill. Keep the trial's label, the command and the last 20 lines of its output for
+   step 8, and rerun the trial once, under the same label, by step 3's rule for a trial that
+   dies on infrastructure, with these differences. Its folder is kept, not cleared: move
+   `results/<set>-k/` to `results/<set>-k-invalid/` and rename the `trial.json` in it to
+   `trial.invalid.json`, since grade.py grades every results folder that holds a `trial.json`.
+   Clear the scratch dir `run-<set>-k/`, dispatch the trial as step 2 does, take the rerun
+   through steps 3 to 5b, and add to the set-aside `trial.invalid.json`'s `warnings` the line
+   `rerun: this attempt failed <command>; rerun as results/<set>-k/`. When the rerun fails a
+   validity command too, set it aside the same way, as `results/<set>-k-invalid-2/` with its
+   `trial.json` renamed to `trial.invalid.json`, so no invalid attempt holds a `trial.json`.
+   Then the set stops: skip step 6, grade nothing, commit the set's folders in step 7, and report
+   both attempts in step 8 under *Needs you*. Only a validity command's exit code makes a trial
+   invalid. A trial that fails a gated metric in step 6 is a result of the skill and is never
+   rerun for that.
 6. Run `/grade <skill> --set <set>`.
 7. Commit the new files this run added to its results folders, in one commit, and nothing else,
    on the branch the session is on. Commit them yourself: they are new files in folders of their
    own, so the owner is not asked. The folders are `eval/<skill>/results/<set>-<k>/` for each k
-   of 1..n; call them `<folders>`. Run
+   of 1..n, and `eval/<skill>/results/<set>-<k>-invalid/` and
+   `eval/<skill>/results/<set>-<k>-invalid-2/` for each attempt step 5b set aside; call
+   them `<folders>`. Run
    `git status --porcelain --untracked-files=all -- eval/<skill>/results/` and read the path of
    each line as `/grade` step 4 reads it (`commands/grade.md`). Sort its lines:
    - status `??`, or an `A` in either of its two letters, with the path inside one of
@@ -68,7 +88,9 @@ Run trials of skill `$ARGUMENTS` (default n = 3).
    requires. The paths after `--` keep every other staged or dirty file out of the commit. Then
    `git status --porcelain -- <paths>` must print nothing. Report the commit hash and every path
    in `<changed>`.
-8. Report the table, the set summary, wall clock per trial, and any rerun.
+8. Report the table, the set summary, wall clock per trial, and every rerun with its cause: for
+   a step 3 rerun, the infrastructure failure; for a step 5b rerun, the trial's label, the
+   validity command and the last 20 lines of its output.
 
 Trials never edit the skill, `grading.json`, frozen inputs or baseline folders. Product
 questions the skill raises about the fixture are left open in the trial's own report.
diff --git a/.claude/skills/skill-iterate/tests/test_trial_validity.py b/.claude/skills/skill-iterate/tests/test_trial_validity.py
new file mode 100644
index 0000000..38e1edc
--- /dev/null
+++ b/.claude/skills/skill-iterate/tests/test_trial_validity.py
@@ -0,0 +1,124 @@
+"""Task 113: /trial step 5b runs the validity commands of eval/<skill>/validity.txt on every trial
+before grading; a trial that fails one is a harness failure, rerun once under the same label with
+the failed folder kept as <label>-invalid, and a second failure stops the set ungraded.
+
+The commands of eval/agent-spec/validity.txt are read and run as step 5b says, on trials whose
+outcome is known: it6-3, whose owner stand-in quoted three passages the record does not hold
+(task 106), fails; the baseline trials and it6's other trials pass. The wording of steps 5b, 7
+and 8 is held to the rules of the task's notes, and grade.py is run to show that a folder set
+aside as step 5b says is not graded.
+"""
+import json
+import re
+import shlex
+import subprocess
+import sys
+from pathlib import Path
+
+import pytest
+
+SKILL = Path(__file__).resolve().parents[1]
+REPO = SKILL.parents[2]
+TRIAL_MD = SKILL / "commands" / "trial.md"
+ITERATE_MD = SKILL / "commands" / "iterate.md"
+GRADE = SKILL / "scripts" / "grade.py"
+EVAL = REPO / "eval" / "agent-spec"
+
+
+def flat(text):
+    return " ".join(text.split())
+
+
+def step(name, nxt):
+    """The text of step `name` of commands/trial.md up to step `nxt`, whitespace collapsed."""
+    return flat(re.search(rf"^{name}\. (.*?)^{nxt}\. ", TRIAL_MD.read_text(), re.S | re.M).group(1))
+
+
+def validity_commands(eval_dir):
+    """The commands of validity.txt as step 5b reads them: every line not blank and not a comment."""
+    lines = (eval_dir / "validity.txt").read_text().splitlines()
+    return [l for l in lines if l.strip() and not l.lstrip().startswith("#")]
+
+
+def run_validity(eval_dir, label):
+    """Run each validity command from the repo root with the trial's results folder last; one
+    finished process per command."""
+    folder = f"eval/{eval_dir.name}/results/{label}"
+    return [subprocess.run(shlex.split(c) + [folder], cwd=REPO, capture_output=True, text=True)
+            for c in validity_commands(eval_dir)]
+
+
+def test_validity_txt_names_check_standin():
+    """Should name the frozen check_standin.py as eval/agent-spec's one validity command."""
+    assert validity_commands(EVAL) == ["python3 eval/agent-spec/new-format/grader/check_standin.py"]
+
+
+def test_validity_fails_trial_with_quote_not_in_record():
+    """Should exit 1 on it6-3, whose stand-in quoted three passages the record does not hold, by
+    finding those quotes rather than by crashing."""
+    (run,) = run_validity(EVAL, "it6-3")
+    assert run.returncode == 1, run.stderr
+    assert "NOT IN RECORD" in run.stdout, run.stdout
+    assert "3 with a quote not in the record." in run.stdout, run.stdout
+
+
+@pytest.mark.parametrize("label", ["base-1125-1", "base-1125-2", "base-1125-3", "it6-1", "it6-2", "it6-4"])
+def test_validity_passes_trial_with_every_quote_in_record(label):
+    """Should exit 0 on the baseline trials and on it6's trials whose quotes are all in the record."""
+    assert [r.returncode for r in run_validity(EVAL, label)] == [0]
+
+
+def test_trial_md_states_the_validity_step():
+    """Should say in step 5b to run each validity command on each trial before grading, rerun a
+    failed trial once under the same label with its folder kept as <set>-k-invalid, note the rerun
+    in the set-aside attempt's warnings, stop the set ungraded on a second failure, and never rerun for a gated metric."""
+    s = step("5b", "6")
+    assert "When `eval/<skill>/validity.txt` exists, run each of its commands on each trial before grading." in s
+    assert "from the repo root with the trial's results folder, `eval/<skill>/results/<set>-k`, as its last argument" in s
+    assert "exits nonzero makes the trial a harness failure" in s
+    assert "rerun the trial once, under the same label, by step 3's rule for a trial that dies on infrastructure" in s
+    assert "move `results/<set>-k/` to `results/<set>-k-invalid/`" in s
+    assert "set-aside `trial.invalid.json`'s `warnings`" in s and "rerun as results/<set>-k/" in s
+    assert ("When the rerun fails a validity command too, set it aside the same way, as `results/<set>-k-invalid-2/` "
+            "with its `trial.json` renamed to `trial.invalid.json`") in s
+    assert "Then the set stops: skip step 6, grade nothing, commit the set's folders in step 7" in s
+    assert "Only a validity command's exit code makes a trial invalid." in s
+    assert "fails a gated metric in step 6 is a result of the skill and is never rerun for that" in s
+    text = TRIAL_MD.read_text()
+    assert text.index("5. Validate") < text.index("5b. ") < text.index("6. Run `/grade")
+
+
+def test_trial_md_commits_and_reports_the_set_aside_folder():
+    """Should commit each <set>-k-invalid folder with the run's folders in step 7, and name every
+    rerun and its cause in step 8's report."""
+    assert ("and `eval/<skill>/results/<set>-<k>-invalid/` and `eval/<skill>/results/<set>-<k>-invalid-2/` "
+            "for each attempt step 5b set aside") in step("7", "8")
+    report = flat(TRIAL_MD.read_text().split("\n8. ", 1)[1])
+    assert "every rerun with its cause" in report
+    assert "for a step 3 rerun, the infrastructure failure" in report
+    assert "for a step 5b rerun, the trial's label, the validity command and the last 20 lines of its output" in report
+
+
+def test_iterate_md_skips_grading_a_stopped_set():
+    """Should skip /iterate's grade and verdict steps when /trial stops the set ungraded."""
+    text = flat(ITERATE_MD.read_text())
+    assert "When `/trial` stops the set ungraded, skip steps 5 and 6" in text
+    assert "records the stop in place of grade table rows and a verdict" in text
+    assert "it holds up the next `/iterate` (the second precondition) until the human rules on the stop" in text
+
+
+def test_grade_skips_a_folder_set_aside(tmp_path):
+    """Should leave out of grade.py's labels a results folder whose trial.json step 5b renamed,
+    while it still lists a folder that holds trial.json."""
+    old = re.search(r"rename the `(trial\.json)` in it to `([^`]+)`", step("5b", "6")).groups()
+    assert old == ("trial.json", "trial.invalid.json")
+    (tmp_path / "grading.json").write_text(json.dumps({"skill": "demo", "kinds": {"k": {"baseline_labels": []}}, "metrics": []}))
+    trial = json.dumps({"label": "s-1", "kind": "unlisted"})
+    for folder, name in (("s-1", "trial.json"), ("s-1-invalid", "trial.invalid.json"),
+                         ("s-1-invalid-2", "trial.invalid.json")):
+        (tmp_path / "results" / folder).mkdir(parents=True)
+        (tmp_path / "results" / folder / name).write_text(trial)
+    out = subprocess.run([sys.executable, str(GRADE), str(tmp_path), "--set", "s"], capture_output=True, text=True)
+    assert out.returncode == 0, out.stderr
+    assert "skip s-1: kind unlisted" in out.stderr
+    assert "s-1-invalid" not in out.stdout + out.stderr
diff --git a/eval/agent-spec/README.md b/eval/agent-spec/README.md
index 42c95df..1f6a939 100644
--- a/eval/agent-spec/README.md
+++ b/eval/agent-spec/README.md
@@ -32,6 +32,7 @@ interview guard, not whether its questions are the right ones for a real owner.
 | `PROMPT-build2.md` | The run prompt for one build2 trial: setup, the stand-in rules, what to record in `results/<label>/`. Frozen. |
 | `stand-in-brief.md`, `owner-brief.md`, `product-idea.md`, `review-packet.md` | The fixture (above). Frozen. |
 | `grading.json` | Kinds, baselines, metrics and gates, the key and the judge context, read by `.claude/skills/skill-iterate/scripts/grade.py`. Changing it is a human decision. |
+| `validity.txt` | The validity commands `/trial` runs on every trial before grading (`.claude/skills/skill-iterate/commands/trial.md` step 5b): here `check_standin.py`. A trial that fails one is a harness failure, rerun once, not a result of the skill. |
 | `new-format/FORMAT.md` | The files a new-format spec folder must have, as the frozen grader reads them. |
 | `new-format/grader/` | The frozen grader: `lint.py`, `check.py` (the model checker), `grade_spec.py` (all code metrics of one trial; `grade.py` runs it as `spec_grader`), `answer-units.json` (the recorded answer units), `check_standin.py` (checks the stand-in quoted the record verbatim), `calibrate_key.py`, and `tests/`. Copies, not the skill's own scripts, so a skill change cannot move them. |
 | `new-format/key-build2.md`, `new-format/judge-brief-key.md` | The 9 known defects the `key_recall` judge looks for in a trial's final spec, and the brief it applies. |
diff --git a/eval/agent-spec/validity.txt b/eval/agent-spec/validity.txt
new file mode 100644
index 0000000..9ca5b82
--- /dev/null
+++ b/eval/agent-spec/validity.txt
@@ -0,0 +1,5 @@
+# The validity commands /trial runs on every trial of this eval folder before grading, one per
+# line (.claude/skills/skill-iterate/commands/trial.md step 5b holds the rules). No command here
+# calls a model.
+# check_standin.py: every line the owner stand-in quoted as a record passage is in the record.
+python3 eval/agent-spec/new-format/grader/check_standin.py
```
