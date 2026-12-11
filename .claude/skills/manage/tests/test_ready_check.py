"""Task 229, part A: the Ready check in tasks.py lint refuses a Ready task a builder started by the
manager cannot do. Its rules are fixed by the past cases, each task file as it stood in the commit
that set it Ready, read from this repo's git history, and must pass the tasks built without trouble."""
import json
import subprocess

import pytest

import tasks
from conftest import SKILL, TAGS, task

REPO = SKILL.parents[2]

# The commit that first set each past case Ready, from `git log -- tasks/<id>.json`.
SET_READY = {220: "59286f6", 189: "bb0be70"}
# The 50 Done tasks with the highest ids, bar 189, 217 and 220, on 2026-12-10, when task 229 was built.
# Pinned, so a task finished later that was set Ready with a lint failure does not break this test.
BUILT_WITHOUT_TROUBLE = [223, 219, 215, 212, 211, 210, 209, 208, 203, 202, 201, 200, 199, 198, 197, 196, 195,
                         194, 193, 192, 191, 190, 188, 187, 186, 185, 183, 182, 181, 180, 179, 177, 176, 175,
                         173, 171, 166, 164, 163, 162, 161, 160, 159, 158, 157, 156, 155, 154, 153, 152]
# Task 163 was the owner's own architecture pass: it went from Backlog to Done and was never Ready.
NEVER_READY = {163}


def git(*args, stdin=None):
    return subprocess.run(["git", "-C", str(REPO), *args], input=stdin, capture_output=True, text=True,
                          check=True).stdout


def task_file_at(commit, task_id):
    return git("show", f"{commit}:tasks/{task_id:03d}.json")


def versions_set_ready(task_id):
    """[(commit, task)] for each commit of this repo in which tasks/<id>.json turned Ready, oldest first."""
    path = f"tasks/{task_id:03d}.json"
    commits = git("log", "--format=%H", "--reverse", "--", path).split()
    found, before = [], None
    for c in commits:
        t = json.loads(task_file_at(c, task_id))
        if t["status"] == "Ready" and before != "Ready":
            found.append((c[:7], t))
        before = t["status"]
    return found


def lint_as_it_stood(tmp_path, capsys, task_id):
    """tasks.py lint's exit code and output on a tasks folder holding the one task file as it stood when
    first set Ready, with this repo's tags."""
    (tmp_path / "tasks").mkdir()
    (tmp_path / "tasks/tags.txt").write_text((REPO / "tasks/tags.txt").read_text())
    (tmp_path / f"tasks/{task_id:03d}.json").write_text(task_file_at(SET_READY[task_id], task_id))
    code = tasks.main(["--root", str(tmp_path), "lint"])
    return code, capsys.readouterr().out


def test_lint_fails_task_220_as_set_ready_for_its_mcp_server(tmp_path, capsys):
    """Should fail tasks/220.json of commit 59286f6, whose done_means had a builder deploy through Render's MCP server, saying to move that step to the owner's session."""
    code, out = lint_as_it_stood(tmp_path, capsys, 220)
    assert code == 1
    assert ("FAIL 220.json: a Ready task a builder cannot do: its done_means needs an MCP server, and a builder "
            "started by the manager has none (agents/builder.md; task 220): do that step in a session of the "
            "owner's first, and keep in done_means only what a builder can then check") in out


def test_lint_fails_task_189_as_first_set_ready_for_its_missing_adds_tasks(tmp_path, capsys):
    """Should fail tasks/189.json of the commit that first set it Ready, a slicing task with no adds_tasks, saying to set adds_tasks."""
    code, out = lint_as_it_stood(tmp_path, capsys, 189)
    assert code == 1
    assert ("FAIL 189.json: a Ready task a builder cannot do: its title, item or notes have a builder run "
            "to-tickets, which adds several Proposed tasks, and adds_tasks is not true, so checks.py protected "
            "would refuse the branch (task 189): set adds_tasks to true, or have the builder add one task") in out


def test_the_past_cases_pass_once_fixed():
    """Should pass task 189 as the owner set it Ready again with adds_tasks, and task 220 as he set it Ready again after deploying it himself."""
    assert tasks.ready_problems(json.loads(task_file_at("0636338", 189))) == []
    assert tasks.ready_problems(json.loads(task_file_at("7df23f0", 220))) == []


@pytest.mark.parametrize("task_id", BUILT_WITHOUT_TROUBLE)
def test_ready_check_passes_each_task_built_without_trouble_as_set_ready(task_id):
    """Should pass each of the 50 Done tasks bar the three cases, in every version that set it Ready."""
    found = versions_set_ready(task_id)
    assert bool(found) != (task_id in NEVER_READY), f"task {task_id}: versions set Ready {[c for c, _ in found]}"
    for commit, t in found:
        assert tasks.ready_problems(t) == [], f"task {task_id} at {commit}"


def test_ready_check_runs_on_ready_tasks_only():
    """Should leave a task that is not Ready to the check of the moment it is set Ready."""
    mcp = {"done_means": "The service exists, made through Render's MCP server."}
    assert any("MCP server" in e for e in tasks.lint_task("001.json", task(1) | mcp, TAGS))
    for status in ["Proposed", "Backlog", "In progress", "Done"]:
        t = task(1, status=status) | mcp | ({"finished": "2026-12-10"} if status == "Done" else {})
        assert tasks.lint_task("001.json", t, TAGS) == [], status


def test_ready_check_leaves_a_task_the_owner_runs():
    """Should pass a task that runs as you, done in the owner's own session where his MCP servers are."""
    t = task(1) | {"runs_as": "you", "done_means": "The service exists, made through Render's MCP server.",
                   "item": "A builder runs to-tickets on the notes."}
    assert tasks.ready_problems(t) == []


def test_mcp_in_the_notes_alone_passes():
    """Should pass a task whose notes name an MCP server only to say the builder has none."""
    assert tasks.ready_problems(task(1) | {"notes": "Everything is files and git; no MCP server, no money."}) == []


def test_done_means_that_forbids_an_mcp_server_passes():
    """Should pass task 226's line (4), the line DECISIONS.md asks a drafter to write, which forbids an MCP server."""
    line = ("(4) No slice has a builder use an MCP server, spend money, create an account or deploy; every step "
            "only the owner can do is named in its slice as his.")
    assert tasks.ready_problems(task(1) | {"done_means": line}) == []


@pytest.mark.parametrize("done_means", [
    "The builder printed no key, and the service exists, made through Render's MCP server.",
    "(1) No key is printed. (2) The service is made through Render's MCP server.",
    "The builder uses no key; it deploys with the MCP server.",
])
def test_a_negation_in_another_clause_does_not_pass_an_mcp_server(done_means):
    """Should fail a done_means whose MCP server is needed, though a negation stands elsewhere in it."""
    assert any("needs an MCP server" in p for p in tasks.ready_problems(task(1) | {"done_means": done_means}))


@pytest.mark.parametrize("field", ["title", "item", "notes"])
def test_a_builder_running_to_tickets_needs_adds_tasks(field):
    """Should fail a task whose title, item or notes have a builder run to-tickets, until adds_tasks is true."""
    t = task(1) | {field: "A builder runs to-tickets on the architecture notes."}
    assert any("set adds_tasks to true" in p for p in tasks.ready_problems(t))
    assert tasks.ready_problems(t | {"adds_tasks": True}) == []


def test_task_fields_describes_the_ready_check():
    """Should say in references/task-fields.md that lint checks every Ready task not run as you, its two rules with their cases, and where they are replayed."""
    t = " ".join((SKILL / "references/task-fields.md").read_text().split())
    for part in ["**The Ready check.** `tasks.py lint` also checks every Ready task that does not run as `you` "
                 "against what a builder started by the manager can do (`agents/builder.md`)",
                 "It fails a task whose `done_means` names an MCP server, since a builder has none (task 220), and "
                 "one whose title, item or notes have a builder run or start to-tickets while `adds_tasks` is not "
                 "true", "each message says what to change in the task",
                 "`tests/test_ready_check.py` replays both on the task files as they stood when set Ready"]:
        assert part in t, part


def test_naming_to_tickets_without_a_builder_running_it_passes():
    """Should pass task 158's kind of text, which builds the means for a builder to start to-tickets without running it."""
    t = task(1) | {"title": "Manager: a builder can cut a build into slices with to-tickets",
                   "notes": "(d) builder.md says when to start to-tickets; slices were cut by task 189 with to-tickets."}
    assert tasks.ready_problems(t) == []
