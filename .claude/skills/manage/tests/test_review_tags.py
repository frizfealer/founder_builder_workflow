"""The task limit in a clone that may lack the owner's review tags (task 176): checks.py merge-limit
and tasks.py batch count from the latest review tag, never from a clone's cut. Origin is a bare repo
in tmp_path, and each clone is made from it as a cloud session makes one: without tags, and shallow
or not."""
import subprocess

import pytest

import checks
import tasks
from conftest import BASE, SKILL, TAGS, Repo

TAG = "review/2026-11-30"


def git(path, *args):
    return subprocess.run(["git", "-C", str(path), *args], check=True, capture_output=True, text=True).stdout


@pytest.fixture
def origin(repo, tmp_path):
    """A bare origin whose working branch holds two task merges, the review tag, then three more."""
    repo.write("tasks/tags.txt", "\n".join(TAGS) + "\n")
    repo.commit("tags")
    for i in (101, 102):
        repo.merge_task(i)
    repo.git("tag", TAG)
    for i in (103, 104, 105):
        repo.merge_task(i)
    path = tmp_path / "origin.git"
    git(tmp_path, "clone", "-q", "--bare", str(repo.path), str(path))
    return path


def clone(origin, tmp_path, shallow):
    """A clone of origin that fetched branches only, as a cloud session's clone does."""
    dst = tmp_path / ("shallow" if shallow else "clone")
    depth = ["--depth", "2"] if shallow else []
    git(tmp_path, "clone", "-q", "--no-tags", *depth, f"file://{origin}", str(dst))
    assert git(dst, "tag", "--list").strip() == ""
    return Repo(dst)


def run_merge_limit(path, monkeypatch, capsys):
    monkeypatch.chdir(path)
    code = checks.main(["merge-limit", "--base", BASE])
    return code, capsys.readouterr().out


def run_batch(path, capsys):
    code = tasks.main(["--root", str(path), "--base", BASE, "batch"])
    return code, capsys.readouterr().out


@pytest.mark.parametrize("shallow", [False, True])
def test_merge_limit_refuses_to_count_when_origin_holds_review_tags_the_clone_lacks(
        origin, tmp_path, monkeypatch, capsys, shallow):
    """Should exit 2, cannot count, not 1, limit reached, and name the fetch of the review tags, in checks.py merge-limit and tasks.py batch, when the clone holds no review tag and origin holds one."""
    c = clone(origin, tmp_path, shallow)
    with pytest.raises(RuntimeError, match="holds no review tag"):
        checks.task_merges_since_review(c.path, BASE)
    code, out = run_merge_limit(c.path, monkeypatch, capsys)
    assert code == 2
    assert out.startswith("FAIL ") and checks.FETCH_REVIEW_TAGS in out
    assert checks.FETCH_REVIEW_TAGS == "git fetch origin 'refs/tags/review/*:refs/tags/review/*'"
    code, out = run_batch(c.path, capsys)
    assert code == 2
    assert out.startswith("FAIL ") and checks.FETCH_REVIEW_TAGS in out and "task 1" not in out


def test_merge_limit_counts_from_the_tag_once_the_clone_fetches_it(origin, repo, tmp_path, monkeypatch, capsys):
    """Should count, after the fetch the message names, the three task merges since the review tag, as origin's own repo counts them."""
    c = clone(origin, tmp_path, shallow=False)
    subprocess.run(checks.FETCH_REVIEW_TAGS, shell=True, cwd=c.path, check=True, capture_output=True)
    assert checks.task_merges_since_review(c.path, BASE) == (3, TAG)
    assert checks.task_merges_since_review(repo.path, BASE) == (3, TAG)
    code, out = run_merge_limit(c.path, monkeypatch, capsys)
    assert code == 0 and f"3 task merge(s) on {BASE} since {TAG}" in out
    assert tasks.merges_left(c.path, BASE) == 7


def test_shallow_clone_counts_from_the_tag_once_it_fetches_the_tags_and_the_history(
        origin, tmp_path, monkeypatch, capsys):
    """Should still exit 2 in a shallow clone whose history stops before the fetched review tag, naming git fetch --unshallow origin, and count from the tag once that has run."""
    c = clone(origin, tmp_path, shallow=True)
    subprocess.run(checks.FETCH_REVIEW_TAGS, shell=True, cwd=c.path, check=True, capture_output=True)
    assert git(c.path, "tag", "--list").split() == [TAG]
    code, out = run_merge_limit(c.path, monkeypatch, capsys)
    assert code == 2 and "git fetch --unshallow origin" in out and "shallow" in out
    code, out = run_batch(c.path, capsys)
    assert code == 2 and "git fetch --unshallow origin" in out
    subprocess.run("git fetch --unshallow origin", shell=True, cwd=c.path, check=True, capture_output=True)
    assert checks.task_merges_since_review(c.path, BASE) == (3, TAG)
    code, out = run_merge_limit(c.path, monkeypatch, capsys)
    assert code == 0 and f"since {TAG}" in out


@pytest.mark.parametrize("shallow", [False, True])
def test_merge_limit_counts_every_visible_task_merge_when_no_review_tag_exists_anywhere(
        repo, tmp_path, monkeypatch, capsys, shallow):
    """Should count every task merge the clone can see, as before, when neither the clone nor origin holds a review tag, a shallow clone included."""
    repo.write("tasks/tags.txt", "\n".join(TAGS) + "\n")
    repo.commit("tags")
    for i in (101, 102, 103):
        repo.merge_task(i)
    bare = tmp_path / "origin.git"
    git(tmp_path, "clone", "-q", "--bare", str(repo.path), str(bare))
    c = clone(bare, tmp_path, shallow)
    # Depth 2 keeps the merges of 103 and 102, and git sees no parents past the cut, so only 103's
    # is a merge there.
    assert checks.task_merges_since_review(c.path, BASE) == (1 if shallow else 3, None)
    code, out = run_merge_limit(c.path, monkeypatch, capsys)
    assert code == 0 and "with no review tag yet (all of them)" in out
    code, out = run_batch(c.path, capsys)
    assert code == 0 and out.startswith("task 1: Task 1")


def test_merge_limit_cannot_count_when_origin_cannot_be_reached(repo, tmp_path, monkeypatch, capsys):
    """Should exit 2, cannot count, naming the fetch of the review tags, when the clone holds no review tag and origin cannot be reached to tell whether it holds one."""
    repo.merge_task(101)
    repo.git("remote", "add", "origin", str(tmp_path / "gone.git"))
    code, out = run_merge_limit(repo.path, monkeypatch, capsys)
    assert code == 2 and "origin cannot be reached" in out and checks.FETCH_REVIEW_TAGS in out


@pytest.mark.parametrize("doc", ["SKILL.md", "commands/manage.md"])
def test_docs_say_the_run_fetches_the_tags_then_counts_again(doc):
    """Should have SKILL.md and commands/manage.md name both fetches the scripts name and say the run counts again after them."""
    t = " ".join((SKILL / doc).read_text().split())
    assert f"`{checks.FETCH_REVIEW_TAGS}`" in t and f"`{checks.UNSHALLOW}`" in t
    assert "counts again" in t or "count again" in t


def test_merge_limit_counts_as_before_with_no_origin(repo):
    """Should count every task merge when the repo holds no review tag and has no origin to hold one."""
    for i in (101, 102):
        repo.merge_task(i)
    assert checks.task_merges_since_review(repo.path, BASE) == (2, None)
