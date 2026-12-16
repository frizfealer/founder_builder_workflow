"""Task 157: a skill folder and a product folder (a folder under examples/ that holds a verify.txt)
list in a reads.txt the paths outside themselves their checks read, and checks.py verify runs a
folder's verify.txt when the branch changes that folder or a listed path; an eval folder's
reads.txt, relative to its skill's folder, does the same."""
import re

import pytest

import checks
from conftest import BASE, SKILL, task
from test_verify import branch, verify

ROOT = SKILL.parents[2]
SPEC = ".claude/skills/agent-spec/examples/cafe/spec/"
BDD = ".claude/skills/agent-spec-to-pytest-bdd"
CAFE = "examples/cafe_reservation_agent"


def ran(msg):
    """(label, command) of each command the message shows run, but for the task lint of every pass."""
    return [r for r in re.findall(r"^\[(.*)\] exit \S+: (.*)$", msg, re.M) if r[0] != checks.EVERY_PASS]


@pytest.fixture
def folders(repo):
    """The working branch with a skill alpha whose reads.txt lists a folder and a file outside it,
    a skill beta with no reads.txt, a product folder shop with its verify.txt and reads.txt, and a
    folder plain under examples/ with no verify.txt, so not a product folder."""
    repo.write(".claude/skills/alpha/SKILL.md", "# alpha\n")
    repo.write(".claude/skills/alpha/verify.txt", "echo alpha-ran\n")
    repo.write(".claude/skills/alpha/reads.txt", "# what alpha's checks read\n\ndocs/spec/\ntools/data.json\n")
    repo.write(".claude/skills/beta/SKILL.md", "# beta\n")
    repo.write(".claude/skills/beta/verify.txt", "echo beta-ran\n")
    repo.write("examples/shop/verify.txt", "echo shop-ran\n")
    repo.write("examples/shop/reads.txt", "docs/spec/\n")
    repo.write("examples/shop/app.py", "x = 1\n")
    repo.write("examples/plain/app.py", "y = 1\n")
    repo.write("examples/plain/reads.txt", "docs/spec/\n")
    repo.write("docs/spec/rules.md", "# rules\n")
    repo.write("docs/other.md", "# other\n")
    repo.write("tools/data.json", "{}\n")
    repo.write("tools/data2.json", "{}\n")
    repo.commit("folders with reads lists")
    return repo


# --- (1) a skill's reads.txt ---------------------------------------------------------------------

@pytest.mark.parametrize("changed", ["docs/spec/rules.md", "docs/spec/new/added.md", "tools/data.json"])
def test_skill_list_runs_when_only_a_listed_path_changes(folders, tmp_path, changed):
    """Should run a skill's verify.txt when the branch changes only a path its reads.txt lists: a file under a listed folder, a file added there, or a listed file."""
    name, path = branch(folders, tmp_path, {changed: "changed\n"})
    code, msg = verify(folders, name, path)
    assert code == 0, msg
    assert "skill folders the diff touches: none" in msg
    assert ("alpha", "echo alpha-ran") in ran(msg)
    assert ("beta", "echo beta-ran") not in ran(msg)


@pytest.mark.parametrize("changed", ["docs/other.md", "tools/data2.json", "docs/spec.md"])
def test_skill_list_does_not_run_when_neither_its_folder_nor_a_listed_path_changes(folders, tmp_path, changed):
    """Should run no skill's or product's list when the branch changes neither the folder nor a path a reads.txt lists, a neighbour of a listed file or folder included."""
    name, path = branch(folders, tmp_path, {changed: "changed\n"})
    code, msg = verify(folders, name, path, "echo given-ran")
    assert code == 0, msg
    assert ran(msg) == [("given", "echo given-ran")]
    assert "folders a path of whose reads.txt the diff touches: none" in msg


def test_skill_list_still_runs_when_its_own_folder_changes(folders, tmp_path):
    """Should still run a skill's list when the branch changes its own folder, whatever its reads.txt lists."""
    name, path = branch(folders, tmp_path, {".claude/skills/alpha/SKILL.md": "# alpha, changed\n"})
    code, msg = verify(folders, name, path)
    assert code == 0, msg
    assert ran(msg) == [("alpha", "echo alpha-ran")]


# --- (2) a product folder ------------------------------------------------------------------------

@pytest.mark.parametrize("changed, runs", [("docs/spec/rules.md", True), ("examples/shop/app.py", True),
                                           ("docs/other.md", False), ("examples/plain/app.py", False)])
def test_product_list_runs_for_its_folder_or_a_listed_path_only(folders, tmp_path, changed, runs):
    """Should run a product folder's verify.txt when the branch changes the folder or a path its reads.txt lists, and not otherwise; a folder under examples/ with no verify.txt is no product folder and runs nothing."""
    name, path = branch(folders, tmp_path, {changed: "changed\n"})
    code, msg = verify(folders, name, path)
    assert code == 0, msg
    assert (("examples/shop", "echo shop-ran") in ran(msg)) == runs
    assert "examples/plain" not in msg
    assert ("product folders the diff touches: shop" in msg) == (changed == "examples/shop/app.py")


# --- an eval folder's reads.txt -----------------------------------------------------------------

def test_eval_list_runs_when_a_path_its_reads_list_names_in_its_skill_changes(repo, tmp_path):
    """Should run an eval folder's verify.txt when the branch changes only a path of its skill that the eval's reads.txt lists, relative to that skill's folder, and not for another path of the skill."""
    repo.write("eval/manage-reviewer/grading.json", '{"skill": "manage"}\n')
    repo.write("eval/manage-reviewer/reads.txt", "agents/reviewer.md\n")
    repo.write("eval/manage-reviewer/verify.txt", "echo eval-ran\n")
    repo.write(".claude/skills/manage/agents/reviewer.md", "# reviewer\n")
    repo.write(".claude/skills/manage/agents/builder.md", "# builder\n")
    repo.commit("an eval that reads one file of its skill")
    name, path = branch(repo, tmp_path, {".claude/skills/manage/agents/reviewer.md": "changed\n"})
    code, msg = verify(repo, name, path)
    assert code == 0, msg
    assert "eval folders the diff touches: none" in msg
    assert ("eval/manage-reviewer", "echo eval-ran") in ran(msg)
    name, path = branch(repo, tmp_path, {".claude/skills/manage/agents/builder.md": "changed\n"}, name="task/2")
    assert ("eval/manage-reviewer", "echo eval-ran") not in ran(verify(repo, name, path)[1])


@pytest.mark.parametrize("changed, runs", [(".claude/skills/manage/agents/reviewer.md", True),
                                           (".claude/skills/manage/agents.md", False)])
def test_eval_list_matches_a_folder_listed_without_its_slash_as_the_stale_check_does(repo, tmp_path, changed, runs):
    """Should run an eval folder's verify.txt for a change inside a folder its reads.txt lists without a trailing /, which watched_paths accepts and checks.py stale matches as the whole folder, and not for a neighbour of that folder."""
    repo.write("eval/manage-reviewer/grading.json", '{"skill": "manage"}\n')
    repo.write("eval/manage-reviewer/reads.txt", "agents\n")
    repo.write("eval/manage-reviewer/verify.txt", "echo eval-ran\n")
    repo.write(".claude/skills/manage/agents/reviewer.md", "# reviewer\n")
    repo.write(".claude/skills/manage/agents.md", "# agents\n")
    repo.commit("an eval that reads a folder of its skill, listed without its /")
    name, path = branch(repo, tmp_path, {changed: "changed\n"})
    code, msg = verify(repo, name, path)
    assert code == 0, msg
    assert (("eval/manage-reviewer", "echo eval-ran") in ran(msg)) == runs
    # checks.py stale, on a base that made the same change, answers the same way
    repo.git("switch", "-q", "-c", "base-changed", BASE)
    repo.write(changed, "changed on base\n")
    repo.commit("the same change on a base")
    stale_ok, _ = checks.check_stale(repo.path, "manage-reviewer", name, base="base-changed")
    assert stale_ok == (not runs)


# --- (4) a command listed by several folders -----------------------------------------------------

def test_a_command_several_triggered_lists_hold_runs_once(folders, tmp_path):
    """Should run once a command that the lists of a skill, a product and an eval all hold, when a change to one listed path triggers all three."""
    shared = "echo shared-ran"
    folders.write(".claude/skills/alpha/verify.txt", f"echo alpha-ran\n{shared}\n")
    folders.write("examples/shop/verify.txt", f"{shared}\necho shop-ran\n")
    folders.write("eval/alpha/reads.txt", "SKILL.md\n")
    folders.write("eval/alpha/verify.txt", f"{shared}\n")
    folders.commit("one command in three lists")
    name, path = branch(folders, tmp_path, {"docs/spec/rules.md": "changed\n",
                                            ".claude/skills/alpha/SKILL.md": "changed\n"})
    code, msg = verify(folders, name, path)
    assert code == 0, msg
    assert ran(msg) == [("alpha", "echo alpha-ran"), ("alpha", shared), ("examples/shop", "echo shop-ran")]
    assert len(re.findall(r"^    shared-ran$", msg, re.M)) == 1


# --- a path that watches nothing -----------------------------------------------------------------

def test_a_listed_path_the_branch_does_not_hold_as_written_gets_a_line(folders, tmp_path):
    """Should print one line for each path of a reads.txt the branch does not hold as written (gone, or a folder written without its /), and not fail for it."""
    folders.write("examples/shop/reads.txt", "docs/spec\ndocs/gone.md\n")
    folders.commit("a list with two faults")
    name, path = branch(folders, tmp_path, {"notes.txt": "n\n"})
    code, msg = verify(folders, name, path)
    assert code == 0, msg
    assert f"examples/shop/reads.txt lists docs/spec, a folder there: end it with / to cover the folder on {name}" in msg
    assert f"examples/shop/reads.txt lists docs/gone.md, which it does not hold on {name}" in msg
    assert "alpha/reads.txt" not in msg


# --- (3) the real lists: a change to the café spec or the café product ------------------------

REAL_LISTS = [f"{BDD}/verify.txt", f"{BDD}/reads.txt", ".claude/skills/agent-spec/verify.txt",
              f"{CAFE}/verify.txt", f"{CAFE}/reads.txt"]


@pytest.fixture
def real_lists(repo):
    """The working branch with the repo's real verify.txt and reads.txt of the BDD skill, agent-spec
    and the café product, and a file at each path those reads.txt list, so none of them gets a line."""
    for rel in REAL_LISTS:
        repo.write(rel, (ROOT / rel).read_text())
    repo.write(f"{SPEC}rules.md", "# rules\n")
    repo.write(f"{BDD}/examples/cafe/probe/__init__.py", "# probe\n")
    repo.write(f"{BDD}/examples/cafe/probe/llm.py", "# llm\n")
    repo.write(f"{CAFE}/cafe_agent/booking_system.py", "# booking\n")
    repo.write(f"{CAFE}/throwaway_store.py", "# store\n")
    repo.write(f"{CAFE}/talk.py", "# talk\n")
    repo.commit("the real lists")
    return repo


def test_a_change_to_the_cafe_spec_alone_runs_the_bdd_skills_and_the_products_checks(real_lists, tmp_path):
    """Should, with the repo's real verify.txt and reads.txt of the BDD skill, agent-spec and the café product, plan for a branch that changes only a file under the café spec the BDD skill's three commands and the café product's test command, besides agent-spec's own."""
    repo = real_lists
    name, _ = branch(repo, tmp_path, {f"{SPEC}rules.md": "# rules, changed\n"})
    _, lines, commands = checks.verify_plan(repo.path, name, base=BASE)
    planned = [c for _, c in commands]
    bdd = checks.verify_commands((ROOT / BDD / "verify.txt").read_text())
    cafe = checks.verify_commands((ROOT / CAFE / "verify.txt").read_text())
    assert len(bdd) == 3 and len(cafe) == 1
    assert [c for c in bdd + cafe if c not in planned] == []
    assert "cd examples/cafe_reservation_agent && ANTHROPIC_BASE_URL=http://127.0.0.1:9 uv run pytest -q" in planned
    assert [label for label, c in commands if c in bdd] == ["agent-spec-to-pytest-bdd"] * 3
    assert [label for label, c in commands if c in cafe] == [CAFE]
    assert "skill folders the diff touches: agent-spec" in lines
    assert not [line for line in lines if " lists " in line], lines


@pytest.mark.parametrize("changed, runs", [(f"{CAFE}/cafe_agent/booking_system.py", True),
                                           (f"{CAFE}/throwaway_store.py", True),
                                           (f"{CAFE}/talk.py", False)])
def test_a_change_to_the_cafe_product_runs_the_bdd_skills_checks_only_for_a_path_its_list_names(real_lists, tmp_path, changed, runs):
    """Should, with the repo's real lists, plan the BDD skill's three commands for a branch that changes only a file under the café product's cafe_agent/ or its throwaway_store.py, and none of them for a branch that changes another file of the product, which touches neither the skill's folder nor a path its reads.txt lists; the café product's own test command runs either way."""
    repo = real_lists
    name, _ = branch(repo, tmp_path, {changed: "# changed\n"})
    _, lines, commands = checks.verify_plan(repo.path, name, base=BASE)
    bdd = checks.verify_commands((ROOT / BDD / "verify.txt").read_text())
    cafe = checks.verify_commands((ROOT / CAFE / "verify.txt").read_text())
    assert len(bdd) == 3
    assert [c for label, c in commands if label == "agent-spec-to-pytest-bdd"] == (bdd if runs else [])
    assert [c for label, c in commands if label == CAFE] == cafe
    assert "skill folders the diff touches: none" in lines
    assert not [line for line in lines if " lists " in line], lines


def test_the_real_reads_lists_name_paths_the_repo_holds_and_the_product_list_calls_no_model():
    """Should have the real reads.txt files list the café spec folder, the BDD skill's also the café product's cafe_agent/ and throwaway_store.py, and the product's the harness files talk.py imports and runs, each a path the repo holds as written, and the product's verify.txt name its test run with no paid call."""
    bdd = checks.verify_commands((ROOT / BDD / "reads.txt").read_text())
    cafe = checks.verify_commands((ROOT / CAFE / "reads.txt").read_text())
    assert bdd == [SPEC, f"{CAFE}/cafe_agent/", f"{CAFE}/throwaway_store.py"]
    assert cafe == [SPEC, f"{BDD}/examples/cafe/probe/__init__.py", f"{BDD}/examples/cafe/probe/llm.py"]
    for p in bdd + cafe:
        assert (ROOT / p).is_dir() if p.endswith("/") else (ROOT / p).is_file(), p
    listed = checks.verify_commands((ROOT / CAFE / "verify.txt").read_text())
    assert listed == ["cd examples/cafe_reservation_agent && ANTHROPIC_BASE_URL=http://127.0.0.1:9 uv run pytest -q"]
    assert [c for c in listed if checks.paid_calls(c)] == []


# --- (5) protection -------------------------------------------------------------------------------

@pytest.mark.parametrize("rel", [f"{BDD}/reads.txt", f"{CAFE}/verify.txt", f"{CAFE}/reads.txt"])
@pytest.mark.parametrize("named", [False, True])
def test_protected_refuses_a_change_to_a_new_list_not_named_in_may_edit(repo, rel, named):
    """Should fail a branch that changes a skill's reads.txt, or a product's verify.txt or reads.txt, when the task's may edit does not name it, and pass it when it does."""
    repo.write(rel, "something\n")
    repo.write_task(task(1, may_edit=[rel] if named else []))
    repo.commit("a list")
    repo.git("switch", "-q", "-c", "task/1", BASE)
    repo.write(rel, "")
    repo.commit("task 1: shorten the list")
    fails = checks.check_protected(repo.path, 1, "task/1", base=BASE)
    if named:
        assert fails == []
    else:
        assert len(fails) == 1 and fails[0].startswith(f"{rel}:"), fails


def test_protected_list_names_the_new_lists():
    """Should name, under the named rule, every skill's reads.txt and every product folder's verify.txt and reads.txt, as it names eval/*/reads.txt."""
    rules = checks.parse_list((SKILL / "protected-paths.txt").read_text())
    for pattern in [".claude/skills/*/reads.txt", "examples/*/verify.txt", "examples/*/reads.txt",
                    "eval/*/reads.txt"]:
        assert ("named", pattern) in rules, pattern


# --- (6) the skill text --------------------------------------------------------------------------

def test_skill_says_what_a_reads_list_is_for_a_skill_a_product_and_an_eval():
    """Should say in SKILL.md's verify bullet what a product folder is and what a reads.txt lists for a skill or a product and for an eval."""
    t = " ".join((SKILL / "SKILL.md").read_text().split())
    s = t[t.index("- `scripts/checks.py verify"):t.index("- `scripts/checks.py stale")]
    assert "product folders (a folder under `examples/` that holds a `verify.txt`)" in s
    assert ("beside a skill's or a product's `verify.txt`: the paths outside the folder its commands read, "
            "relative to the repo's root") in s
    assert ("in an eval folder: the paths of its skill its trials read, relative to the folder of the skill "
            "its `grading.json` names") in s
