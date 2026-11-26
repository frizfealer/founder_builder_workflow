"""Task 115: a kept iterate result is checked for staleness before any work on it, and a task that
would make an open iterate result stale waits. The planner cases run pick_batch on task files and
the branches of a throwaway repo; the check-first cases run checks.py stale on a kept branch and
read the step that runs it."""
import pytest

import checks
import tasks
from conftest import BASE, SKILL, TAGS, task

SKILLS = ["agent-spec", "agent-spec-to-pytest-bdd", "manage"]


def as_files(*ts):
    return {f"{t['id']:03d}.json": t for t in ts}


def iterate(task_id, skill, status="Ready"):
    t = task(task_id, status=status) | {"runs_as": "iterate", "title": f"{skill}: one change"}
    if status == "Needs you":
        t["needs_you"] = {"question": "checks.py stale failed. Run it again?", "recommendation": "yes",
                          "leaves_open": "nothing", "if_vetoed": "It stays parked."}
    if status == "Done":
        t["finished"] = "2026-11-25"
    return t


def batch(*ts, kept=None, n=3):
    taken, why = tasks.pick_batch(as_files(*ts), n, SKILLS, 10, kept or {})
    return [t["id"] for t in taken], why


def kept_branch(repo, name):
    """A result branch cut from BASE with one commit the working branch has not merged."""
    repo.git("switch", "-q", "-c", name, BASE)
    repo.write(f"results-{name.replace('/', '-')}.txt", "trial\n")
    repo.commit(f"{name}: trial")
    repo.git("switch", "-q", BASE)


# --- (2) the planner --------------------------------------------------------------------------

@pytest.mark.parametrize("path", [".claude/skills/agent-spec/", ".claude/skills/agent-spec/examples/cafe.md",
                                  "eval/agent-spec/", ".claude/skills/"])
def test_batch_leaves_out_a_task_on_the_skill_while_its_iterate_task_is_ready(path):
    """Should leave out a build task whose may_edit names a path under the skill's folder or its eval folder while an iterate task on that skill is Ready, take the iterate task, and name both tasks with the reason."""
    ids, why = batch(task(1, may_edit=[path], priority="high"), iterate(2, "agent-spec"))
    assert ids == [2]
    assert "task 1: waits on iterate task 2 on agent-spec, which is Ready" in why
    assert "its merge would make that result stale" in why


def test_batch_leaves_out_a_task_while_its_iterate_task_is_in_progress():
    """Should leave out a task on the skill while an iterate task on it is In progress, as from a run that ended before it merged or parked."""
    ids, why = batch(task(1, may_edit=["eval/agent-spec/"]), iterate(2, "agent-spec", status="In progress"))
    assert ids == []
    assert "task 1: waits on iterate task 2 on agent-spec, which is In progress" in why


def test_batch_leaves_out_a_task_while_its_iterate_task_is_parked_with_a_kept_branch():
    """Should leave out a task on the skill while an iterate task on it is Needs you with a result branch the working branch has not merged, as task 110 waited on task 106, and name the branch."""
    kept = {"agent-spec": ["iterate/agent-spec/it6"]}
    ids, why = batch(task(110, may_edit=[".claude/skills/agent-spec/"]), iterate(106, "agent-spec", "Needs you"),
                     kept=kept)
    assert ids == []
    assert ("task 110: waits on iterate task 106 on agent-spec, which is Needs you with its result branch "
            "iterate/agent-spec/it6 kept") in why


@pytest.mark.parametrize("status, kept", [("Done", {"agent-spec": ["iterate/agent-spec/it6"]}),
                                          ("Needs you", {}),
                                          ("Needs you", {"manage": ["iterate/manage/it1"]})])
def test_batch_takes_the_task_when_the_iterate_task_is_done_or_has_no_kept_branch(status, kept):
    """Should take a task on the skill when the iterate task on it is Done, or Needs you with no kept branch of that skill."""
    ids, why = batch(task(1, may_edit=[".claude/skills/agent-spec/"]), iterate(2, "agent-spec", status), kept=kept)
    assert ids == [1], why
    assert "waits on iterate task" not in why


def test_batch_takes_a_task_on_another_skill():
    """Should take a task whose may_edit names another skill's folder, a sibling whose name starts the same included, beside the iterate task."""
    ids, why = batch(task(1, may_edit=[".claude/skills/agent-spec-to-pytest-bdd/", "eval/manage/"]),
                     iterate(2, "agent-spec"))
    assert ids == [1, 2], why


def test_batch_never_holds_back_an_iterate_task_and_leaves_a_hard_dependency_to_order_them():
    """Should never leave out an iterate task under this rule, and not apply it to two tasks a hard dependency already orders, so a task the iterate task waits on is taken."""
    first = task(1, may_edit=[".claude/skills/agent-spec/"])
    later = iterate(2, "agent-spec") | {"depends_on": [{"id": 1, "soft": False}]}
    ids, why = batch(first, later)
    assert ids == [1], why
    assert "waits on iterate task" not in why
    ids, _ = batch(iterate(1, "agent-spec", "Needs you"), iterate(2, "agent-spec") | {"may_edit": [".claude/skills/agent-spec/"]},
                   kept={"agent-spec": ["iterate/agent-spec/it1"]})
    assert ids == [2]


def test_batch_leaves_a_chain_of_hard_dependencies_to_order_them():
    """Should take a task on the skill that the iterate task waits on through a chain of hard dependencies, so the chain does not leave every task blocked."""
    deepest = task(1, may_edit=[".claude/skills/agent-spec/"])
    middle = task(2, may_edit=["docs/"], depends_on=[{"id": 1, "soft": False}])
    later = iterate(3, "agent-spec") | {"depends_on": [{"id": 2, "soft": False}]}
    ids, why = batch(deepest, middle, later)
    assert ids == [1], why
    assert "waits on iterate task" not in why


def test_batch_counts_an_iterate_task_naming_no_skill_as_on_every_skill():
    """Should hold a task on any skill's folder while an iterate task that names no skill is Ready, as the side-by-side rule counts it."""
    unnamed = task(2) | {"runs_as": "iterate", "title": "One change", "item": ""}
    ids, why = batch(task(1, may_edit=[".claude/skills/manage/"]), unnamed)
    assert ids == [2]
    assert "task 1: waits on iterate task 2 on every skill, as far as the script can tell" in why


def test_kept_branches_lists_iterate_branches_the_working_branch_has_not_merged(repo):
    """Should list each iterate/<skill>/<set> branch by its skill, leaving out one the working branch has merged and every other branch."""
    kept_branch(repo, "iterate/agent-spec/it6")
    kept_branch(repo, "iterate/agent-spec/it5")
    kept_branch(repo, "iterate/manage/it1")
    repo.git("merge", "-q", "--no-ff", "-m", "merge it1", "iterate/manage/it1")
    kept_branch(repo, "task/007")
    assert tasks.kept_branches(repo.path, BASE) == {"agent-spec": ["iterate/agent-spec/it5", "iterate/agent-spec/it6"]}


def test_batch_cli_leaves_out_the_task_while_the_iterate_task_is_parked_with_its_branch(repo, capsys):
    """Should, from the command line, leave out the task on the skill while its iterate task is Needs you with a kept branch, and take it once that branch is merged."""
    repo.write("tasks/tags.txt", "\n".join(TAGS) + "\n")
    repo.write_task(task(2, may_edit=[".claude/skills/agent-spec/"]))
    repo.write_task(iterate(1, "agent-spec", "Needs you"))
    repo.write(".claude/skills/agent-spec/SKILL.md", "# agent-spec\n")
    repo.commit("an iterate task parked, a task on its skill Ready")
    kept_branch(repo, "iterate/agent-spec/it1")
    assert tasks.main(["--root", str(repo.path), "--base", BASE, "batch"]) == 1
    out = capsys.readouterr().out
    assert out.startswith("no task to take: ")
    assert "task 2: waits on iterate task 1 on agent-spec, which is Needs you with its result branch" in out
    repo.git("merge", "-q", "--no-ff", "-m", "merge it1", "iterate/agent-spec/it1")
    assert tasks.main(["--root", str(repo.path), "--base", BASE, "batch"]) == 0
    assert capsys.readouterr().out.startswith("task 2: Task 2\n")


# --- (1) the check first ------------------------------------------------------------------------

def test_stale_check_on_a_kept_branch_fails_naming_the_changed_files_and_passes_on_a_fresh_one(repo):
    """Should fail checks.py stale on a kept iterate branch once the working branch changed the skill's folder after it was cut, naming each changed file, and pass on a branch cut after that change."""
    kept_branch(repo, "iterate/agent-spec/it6")
    assert checks.check_stale(repo.path, "agent-spec", "iterate/agent-spec/it6", base=BASE)[0]
    repo.write(".claude/skills/agent-spec/examples/cafe.md", "changed\n")
    repo.write("eval/agent-spec/inputs.md", "changed\n")
    repo.commit("task 110's merge")
    ok, msg = checks.check_stale(repo.path, "agent-spec", "iterate/agent-spec/it6", base=BASE)
    assert not ok
    assert ".claude/skills/agent-spec/examples/cafe.md" in msg and "eval/agent-spec/inputs.md" in msg
    kept_branch(repo, "iterate/agent-spec/it7")
    assert checks.check_stale(repo.path, "agent-spec", "iterate/agent-spec/it7", base=BASE)[0]


def text(doc):
    return " ".join((SKILL / doc).read_text().split())


def test_step_4_runs_the_stale_check_first_on_a_kept_iterate_branch():
    """Should have step 4 run checks.py stale on an iterate task's kept branch before any trial, edit, review or advisor call, park as failed naming the changed files when it fails, and go on when it passes, with step 7's check as it was."""
    t = text("commands/manage.md")
    work = t[t.index("## 4. Work"):t.index("**The commands first.**")]
    iterate_part = work[work.index("- **iterate:**"):]
    first = iterate_part.index("`checks.py stale <skill> <kept branch>`")
    assert first < iterate_part.index("follow `.claude/commands/iterate.md`")
    assert "before any trial, edit, review or advisor call" in iterate_part
    assert ("park (reason `failed`) at once with its output as the cause: it names each file the working "
            "branch changed in the skill's folder or its eval folder since that branch was cut") in iterate_part
    assert "When it passes, go on" in iterate_part
    merge = t[t.index("## 7. Merge"):t.index("## 8. Park")]
    assert ("For an iterate task, `checks.py stale <skill> <branch>`; if it fails, park (reason `failed`) "
            "with its output: the result was measured on an older version of the skill.") in merge


# --- (4) SKILL.md says each rule in one sentence -------------------------------------------------

PLANNER_RULE = ("A task whose `may_edit` names a path in a skill's folder or its eval folder waits while an "
                "iterate task on that skill is Ready, In progress, or Needs you with its result branch kept, "
                "since its merge would make that result stale; a chain of hard dependencies between the two "
                "orders them instead, and the iterate task itself never waits for this.")
CHECK_FIRST_RULE = ("An iterate task with a result branch an earlier run kept runs `checks.py stale` on that "
                    "branch before any other work on it, and parks at once when it fails.")


@pytest.mark.parametrize("rule", [PLANNER_RULE, CHECK_FIRST_RULE])
def test_skill_says_each_rule_once_in_rule_8(rule):
    """Should state the planner's rule and the check-first rule in one sentence each, once, in rule 8 of SKILL.md."""
    skill = text("SKILL.md")
    rule_8 = skill[skill.index("8. Tasks run side by side"):skill.index("## What needs the owner")]
    assert rule in rule_8
    assert skill.count(rule) == 1
