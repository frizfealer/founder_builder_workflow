"""Task 81: a second reader decides what reaches the owner. checks.py report-form reads the newest
run of a run report and names each Needs you item that is not in the form of step 9 (five parts since
task 111, which added Leaves open); the
hook refuses the run report's commit while report-form fails or an item has no saved ruling of the
advisor (job e); and the skill text narrows test 3 and adds the advisor's job (e)."""
import re

import pytest

import checks
from conftest import BASE, SKILL, task
from test_deletion import cli, hook, run  # noqa: F401 (run is a fixture)
from test_parallel import worktree
from test_skill_text import report_template, step, text

ITEM = """- task 53 result: the skill's text contradicts itself on judge cases
  - Question: Should the skill's opening sentence win over references/checkers.md?
  - Recommended: yes
  - Leaves open: the 105 judge cases the builder wrote follow checkers.md; should they be removed? Recommended: yes.
  - If you say no: checkers.md wins, and the opening sentence is reworded instead
  - Reason: permission, it changes the outcome of a task that is Done. Why: task 52, which is Done, built the skill on the opening sentence's reading.
"""
PROPOSED = """- task 82 (Proposed): Settle the BDD skill's text on judge cases. Ready, change or drop.
  - What:
    - The skill's opening and references/checkers.md say the same about judge cases.
  - Outcome: a builder reads one rule.
  - Scope: one skill's text.
  - Risk: none beyond the text.
  - Cost: one builder run.
"""


def report(needs, older="- none.\n", time="16:12", date="2026-11-22"):
    """A run report with two runs, newest first: the newest one's Needs you holds needs."""
    return (f"# Manager runs\n\n## Run {date} {time}\n\nStopped because: no task to take.\n\n"
            f"### Decided for you\n- none.\n\n### Parked\n- none.\n\n### Needs you\n{needs}\n"
            f"## Run 2026-11-21 09:00\n\nStopped because: no task to take.\n\n### Needs you\n{older}")


def form(repo, needs, **kw):
    """checks.py report-form on a report file whose newest run's Needs you holds needs: (code, stdout)."""
    repo.write("tasks/RUNS.md", report(needs, **kw))
    code, out, _ = cli(repo, "report-form", "tasks/RUNS.md")
    return code, out


# --- checks.py report-form --------------------------------------------------------------------

def test_report_form_passes_a_complete_item(repo):
    """Should exit 0 when the newest run's one Needs you item has its question, one recommended answer, what changes on no, and its test with the reason."""
    code, out = form(repo, ITEM)
    assert code == 0 and "holds 1 item(s)" in out, out


@pytest.mark.parametrize("part, named", [("  - Question:", "lacks Question"), ("  - Recommended:", "lacks Recommended"),
                                         ("  - Leaves open:", "lacks Leaves open"),
                                         ("  - If you say no:", "lacks If you say no"), ("  - Reason:", "lacks Reason")])
def test_report_form_names_an_item_lacking_a_part(repo, part, named):
    """Should exit 1 naming the item and the part when an item lacks one of its five parts."""
    lacking = "".join(line + "\n" for line in ITEM.splitlines() if not line.startswith(part))
    code, out = form(repo, ITEM + lacking)
    assert code == 1, out
    assert "item 2 (task 53 result: the skill's text contradicts itself on judge cases)" in out
    assert named in out and "item 1 " not in out, out


@pytest.mark.parametrize("part, bad, named", [
    ("  - Question:", "  - Question: The skill's opening sentence should win.", "lacks Question"),
    ("  - Question:", "  - Question: Should the opening win? Or should checkers.md?", "lacks Question"),
    ("  - Reason:", "  - Reason: permission, it changes the outcome of a task that is Done.", "lacks Reason"),
    ("  - Reason:", "  - Reason: it matters. Why: it does.", "lacks Reason"),
    ("  - Reason:", "  - Reason: permissions, it matters. Why: it does.", "lacks Reason"),
    ("  - Reason:", "  - Reason: changes direction. Why: it names permission.", "lacks Reason"),
    ("  - Reason:", "  - Test 3: changes direction. Why: it does.", "lacks Reason"),
])
def test_report_form_names_a_part_not_in_its_form(repo, part, bad, named):
    """Should name a question that is not one sentence ending in ?, and a Reason with no Why, one that names none of the four reasons first, or the old Test <n> part, as a part the item lacks."""
    item = "".join((bad if line.startswith(part) else line) + "\n" for line in ITEM.splitlines())
    code, out = form(repo, item)
    assert code == 1 and named in out, out
    if named == "lacks Reason":
        assert "one of failed, owner-fact, permission, your-action" in out, out


@pytest.mark.parametrize("reason", ["owner-fact", "permission", "your-action", "failed", "`permission`"])
def test_report_form_passes_an_item_naming_each_of_the_four_reasons(repo, reason):
    """Should exit 0 for an item whose Reason names any one of the four reasons of SKILL.md (What needs the owner), in backticks or not."""
    item = ITEM.replace("Reason: permission,", f"Reason: {reason},")
    code, out = form(repo, item)
    assert code == 0 and "holds 1 item(s)" in out, out


def test_report_form_refuses_two_answers_joined_by_or(repo):
    """Should exit 1 naming the item when its Recommended holds two answers joined by ' or '."""
    item = ITEM.replace("Recommended: yes", "Recommended: name such files otherwise, or accept that the manager saves them")
    code, out = form(repo, item)
    assert code == 1 and "item 1 (task 53 result" in out and "two answers joined by ' or '" in out, out


# --- task 111: what the recommended answer leaves open ---------------------------------------------

LEAVES_OPEN = next(line + "\n" for line in ITEM.splitlines() if line.startswith("  - Leaves open:"))


@pytest.mark.parametrize("leaves_open", ["  - Leaves open: nothing\n", "  - Leaves open: nothing.\n", LEAVES_OPEN])
def test_report_form_passes_an_item_whose_leaves_open_says_nothing_or_a_follow_up(repo, leaves_open):
    """Should exit 0 for an item whose Leaves open says nothing, and for one that names what a yes leaves open with its follow-up question."""
    code, out = form(repo, ITEM.replace(LEAVES_OPEN, leaves_open))
    assert code == 0 and "holds 1 item(s)" in out, out


@pytest.mark.parametrize("leaves_open", ["", "  - Leaves open:\n", "  - Leaves open:   \n"])
def test_report_form_refuses_an_item_without_leaves_open(repo, leaves_open):
    """Should exit 1 naming the item when its Leaves open is missing or empty, since nothing is written as the word nothing."""
    code, out = form(repo, ITEM.replace(LEAVES_OPEN, leaves_open))
    assert code == 1 and "item 1 (task 53 result" in out and "lacks Leaves open" in out, out


def test_report_form_leaves_a_run_written_before_task_111_unread(repo):
    """Should pass a report whose older run holds an item in the four-part form of before task 111, since only the newest run is read, and refuse that item as the newest run's."""
    before = ITEM.replace(LEAVES_OPEN, "")
    assert form(repo, ITEM, older=before)[0] == 0
    assert form(repo, before, older=ITEM)[0] == 1


def test_report_form_passes_a_proposed_task_shown_by_its_summary(repo):
    """Should exit 0 for a Proposed task shown by its six-part summary, which has no question of its own, and still check the items beside it."""
    assert form(repo, PROPOSED)[0] == 0
    code, out = form(repo, PROPOSED + ITEM.replace("  - Recommended: yes\n", ""))
    assert code == 1 and "item 2 " in out and "item 1 " not in out, out


def test_report_form_holds_a_proposed_task_without_its_summary_to_the_five_parts(repo):
    """Should read a (Proposed) item that lacks its summary as an item of the five-part form, and name what it lacks."""
    code, out = form(repo, PROPOSED.split("  - Outcome")[0])
    assert code == 1 and "item 1 (task 82 (Proposed)" in out and "lacks Question" in out, out


# --- task 201: a Proposed task shows its why first --------------------------------------------------

WHY_LINE = ("  - Why: The owner could not tell from task 200's summary why it was needed; seen in the run report "
            "of 2026-12-04. Without it he decides blind.\n")
PROPOSED_WHY = PROPOSED.replace("  - What:\n", WHY_LINE + "  - What:\n", 1)
AFTER = {"date": "2026-12-05", "time": "10:00"}  # a run after 2026-12-04 13:52, the last without Why


@pytest.mark.parametrize("task_id", [82, 202, 203])
def test_report_form_passes_a_proposed_task_with_its_why_first(repo, task_id):
    """Should exit 0 for a Proposed task of any id shown by its summary with Why as its first part in a run after 2026-12-04 13:52."""
    code, out = form(repo, PROPOSED_WHY.replace("task 82 ", f"task {task_id} "), **AFTER)
    assert code == 0 and "holds 1 item(s)" in out, out


@pytest.mark.parametrize("task_id", [82, 202, 203])
@pytest.mark.parametrize("entry", [
    PROPOSED_WHY.replace(WHY_LINE, ""),
    PROPOSED_WHY.replace(WHY_LINE, "  - Why:   \n"),
    PROPOSED_WHY.replace(WHY_LINE, "") + WHY_LINE,
    PROPOSED_WHY.replace(WHY_LINE, "  - Reason: the owner could not tell why.\n"),
])
def test_report_form_refuses_a_proposed_task_without_its_why_first(repo, entry, task_id):
    """Should exit 1 naming the item when, in a run after 2026-12-04 13:52, a Proposed task of any id lacks Why, holds an empty one, or shows it after What, and still ask no question of it."""
    code, out = form(repo, entry.replace("task 82 ", f"task {task_id} "), **AFTER)
    assert code == 1 and f"item 1 (task {task_id} (Proposed)" in out and "lacks Why" in out, out
    assert "lacks Question" not in out, out


def test_report_form_holds_only_runs_after_2026_12_04_13_52_to_the_why(repo):
    """Should exit 0 for a Proposed task shown without Why in a run up to 2026-12-04 13:52, the last written before the report showed a why, so tasks/RUNS.md as it is keeps passing, and exit 1 in the next minute's run."""
    assert form(repo, PROPOSED)[0] == 0
    assert form(repo, PROPOSED, date="2026-12-04", time="13:52")[0] == 0
    assert form(repo, PROPOSED, date="2026-12-04", time="13:53")[0] == 1


@pytest.mark.parametrize("needs", ["- none.\n", "- None\n", "None.\n", ""])
def test_report_form_passes_a_run_with_no_item(repo, needs):
    """Should exit 0 for a newest run whose Needs you holds no item."""
    code, out = form(repo, needs)
    assert code == 0 and "holds 0 item(s)" in out, out


def test_report_form_reads_only_the_newest_run(repo):
    """Should leave an older run's items unread: the runs before this task were written in another form."""
    assert form(repo, "- none.\n", older="- merge limit reached. Test 3: changes direction.\n")[0] == 0
    assert form(repo, "- merge limit reached. Test 3: changes direction.\n")[0] == 1


NO_SECTION = [
    "### Parked\n- none.\n\n",
    "### Needs You\n- merge limit reached. Test 3: changes direction.\n\n",
]


@pytest.mark.parametrize("newest", NO_SECTION)
def test_report_form_exits_2_when_the_newest_run_has_no_needs_you_section(repo, newest):
    """Should exit 2 naming the newest run and the heading it expects when that run holds no '### Needs you' heading, a mistyped one above a malformed item included, and leave an older run's items unread."""
    repo.write("tasks/RUNS.md", f"## Run 2026-11-22 16:12\n\n{newest}## Run 2026-11-21 09:00\n\n"
                                "### Needs you\n- merge limit reached. Test 3: changes direction.\n")
    code, out, _ = cli(repo, "report-form", "tasks/RUNS.md")
    assert code == 2 and "cannot read tasks/RUNS.md" in out, out
    assert "## Run 2026-11-22 16:12" in out and "'### Needs you'" in out, out
    assert "2026-11-21" not in out and "item 1" not in out, out


@pytest.mark.parametrize("content", [
    None, "# Manager runs\n\nno run yet\n",
    report("- none.\n", time="%H:%M"), report("- none.\n", time="16:12 or so"),
    report("- none.\n").replace("2026-11-22", "2026-13-40"),
])
def test_report_form_exits_2_when_it_cannot_read_a_run(repo, content):
    """Should exit 2 when the file does not exist, holds no run heading, or its newest run's heading holds no date and time, rather than read the older run beneath it as the newest."""
    if content is not None:
        repo.write("tasks/RUNS.md", content)
    code, out, _ = cli(repo, "report-form", "tasks/RUNS.md")
    assert code == 2 and "cannot read tasks/RUNS.md" in out, out


def test_report_template_is_in_the_form_report_form_checks():
    """Should have step 9's template pass report-form, so the form the manager is shown and the form the script checks are one."""
    filled = (report_template().replace("<date> <time>", "2026-12-05 9:30").replace("Reason: <the reason>,", "Reason: owner-fact,")
              .replace("task <id> (Proposed)", "task 203 (Proposed)"))
    run_key, items, fails = checks.report_form(filled)
    assert fails == [] and run_key == "2026-12-05-0930" and run_key > checks.WHY_AFTER_RUN
    kinds = [checks.item_faults(i) for i in items]
    assert kinds.count(None) == 1 and len(kinds) >= 6, items  # one Proposed task, the rest five-part


def test_report_template_items_for_run_start_lines_pass_report_form_with_the_lines_run_start_prints(repo):
    """Should have each template item for a line of checks.py run-start pass report-form once filled with the line run-start prints, its recommendation and its veto, so no item copies a recommendation of two answers."""
    repo.write(".gitignore", "build/\n")
    repo.write("shared.txt", "one line\n")
    repo.write_task(task(3, status="In progress"))
    repo.commit("an earlier run left task 3 In progress")
    dirty = worktree(repo, "task/002")
    (dirty / "shared.txt").write_text("half done\n")
    ok, msg = checks.run_start(repo.path, base=BASE)
    assert ok, msg
    lines = {kind: next(l for l in msg.splitlines() if key in l)
             for kind, key in [("worktree", "holds uncommitted changes"), ("task", "is In progress")]}
    needs = report_template()[report_template().index("### Needs you"):]
    filled = []
    for kind, line in lines.items():
        item = next(i for i in re.split(r"^(?=- )", needs, flags=re.M)
                    if i.startswith(f"- <a line of checks.py run-start for a {kind}"))
        recommended, veto = re.fullmatch(r".*Recommended: (.*?)\. If you veto: (.*)", line).groups()
        parts = (item.split("\n", 1)[1].replace("<the line's recommendation>", recommended)
                 .replace("<the line's \"If you veto\">", veto))
        filled.append(f"- {line}\n{parts}")
    run_key, items, fails = checks.report_form(f"## Run 2026-11-22 16:12\n\n### Needs you\n{''.join(filled)}")
    assert len(items) == 2 and fails == [], fails


# --- advice and miss leave the run's advisor reply alone ------------------------------------------

def test_advice_and_miss_ignore_the_run_reply(repo):
    """Should leave tasks/advice/run-<date>-<time>.md out of checks.py advice and checks.py miss, also for a task whose id the run's date could be read as."""
    repo.write("tasks/advice/run-2026-11-22-1612.md", "RULINGS: 1\nJOB: e\n1. REACHES HIM\n")
    for task_id in (1, 2026):
        assert checks.saved_replies(repo.path, checks.ADVICE_DIR, task_id) == {}
        assert checks.check_miss(repo.path, task_id) == []
    assert checks.check_advice(repo.path, 1) == (True, "task 1 has no line for the advisor")
    assert cli(repo, "advice", "1")[0] == 0 and cli(repo, "miss", "1")[:2] == (0, "")


# --- the hook and the run report's commit -------------------------------------------------------

REPLY = "tasks/advice/run-2026-11-22-1612.md"
COMMIT = f"git add {REPLY} && git commit -m 'manage: run report 2026-11-22' -- tasks/RUNS.md {REPLY}"
COMMIT_REPORT_ONLY = "git commit -m 'manage: run report 2026-11-22' -- tasks/RUNS.md"


def test_hook_refuses_report_commit_with_malformed_item(run):
    """Should refuse with exit 2 the run report's commit while report-form fails on tasks/RUNS.md, even with the reply saved, and name report-form, the item and what to do on a first and a second refusal."""
    run.write("tasks/RUNS.md", report(ITEM.replace("  - If you say no: checkers.md wins, and the opening sentence is reworded instead\n", "")))
    run.write(REPLY, "RULINGS: 1\nJOB: e\n1. REACHES HIM\n")
    code, err = hook(run, COMMIT)
    assert code == 2, err
    assert "checks.py report-form fails on tasks/RUNS.md: item 1 (task 53 result" in err and "lacks If you say no" in err
    assert "no advisor reply" not in err
    assert "Fix what this names once and commit again" in err and "refused a second time, commit nothing" in err
    assert "single quotes" not in err  # the commit itself is refused: no hint about its message


def test_hook_refuses_report_commit_with_item_and_no_saved_ruling(run):
    """Should refuse the run report's commit when its Needs you holds an item of the five-part form and the commit holds no advisor reply of this run, and name the reply it expects."""
    run.write("tasks/RUNS.md", report(ITEM))
    code, err = hook(run, COMMIT_REPORT_ONLY)
    assert code == 2 and f"no advisor reply of this run is in the commit" in err and REPLY in err, err
    assert "report-form fails" not in err
    run.write("tasks/advice/run-2026-11-21-0900.md", "RULINGS: 1\nJOB: e\n1. REACHES HIM\n")  # an earlier run's
    assert hook(run, COMMIT_REPORT_ONLY.replace("tasks/RUNS.md", "tasks/RUNS.md tasks/advice/run-2026-11-21-0900.md"))[0] == 2
    assert hook(run, COMMIT)[0] == 2  # named in the commit but not saved


def test_hook_allows_report_commit_with_form_and_saved_ruling(run):
    """Should allow the run report's commit when report-form passes and this run's advisor reply is saved and in the commit."""
    run.write("tasks/RUNS.md", report(ITEM + PROPOSED))
    run.write(REPLY, "RULINGS: 2\nJOB: e\n1. REACHES HIM\n2. TASK\n")
    assert hook(run, COMMIT) == (0, "")
    assert hook(run, f"git commit -m 'manage: run report 2026-11-22' -- ./tasks/RUNS.md ./{REPLY}") == (0, "")


@pytest.mark.parametrize("needs", ["- none.\n", PROPOSED])
def test_hook_allows_report_commit_with_no_five_part_item_and_no_ruling(run, needs):
    """Should allow the run report's commit with no advisor reply when Needs you holds no item of the five-part form."""
    run.write("tasks/RUNS.md", report(needs))
    assert hook(run, COMMIT_REPORT_ONLY) == (0, "")


def test_hook_refuses_report_commit_whose_newest_heading_has_no_time(run):
    """Should refuse the run report's commit when the newest run's heading holds no time, though the older run beneath it is in form."""
    run.write("tasks/RUNS.md", report(ITEM.replace("  - Recommended: yes\n", ""), time="%H:%M"))
    code, err = hook(run, COMMIT_REPORT_ONLY)
    assert code == 2 and "checks.py report-form cannot read tasks/RUNS.md" in err and "%H:%M" in err, err


def test_hook_refuses_report_commit_whose_newest_run_has_no_needs_you_section(run):
    """Should refuse the run report's commit when the newest run's Needs you heading is mistyped above a malformed item, rather than read it as a run with no item."""
    run.write("tasks/RUNS.md", report(ITEM.replace("  - Recommended: yes\n", "")).replace("### Needs you\n", "### Needs You\n", 1))
    code, err = hook(run, COMMIT_REPORT_ONLY)
    assert code == 2 and "checks.py report-form cannot read tasks/RUNS.md" in err and "'### Needs you'" in err, err


def test_hook_allows_report_commit_outside_run(repo):
    """Should allow the run report's commit when no run is active, even with a malformed item."""
    repo.write("tasks/RUNS.md", report("- something. Test 3: changes direction.\n"))
    assert hook(repo, COMMIT_REPORT_ONLY) == (0, "")


@pytest.mark.parametrize("command", ["git commit -m 'task 1: parked' -- tasks/001.json", "git add tasks/RUNS.md",
                                     "git commit -m 'note tasks/RUNS.md'", "cat tasks/RUNS.md"])
def test_hook_reads_only_the_commit_that_names_the_report(run, command):
    """Should leave alone, while a malformed report sits in the folder, every command that is not a git commit naming tasks/RUNS.md."""
    run.write("tasks/RUNS.md", report("- something. Test 3: changes direction.\n"))
    assert hook(run, command) == (0, "")


# --- the skill text -----------------------------------------------------------------------------

def test_skill_keeps_test_3_narrowed_and_sends_a_new_task_to_a_proposed_task():
    """Should keep test 3 as task 81 narrowed it, now a condition of permission, and say a problem a new task would fix is a Proposed task and not a question for the owner."""
    reasons = step("SKILL.md", "## What needs the owner: four reasons", "## What reaches the owner")
    assert ("change the outcome or scope of a task he has set Ready or that is Done, a task growing past its "
            "stated scope included; change `DECISIONS.md`") in reasons
    s = step("SKILL.md", "## What reaches the owner", "## Park, never ask")
    assert ("A problem that a new task would fix is no reason and not a question for the owner: it is a Proposed "
            "task, shown by its summary, which he answers with Ready, change or drop.") in s
    assert "what gets built next" not in reasons + s


def test_step_9_gives_every_item_five_parts_and_never_only_a_file_to_read():
    """Should have step 9 give every Needs you item but a Proposed task its five parts, and say an item never asks the owner only to read a file."""
    s = step("commands/manage.md", "## 9. End", "Tokens: `checks.py tokens` holds")
    for part in ["`Question:` the question, in one sentence he can answer with yes or no",
                 "`Recommended:` one answer, never two joined by or",
                 "`Leaves open:` one or two sentences on what the recommended answer removes, changes or commits",
                 "When there is nothing, the part says `nothing`; it is always there",
                 "`If you say no:` what changes",
                 "`Reason:` the name of the reason that holds and the condition of it that holds, then `Why:` "
                 "and your reason in one sentence"]:
        assert part in s, part
    assert ("An item never asks him only to read a file: it states the question the file raises, and names the "
            "file as where the evidence is.") in s
    assert "`checks.py report-form tasks/RUNS.md`" in s


def test_step_9_names_job_e_before_the_report_is_written():
    """Should have step 9 dispatch the advisor for job (e) before it writes the report, and only when the list holds an item."""
    s = step("commands/manage.md", "## 9. End", "```markdown")
    assert s.index("dispatch a fresh `manager-advisor` for job (e)") < s.index("Prepend this run to `tasks/RUNS.md`")
    assert "With an empty list, dispatch no advisor." in s
    assert "Parked tasks are not on the list" in s


def test_step_9_applies_each_ruling_saves_the_reply_and_commits_it_with_the_report():
    """Should have step 9 apply REACHES HIM, SETTLE and TASK as the notes say, save the reply word for word as tasks/advice/run-<date>-<time>.md, and commit it with the report while the run is active."""
    s = step("commands/manage.md", "## 9. End", "```markdown")
    assert "`REACHES HIM`: the item stays under Needs you." in s
    assert "`SETTLE`: take the option it names, and log it under Decided for you with the advisor's reason." in s
    assert ("`TASK`: when rule 2 of SKILL.md lets an agent create it, draft it as a Proposed task with its summary "
            "(Every task you draft, above)") in s
    assert "else it goes under Decided for you as not taken up, with the advisor's reason" in s
    assert "save the reply word for word as `tasks/advice/run-<date>-<time>.md`" in s
    assert ("git commit -m 'manage: run report <date>' -- tasks/RUNS.md tasks/advice/run-<date>-<time>.md") in s
    assert s.index("git commit -m 'manage: run report <date>'") < s.index("Then `checks.py run-end`")
    assert "On a first refusal, fix what its message names and commit again." in s
    assert ("On a second refusal, commit nothing and give the report, with the hook's message, in your final "
            "message") in s


def test_step_9_names_job_e_dispatch_its_tokens_and_the_files_a_second_refusal_leaves():
    """Should have the job (e) dispatch, which belongs to no task, start its description `run report:` and put its tokens on their own line, and have a second refusal leave the report's files uncommitted and named."""
    agents = step("commands/manage.md", "**Agents and tokens.**", "**The commit a reply read.**")
    assert ("The two dispatches that belong to no task are the advisor's job (f) of step 1 and job (e) of step 9: "
            "each description starts `run report:`") in agents
    s = step("commands/manage.md", "## 9. End", "```markdown")
    assert "described `run report: advisor (job e)`" in s
    assert "go on their own line under Tokens, outside the total" in s
    assert s.index("described `run report: advisor (job e)`") > s.index("`checks.py tokens` for the Tokens lines")
    assert ("Leave `tasks/RUNS.md`, the replies and each drafted task file as they are, uncommitted, and name them in "
            "that message: the next run's step 1 stops until they are committed or discarded.") in s
    assert "- run report advisor (job e): <n>, not in the total" in report_template()
    assert "or in job (e) one per item" in text("agents/advisor.md")


def test_closing_message_shows_needs_you_after_the_rulings():
    """Should have the closing message show Needs you as it stands after the advisor's rulings."""
    t = text("commands/manage.md")
    closing = t[t.index("Report in one message, the closing message to the owner"):]
    assert "Needs you as it stands after the advisor's rulings" in closing


def test_advisor_has_job_e_with_its_rulings_first_lines_and_items_it_never_settles():
    """Should give agents/advisor.md job (e) with its three rulings, the first lines of its reply, the items it never rules SETTLE on, and SKILL.md rule 7 six jobs."""
    e = step("agents/advisor.md", "## (e)", "## Never")
    for ruling in ["`REACHES HIM`", "`SETTLE: <option>`", "`TASK`"]:
        assert ruling in e, ruling
    assert "the option that is cheapest to undo" in e and "rule 2 of `.claude/skills/manage/SKILL.md`" in e
    assert ("Never rule `SETTLE` on an item of `permission` that is hard to undo or spends money (a deletion "
            "included), on the review tag at the task limit, or on a line a script printed for Needs you (a branch not deleted, a worktree not "
            "removed): rule `REACHES HIM`, and they reach him as they are.") in e
    a = text("agents/advisor.md")
    assert "first line `RULINGS: <k>`, k the number of items (job e)" in a and "`JOB: e`" in a
    assert "The brief names one job, (a) to (f)" in a
    rule7 = step("SKILL.md", "7. The advisor", "8. Tasks run side by side")
    assert "has six jobs" in rule7 and "(e) before the run report is written" in rule7
    assert "`tasks/advice/run-<date>-<time>.md`" in rule7


def test_skill_describes_report_form_and_the_hook_refusing_the_report_commit():
    """Should describe checks.py report-form and the hook's refusal of the run report's commit under What the scripts enforce."""
    s = step("SKILL.md", "## What the scripts enforce", "## Commands and agents")
    assert "`scripts/checks.py report-form <file>`" in s
    assert "the run report's commit, a `git commit` that names `tasks/RUNS.md`" in s


# --- task 111: Leaves open in the forms, the advisor and SKILL.md -----------------------------------

def test_forms_hold_leaves_open_after_the_recommendation():
    """Should have every five-part item of step 9's template, the Parked line and step 8's needs_you hold what a yes leaves open right after the recommendation."""
    needs = report_template()[report_template().index("### Needs you"):]
    items = [i for i in re.split(r"^(?=- )", needs, flags=re.M)[1:] if "(Proposed)" not in i.splitlines()[0]]
    assert len(items) >= 8
    for i in items:
        labels = [l.strip()[2:].split(":")[0] for l in i.splitlines()[1:]]
        assert labels == ["Question", "Recommended", "Leaves open", "If you say no", "Reason"], i
    parked = report_template()[report_template().index("### Parked"):report_template().index("### Needs you")]
    assert "Recommended: <answer>. Leaves open: <what a yes leaves open, or nothing>. If you veto:" in parked
    park = step("commands/manage.md", "## 8. Park", "## 9. End")
    assert ("`needs_you` holds, in this order, `question`, `recommendation`, `leaves_open` and `if_vetoed`: the "
            "question, then step 9's `Recommended:`, `Leaves open:` and `If you say no:`") in park
    assert "write the consequence it names into `leaves_open`" in park


def test_advisor_rules_on_leaves_open_in_jobs_b_and_e_and_returns_a_nothing_once():
    """Should have the advisor rule on Leaves open in jobs (b) and (e), and return an item once when the part says nothing and it can name a consequence."""
    b = step("agents/advisor.md", "## (b)", "## (c)")
    e = step("agents/advisor.md", "## (e)", "## What a yes leaves open")
    assert "rule on `leaves_open` (What a yes leaves open, below)" in b
    assert "Rule on each item's `Leaves open:` too (What a yes leaves open, below)" in e
    rule = step("agents/advisor.md", "## What a yes leaves open, jobs (b) and (e)", "## Never")
    assert "Rule on it as on the rest of the question" in rule
    assert ("When the part says `nothing` and you can name a consequence of the recommended answer, return it to "
            "the manager once, under **Returned:**") in rule
    assert "- **Returned:** for jobs b and e" in text("agents/advisor.md")
    s = step("commands/manage.md", "## 9. End", "```markdown")
    assert "For each item the reply returns under **Returned:**" in s


def test_skill_names_leaves_open_in_one_sentence():
    """Should have SKILL.md name the part once, in one sentence, for a park's needs_you and a Needs you item alike."""
    s = text("SKILL.md")
    sentence = ("Every question put to him, a park's `needs_you` and an item under Needs you alike, says after its "
                "recommended answer what that answer leaves open (`leaves_open`, `Leaves open:`)")
    assert s.count(sentence) == 1
    assert "four parts of step 9" not in s and "four-part form" not in s
