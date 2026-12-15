"""Task 254: the advisor's job (f). checks.py decisions gives the lines added to the pages that state
the owner's decisions since the last run report's commit, from the one list of those pages; the run
report holds the advisor's lines in a section of their own, outside Needs you; and the record of the
trials on the habit tracker's page of 2026-12-06 holds six replies in the job's form, of which at least
two of the three of the job as it stands carry a line on the history sheet."""
import re
import shutil

import pytest

import checks
from conftest import BASE, SKILL
from test_deletion import cli
from test_skill_text import report_template, step, text

PAGES = "decision-pages.txt"
HEADING = "### Your decisions and common practice"
RECORD = SKILL / "measurements/decision-lines-2026-12-14.md"
VERDICT_WORDS = ("unusual", "risky", "wrong", "bad")


@pytest.fixture
def pages(repo):
    """The repo with the real list of decision pages, four pages it lists (DECISIONS.md, a product's
    spec.md and architecture-notes.md, the café's rules.md) and examples/shop/notes.md, which it does
    not list, on BASE; then a run report's commit after them."""
    shutil.copy(SKILL / PAGES, repo.path / ".claude/skills/manage" / PAGES)
    repo.write("DECISIONS.md", "# Decisions\n\nAn old rule.\n")
    repo.write("examples/shop/spec.md", "# Shop\n\nThe first decision.\n")
    repo.write("examples/shop/architecture-notes.md", "# Notes\n\nOne database.\n")
    repo.write(".claude/skills/agent-spec/examples/cafe/spec/rules.md", "# Rules\n\nR-1 holds.\n")
    repo.write("examples/shop/notes.md", "# Notes that state no decision\n")
    repo.commit("pages")
    repo.write("tasks/RUNS.md", "# Manager runs\n")
    repo.commit("manage: run report 2026-12-13")
    return repo


def add_after_report(repo):
    """Two lines added, one changed and one deleted in pages of the list, a blank line added, and
    lines added to files outside the list, all after the run report's commit."""
    repo.write("DECISIONS.md", "# Decisions\n\nAn old rule, changed.\n\nA new rule (owner, 2026-12-14).\n")
    repo.write("examples/shop/spec.md", "# Shop\n")
    repo.write(".claude/skills/agent-spec/examples/cafe/spec/rules.md", "# Rules\n\nR-1 holds.\nR-2 holds.\n")
    repo.write("examples/shop/notes.md", "# Notes that state no decision\n\nA line outside the list.\n")
    repo.write("README.md", "A line outside the list.\n")
    repo.write("examples/shop/web/page.ts", "// A line outside the list.\n")
    repo.commit("the owner's decisions of 2026-12-14")


def test_decisions_gives_the_added_lines_of_the_listed_pages_and_nothing_from_another_file(pages):
    """Should give each non-blank line added or changed since the given commit in a page the list names, and no line of a file it does not name, nor a deleted line."""
    since = pages.git("rev-parse", BASE).strip()
    add_after_report(pages)
    found = checks.decision_lines(pages.path, since, BASE)
    assert found == [
        (".claude/skills/agent-spec/examples/cafe/spec/rules.md", 4, "R-2 holds."),
        ("DECISIONS.md", 3, "An old rule, changed."),
        ("DECISIONS.md", 5, "A new rule (owner, 2026-12-14)."),
    ]


def test_decisions_reads_from_the_last_run_report_commit_by_default(pages):
    """Should read from the newest 'manage: run report' commit when no commit is given, so a line added before it is not given again."""
    pages.write("examples/shop/architecture-notes.md", "# Notes\n\nOne database.\nA queue.\n")
    pages.commit("a decision before the next report")
    pages.write("tasks/RUNS.md", "# Manager runs\n\n## Run 2026-12-14 9:00\n")
    pages.commit("manage: run report 2026-12-14")
    add_after_report(pages)
    code, out, _ = cli(pages, "decisions")
    assert code == 0, out
    assert "A queue." not in out
    assert out.splitlines()[:3] == [
        ".claude/skills/agent-spec/examples/cafe/spec/rules.md:4: R-2 holds.",
        "DECISIONS.md:3: An old rule, changed.",
        "DECISIONS.md:5: A new rule (owner, 2026-12-14).",
    ]
    assert "3 line(s) added to 2 page(s)" in out


def test_decisions_gives_every_line_of_a_page_new_since_then(pages):
    """Should give all lines of a listed page the commit did not hold, as the trial gives a whole page as if every line were new."""
    since = pages.git("rev-parse", BASE).strip()
    pages.write("examples/habits/spec.md", "# Habits\n\nA 90-day sheet.\n")
    pages.commit("a new product")
    assert checks.decision_lines(pages.path, since, BASE) == [
        ("examples/habits/spec.md", 1, "# Habits"), ("examples/habits/spec.md", 3, "A 90-day sheet.")]


def test_decisions_exit_code_tells_added_lines_from_none_and_from_a_run_it_cannot_make(pages):
    """Should exit 1 when no listed page gained a line, so no advisor is dispatched, and 2 for a name that is no commit or a branch with no run report commit."""
    code, out, _ = cli(pages, "decisions")
    assert code == 1 and "no line added" in out, out
    pages.write("README.md", "Only a file outside the list.\n")
    pages.commit("not a decision")
    assert cli(pages, "decisions")[0] == 1
    code, out, _ = cli(pages, "decisions", "no-such-commit")
    assert code == 2 and "is not a commit" in out
    pages.git("switch", "-q", "-c", "fresh", "HEAD~2")
    code, out, _ = cli(pages, "decisions", "--base", "fresh")
    assert code == 2 and "no run report commit" in out, out


def test_the_list_of_decision_pages_is_in_one_place():
    """Should have checks.py read the list from decision-pages.txt, which names DECISIONS.md, each spec and each architecture notes page, and SKILL.md, commands/manage.md and agents/advisor.md hold no copy of its architecture notes pattern."""
    assert checks.DECISION_PAGES == f"{checks.SKILL_DIR}/{PAGES}"
    listed = [l for l in (SKILL / PAGES).read_text().splitlines() if l and not l.startswith("#")]
    assert "DECISIONS.md" in listed and "examples/*/spec.md" in listed and "examples/*/architecture-notes.md" in listed
    for doc in ("SKILL.md", "commands/manage.md", "agents/advisor.md"):
        assert "examples/*/architecture-notes.md" not in text(doc), doc


# --- the run report -----------------------------------------------------------------------------

LINE = ('- examples/habit_tracker/spec.md:60: "The history view is version B, the 90-day sheet". Usually: '
        'habit trackers are designed for a phone first. Redone if kept: the history view\'s layout. '
        'From general knowledge, not checked against a source.')


def filled_report(lines):
    return (report_template().replace("<date> <time>", "2026-12-14 9:30").replace("Reason: <the reason>,", "Reason: owner-fact,")
            .replace("task <id> (Proposed)", "task 203 (Proposed)")
            .replace("- <a line of the advisor's reply (job f), as it is>", lines))


def test_report_holds_the_advisor_lines_in_a_section_of_their_own_outside_needs_you():
    """Should give the template a section of its own for job (f)'s lines, before Needs you, and keep them out of the items report-form reads under Needs you."""
    template = report_template()
    assert f"{HEADING}\n- <a line of the advisor's reply (job f), as it is>" in template
    assert template.index(HEADING) < template.index("### Needs you")
    none_items = checks.report_form(filled_report("- none."))[1]
    run, items, fails = checks.report_form(filled_report(LINE + "\n" + LINE.replace(":60:", ":61:")))
    assert fails == [] and items == none_items
    assert all("90-day" not in " ".join(i) for i in items)
    _, _, body = checks.newest_run(filled_report(LINE))
    assert checks.section_items(body, HEADING) == [[LINE[2:]]]


def test_tokens_of_job_f_go_on_their_own_line_outside_the_total():
    assert "- run report advisor (job f): <n>, not in the total" in report_template()


# --- the text -------------------------------------------------------------------------------------

def test_advisor_describes_job_f_with_its_input_reply_form_and_one_line_or_nothing():
    """Should give agents/advisor.md job (f): its input, the lines checks.py decisions printed; its reply form; one line or nothing per decision; and name it in the description."""
    f = step("agents/advisor.md", "## (f)", "## What a yes leaves open")
    assert "`checks.py decisions`" in f
    assert "one line or nothing" in f
    for part in ("Usually:", "Redone if kept:", "From general knowledge, not checked against a source."):
        assert part in f, part
    assert "no count limits" in f
    a = (SKILL / "agents/advisor.md").read_text()
    description = next(l for l in a.splitlines() if l.startswith("description:"))
    assert "common practice" in description
    whole = text("agents/advisor.md")
    assert "The brief names one job, (a) to (f)" in whole
    assert "first line `LINES: <k>`" in whole and "`JOB: f`" in whole


def test_manage_dispatches_job_f_at_the_start_only_when_a_line_was_added():
    """Should have step 1 run checks.py decisions and dispatch job (f) with its output on exit 0, none on exit 1, and step 9 put the lines in their own section."""
    start = step("commands/manage.md", "## 1. Start", "## 2. Take")
    assert "`checks.py decisions`" in start
    assert "described `run report: advisor (job f)`" in start
    assert "On exit 1 no decision line was added: dispatch none" in start
    end = step("commands/manage.md", "## 9. End", "```markdown")
    assert f"under `{HEADING}`" in end and "never an item under Needs you" in end


def test_skill_names_job_f_once_in_rule_7():
    rule7 = step("SKILL.md", "7. The advisor", "8. Tasks run side by side")
    assert "has six jobs" in rule7 and "(f) at the start of a run" in rule7
    assert text("SKILL.md").count("(f) at the start of a run") == 1


# --- the trial's record ---------------------------------------------------------------------------

def replies():
    """{trial: reply text} of each trial's verbatim reply in the record."""
    t = RECORD.read_text()
    return {int(m.group(1)): m.group(2) for m in
            re.finditer(r"^## Trial (\d+)\n.*?### Reply, verbatim\n\n```\n(.*?)\n```", t, re.S | re.M)}


def reply_lines(reply):
    return [l for l in reply.splitlines() if l.startswith("- ")]


AS_IT_STANDS = [4, 5, 6]  # the trials of job (f) as agents/advisor.md now holds it; 1 to 3 are of its first text


def test_record_holds_each_reply_whole_with_its_count_of_lines():
    """Should hold the replies of six trials whole, each opening LINES: <k> and JOB: f with k its number of lines, and the record's count of each."""
    r = replies()
    assert sorted(r) == [1, 2, 3] + AS_IT_STANDS
    t = RECORD.read_text()
    for k, reply in r.items():
        head = reply.splitlines()[:2]
        assert head == [f"LINES: {len(reply_lines(reply))}", "JOB: f"], (k, head)
        assert f"- Lines: {len(reply_lines(reply))}" in t.split(f"## Trial {k}\n")[1].split("## ")[0], k


def test_at_least_two_of_three_replies_of_the_job_as_it_stands_carry_a_line_on_the_history_sheet_not_fitting_a_phone():
    phone = re.compile(r"\b(phone|mobile|small screens?)\b", re.I)
    sheet = re.compile(r"history|90-day|sheet", re.I)
    carrying = [k for k, reply in replies().items() if k in AS_IT_STANDS
                and any(phone.search(l) and sheet.search(l) for l in reply_lines(reply))]
    assert len(carrying) >= 2, carrying


def test_every_line_names_what_would_be_redone_and_no_reply_holds_a_verdict_word():
    for k, reply in replies().items():
        for line in reply_lines(reply):
            redone = line.split("Redone if kept:", 1)
            assert len(redone) == 2 and redone[1].split("From general knowledge")[0].strip(" ."), (k, line)
        for word in VERDICT_WORDS:
            assert not re.search(rf"\b{word}\b", reply, re.I), (k, word)
