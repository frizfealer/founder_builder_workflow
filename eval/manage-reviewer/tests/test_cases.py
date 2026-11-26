"""Tests of cases.py: the check that every patch applies and every command tells the work apart."""
import cases as C
from conftest import PATCH, freeze, write_case


def test_check_case_holds_for_patch_that_applies(repo, tmp_path):
    """Should find no problem when the patch applies and the command exits 0 without it and 1 with it."""
    root, merge, base, commit = repo
    case = C.load(write_case(root, "001", "planted", merge, base, commit, PATCH, "grep -qx hello a.txt"))
    assert freeze(root, case, tmp_path) == 0
    assert C.check_case(root, case, tmp_path / "scratch") == []


def test_check_case_fails_patch_that_does_not_apply(repo, tmp_path):
    """Should name the patch when it does not apply to the case's commit."""
    root, merge, base, commit = repo
    bad = PATCH.replace("-hello", "-goodbye")
    case = C.load(write_case(root, "001", "planted", merge, base, commit, bad, "grep -qx hello a.txt"))
    problems = C.check_case(root, case, tmp_path / "scratch")
    assert len(problems) == 1 and "planted.patch does not apply" in problems[0]


def test_check_case_fails_command_that_does_not_tell_work_apart(repo, tmp_path):
    """Should fail a command that exits 0 with the patch as well as without it."""
    root, merge, base, commit = repo
    case = C.load(write_case(root, "001", "planted", merge, base, commit, PATCH, "test -f a.txt"))
    freeze(root, case, tmp_path)
    problems = C.check_case(root, case, tmp_path / "scratch")
    assert problems == ["001: its command exits 0 with the patch too, so it does not tell the two apart"]


def test_check_case_fails_command_that_fails_without_patch(repo, tmp_path):
    """Should fail a command that exits non-zero on the work as merged."""
    root, merge, base, commit = repo
    case = C.load(write_case(root, "001", "planted", merge, base, commit, PATCH, "grep -qx hullo a.txt"))
    freeze(root, case, tmp_path)
    problems = C.check_case(root, case, tmp_path / "scratch")
    assert any("without the patch, not 0" in p for p in problems)


def test_check_case_fails_verify_output_of_other_work(repo, tmp_path):
    """Should fail a case whose frozen verify output was made before its patch changed."""
    root, merge, base, commit = repo
    folder = write_case(root, "001", "planted", merge, base, commit, PATCH, "grep -qx hello a.txt")
    case = C.load(folder)
    freeze(root, case, tmp_path)
    (folder / "planted.patch").write_text(PATCH.replace("+hullo", "+hallo"))
    problems = C.check_case(root, C.load(folder), tmp_path / "scratch")
    assert any("made on other work" in p for p in problems)


def test_plant_gives_same_commit_each_time(repo, tmp_path):
    """Should plant the same commit id in two worktrees, so every trial reviews the same work."""
    root, merge, base, commit = repo
    case = C.load(write_case(root, "001", "planted", merge, base, commit, PATCH, None))
    heads = [C.build(root, case, tmp_path / f"wt{i}") for i in (1, 2)]
    assert heads[0] == heads[1] and heads[0] != commit


def test_defect_marks_changed_lines_and_both_sides_of_deletion():
    """Should give the planted file's numbers of added lines, and of the lines around a deletion."""
    patch = ("--- a/x.py\n+++ b/x.py\n@@ -10,3 +10,3 @@\n a\n-b\n+B\n c\n@@ -30,3 +30,2 @@\n d\n-e\n f\n"
             "--- a/gone.md\n+++ /dev/null\n@@ -1 +0,0 @@\n-x\n")
    assert C.defect(patch) == {"x.py": [(10, 11), (30, 31)], "gone.md": [(1, 10 ** 9)]}


def test_defect_reads_content_lines_that_look_like_file_headers():
    """Should read a removed `-- ` line and an added `++ ` line inside a hunk as content, not headers."""
    patch = "--- a/q.sql\n+++ b/q.sql\n@@ -5,3 +5,3 @@\n a\n--- old note\n+++ new note\n b\n"
    assert C.defect(patch) == {"q.sql": [(5, 6)]}


def test_main_check_holds_beside_another_check_of_the_same_case(repo, tmp_path, monkeypatch):
    """Should check a case while another check, or a killed one, holds a worktree of it."""
    root, merge, base, commit = repo
    case = C.load(write_case(root, "001", "planted", merge, base, commit, PATCH, "grep -qx hello a.txt"))
    freeze(root, case, tmp_path)
    C.git(root, "worktree", "add", "-q", "--detach", str(root / C.SCRATCH / "check" / "001"), commit)
    monkeypatch.chdir(root)
    assert C.main(["check"]) == 0
    assert [p.name for p in (root / C.SCRATCH / "check").iterdir()] == ["001"]


def test_done_means_lines_split_numbered_lines():
    """Should key each done_means line by its number, keeping a (n) inside a line's text."""
    assert C.done_means_lines("(1) one (see (a)). (2) two.") == {1: "one (see (a)).", 2: "two."}
