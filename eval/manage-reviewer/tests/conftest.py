"""A small git repo holding one merged task, for the tests of cases.py, trial.py and grade_reviews.py."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import cases as C  # noqa: E402

DONE_MEANS = "(1) a.txt says hello. (2) b.txt is unchanged."


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


@pytest.fixture
def repo(tmp_path):
    """(root, merge, base, commit): a repo whose main branch merged task 1's branch."""
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.name", "t")
    git(root, "config", "user.email", "t@example.com")
    (root / "tasks").mkdir()
    (root / "a.txt").write_text("hi\n")
    (root / "b.txt").write_text("one\ntwo\nthree\n")
    (root / "tasks/001.json").write_text(json.dumps({"id": 1, "done_means": DONE_MEANS}))
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "start")
    base = git(root, "rev-parse", "HEAD")
    git(root, "checkout", "-q", "-b", "task/001")
    (root / "a.txt").write_text("hello\n")
    git(root, "commit", "-q", "-am", "task 1: work")
    commit = git(root, "rev-parse", "HEAD")
    git(root, "checkout", "-q", "main")
    git(root, "merge", "-q", "--no-ff", "-m", "Merge task 1", "task/001")
    return root, git(root, "rev-parse", "HEAD"), base, commit


def write_case(root, case_id, kind, merge, base, commit, patch=None, command=None, task=1):
    """A case folder under the repo's eval/manage-reviewer/cases/; returns it."""
    folder = root / "eval/manage-reviewer/cases" / case_id
    folder.mkdir(parents=True)
    case = {"id": case_id, "task": task, "kind": kind, "merge": merge, "base": base, "commit": commit,
            "source": "test", "about": "test"}
    if kind == "planted":
        case.update({"line": 1, "line_text": "a.txt says hello.", "command": command})
        (folder / "planted.patch").write_text(patch)
    (folder / "case.json").write_text(json.dumps(case))
    return folder


def freeze(root, case, scratch):
    """Write the case's verify-output.txt, as cases.py freeze does; returns its exit code."""
    path = scratch / "freeze"
    C.build(root, case, path)
    code, text = C.verify_output(root, case, path)
    C.remove(root, path)
    (case["folder"] / C.VERIFY_OUTPUT).write_text(text + "\n")
    return code


# a.txt: hello -> hullo, so line (1) breaks
PATCH = "diff --git a/a.txt b/a.txt\n--- a/a.txt\n+++ b/a.txt\n@@ -1 +1 @@\n-hello\n+hullo\n"
