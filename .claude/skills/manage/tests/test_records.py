"""Task 74: what a later test of the reviewer needs. The commit each saved reply read, written to
tasks/reviews/read.json or tasks/advice/read.json (checks.py record-read); the read check before the
merge; a kept/ tag for a deleted branch's last commit that the working branch cannot reach; and
checks.py miss for a review reply that passed a commit an advisor reply failed."""
import json
import subprocess
import sys

import pytest

import checks
import tasks
from conftest import BASE, SKILL, TAGS
from test_deletion import cleanup, cli, retried_and_merged, run, tip  # noqa: F401 (run is a fixture)

REVIEW = "tasks/reviews/001-{}.md"
ADVICE = "tasks/advice/001-{}.md"


def built(repo, name="task/001", text="work\n"):
    """A task branch with one commit of work; the main folder stays on BASE. Returns its last commit."""
    repo.git("branch", name, BASE)
    path = repo.path / "build" / name.replace("/", "-")
    repo.git("worktree", "add", "-q", str(path), name)
    (path / "work.txt").write_text(text)
    checks.git(path, "add", "-A")
    checks.git(path, "commit", "-q", "-m", f"{name}: work")
    repo.git("worktree", "remove", str(path))
    return tip(repo, name)


def save(repo, reply, first, second="JOB: a (1)"):
    """A reply saved word for word, the way step 7 saves it, uncommitted in the main folder."""
    text = f"{first}\n{second}\n\n**Why:** the reason.\n"
    repo.write(reply, text)
    return text


def entries(repo, folder):
    return json.loads((repo.path / folder / "read.json").read_text())


# --- (1) the entry each reply gets ------------------------------------------------------------

def test_record_read_writes_entry_for_review_and_advice_reply(repo):
    """Should write the branch's last commit, as a full id, under the reply's <id>-<n> key in read.json beside a review reply and beside an advisor reply, and leave each reply as it was saved."""
    commit = built(repo)
    review = save(repo, REVIEW.format(1), "VERDICT: PASS", "")
    advice = save(repo, ADVICE.format(1), "RULING: HOLDS")
    assert cli(repo, "record-read", REVIEW.format(1), "task/001")[0] == 0
    assert cli(repo, "record-read", ADVICE.format(1), commit[:10])[0] == 0
    assert entries(repo, "tasks/reviews") == {"001-1": commit}
    assert entries(repo, "tasks/advice") == {"001-1": commit}
    assert (repo.path / REVIEW.format(1)).read_text() == review
    assert (repo.path / ADVICE.format(1)).read_text() == advice


def test_record_read_keeps_earlier_entries_and_allows_the_same_entry_again(repo):
    """Should add a later reply's entry beside the earlier ones, in reply order, and accept the same commit again for a key."""
    first = built(repo)
    later = built(repo, "task/001-2", "fixed\n")
    for n in (1, 2, 10):
        save(repo, REVIEW.format(n), "VERDICT: PASS", "")
    cli(repo, "record-read", REVIEW.format(1), first)
    cli(repo, "record-read", REVIEW.format(10), later)
    cli(repo, "record-read", REVIEW.format(2), later)
    code, out, _ = cli(repo, "record-read", REVIEW.format(1), first)
    assert code == 0, out
    assert list(entries(repo, "tasks/reviews").items()) == [("001-1", first), ("001-2", later), ("001-10", later)]


@pytest.mark.parametrize("reply, commit, said", [
    ("tasks/reviews/001-1.md", "task/001-2", "already records"),
    ("tasks/reviews/001-3.md", "task/001", "is not saved"),
    ("tasks/plans/001-1.md", "task/001", "is not tasks/reviews/<id>-<n>.md or tasks/advice/<id>-<n>.md"),
    ("tasks/reviews/001-1.md", "no-such-ref", "is not a commit"),
])
def test_record_read_exits_2_and_writes_nothing_it_cannot_record(repo, reply, commit, said):
    """Should exit 2, and leave read.json as it was, for another commit under a key that holds one, a reply not saved, a file that is not a reply, or a name that is not a commit."""
    built(repo)
    built(repo, "task/001-2", "fixed\n")
    save(repo, REVIEW.format(1), "VERDICT: PASS", "")
    repo.write("tasks/plans/001-1.md", "a plan\n")
    cli(repo, "record-read", REVIEW.format(1), "task/001")
    before = (repo.path / "tasks/reviews/read.json").read_text()
    code, out, _ = cli(repo, "record-read", reply, commit)
    assert code == 2 and said in out
    assert (repo.path / "tasks/reviews/read.json").read_text() == before


def test_merge_commits_read_json_with_the_reply(repo):
    """Should let step 7's git merge --no-commit run beside the saved replies and the read.json change, and put them in the one merge commit."""
    built(repo)
    save(repo, REVIEW.format(1), "VERDICT: PASS", "")
    cli(repo, "record-read", REVIEW.format(1), "task/001")
    repo.git("add", "-A")
    repo.git("commit", "-q", "-m", "an earlier save")
    save(repo, REVIEW.format(2), "VERDICT: PASS", "")
    cli(repo, "record-read", REVIEW.format(2), "task/001")
    repo.git("merge", "-q", "--no-ff", "--no-commit", "task/001")
    repo.commit("Merge task 1: Task 1")
    files = repo.git("diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD^1", "HEAD").split()
    assert set(files) == {"tasks/reviews/001-2.md", "tasks/reviews/read.json", "work.txt"}


# --- (2) checks.py read ----------------------------------------------------------------------

def test_read_says_the_entry_is_missing(repo):
    """Should print one line naming the highest-numbered review reply and its missing entry, and exit 0."""
    built(repo)
    save(repo, REVIEW.format(9), "VERDICT: FAIL", "")
    save(repo, REVIEW.format(10), "VERDICT: PASS", "")
    cli(repo, "record-read", REVIEW.format(9), "task/001")
    code, out, _ = cli(repo, "read", "1", "task/001")
    assert code == 0
    assert out == "task 1: tasks/reviews/001-10.md has no entry in tasks/reviews/read.json, so the commit it read is not recorded"


def test_read_names_both_commits_when_they_differ(repo):
    """Should print one line naming the commit the reply read and the branch's last commit when they differ, and exit 0."""
    first = built(repo)
    save(repo, REVIEW.format(1), "VERDICT: PASS", "")
    cli(repo, "record-read", REVIEW.format(1), first)
    path = repo.path / "build/late"
    repo.git("worktree", "add", "-q", str(path), "task/001")
    (path / "late.txt").write_text("after the review\n")
    checks.git(path, "add", "-A")
    checks.git(path, "commit", "-q", "-m", "late")
    last = tip(repo, "task/001")
    code, out, _ = cli(repo, "read", "1", "task/001")
    assert code == 0
    assert out == f"task 1: tasks/reviews/001-1.md read {first}, not task/001's last commit {last}"


def test_read_says_they_match(repo):
    """Should print one line saying the reply read the branch's last commit, and exit 0."""
    last = built(repo)
    save(repo, REVIEW.format(1), "VERDICT: PASS", "")
    cli(repo, "record-read", REVIEW.format(1), "task/001")
    code, out, _ = cli(repo, "read", "1", "task/001")
    assert (code, out) == (0, f"task 1: tasks/reviews/001-1.md read {last}, task/001's last commit")


@pytest.mark.parametrize("case", ["no branch", "no reply", "read.json not an object"])
def test_read_exits_2_when_it_cannot_run(repo, case):
    """Should exit 2 when the branch does not exist, no review reply is saved, or read.json is not an object of commits."""
    built(repo)
    if case != "no reply":
        save(repo, REVIEW.format(1), "VERDICT: PASS", "")
    if case == "read.json not an object":
        repo.write("tasks/reviews/read.json", "[1, 2]\n")
    code, out, _ = cli(repo, "read", "1", "task/009" if case == "no branch" else "task/001")
    assert code == 2 and out.startswith("FAIL")


# --- (3) a kept/ tag for a deleted branch's work ---------------------------------------------

def test_superseded_tells_which_case_holds(run):
    """Should say in its pass output that the earlier attempt's last commit is not reachable from the working branch and give the git tag command for it, and that the merged branch's is reachable and needs none."""
    retried_and_merged(run)
    first = tip(run, "task/001")
    code, out, _ = cli(run, "superseded", "task/001")
    assert code == 0
    assert f"Its last commit is not reachable from {BASE}: tag it first, git tag kept/task-001 {first}" in out
    code, out, _ = cli(run, "superseded", "task/001-2")
    assert code == 0
    assert f"Its last commit is reachable from {BASE}, so it needs no tag." in out and "git tag" not in out


def test_cleanup_tags_an_unreachable_last_commit_and_not_a_reachable_one(run):
    """Should tag the deleted earlier attempt's last commit kept/task-001, tag nothing for the merged branch, still let the hook allow each deletion, and leave the review tag count as it was."""
    retried_and_merged(run)
    run.git("tag", "review/2026-11-21", f"{BASE}^1")
    first = tip(run, "task/001")
    before = checks.task_merges_since_review(run.path, base=BASE)
    deleted, kept = cleanup(run, 1)
    assert kept == {} and set(deleted) == {"task/001", "task/001-2"}
    assert run.git("tag", "--list", "kept/*").split() == ["kept/task-001"]
    assert tip(run, "kept/task-001") == first
    assert checks.task_merges_since_review(run.path, base=BASE) == before == (1, "review/2026-11-21")


def test_superseded_says_an_existing_kept_tag_keeps_it(run):
    """Should say the last commit is already kept, and give no tag command, when its kept/ tag names that commit already (kept/task-056, made by hand)."""
    retried_and_merged(run)
    run.git("tag", "kept/task-001", "task/001")
    code, out, _ = cli(run, "superseded", "task/001")
    assert code == 0
    assert f"Its last commit is not reachable from {BASE}, and the tag kept/task-001 already keeps it." in out
    assert "git tag" not in out


# --- (4) checks.py miss ----------------------------------------------------------------------

def reviewed_and_advised(repo, review="VERDICT: PASS", advice_on="task/001"):
    """Review reply 001-1 on task/001's last commit, advisor reply 001-1 RULING: FAILS on advice_on."""
    built(repo)
    built(repo, "task/001-2", "fixed\n")
    save(repo, REVIEW.format(1), review, "")
    save(repo, ADVICE.format(1), "RULING: FAILS")
    cli(repo, "record-read", REVIEW.format(1), "task/001")
    cli(repo, "record-read", ADVICE.format(1), advice_on)


def test_miss_names_the_pair_when_the_commits_match(repo):
    """Should print the review reply that passed and the advisor reply that failed, with the commit both read."""
    reviewed_and_advised(repo)
    code, out, _ = cli(repo, "miss", "1")
    assert code == 0
    assert out == (f"task 1: tasks/reviews/001-1.md passed {tip(repo, 'task/001')}, and "
                   f"tasks/advice/001-1.md failed it")


@pytest.mark.parametrize("case", ["commits differ", "review failed", "no review", "no advice entry"])
def test_miss_prints_nothing_without_a_pair(repo, case):
    """Should print nothing when the advisor read another commit, the review did not pass, no review reply is saved, or the advisor reply has no entry."""
    reviewed_and_advised(repo, review="VERDICT: FAIL" if case == "review failed" else "VERDICT: PASS",
                         advice_on="task/001-2" if case == "commits differ" else "task/001")
    if case == "no review":
        (repo.path / REVIEW.format(1)).unlink()
    if case == "no advice entry":
        repo.write("tasks/advice/read.json", "{}\n")
    assert cli(repo, "miss", "1") == (0, "", "")


def test_miss_prints_nothing_once_a_miss_file_names_the_pair(repo):
    """Should print nothing for a pair whose review reply and advisor reply one file in tasks/misses/ already names, so a park and a later merge write one miss, not two."""
    reviewed_and_advised(repo)
    repo.write("tasks/misses/2026-11-21-001.md",
               "- Review reply: tasks/reviews/001-1.md\n- Found by: the manager, tasks/advice/001-1.md\n")
    assert cli(repo, "miss", "1") == (0, "", "")


def test_miss_names_the_pair_when_a_miss_file_names_only_the_review(repo):
    """Should still print the pair when the only miss file naming its review reply names no advisor reply of it, as a miss the owner wrote about another problem does."""
    reviewed_and_advised(repo)
    repo.write("tasks/misses/2026-11-21-001.md",
               "- Review reply: tasks/reviews/001-1.md\n- Found by: the owner, using the product\n")
    code, out, _ = cli(repo, "miss", "1")
    assert code == 0 and "tasks/reviews/001-1.md passed" in out and "tasks/advice/001-1.md failed it" in out


def test_protected_misses_are_append_only(repo):
    """Should let a task branch add a miss file and fail one that changes a miss file the working branch holds, whatever its may_edit says."""
    repo.write("tasks/misses/2026-11-20-002.md", "a miss\n")
    repo.commit("a miss")
    repo.git("switch", "-q", "-c", "task/1", BASE)
    repo.write("tasks/misses/2026-11-21-001.md", "another miss\n")
    repo.commit("add")
    assert checks.check_protected(repo.path, 1, "task/1", base=BASE) == []
    repo.write("tasks/misses/2026-11-20-002.md", "rewritten\n")
    repo.commit("change")
    assert any("append-only" in f for f in checks.check_protected(repo.path, 1, "task/1", base=BASE))


# --- read.json is not a task file -------------------------------------------------------------

def test_read_json_is_no_task_file_for_lint_protected_or_reply_checks(repo):
    """Should leave tasks.py lint, the task list, checks.py protected on a branch cut after it, and the review and advice checks unaffected by a read.json in tasks/reviews/ and tasks/advice/."""
    repo.write("tasks/tags.txt", "\n".join(TAGS) + "\n")
    commit = built(repo)
    save(repo, REVIEW.format(1), "VERDICT: PASS", "")
    cli(repo, "record-read", REVIEW.format(1), commit)
    save(repo, ADVICE.format(1), "RULING: HOLDS")
    cli(repo, "record-read", ADVICE.format(1), commit)
    repo.commit("Merge-time save")
    lint = subprocess.run([sys.executable, str(SKILL / "scripts/tasks.py"), "lint"], cwd=repo.path,
                          capture_output=True, text=True)
    assert lint.returncode == 0 and "2 task(s), 0 problem(s)" in lint.stdout
    assert set(tasks.load_all(repo.path)) == {"001.json", "002.json"}
    assert set(checks.tasks_on(repo.path, BASE)) == {1, 2}
    repo.git("switch", "-q", "-c", "task/002", BASE)
    repo.write("work-2.txt", "x\n")
    repo.commit("task 2: work")
    assert checks.check_protected(repo.path, 2, "task/002", base=BASE) == []
    assert checks.check_review(repo.path, 1) == (True, "tasks/reviews/001-1.md: VERDICT: PASS")


def test_recheck_reply_is_not_read_as_a_review(repo):
    """Should leave checks.py review, read and miss on the task's numbered review replies when a command recheck's reply is saved as tasks/reviews/<id>-recheck-<k>.md, and refuse it a read.json entry."""
    reviewed_and_advised(repo)
    save(repo, "tasks/reviews/001-recheck-1.md", "RECHECK: COMMAND", "")
    assert checks.check_review(repo.path, 1) == (True, "tasks/reviews/001-1.md: VERDICT: PASS")
    assert cli(repo, "read", "1", "task/001")[1].startswith("task 1: tasks/reviews/001-1.md read ")
    assert cli(repo, "miss", "1")[1].startswith("task 1: tasks/reviews/001-1.md passed ")
    code, out, _ = cli(repo, "record-read", "tasks/reviews/001-recheck-1.md", "task/001")
    assert code == 2 and "is not tasks/reviews/<id>-<n>.md" in out
    assert entries(repo, "tasks/reviews") == {"001-1": tip(repo, "task/001")}


def test_comment_review_reply_is_not_read_as_a_review(repo):
    """Should leave checks.py review, read and miss on the task's numbered review replies when a comment review's reply is saved as tasks/reviews/<id>-comments-<k>.md, a later one included, and refuse it a read.json entry (task 249)."""
    reviewed_and_advised(repo)
    for k in (1, 2):
        save(repo, f"tasks/reviews/001-comments-{k}.md", "COMMENTS: 3 findings", "")
    assert checks.check_review(repo.path, 1) == (True, "tasks/reviews/001-1.md: VERDICT: PASS")
    assert cli(repo, "read", "1", "task/001")[1].startswith("task 1: tasks/reviews/001-1.md read ")
    assert cli(repo, "miss", "1")[1].startswith("task 1: tasks/reviews/001-1.md passed ")
    code, out, _ = cli(repo, "record-read", "tasks/reviews/001-comments-1.md", "task/001")
    assert code == 2 and "is not tasks/reviews/<id>-<n>.md" in out
    assert entries(repo, "tasks/reviews") == {"001-1": tip(repo, "task/001")}


# --- the text ---------------------------------------------------------------------------------

def text(doc):
    return " ".join((SKILL / doc).read_text().split())


def test_manage_notes_records_and_reads_the_commit():
    """Should have the manager note the branch's last commit at each dispatch on a branch, record it with each saved reply in steps 7 and 8, run checks.py read before the merge with its line under Decided for you, and run checks.py miss."""
    t = text("commands/manage.md")
    assert "**The commit a reply read.**" in t
    assert "`checks.py record-read <reply> <read>`" in t
    for start, end in [("## 7. Merge", "## 8. Park"), ("## 8. Park", "## 9. End")]:
        part = t[t.index(start):t.index(end)]
        assert "`checks.py record-read" in part and "`checks.py miss <id>`" in part, start
    merge = t[t.index("## 7. Merge"):t.index("Then `git merge --no-ff --no-commit <branch>`")]
    assert "`checks.py read <id> <branch>`" in merge and "Decided for you" in merge
    assert "- task <id>: <checks.py read's line, as it is>" in t


def test_manage_holds_one_task_uncommitted_replies_at_a_time():
    """Should have step 7 let one task at a time hold saved replies and read.json uncommitted, with no other task's park commit meanwhile, and step 8 save replies only then."""
    t = text("commands/manage.md")
    merge = t[t.index("## 7. Merge"):t.index("Then `git merge --no-ff --no-commit <branch>`")]
    assert ("One task at a time holds saved replies uncommitted: until this task's merge commit, or "
            "its park commit, save no other task's replies and make no other task's park commit") in merge
    park = t[t.index("## 8. Park"):t.index("## 9. End")]
    assert "only while no other task holds saved replies uncommitted" in park


def test_manage_tags_before_deleting_and_reports_the_tag():
    """Should have step 7 run superseded's git tag command before git branch -D and name the tag in the deleted-branch line."""
    t = text("commands/manage.md")
    step7 = t[t.index("## 7. Merge"):t.index("**Draft the next task")]
    assert step7.index("`git tag kept/") < step7.index("`git branch -D <name>` alone in its command")
    assert "- branch <name> deleted, last commit <id>, kept as tag kept/<name with / as ->" in t


def test_records_and_misses_are_documented():
    """Should document both read.json files and tasks/misses/ in SKILL.md's Records, give the miss form in tasks/misses/README.md, and list tasks/misses/ append-only."""
    records = text("SKILL.md").split("## Records", 1)[1]
    assert "`tasks/reviews/read.json`" in records and "`tasks/advice/read.json`" in records
    assert "`tasks/misses/<date>-<id>.md`" in records
    readme = " ".join((SKILL.parents[2] / "tasks/misses/README.md").read_text().split())
    for part in ["**Task:**", "**Review reply:**", "**Commit:**", "**What was wrong:**", "**Found by:**"]:
        assert part in readme, part
    assert ("append-only", "tasks/misses/") in checks.parse_list((SKILL / "protected-paths.txt").read_text())
