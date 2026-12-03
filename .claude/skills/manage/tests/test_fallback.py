"""Task 183: the run report counts the cases a spec leaves to its fallback row. checks.py fallback gives,
for a spec folder at two commits, the number of chart states in which the fallback step is the agent's
only step at each and the chart states the second adds, read from agent-spec's check.py; during a run,
with no argument, it gives that line for each product spec a merged task changed. report-form, during a
run, and the hook on the run report's commit refuse a newest run that lacks one of those lines under
'### Fallback row'; the skill text says where the line goes and that it is never a question."""
import json
import subprocess
import sys

import checks
from conftest import BASE, SKILL
from test_deletion import cli, hook
from test_skill_text import report_template, step, text

SPEC = "examples/toy/spec"
CHECK_PY = SKILL.parent / "agent-spec/scripts/check.py"
MODEL = '''"""A toy spec: a visitor asks about one thing; the agent answers it, or the fallback row applies."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Step:
    actor: str
    label: str


ASKS = {asks!r}  # what a visitor may ask, each a chart state of its own
ANSWERED = ["hours"]  # the asks a row of the spec answers; every other falls to the fallback row
FALLBACK = {fallback!r}
INITIAL = "start"


def successors(s):
    if s == "start":
        return [(Step("customer", f"visitor asks about {{a}}"), a) for a in ASKS]
    if s in ASKS:
        return [(Step("agent", "agent gives the hours" if s in ANSWERED else "agent says it cannot help"), "end")]
    return []


def is_end(s):
    return s == "end"


def chart(s):
    return {{"start": "Start", "end": "Done"}}.get(s, f"Asked about {{s}}")


RULES = []
SELFTEST = dict(id="selftest", step=lambda s, st, t: "an agent step" if st.actor == "agent" else None, end=None)
'''


def write_spec(repo, asks, folder=SPEC, fallback="agent says it cannot help", rules=True):
    repo.write(f"{folder}/model.py", MODEL.format(asks=list(asks), fallback=fallback))
    if rules:
        repo.write(f"{folder}/rules.md", "# Rules\n")


def commit(repo, message):
    repo.commit(message)
    return repo.git("rev-parse", "HEAD").strip()


def line(before, after, added=None):
    n = lambda k: f"{k} chart state{'' if k == 1 else 's'}"
    if added is None:
        return f"{SPEC}: no change; the fallback row is the agent's only step in {n(after)}"
    return (f"{SPEC}: the fallback row is the agent's only step in {n(before)} before and {n(after)} after; "
            f"added: {added}")


# --- (1) checks.py fallback <spec> <from> <to> ------------------------------------------------------

def test_fallback_gives_the_count_at_each_commit_and_the_states_the_second_adds(repo):
    """Should give, for a small spec to which the second commit adds one chart state left to the fallback row, 1 before, 2 after and that state, and no change between a commit and itself."""
    write_spec(repo, ["hours", "menu"])
    first = commit(repo, "a toy spec: the fallback row answers the menu")
    write_spec(repo, ["hours", "menu", "parking"])
    second = commit(repo, "the toy spec: a visitor may ask about parking, which no row answers")
    assert cli(repo, "fallback", SPEC, first, second)[:2] == (0, line(1, 2, "Asked about parking"))
    assert cli(repo, "fallback", SPEC, second, second)[:2] == (0, line(None, 2))
    assert cli(repo, "fallback", SPEC, second, first)[:2] == (0, line(2, 1, "none"))


def test_fallback_count_is_the_one_check_py_gives(repo, tmp_path):
    """Should give as its number the count of chart states in check.py's own fallback_states for the spec, so the number is read from check.py and not counted a second way."""
    write_spec(repo, ["hours", "menu", "parking", "dogs"])
    tip = commit(repo, "a toy spec")
    out = tmp_path / "check.json"
    subprocess.run([sys.executable, str(CHECK_PY), str(repo.path / SPEC), "--json", str(out)], capture_output=True)
    states = json.loads(out.read_text())["fallback_states"]
    assert len(states) == 3, states
    assert cli(repo, "fallback", SPEC, tip, tip)[1] == line(None, len(states))


def test_fallback_counts_no_state_for_a_spec_absent_and_says_when_its_model_names_no_fallback(repo):
    """Should count 0 chart states at a commit that holds no such spec folder, and say, rather than count 0, that the model names no FALLBACK at a commit where check.py counts none for that reason."""
    repo.write("README.md", "no spec yet\n")
    empty = commit(repo, "no spec")
    write_spec(repo, ["hours", "menu"], fallback="")
    no_row = commit(repo, "a spec with no fallback row")
    write_spec(repo, ["hours", "menu"])
    with_row = commit(repo, "the spec names its fallback row")
    assert cli(repo, "fallback", SPEC, empty, with_row)[1] == line(0, 1, "Asked about menu")
    no_count = "model.py names no FALLBACK, so check.py counts no chart state for the fallback row"
    assert cli(repo, "fallback", SPEC, no_row, no_row)[1] == f"{SPEC}: no change; {no_count}"
    assert cli(repo, "fallback", SPEC, no_row, with_row)[1] == (
        f"{SPEC}: before, {no_count}; after, the fallback row is the agent's only step in 1 chart state; "
        f"added: Asked about menu")
    assert cli(repo, "fallback", SPEC, with_row, no_row)[1] == (
        f"{SPEC}: before, the fallback row is the agent's only step in 1 chart state; after, {no_count}; "
        f"added: none")


def test_fallback_counts_any_folder_holding_a_model_when_given_one(repo):
    """Should count, for a spec folder given by name, the states of any folder holding a model.py, one under eval/ or without a rules.md included, as the product-spec filter is for the no-argument form only."""
    folder = "eval/x/results/run-1/spec-final"
    write_spec(repo, ["hours", "menu"], folder=folder, rules=False)
    first = commit(repo, "a spec folder under eval/ with no rules.md")
    write_spec(repo, ["hours", "menu", "parking"], folder=folder, rules=False)
    second = commit(repo, "it takes questions about parking")
    code, out, _ = cli(repo, "fallback", folder, first, second)
    assert (code, out) == (0, line(1, 2, "Asked about parking").replace(SPEC, folder, 1)), out


def test_fallback_exits_2_when_neither_commit_holds_the_folders_model(repo):
    """Should exit 2 naming the folder when neither commit holds a model.py in it, such as a mistyped path, rather than count 0."""
    write_spec(repo, ["hours", "menu"])
    tip = commit(repo, "a toy spec")
    code, out, _ = cli(repo, "fallback", "examples/toy/spce", tip, tip)
    assert code == 2 and "examples/toy/spce/model.py" in out, out


def test_fallback_exits_2_when_check_py_cannot_load_the_model(repo):
    """Should exit 2 naming the spec, the commit and check.py's error when the model fails to import, rather than count 0."""
    write_spec(repo, ["hours"])
    good = commit(repo, "a toy spec")
    repo.write(f"{SPEC}/model.py", "raise SystemError('half written')\n")
    bad = commit(repo, "a broken model")
    code, out, _ = cli(repo, "fallback", SPEC, good, bad)
    assert code == 2 and SPEC in out and bad in out and "half written" in out, out


# --- (2) during a run: the lines the run report holds ---------------------------------------------

def report(fallback=None):
    """A run report whose newest run holds fallback under '### Fallback row', or no such section."""
    section = "" if fallback is None else f"### Fallback row\n{fallback}\n"
    return (f"# Manager runs\n\n## Run 2026-12-02 16:12\n\nStopped because: no task to take.\n\n"
            f"### Tokens\n- total: 0\n\n{section}### Decided for you\n- none.\n\n### Needs you\n- none.\n")


def run_changing_the_spec(repo):
    """A spec on the working branch, a run marked active, then a merged change adding one fallback state."""
    write_spec(repo, ["hours", "menu"])
    commit(repo, "a toy spec")
    assert checks.run_start(repo.path, base=BASE)[0]
    write_spec(repo, ["hours", "menu", "parking"])
    commit(repo, "Merge task 7: the toy spec takes questions about parking")


def test_fallback_during_a_run_gives_a_line_for_each_spec_a_merge_changed(repo):
    """Should give, with no argument during a run, the line for each product spec changed since run-start, and leave out a model.py outside a spec folder, under tests/ or under eval/."""
    others = {"examples/app/code": False, ".claude/skills/x/tests/fixtures/toy": True, "eval/x/results/run-1/spec": True}
    for folder, rules in others.items():
        write_spec(repo, ["hours"], folder=folder, rules=rules)
    run_changing_the_spec(repo)
    for folder, rules in others.items():
        write_spec(repo, ["hours", "menu"], folder=folder, rules=rules)
    commit(repo, "Merge task 8: model.py files that are no product spec")
    assert cli(repo, "fallback")[:2] == (0, line(1, 2, "Asked about parking"))


def test_fallback_during_a_run_says_when_no_spec_changed_and_exits_2_outside_one(repo):
    """Should say no product spec changed when no merge of the run touched one, and exit 2 when no run is active."""
    write_spec(repo, ["hours", "menu"])
    commit(repo, "a toy spec")
    assert cli(repo, "fallback")[0] == 2
    assert checks.run_start(repo.path, base=BASE)[0]
    repo.write("README.md", "other work\n")
    commit(repo, "Merge task 7: other work")
    assert cli(repo, "fallback")[:2] == (0, "no product spec changed since run-start")


# --- (3) report-form and the hook --------------------------------------------------------------------

def test_report_form_refuses_a_run_that_leaves_out_the_line_of_a_changed_spec(repo):
    """Should exit 1 naming the spec and the line it expects when a spec changed in the run and the newest run lacks its line, its section, or holds another number, and exit 0 with the line as checks.py fallback gives it."""
    run_changing_the_spec(repo)
    expected = cli(repo, "fallback")[1]
    for bad in [report(), report("- none.\n"), report(f"- {line(1, 3, 'Asked about parking')}\n")]:
        repo.write("tasks/RUNS.md", bad)
        code, out, _ = cli(repo, "report-form", "tasks/RUNS.md")
        assert code == 1 and f"lacks under '### Fallback row' the line for {SPEC}: {expected}" in out, out
    repo.write("tasks/RUNS.md", report(f"- {expected}\n"))
    code, out, _ = cli(repo, "report-form", "tasks/RUNS.md")
    assert code == 0 and "a line under '### Fallback row' for each of the 1 product spec(s)" in out, out


def test_report_form_needs_no_fallback_line_when_no_spec_changed_or_no_run_is_active(repo):
    """Should pass a newest run with no '### Fallback row' when no spec changed in the run, and say outside a run that it does not check the lines."""
    write_spec(repo, ["hours", "menu"])
    commit(repo, "a toy spec")
    repo.write("tasks/RUNS.md", report())
    code, out, _ = cli(repo, "report-form", "tasks/RUNS.md")
    assert code == 0 and "no manager run is active, so its '### Fallback row' lines are not checked" in out, out
    assert checks.run_start(repo.path, base=BASE)[0]
    code, out, _ = cli(repo, "report-form", "tasks/RUNS.md")
    assert code == 0 and "each of the 0 product spec(s)" in out, out


COMMIT_REPORT = "git commit -m 'manage: run report 2026-12-02' -- tasks/RUNS.md"


def test_hook_refuses_the_report_commit_without_the_line_of_a_changed_spec(repo):
    """Should refuse the run report's commit while its newest run lacks the line of a spec a merge of the run changed, and allow it with the line."""
    run_changing_the_spec(repo)
    expected = cli(repo, "fallback")[1]
    repo.write("tasks/RUNS.md", report())
    code, err = hook(repo, COMMIT_REPORT)
    assert code == 2 and f"checks.py report-form fails on tasks/RUNS.md: lacks under '### Fallback row' the line for {SPEC}" in err, err
    repo.write("tasks/RUNS.md", report(f"- {expected}\n"))
    assert hook(repo, COMMIT_REPORT) == (0, "")


# --- (2) the skill text ------------------------------------------------------------------------------

def test_step_9_and_the_template_say_where_the_fallback_line_goes():
    """Should have step 9 run checks.py fallback and put each line it prints, as it is, under '### Fallback row', with the template holding that section, and report-form name the lines."""
    end = step("commands/manage.md", "## 9. End", "```markdown")
    assert "`checks.py fallback`" in end and "under `### Fallback row`" in end, end
    assert "### Fallback row\n- <checks.py fallback's line" in report_template()
    run_key, items, fails = checks.report_form(report_template().replace("<date> <time>", "2026-11-22 16:12")
                                               .replace("Reason: <the reason>,", "Reason: owner-fact,")
                                               .replace("task <id> (Proposed)", "task 82 (Proposed)"))
    assert fails == [], fails


def test_skill_says_the_fallback_line_is_a_report_and_never_a_question():
    """Should have SKILL.md say the fallback lines are a report, never a question for the owner and never under Needs you, and describe checks.py fallback and report-form's check of the lines."""
    reaches = text("SKILL.md")[text("SKILL.md").index("## What reaches the owner"):text("SKILL.md").index("## Park, never ask")]
    assert "are a report, never a question for the owner" in reaches, reaches
    skill = text("SKILL.md")
    assert "`scripts/checks.py fallback [<spec> <from> <to>]`" in skill
    assert "the line `checks.py fallback` gives for each product spec a merged task changed" in skill
