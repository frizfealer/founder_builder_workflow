"""Task 158: a slicing task (adds_tasks true) cuts a build with to-tickets; its branch may add several
Proposed tasks, and the merge gives them the next free ids on the working branch."""
import hashlib
import json
import re
import subprocess
import sys

import pytest

import checks
import tasks
from conftest import BASE, SKILL, TAGS, task

REPO = SKILL.parents[2]
TO_TICKETS = REPO / ".claude/skills/to-tickets"


def text(path):
    """The file with its whitespace folded, so a sentence wrapped over lines still matches."""
    return " ".join(path.read_text().split())


def slice_task(task_id, depends_on=()):
    """A slice as to-tickets writes it by docs/agents/issue-tracker.md: Proposed, with its summary."""
    return task(task_id, status="Proposed", depends_on=[{"id": d, "soft": False} for d in depends_on]) | {
        "title": f"Slice {task_id}",
        "summary": {"what": ["One end-to-end path works."], "outcome": "It works.", "scope": "One path.",
                    "risk": "Low. A test catches it.", "cost": "One builder run."},
    }


@pytest.fixture
def sliced(repo):
    """The working branch with tasks/tags.txt, and task/001 that adds three slices, 4 and 5 each
    blocked by the one before, 5 also by task 2, which the working branch held already."""
    repo.write("tasks/tags.txt", "\n".join(TAGS) + "\n")
    repo.commit("tags")
    repo.git("switch", "-q", "-c", "task/001", BASE)
    repo.write_task(slice_task(3))
    repo.write_task(slice_task(4, [3]))
    repo.write_task(slice_task(5, [4, 2]))
    repo.commit("task 1: three slices")
    repo.git("switch", "-q", BASE)
    return repo


def set_adds_tasks(repo, value):
    """The owner's commit on the working branch: task 1's adds_tasks set to value."""
    repo.write_task(task(1) | {"adds_tasks": value})
    repo.commit("owner: task 1 adds tasks")


def protected(repo, task_id=1, branch="task/001"):
    return checks.check_protected(repo.path, task_id, branch, base=BASE)


# --- (4) checks.py protected -------------------------------------------------------------------

def test_protected_passes_three_slices_for_a_task_with_adds_tasks(sliced):
    """Should pass a branch that adds three Proposed tasks that lint, with no outside_problems, when the working branch's copy of the task has adds_tasks true."""
    set_adds_tasks(sliced, True)
    assert protected(sliced) == []


@pytest.mark.parametrize("value", [None, False])
def test_protected_fails_the_same_branch_for_a_task_without_adds_tasks(sliced, value):
    """Should fail the same three slices for a task without the field, or with it false: one Proposed task at most, and only for an earlier problem."""
    if value is not None:
        set_adds_tasks(sliced, value)
    fails = protected(sliced)
    assert fails and fails[-1].startswith("tasks/003.json, tasks/004.json, tasks/005.json: a task run adds "
                                          "at most one Proposed task")
    assert sum("outside_problems" in f for f in fails[:-1]) == 3


def test_protected_reads_adds_tasks_from_the_working_branch(sliced):
    """Should fail a branch that sets adds_tasks on its own task: the field is the owner's, read from the working branch."""
    sliced.git("switch", "-q", "task/001")
    sliced.write_task(task(1) | {"adds_tasks": True})
    sliced.commit("task 1: grant itself adds_tasks")
    fails = protected(sliced)
    assert any("it changed ['adds_tasks']" in f for f in fails)
    assert any("at most one Proposed task" in f for f in fails)


@pytest.mark.parametrize("status", ["Ready", "Backlog", "In progress"])
def test_protected_fails_a_new_task_file_not_proposed(sliced, status):
    """Should fail, for a task with adds_tasks, a new task file whose status is not Proposed."""
    set_adds_tasks(sliced, True)
    sliced.git("switch", "-q", "task/001")
    sliced.write_task(slice_task(6) | {"status": status})
    sliced.commit("task 1: a slice set Ready")
    assert protected(sliced) == ["tasks/006.json: a new task file must have status Proposed"]


@pytest.mark.parametrize("change, problem", [
    ({"tags": ["slicing"]}, "tags ['slicing'] are not in tasks/tags.txt"),
    ({"depends_on": [{"id": 9, "soft": False}]}, "depends on task 9, which does not exist"),
    ({"summary": None}, "summary must be an object"),
])
def test_protected_fails_a_slice_that_does_not_lint(sliced, change, problem):
    """Should fail, for a task with adds_tasks, a new Proposed task that tasks.py lint rejects, naming its path and the problem."""
    set_adds_tasks(sliced, True)
    sliced.git("switch", "-q", "task/001")
    sliced.write_task(slice_task(6) | change)
    sliced.commit("task 1: a slice that does not lint")
    fails = protected(sliced)
    assert len(fails) == 1 and fails[0].startswith("tasks/006.json: ") and problem in fails[0]


# --- (5) the merge step gives the new task files the next free ids ------------------------------

def gain_task_3(repo):
    """Meanwhile the working branch gains a task 3 of its own, from another merge."""
    repo.write_task(task(3, status="Proposed") | {"title": "Another branch's task"})
    repo.commit("Merge task 2: another branch's Proposed task")


def lint_passes(path):
    r = subprocess.run([sys.executable, str(SKILL / "scripts/tasks.py"), "lint", "--root", str(path)],
                       capture_output=True, text=True)
    return r.returncode == 0, r.stdout + r.stderr


def on_disk(repo, task_id):
    return json.loads((repo.path / f"tasks/{task_id:03d}.json").read_text())


def test_merge_step_gives_the_slices_the_next_free_ids(sliced, monkeypatch, capsys):
    """Should, in step 7's open merge, move the three slices to ids 4, 5 and 6 when the working branch gained a task 3 meanwhile, rewrite the depends_on among them and keep the one on task 2, give tasks/003.json back the working branch's file, and leave tasks.py lint passing after the merge commit."""
    set_adds_tasks(sliced, True)
    gain_task_3(sliced)
    r = subprocess.run(["git", "-C", str(sliced.path), "merge", "--no-ff", "--no-commit", "task/001"],
                       capture_output=True, text=True)
    assert r.returncode != 0 and "tasks/003.json" in r.stdout  # the clash git cannot settle alone
    monkeypatch.chdir(sliced.path)
    assert checks.main(["new-tasks", "task/001", "--base", BASE]) == 0
    assert capsys.readouterr().out.split("\n")[:3] == [
        "tasks/003.json -> tasks/004.json", "tasks/004.json -> tasks/005.json", "tasks/005.json -> tasks/006.json"]
    # Safe to rerun in the same merge: the same moves, the same files.
    assert checks.check_new_tasks(sliced.path, "task/001", base=BASE)[0] == 0
    sliced.git("commit", "-q", "-m", "Merge task 1: Task 1")

    assert on_disk(sliced, 3)["title"] == "Another branch's task"
    assert [(t["id"], t["title"], t["depends_on"]) for t in map(lambda i: on_disk(sliced, i), [4, 5, 6])] == [
        (4, "Slice 3", []),
        (5, "Slice 4", [{"id": 4, "soft": False}]),
        (6, "Slice 5", [{"id": 5, "soft": False}, {"id": 2, "soft": False}]),
    ]
    assert not (sliced.path / "tasks/007.json").exists()
    assert sliced.git("status", "--porcelain") == ""
    ok, out = lint_passes(sliced.path)
    assert ok, out


def test_merge_step_reruns_when_a_gap_in_the_ids_frees_a_path(repo):
    """Should, rerun in the same merge, end as the first run did when the branch's ids have a gap: slices 4 and 7 over a working branch whose highest id is 3 move to 4 and 5, and the second run finds tasks/007.json already removed."""
    repo.write("tasks/tags.txt", "\n".join(TAGS) + "\n")
    repo.write_task(task(1) | {"adds_tasks": True})
    repo.write_task(task(3, status="Proposed"))
    repo.commit("tags, task 1 adds tasks, task 3")
    repo.git("switch", "-q", "-c", "task/001", BASE)
    repo.write_task(slice_task(4))
    repo.write_task(slice_task(7, [4]))
    repo.commit("task 1: two slices with a gap in their ids")
    repo.git("switch", "-q", BASE)
    repo.git("merge", "-q", "--no-ff", "--no-commit", "task/001")

    assert checks.check_new_tasks(repo.path, "task/001", base=BASE) == (0, "tasks/007.json -> tasks/005.json")
    assert checks.check_new_tasks(repo.path, "task/001", base=BASE) == (0, "tasks/007.json -> tasks/005.json")
    repo.git("commit", "-q", "-m", "Merge task 1: Task 1")
    assert not (repo.path / "tasks/007.json").exists()
    assert on_disk(repo, 5)["depends_on"] == [{"id": 4, "soft": False}]
    assert repo.git("status", "--porcelain") == ""
    ok, out = lint_passes(repo.path)
    assert ok, out


def test_merge_step_keeps_the_ids_when_nothing_took_them(sliced, monkeypatch, capsys):
    """Should leave the slices as the branch wrote them when the working branch gained no task meanwhile."""
    set_adds_tasks(sliced, True)
    sliced.git("merge", "-q", "--no-ff", "--no-commit", "task/001")
    monkeypatch.chdir(sliced.path)
    assert checks.main(["new-tasks", "task/001", "--base", BASE]) == 0
    assert "keep their ids" in capsys.readouterr().out
    assert [on_disk(sliced, i)["title"] for i in [3, 4, 5]] == ["Slice 3", "Slice 4", "Slice 5"]


def test_new_tasks_refuses_without_an_open_merge_of_the_branch(sliced):
    """Should exit 2 and change nothing when no merge of the branch is open."""
    code, msg = checks.check_new_tasks(sliced.path, "task/001", base=BASE)
    assert code == 2 and "no merge of task/001 is open" in msg
    assert sliced.git("status", "--porcelain") == ""


def test_new_tasks_exits_1_on_a_conflict_left_in_another_file(sliced):
    """Should exit 1 naming the file when the merge still conflicts outside the task files it moves."""
    sliced.write("shared.txt", "working branch\n")
    sliced.commit("shared on the working branch")
    sliced.git("switch", "-q", "task/001")
    sliced.write("shared.txt", "task branch\n")
    sliced.commit("task 1: shared")
    sliced.git("switch", "-q", BASE)
    gain_task_3(sliced)
    subprocess.run(["git", "-C", str(sliced.path), "merge", "--no-ff", "--no-commit", "task/001"],
                   capture_output=True)
    code, msg = checks.check_new_tasks(sliced.path, "task/001", base=BASE)
    assert code == 1 and msg.splitlines()[-1] == "FAIL the merge still conflicts in shared.txt"
    sliced.git("merge", "--abort")


def test_try_merge_settles_the_clash_of_ids_and_leaves_the_worktree_clean(sliced):
    """Should, in the task's worktree, merge the working branch that gained a task 3, give the slices their new ids so lint passes there, and undo it all."""
    sliced.write(".gitignore", "build/\n")
    sliced.commit("ignore build/")
    set_adds_tasks(sliced, True)
    assert checks.run_start(sliced.path, base=BASE)[0]
    tree = sliced.path / checks.WORKTREES / "task-001"
    sliced.git("worktree", "add", "-q", str(tree), "task/001")
    gain_task_3(sliced)
    sliced.change_work()
    lint = f"{sys.executable} {SKILL / 'scripts/tasks.py'} lint"
    seen = "grep -q 'Another branch' tasks/003.json && grep -q '\"Slice 5\"' tasks/006.json"
    code, msg = checks.check_try_merge(sliced.path, 1, tree, [lint, seen], base=BASE)
    assert code == 0 and "(2 command(s))" in msg, msg
    assert checks.git(tree, "status", "--porcelain", "--untracked-files=all").stdout == ""
    assert not (tree / "tasks/006.json").exists()


# --- (6) tasks.py lint and task-fields.md ---------------------------------------------------------

@pytest.mark.parametrize("value", [True, False])
def test_lint_accepts_adds_tasks_true_or_false(value):
    """Should accept adds_tasks true or false."""
    assert tasks.lint_task("001.json", task(1) | {"adds_tasks": value}, TAGS) == []


@pytest.mark.parametrize("value", ["true", 1, 0, None, [], {}])
def test_lint_rejects_adds_tasks_that_is_not_true_or_false(value):
    """Should reject any adds_tasks that is not true or false."""
    assert tasks.lint_task("001.json", task(1) | {"adds_tasks": value}, TAGS) == [
        "001.json: adds_tasks must be true or false"]


def test_adds_tasks_is_an_owner_field():
    """Should list adds_tasks among the owner's fields in tasks.py, task-fields.md, SKILL.md rule 1 and the builder's list of fields it never edits."""
    assert "adds_tasks" in tasks.OWNER_FIELDS and "adds_tasks" in tasks.OPTIONAL
    row = next(line for line in (SKILL / "references/task-fields.md").read_text().splitlines()
               if line.startswith("| `adds_tasks` |"))
    assert row.rstrip().endswith("| Owner; manager may draft |")
    assert "`tasks.py lint` rejects a value that is not `true` or `false`" in row
    assert "`adds_tasks`, `runs_as`, `priority`, `depends_on` and `tags` are his" in text(SKILL / "SKILL.md")
    assert "`may_delete`, `adds_tasks`, `runs_as`, `priority`, `depends_on`, `tags`)" in text(SKILL / "agents/builder.md")


# --- (1) the to-tickets copy ----------------------------------------------------------------------

SOURCE_COMMIT = "49dd158d1076134a641b33efb035946536778336"
# The git blob ids of the files at that commit of github.com/mattpocock/skills: `git ls-tree -r
# 49dd158 skills/engineering/to-tickets LICENSE` there.
SOURCE_BLOBS = {"SKILL.md": "9b77a01db9460c99c22d03c910c349f890f12c0e",
                "agents/openai.yaml": "24605a5db64e4fc750b999aa94aea126bee814ee",
                "LICENSE": "f1dd2c09108dde1a5f56097cee8461b3ea834499"}
FRONTMATTER_LINE = "disable-model-invocation: true\n"
STEP_4_LINE = "Iterate until the user approves the breakdown.\n"


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def test_to_tickets_is_the_source_with_two_edits():
    """Should hold SKILL.md, agents/openai.yaml, LICENSE and SOURCE; SKILL.md with the frontmatter line put back and its one new step-4 line replaced by the source's is the source's file byte for byte, and the other two are the source's unchanged."""
    assert sorted(p.relative_to(TO_TICKETS).as_posix() for p in TO_TICKETS.rglob("*") if p.is_file()) == [
        "LICENSE", "SKILL.md", "SOURCE", "agents/openai.yaml"]
    lines = (TO_TICKETS / "SKILL.md").read_text().splitlines(keepends=True)
    assert FRONTMATTER_LINE not in lines and STEP_4_LINE not in lines
    head_end = lines.index("---\n", 1)
    step_4, step_5 = lines.index("### 4. Quiz the user\n"), lines.index("### 5. Publish the tickets to the configured tracker\n")
    new = [i for i in range(step_4, step_5) if "without waiting" in lines[i]]
    assert len(new) == 1
    lines[new[0]] = STEP_4_LINE
    lines.insert(head_end, FRONTMATTER_LINE)
    assert blob_id("".join(lines).encode()) == SOURCE_BLOBS["SKILL.md"]
    for name in ["agents/openai.yaml", "LICENSE"]:
        assert blob_id((TO_TICKETS / name).read_bytes()) == SOURCE_BLOBS[name], name


def test_to_tickets_source_names_the_commit_and_the_two_edits():
    """Should name the source, the commit writing-for-agents/SOURCE records, the licence and both edits."""
    source = text(TO_TICKETS / "SOURCE")
    assert "https://github.com/mattpocock/skills, folder skills/engineering/to-tickets/" in source
    assert SOURCE_COMMIT in source and SOURCE_COMMIT in text(REPO / ".claude/skills/writing-for-agents/SOURCE")
    assert '1. The frontmatter line "disable-model-invocation: true" is removed' in source
    assert '2. In step 4, the line "Iterate until the user approves the breakdown." is replaced' in source
    assert "Licence: MIT" in source


def test_to_tickets_step_4_publishes_without_waiting():
    """Should say, in step 4, that the breakdown is published as Proposed tasks without waiting and its questions go into the report, as the tracker note says."""
    skill = text(TO_TICKETS / "SKILL.md")
    step_4 = skill[skill.index("### 4. Quiz the user"):skill.index("### 5. Publish")]
    assert ("publish the breakdown in step 5 without waiting for an answer: as Proposed tasks, with the "
            "breakdown and these questions in your report, as `docs/agents/issue-tracker.md` says.") in step_4
    assert "disable-model-invocation" not in skill


# --- (2) the builder starts it --------------------------------------------------------------------

def test_builder_says_when_it_starts_to_tickets_and_with_which_paths():
    """Should have the builder start to-tickets when the task's notes say to cut a build into slices, with the spec's, the architecture notes' and the tracker note's paths, and report its slices."""
    b = text(SKILL / "agents/builder.md")
    assert ("When the task's `notes` say to cut a build into slices, invoke the skill `to-tickets` with the "
            "Skill tool, and give it the paths of the spec and of the architecture notes the notes name, and "
            "`docs/agents/issue-tracker.md`: it reads only what it is given.") in b
    assert "the task's `adds_tasks` is true, so `checks.py protected` lets the branch add several" in b
    assert "- **Slices:** when you ran to-tickets" in b
    assert "to-tickets" in checks.agent_skills(REPO)


# --- (3) the tracker note's slicing rules ----------------------------------------------------------

def test_tracker_note_holds_the_eight_slicing_rules():
    """Should hold the eight slicing rules (five from task 158's notes, two from the owner, 2026-12-12, one from the owner, 2026-12-14), each with the fact it rests on."""
    note = text(REPO / "docs/agents/issue-tracker.md")
    rules = note[note.index("## Slicing rules"):note.index("## Triage labels")]
    assert re.findall(r"(\d)\. \*\*", rules) == ["1", "2", "3", "4", "5", "6", "7", "8"]
    for fact in [
        "No slice of test plumbing alone.", "fold that work into the first slice that needs it",
        "a cap of 5 US dollars of Claude API calls", '`outside_needs` is `["claude-api"]`',
        "3 passes in 3 runs with the real agent",
        "Two slices that change the same file are ordered.", "as a hard dependency",
        "task 132 waits on 140 and task 148 on 149",
        "lists every slice whose scenarios need judge cases the owner has not approved yet, so he approves them in one batch",
        "A spec change is a spec finding, not a slice.", "write no slice that changes the spec",
        "A question to the owner says where it looked.", "A set of slices ends live.",
        "A slice that adds a check may fix what the check finds.", "never which files must not change",
        "the product code and the step code stay separate tickets",
    ]:
        assert fact in rules, fact


# --- (c) the run report ---------------------------------------------------------------------------

def test_run_report_shows_every_slice_by_its_summary_and_step_7_runs_new_tasks():
    """Should have step 9 show every slice under Needs you by its summary, under its new id, and step 7 run checks.py new-tasks in the open merge."""
    m = text(SKILL / "commands/manage.md")
    assert ("The slices a task whose `adds_tasks` is true added are each shown so, every one of them, under "
            "the ids `checks.py new-tasks` gave them, blockers first;") in m
    merge = m[m.index("## 7. Merge"):m.index("## 8. Park")]
    assert "Once the merge is open, even when `git merge` stopped on a conflict, run `checks.py new-tasks <branch>`" in merge
    assert merge.index("Then `git merge --no-ff --no-commit <branch>`") < merge.index("run `checks.py new-tasks")
