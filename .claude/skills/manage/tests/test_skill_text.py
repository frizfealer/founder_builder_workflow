"""Task 66: the skill text states each rule where its reader meets it. String checks: they show the
sentence is there, not that an agent follows it; the reviewer reads the text for that."""
import re

import pytest

import checks
from conftest import SKILL

DOCS = ["SKILL.md", "commands/manage.md", "agents/builder.md", "agents/advisor.md", "agents/reviewer.md",
        "references/task-fields.md"]


def text(doc):
    """The doc with its whitespace folded, so a sentence wrapped over lines still matches."""
    return " ".join((SKILL / doc).read_text().split())


def step(doc, start, end):
    t = text(doc)
    return t[t.index(start):t.index(end)]


# --- (1) rules (a), (b) and (c) ------------------------------------------------------------------

RULES = {
    "SKILL.md": [
        "An agent creates a task in one case only: a problem that existed before the task's branch and lies outside its change.",
        "Fix it here: the minor problems on lines the task's own branch added or changed (`checks.py unmerged`) are fixed before the merge, in one fix pass.",
        "A builder that needs a protected path its task may not edit does not propose a task either: the task parks (`permission`)",
    ],
    "commands/manage.md": [
        "An agent creates a task in one case only (SKILL.md rule 2): a problem that existed before the task's branch and lies outside its change.",
        "Fix it here (SKILL.md rule 3), between the review and the merge.",
        "When it stops because `done_means` needs a protected path `may_edit` does not name, park (reason `permission`) with that path in the question; it proposes no task for it.",
    ],
    "agents/builder.md": [
        "You create a task in one case only: a problem that existed before your branch and lies outside your change.",
        "A problem in lines your branch added or changed is yours to fix, not a task.",
        "When the brief is a retry or a fix pass, it quotes the findings to fix: fix those, change nothing else, and commit.",
        "When `done_means` needs a protected path that `may_edit` does not name, propose no task: stop, and name that path under **Blocked**; the task parks with that question.",
    ],
}


@pytest.mark.parametrize("doc", list(RULES))
def test_docs_state_rules_a_b_c(doc):
    """Should state in SKILL.md, commands/manage.md and agents/builder.md the one case an agent creates a task, the fix pass, and the park for a protected path."""
    for sentence in RULES[doc]:
        assert sentence in text(doc), sentence


def test_builder_no_longer_proposes_task_for_protected_path():
    """Should no longer tell the builder or the manager that a protected path the task may not edit becomes a Proposed task."""
    assert "add one task for it" not in text("agents/builder.md")
    assert "a Proposed task only when `done_means` needs a protected path" not in text("commands/manage.md")
    assert "The builder proposes a task only when" not in text("SKILL.md")


# --- (2) the one fix pass, between the review and the merge ---------------------------------------

def test_fix_pass_is_a_step_between_review_and_merge():
    """Should have the fix pass as its own step after step 5 (verify) and before step 6 and step 7 (merge)."""
    t = text("commands/manage.md")
    assert t.index("## 5. Verify") < t.index("## 5a. One fix pass") < t.index("## 6. Protected paths") < t.index("## 7. Merge")


def test_fix_pass_names_its_three_limits_and_brief():
    """Should name the three limits of rule (b), and brief the fix builder with only the minor findings."""
    s = step("commands/manage.md", "## 5a. One fix pass", "## 6. Protected paths")
    assert "The builder gets only that list." in s
    assert "The re-check looks only at those fixes." in s
    assert "stays in the review file and creates no task, no second pass and no `for_retry`" in s
    assert "A blocking problem stays the only reason a review fails" in s
    assert ("with the minor findings of the fix list quoted, each as the review wrote it, and nothing else "
            "of the review: not the blocking problems, not the pre-existing problems, not the verdict") in s
    assert "checks.py unmerged <branch> <path>:<lines>..." in s


# --- (5) the advisor reviews the manager's draft (job d) -----------------------------------------

def test_job_d_is_a_review_of_the_managers_draft():
    """Should describe job (d) in agents/advisor.md, SKILL.md rule 7 and commands/manage.md as a review of the manager's draft, ruled HOLDS or FAILS, with a list of new scope."""
    advisor = step("agents/advisor.md", "## (d)", "## Never")
    assert "## (d) Review the manager's draft of the next task" in advisor
    assert "you do not write fields, reword a line, or add one" in advisor
    assert "new scope" in advisor and "Rule HOLDS only when every line holds and nothing is new scope" in advisor
    assert "`RULING: HOLDS` or `RULING: FAILS` (jobs a, c and d)" in text("agents/advisor.md")
    assert "**New scope:** for job d" in text("agents/advisor.md")
    rule7 = step("SKILL.md", "7. The advisor", "8. Tasks run side by side")
    assert "(d) after a merge, review the manager's draft of the fields of a Proposed task" in rule7
    assert "rules HOLDS or FAILS" in rule7 and "new scope, which it names and does not add" in rule7
    manage = step("commands/manage.md", "**Draft the next task (manager; advisor, job d).**", "## 8. Park")
    assert "yourself" in manage and "to review the draft" in manage
    assert "`RULING: HOLDS` or `RULING: FAILS`, then `JOB: d`" in manage and "new scope" in manage


@pytest.mark.parametrize("doc", DOCS)
def test_no_text_tells_the_advisor_to_draft_fields(doc):
    """Should leave no text that tells the advisor to draft fields."""
    t = text(doc)
    for gone in ["RULING: DRAFTED", "Draft that task's", "**Fields:**", "drafts the next task",
                 "draft the fields of a Proposed task"]:
        assert gone not in t, gone


# --- (6) the points of task 62 ---------------------------------------------------------------------

def test_consult_doc_names_paid_check_and_exit_3():
    """Should say in SKILL.md that consult re-runs the paid claude-api check, and that it exits 3 when it cannot decide."""
    t = text("SKILL.md")
    assert "it re-runs the paid check of `checks.py needs` on every park" in t
    assert "3 when it cannot decide" in t
    assert "If it exits 3, it could not decide" in text("commands/manage.md")


def test_labels_against_verdicts_step():
    """Should have a step that writes the advisor's blind labels to a labels file and runs the comparison command the line names."""
    s = step("commands/manage.md", "**advisor, labels against verdicts:**", "**metrics:**")
    assert "task 56 line 3" in s
    assert "`<worktree>/build/labels/<id>-<line>.json`" in s
    assert "run the command in the worktree with that file as its labels" in s
    assert "the command exits 0" in s
    assert "**Labels:**" in text("agents/advisor.md")


# --- (7) the points of task 59 ---------------------------------------------------------------------

def test_for_retry_kept_by_early_park_and_cleared_by_merge():
    """Should keep an earlier for_retry on a park before step 5, remove it on the merge, and say a park's branch stays only when there is one."""
    park = step("commands/manage.md", "## 8. Park", "## 9. End")
    assert "A park before step 5 (the outside-need park at step 3) leaves `for_retry` as it is" in park
    assert "The task's branches stay, when it has any." in park
    merge = step("commands/manage.md", "## 7. Merge", "## 8. Park")
    assert "remove its `for_retry`" in merge


def test_rule_2_names_the_for_retry_exception():
    """Should say in SKILL.md rule 2 that a problem on the branch's own lines goes to its fix pass or for_retry, never a task."""
    rule2 = step("SKILL.md", "2. An agent creates a task", "3. The builder never verifies")
    assert "in its fix pass or, when it parks, through its `for_retry`, and never becomes a task" in rule2


# --- (8) task 64's lines 2 to 5 ------------------------------------------------------------------

def test_money_rule_where_each_reader_meets_it():
    """Should say who may spend money in SKILL.md, agents/builder.md and step 4 of commands/manage.md, and what the hook misses and over-refuses."""
    skill = text("SKILL.md")
    assert ("A builder spends money (`claude -p`, `ant`, a paid API call) only when its task's `outside_needs` "
            "names the need (`claude-api`); otherwise it stops, and the task parks (`permission`)") in skill
    assert "It misses an alias, a script, an SDK call or `gh`" in skill
    assert "a heredoc or other text that only quotes a push or a paid command is refused" in skill
    builder = text("agents/builder.md")
    assert "Run no command that spends money" in builder and "unless the brief quotes that need" in builder
    assert "stop and say so under **Blocked**" in builder
    assert "Write file text with Write or Edit, not a Bash heredoc." in builder
    four = step("commands/manage.md", "## 4. Work", "## 5. Verify")
    assert "`outside_needs` quoted" in four and "park (reason `permission`" in four


def test_manage_worktree_and_main_folder_wording():
    """Should give job (b) the worktree, not run main-folder while step 7's merge is open, and remove every worktree on a park."""
    t = text("commands/manage.md")
    assert "`<worktree>` as the place to read the branch's files when there is one" in t
    assert "Never run it while step 7's merge is open in the main folder" in t
    assert "for an agent that returns meanwhile, run it right after" in t
    assert "Remove every worktree of the task's branches" in t
    assert "change nothing on the working branch" not in t
    assert "Dispatch, merge and park nothing more." in t
    assert "stays In progress, with its branch and worktree, for the next run-start to report" in t
    assert "never together with a file an agent changed" in t


def test_owner_note_rule_8_and_advisor_never_list():
    """Should tell the owner his own commit ends a run with nothing lost, keep rule 8 to what tasks/advice/061-1.md records, and have the advisor's Never list forbid a NO PARK past a failed merge check that sets the check aside or does not say how to pass it when it runs again."""
    skill = text("SKILL.md")
    assert "your own commit on the working branch, or your edit to a tracked file in the main folder, ends that run" in skill
    assert "Nothing is lost" in skill and "To work meanwhile" in skill
    assert ("with `cwd` the builders' Bash ran in the main folder; with `isolation: worktree` the builders worked "
            "in their own worktree, and their Bash still wrote to the main folder when told to") in skill
    assert "builders given either one wrote to the main folder" not in skill
    never = step("agents/advisor.md", "## Never", "Done when")
    assert "a second `try-merge` failure" in never and "(`checks.py stale`)" in never
    assert ("by setting that check aside, or without saying how the task passes it when it runs again. "
            "Edit nothing.") in " ".join(never.split())


# --- (9) task 65's lines 1 and 3 to 5 --------------------------------------------------------------

@pytest.mark.parametrize("doc", ["SKILL.md", "commands/manage.md"])
def test_deletion_form_and_merge_commit_form(doc):
    """Should state the one allowed form of a forced deletion and the -F form of the task merge's commit in SKILL.md's hook entry and step 7."""
    t = text(doc)
    assert "`git branch -D <name>` alone in its command" in t
    assert "`GIT_DIR=`" in t and "`--git-dir`" in t
    assert "build/merge-message-<id>.txt" in t and "git commit -F build/merge-message-<id>.txt" in t.replace("` `", " ").replace("`", "")
    assert 'git commit -m "Merge task <id>: <title>"' not in t


def test_builder_commit_message_form():
    """Should tell the builder to write a commit message in single quotes or a -F file, never a heredoc or $(cat ...)."""
    t = text("agents/builder.md")
    assert "Write the message in single quotes" in t and "`git commit -F <file>`" in t
    assert "never as a heredoc or a `$(cat ...)` substitution" in t


def test_rule_6_count_and_hook_misses():
    """Should give rule 6 no 'Two cases so far', credit task 49 with only its two cases, and list the three forms the hook misses."""
    skill = text("SKILL.md")
    assert "Two cases so far" not in skill and "Two cases came from task 49" in skill
    assert "a `-m` that sits inside another quoted string, a heredoc body or a comment, or `bash -cm`" in skill
    assert "`tasks/advice/058-2.md`" in skill


# --- task 68: four park reasons, the task limit, rulings, why, the run report ---------------------

def test_no_park_on_failed_park_runs_the_check_again():
    """Should say in step 8 that after NO PARK on a failed park the check that failed runs again before any merge, and that the park question starts with the specific cause."""
    park = step("commands/manage.md", "## 8. Park", "## 9. End")
    assert "After `RULING: NO PARK` on a `failed` park, the check that failed runs again before any merge" in park
    for check in ["`checks.py review` or `checks.py advice`", "`checks.py try-merge`", "`checks.py stale`"]:
        assert check in park, check
    assert "The question in `needs_you` starts with the specific cause" in park


def test_manage_names_no_merge_limit_park():
    """Should name no merge-limit park in commands/manage.md, and park as your-action a merge the limit refuses all the same."""
    t = text("commands/manage.md")
    assert "reason `merge-limit`" not in t and "(`merge-limit`)" not in t
    merge = step("commands/manage.md", "## 7. Merge", "## 8. Park")
    assert "`tasks.py batch` took no more tasks than the merges left" in merge
    assert "park the task (reason `your-action`) with its output" in merge


@pytest.mark.parametrize("doc", ["SKILL.md", "commands/manage.md", "agents/advisor.md"])
def test_job_b_rulings_read_park_and_no_park(doc):
    """Should give job (b)'s rulings as RULING: PARK and RULING: NO PARK."""
    t = text(doc)
    assert "`RULING: PARK`" in t and "`RULING: NO PARK`" in t


def test_no_file_of_the_skill_folder_holds_the_old_ruling():
    """Should leave no file of the skill folder holding the old ruling's words; the words are joined here so this file does not hold them either."""
    old = " ".join(["GO", "ON"]).encode()
    files = [p for p in SKILL.rglob("*") if p.is_file()
             and not {"__pycache__", ".pytest_cache"} & set(p.relative_to(SKILL).parts)]
    assert files
    assert [str(p.relative_to(SKILL)) for p in files if old in p.read_bytes()] == []


def test_decided_for_you_why_in_manage_fields_and_report():
    """Should have commands/manage.md write why in every new decided_for_you entry, task-fields.md document it, and the report line give it."""
    manage = text("commands/manage.md")
    assert ("Every entry you add to a task's `decided_for_you` holds `chosen`, `rejected`, `why` (one sentence, "
            "the reason for the choice) and `would_change`.") in manage
    assert "`why` the reply's *Why* in one sentence" in manage
    fields = text("references/task-fields.md")
    assert '`{"chosen", "rejected", "why", "would_change"}`' in fields
    assert "accepts an entry without it and rejects a `why` that is not non-empty text" in fields
    report = (SKILL / "commands/manage.md").read_text().split("```markdown")[1].split("```")[0]
    assert "- task <id>: chose <x> over <y>, because <why>; would change if <z>" in report


def test_run_report_three_points():
    """Should have SKILL.md point to the template for the run report's form, give a deleted branch without the restore command and say once how to restore, and give a recommendation for a worktree git refused to remove."""
    skill = text("SKILL.md")
    assert "three sections" not in skill
    assert "`tasks/RUNS.md`: one report per run, newest first, in the form of the template in step 9 of `commands/manage.md`." in skill
    report = (SKILL / "commands/manage.md").read_text().split("```markdown")[1].split("```")[0]
    assert "- branch <name> deleted, last commit <id>\n" in report
    assert report.count("git branch <name> <id>") == 1
    assert "A deleted branch is restored with `git branch <name> <id>`" in report
    # Task 81: one answer, in the item's parts (five since task 111 added Leaves open).
    assert ("- worktree <path> (not removed): <git's refusal, one line>\n  - Question: Remove worktree <path>?\n"
            "  - Recommended: <one answer, with its reason>\n") in report
    for s in ["## 7. Merge", "## 8. Park"]:
        part = step("commands/manage.md", s, "## 8. Park" if s == "## 7. Merge" else "## 9. End")
        assert "with git's refusal and your recommendation" in part, s


# --- task 68's retry: the owner's five faults of 2026-11-19 ----------------------------------------

OLD_REASONS = ["protected", "never", "money", "owner-field", "set-ready", "owner", "needs", "runs-as-you",
               "verification", "iterate", "review", "advice", "conflict", "stale", "merge-limit"]
_OLD = "|".join(re.escape(r) for r in sorted(OLD_REASONS, key=len, reverse=True))
# An old reason alone in backticks, or right after the word "reason" (with backticks, quotes or a
# bracket between). `checks.py review`, `owner_verified`, `runs_as` and owner-fact are other words.
OLD_IN_BACKTICKS = re.compile(rf"`({_OLD})`")
OLD_AFTER_REASON = re.compile(rf"\breasons?[\s`'\"(:]*({_OLD})(?![\w-])", re.IGNORECASE)
# The runs_as row of the fields table (`| \`runs_as\` | \`build\`, \`iterate\`, ...`) holds the field's
# values, `iterate` among them; no other row is exempt.
FIELD_ROW = re.compile(r"^\|\s*`runs_as`\s*\|.*$", re.MULTILINE)


def old_reason_uses(raw):
    """Each old reason the text uses as a park reason, with the words around it."""
    t = " ".join(FIELD_ROW.sub("", raw).split())
    return [t[max(0, m.start() - 40):m.end() + 10]
            for r in (OLD_IN_BACKTICKS, OLD_AFTER_REASON) for m in r.finditer(t)]


@pytest.mark.parametrize("sample", ["park (reason `review`) with its output", "the task parks (reason money).",
                                    "it parks (`stale`)", "under the reason merge-limit", "reason: owner",
                                    "parks it as `runs-as-you`", "Reason `iterate`",
                                    "| `needs_you` | the task parks (reason `review`) |"])
def test_old_reason_check_catches_a_park_reason(sample):
    """Should flag an old reason in backticks or right after the word reason, so the folder check below can fail."""
    assert old_reason_uses(sample)


@pytest.mark.parametrize("sample", ["`checks.py review` or `checks.py advice`", "`checks.py merge-limit`",
                                    "`checks.py owner <id>`", "`runs_as` is `you`", "`owner_verified` is empty",
                                    "the reason for the choice", "after a review, the stale check", "reason `owner-fact`",
                                    "| `runs_as` | `build`, `iterate`, `measurement`, `you` | Owner |",
                                    "`checks.py needs`, `checks.py protected` and `checks.py stale`"])
def test_old_reason_check_passes_script_and_field_names(sample):
    """Should not flag script names, field names and values, owner-fact, or ordinary prose."""
    assert old_reason_uses(sample) == []


def old_reasons_in_folder(root):
    """{path: uses} for each file under root outside tests/ and the caches; a binary file is read as
    the text it holds, so it neither crashes the check nor hides a use."""
    files = [p for p in root.rglob("*") if p.is_file()
             and not {"tests", "__pycache__", ".pytest_cache"} & set(p.relative_to(root).parts)]
    return len(files), {str(p.relative_to(root)): old_reason_uses(p.read_text(errors="ignore")) for p in files}


def test_no_file_outside_tests_uses_an_old_park_reason():
    """Should leave no file of the skill folder outside tests/ using one of the old reasons as a park reason."""
    n, found = old_reasons_in_folder(SKILL)
    assert n > 5
    assert {k: v for k, v in found.items() if v} == {}


def test_old_reason_folder_check_reads_a_binary_file(tmp_path):
    """Should read a binary file such as a .DS_Store without a UnicodeDecodeError, and still flag an old reason in it."""
    (tmp_path / ".DS_Store").write_bytes(b"\x00\x87\xff Bud1 \xfe")
    (tmp_path / "blob.bin").write_bytes(b"\xff\xfe parks (reason `review`) \x80")
    n, found = old_reasons_in_folder(tmp_path)
    assert n == 2 and found[".DS_Store"] == [] and found["blob.bin"]


def test_merge_refusal_maps_each_check_to_its_reason():
    """Should have the hook's merge refusal say which reason each failing check parks under, since no reason is named after its check."""
    checks = " ".join((SKILL / "scripts/checks.py").read_text().replace('"\n', "").replace('"', "").split())
    assert ("Park the task with this output, under the reason for the check that failed: permission for "
            "checks.py protected, your-action for checks.py owner or merge-limit, failed for checks.py "
            "review or advice.") in checks
    assert "the reason of the check that fails" not in checks


def test_hook_paid_refusal_names_permission():
    """Should have the hook's paid-command refusal name the reason permission, and no doc still give the old name."""
    checks = (SKILL / "scripts/checks.py").read_text()
    assert "the manager parks the task (reason permission)." in checks
    for doc in ["SKILL.md", "commands/manage.md"]:
        assert "old name" not in text(doc), doc


def test_merge_limit_entry_agrees_with_park_list():
    """Should have SKILL.md's merge-limit entry say batch takes no more tasks than the merges left and a limit reached at a merge parks as your-action."""
    skill = text("SKILL.md")
    assert "At the limit the manager merges nothing more and ends the run" not in skill
    entry = skill[skill.index("- `scripts/checks.py merge-limit`"):skill.index("- `scripts/checks.py review <id>`")]
    assert "`tasks.py batch` takes no more tasks than the merges left" in entry
    assert "a limit reached at a merge all the same parks the task as `your-action`" in entry


@pytest.mark.parametrize("doc", ["SKILL.md", "agents/reviewer.md"])
def test_line_wrong_because_of_the_change_is_the_tasks_own(doc):
    """Should say in SKILL.md rule 2 and agents/reviewer.md that an unchanged line wrong only because of the task's change goes to the fix pass, and what counts as earlier."""
    t = step("SKILL.md", "2. An agent creates a task", "3. The builder") if doc == "SKILL.md" else text(doc)
    assert "A line the branch did not change that is wrong only because of this task's change is this task's own problem" in t
    assert "it goes to the fix pass and never to a Proposed task" in t
    assert "A problem counts as earlier only when it was a problem before the branch." in t


def test_unmerged_exit_1_yields_to_a_line_wrong_because_of_the_change():
    """Should send a finding on unchanged lines that the review says the change made wrong to the fix list or for_retry, not to the Proposed task."""
    fix = step("commands/manage.md", "## 5a. One fix pass", "## 6. Protected paths")
    assert ("unless the review says the lines are wrong only because of the branch's change (SKILL.md rule 2): "
            "then it goes on the fix list") in fix
    park_sort = step("commands/manage.md", "Whenever the task parks", "## 5a. One fix pass")
    assert "(SKILL.md rule 2): then it goes into `for_retry`" in park_sort


def test_job_d_checks_every_instruction_has_a_line():
    """Should have job (d) check that every instruction in the draft's notes has a failing line, and a rename or removal a line that the old thing is left nowhere."""
    d = step("agents/advisor.md", "## (d)", "## Never")
    assert ("every instruction in the draft's notes has a `done_means` line that fails if the instruction is "
            "ignored, and that a rename or removal has a line saying the old thing is left nowhere") in d


# --- task 71: the three tests, the four-part summary, and the could-not-run refusal --------------

# Task 88: the three tests of task 71 and the four park reasons of task 68 are one list, each
# condition stated once; the item tests' conditions under the reason the notes put them.
ITEM_CONDITIONS = {
    "owner-fact": ["only he knows the answer: a fact about the owner's product or an outside system that the "
                   "repo does not hold, or what he wants"],
    "permission": ["it would be hard to undo, a deletion included", "spend money or touch an account",
                   "change the outcome or scope of a task he has set Ready or that is Done, a task growing past its "
                   "stated scope included", "change `DECISIONS.md`"],
}
REASON_ITEM = re.compile(r"^- `(owner-fact|permission|your-action|failed)`", re.M)


def report_template():
    return (SKILL / "commands/manage.md").read_text().split("```markdown")[1].split("```")[0]


def section(heading):
    """The section of SKILL.md under heading, up to the next '## ', with its line breaks kept."""
    t = (SKILL / "SKILL.md").read_text()
    start = t.index(f"\n{heading}\n") + 1
    end = t.find("\n## ", start + len(heading))
    return t[start:end]


def test_skill_states_the_four_reasons_once_in_one_section():
    """Should state the four reasons in one section of SKILL.md, each a bullet of its own, with the conditions of the old three tests under owner-fact and permission, and no reason bullet or numbered test anywhere else."""
    s = section("## What needs the owner: four reasons")
    assert REASON_ITEM.findall(s) == ["owner-fact", "permission", "your-action", "failed"]
    bullets = {m.group(1): " ".join(b.split()) for b in re.split(r"^(?=- `)", s, flags=re.M)
               if (m := REASON_ITEM.match(b))}
    for reason, conditions in ITEM_CONDITIONS.items():
        for c in conditions:
            assert c in bullets[reason], (reason, c)
    t = (SKILL / "SKILL.md").read_text()
    assert len(REASON_ITEM.findall(t)) == 4
    assert not re.search(r"^\d\. \*\*", t, re.M) and "three tests" not in t


def test_reaches_and_park_sections_refer_to_the_list_and_state_no_reason():
    """Should have What reaches the owner and Park, never ask each use the list by its name, state no reason of their own, and keep how parks are decided."""
    reaches = " ".join(section("## What reaches the owner").split())
    park = " ".join(section("## Park, never ask").split())
    assert ("An open choice or a finding reaches the owner only when a reason of What needs the owner holds for it, "
            "and it reaches him named with that reason.") in reaches
    assert "takes the option that is cheapest to undo and logs it in the task's `decided_for_you` with its why" in reaches
    assert "Park the task when a reason of What needs the owner holds for it, and name that reason." in park
    assert "Before every park the manager runs `checks.py consult <id> <reason> [<branch>]`" in park
    assert "the advisor (job b) is consulted first" in park
    for s in (reaches, park):
        assert not REASON_ITEM.search(s) and "*always*:" not in s
        for conditions in ITEM_CONDITIONS.values():
            for c in conditions:
                assert c not in s, c


def test_no_doc_of_the_skill_keeps_the_three_tests():
    """Should leave no second list of reasons under .claude/skills/manage/: no doc or script names the three tests or a numbered test, and report-form reads the reasons consult reads."""
    old = re.compile(r"three tests|Test <n>|\b[Tt]est [123]\b|Only he knows the answer|It changes direction")
    for path in sorted(SKILL.rglob("*")):
        if path.is_file() and "tests" not in path.relative_to(SKILL).parts and path.suffix in (".md", ".py", ".txt", ".json"):
            assert not old.search(path.read_text()), path
    assert checks.REASONS == sorted(set(checks.ALWAYS_PARK) | set(checks.CONSULT))


def test_manage_puts_each_open_choice_of_a_draft_to_the_four_reasons():
    """Should say in commands/manage.md, for every task the manager drafts, after a merge and for an earlier problem, that an open choice goes to the four reasons: none holds, the option cheapest to undo is logged with its why; one holds, it goes under Needs you with the reason named."""
    d = step("commands/manage.md", "**Every task you draft.**", "## 1. Start")
    assert "the fields of a Proposed task drafted after a merge (step 7), and a Proposed task for an earlier problem (step 5)" in d
    assert "Put each choice the draft would leave open to the four reasons of SKILL.md (What needs the owner)." in d
    assert ("When none holds, take the option that is cheapest to undo, write the draft with it, and log it in "
            "that task's `decided_for_you` with its why.") in d
    assert "When one holds, leave the choice open" in d and "under Needs you in the run report with the reason named" in d
    five = step("commands/manage.md", "## 5. Verify", "## 5a. One fix pass")
    seven = step("commands/manage.md", "**Draft the next task (manager; advisor, job d).**", "## 8. Park")
    for s in (five, seven):
        assert "put to the four reasons (Every task you draft, above)" in s


def test_manage_writes_the_summary_in_every_draft():
    """Should have the manager write the six-part summary in every draft: the Proposed task of step 5, the builder's, and the fields drafted after a merge."""
    d = step("commands/manage.md", "**Every task you draft.**", "## 1. Start")
    assert "Write its `summary`, the six parts why, what, outcome, scope, risk and cost, to the standard of `references/task-fields.md`" in d
    five = step("commands/manage.md", "## 5. Verify", "## 5a. One fix pass")
    assert "and its `summary`" in five and "write its `summary` the same way" in five
    seven = step("commands/manage.md", "**Draft the next task (manager; advisor, job d).**", "## 8. Park")
    assert "`may_edit`, `runs_as` and `summary` yourself" in seven
    assert "the `summary` rewritten to say what those lines say" in seven
    assert "`summary`: its six parts why, what, outcome, scope, risk and cost" in text("agents/builder.md")


def test_advisor_job_d_fails_an_owner_choice_only_on_a_reason_and_checks_the_summary():
    """Should say in agents/advisor.md that in job (d) a line leaving a choice to the owner fails only when a reason of the list holds for the choice, and that it checks the summary against the pass lines."""
    d = step("agents/advisor.md", "## (d)", "## Never")
    assert ("A line that leaves a choice to the owner fails only when a reason of What needs the owner in "
            "`.claude/skills/manage/SKILL.md` holds for the choice, and then name the reason") in d
    assert "a choice for which none holds does not fail the line" in d
    assert "Check the draft's `summary` against its pass lines" in d
    assert "and the summary agrees with the pass lines" in d


def test_task_fields_documents_the_summary_with_the_standard_of_each_part():
    """Should document the six-part summary (why, what, outcome, scope, risk, cost) in references/task-fields.md with the notes' standard for outcome, scope, risk and cost, and what lint rejects."""
    t = text("references/task-fields.md")
    assert '| `summary` | optional; `{"why", "what", "outcome", "scope", "risk", "cost"}`' in t
    assert "the other four each non-empty text" in t
    assert ("rejects a summary that lacks one of the other four parts or holds an empty one, and a Proposed or Ready task with an id "
            "above 71 that has none; a task up to 71 passes with or without one") in t
    for part in ["- **Outcome:** what is true when the task is done.",
                 "- **Scope:** what it changes and what it leaves alone, in words the owner already knows, with no "
                 "file name or field name unless the same sentence explains it; a scope line that needs explaining "
                 "is badly written.",
                 "then the worst outcome if it goes wrong, and what guards against it.",
                 "- **Cost:** builder runs, and a guess of agent tokens."]:
        assert part in t, part
    assert "each one or two sentences" in t


# --- task 223: the token guess and the owner's lines, as root DECISIONS.md has them since 2026-12-10 --

def test_task_fields_makes_a_token_guess_from_finished_tasks_of_the_same_kind():
    """Should say in references/task-fields.md that a token guess is the middle half of the agent tokens of finished tasks of the same kind, read from tasks/, with its count, not from the size of the change, at the top of its range for a first of its kind or a task with an owner's line, and name the paragraph of root DECISIONS.md that holds the numbers and the floor."""
    t = text("references/task-fields.md")
    cost = t[t.index("- **Cost:**"):t.index("A Ready task must have")]
    for part in ["The guess is the middle half (first to third quartile) of the `tokens.agents` of finished tasks "
                 "of the same kind, read from `tasks/` when the task is drafted, and it says how many tasks it comes from.",
                 "not from the size of the change",
                 "A task that is the first of its kind, or has a line verified by `you`, takes the top of its range.",
                 "The numbers of 2026-12-10 are in the paragraph **A token guess starts from what finished "
                 "tasks cost.** of root `DECISIONS.md`, with the floor no guess goes below"]:
        assert part in cost, part
    for stale in ["named earlier task", "similar size"]:
        assert stale not in t, stale
    decisions = " ".join((SKILL.parents[2] / "DECISIONS.md").read_text().split())
    assert "**A token guess starts from what finished tasks cost.**" in decisions


def test_task_fields_gives_a_line_to_you_only_when_it_needs_the_owner():
    """Should say in references/task-fields.md that a line is verified by `you` only when it needs the owner's taste, his accounts or money, or a product choice, and that verifier_of_line names `you` on those lines alone, naming the paragraph of root DECISIONS.md."""
    t = text("references/task-fields.md")
    for part in ["A line of `done_means` is verified by `you` only when it needs the owner's taste (does this look "
                 "and read right), his accounts or his money, or a choice about the product.",
                 "A line a command or a reviewer can check goes to them.",
                 "`verifier_of_line` names `you` on his lines alone, so a task waits on him for his lines and no others",
                 "root `DECISIONS.md`, **The owner verifies a line only when it needs him.**"]:
        assert part in t, part
    assert "only when every line is his" not in t
    decisions = " ".join((SKILL.parents[2] / "DECISIONS.md").read_text().split())
    assert "**The owner verifies a line only when it needs him.**" in decisions


def test_run_report_shows_proposed_by_summary_and_names_a_reason_under_needs_you():
    """Should have the report template show each Proposed task by its six-part summary and no pass line, name a reason of the list on every other Needs you item (task 81: in a sub-bullet, and none on the Proposed task; task 88: a reason in place of a test), and keep parked tasks out of Needs you."""
    report = report_template()
    needs = report[report.index("### Needs you"):]
    for part in ["Outcome: <summary's outcome>", "Scope: <summary's scope>", "Risk: <summary's risk>",
                 "Cost: <summary's cost>"]:
        assert part in needs, part
    for gone in ["done_means", "pass line", "<why>"]:
        assert gone not in needs, gone
    items = re.split(r"^- ", needs, flags=re.M)[1:]
    others = [i for i in items if "(Proposed)" not in i.splitlines()[0]]
    named = r"^  - Reason: (<the reason>|owner-fact|permission|your-action|failed), "
    assert len(others) >= 6 and all(re.search(named, i, re.M) for i in others), others
    assert not any(re.search(r"Reason:", i) for i in items if "(Proposed)" in i.splitlines()[0])
    assert "(parked)" not in needs
    parked = report[report.index("### Parked"):report.index("### Needs you")]
    assert "- task <id> (<park reason>): <question>." in parked
    t = text("commands/manage.md")
    assert ("Under Needs you goes only an item for which one of the four reasons of SKILL.md (What needs the "
            "owner) holds, each with the reason named") in t
    assert ("A Proposed task is shown by its `summary`, in the order Why, What, Outcome, Scope, Risk, Cost, with What "
            "as a list, and no pass line.") in t


def test_closing_message_uses_the_split_and_calls_nothing_decided_his_call():
    """Should say the closing message to the owner uses the report's split and calls nothing his call that sits under Decided for you."""
    t = text("commands/manage.md")
    closing = t[t.index("Report in one message, the closing message to the owner"):]
    assert "with the same split as the report" in closing
    assert ("each Proposed task by its summary, Why first, then What as a list, and each other item for which a reason "
            "holds, with the reason named") in closing
    assert "Call nothing his call that sits under Decided for you" in closing


def test_merge_checks_could_not_run_parks_as_failed():
    """Should name the park reason failed for a merge the hook refuses because the merge checks could not run, in step 7 and in the hook's message."""
    merge = step("commands/manage.md", "## 7. Merge", "## 8. Park")
    assert "and `failed` when its output says the merge checks could not run" in merge
    src = " ".join((SKILL / "scripts/checks.py").read_text().replace('"\n', "").replace('f"', "").replace('"', "").split())
    assert "the merge checks could not run ({type(e).__name__}: {e}), so none has passed: park the task under failed." in src


# --- task 73: the summary's what ----------------------------------------------------------------

def test_task_fields_documents_what_with_its_standard_example_and_which_tasks_need_it():
    """Should document summary.what in references/task-fields.md with the notes' standard, task 72's example, the order shown, and which tasks need it."""
    t = text("references/task-fields.md")
    assert ("shown in this order wherever a summary is shown: why, what, outcome, scope, risk, cost. Why is one to "
            "three sentences; what is a list; the other four are each one or two sentences") in t
    for s in ["- **What:** the changes the task makes, one plain sentence each, 1 to 6 of them, in the order a reader would follow",
              "It holds the same standard as scope: words the owner already knows, no file name or field name unless the same sentence explains it.",
              "It says what is done, not how it is checked; a sentence that restates a pass line's test is badly written.",
              "- Each skill gets a short list of the commands that must pass for any change to it.",
              "- A script runs those lists, and the builder's own check, before any reviewer.",
              "- The reviewer is given the results, the existing tests the task changed, and on a retry the earlier review's problems.",
              "A Proposed or Ready task with an id above 73 needs it; a task up to 73 passes with or without it."]:
        assert s in t, s
    assert ("It rejects a `what` that is not a list, is empty, holds more than 6 entries or holds an entry that is not "
            "non-empty text, and a Proposed or Ready task with an id above 73 whose summary has no `what`; a task up to "
            "73 passes with or without one") in t


def test_manage_builder_and_advisor_write_and_check_what():
    """Should have the manager write what in every summary it drafts, the builder write it for a task it proposes, and the advisor check in job (d) that it is there, agrees with the pass lines and names no change they do not hold."""
    d = step("commands/manage.md", "**Every task you draft.**", "## 1. Start")
    assert "`what` is the list of the changes the task makes, one plain sentence each, saying what is done and not how it is checked" in d
    b = text("agents/builder.md")
    assert ("`what` the list of the changes the task makes, one plain sentence each, saying what is done and not "
            "how it is checked (`tasks.py lint` rejects a new Proposed task without a summary or without its `why` or its "
            "`what`)") in b
    a = step("agents/advisor.md", "## (d)", "## Never")
    assert "each of its six parts, why, what, outcome, scope, risk and cost, is there and non-empty" in a
    assert ("Its `what`, the list of the changes the task makes, agrees with the pass lines and names no change the "
            "pass lines do not hold") in a


def test_run_report_shows_what_first_as_a_list():
    """Should have the report template show each Proposed task as What, Outcome, Scope, Risk, Cost, in that order, with What as a list."""
    report = report_template()
    needs = report[report.index("### Needs you"):]
    order = ["  - What:\n    - <summary's what, one entry per line>\n", "  - Outcome: <summary's outcome>",
             "  - Scope: <summary's scope>", "  - Risk: <summary's risk>", "  - Cost: <summary's cost>"]
    at = [needs.index(o) for o in order]
    assert at == sorted(at), at


def test_no_doc_counts_the_summary_as_four_parts():
    """Should leave no doc of the skill naming the summary in four parts; SKILL.md names five, what first."""
    for doc in DOCS:
        t = text(doc)
        for gone in ["four-part summary", "four-part `summary`", "`summary` in four parts", "summary has four parts",
                     "four parts outcome, scope, risk and cost", "its four parts, outcome, scope, risk and cost"]:
            assert gone not in t, (doc, gone)
    assert "carries a `summary` in six parts, why, what, outcome, scope, risk and cost" in text("SKILL.md")


# --- task 201: the summary's why -----------------------------------------------------------------

WHY_HOLDS = ["the problem", "how it was found", "what happens if the task is not done",
             "whether the problem was observed or is only a risk"]


def test_manager_builder_and_tracker_say_what_why_holds():
    """Should have the manager's instructions, the builder's brief and docs/agents/issue-tracker.md each say what a why holds: the problem, how it was found, what happens if the task is not done, and whether the problem was observed or is only a risk."""
    tracker = " ".join((SKILL.parents[2] / "docs/agents/issue-tracker.md").read_text().split())
    tracker = tracker[tracker.index("- **Summary:**"):tracker.index("- **Runs as:**")]
    for name, t in [("commands/manage.md", step("commands/manage.md", "**Every task you draft.**", "## 1. Start")),
                    ("SKILL.md", step("SKILL.md", "Every task the manager drafts", "Every other item reaches him")),
                    ("agents/builder.md", text("agents/builder.md")),
                    ("references/task-fields.md", text("references/task-fields.md")),
                    ("docs/agents/issue-tracker.md", tracker)]:
        for part in WHY_HOLDS:
            assert part in t, (name, part)
    assert "six-part `summary` (why, what, outcome, scope, risk, cost)" in tracker


def test_task_fields_documents_why_and_which_tasks_need_it():
    """Should document summary.why in references/task-fields.md with its standard, an example, its place first, and which tasks need it."""
    t = text("references/task-fields.md")
    for s in ["- **Why:** why the task is needed, in plain words for the owner",
              "A Proposed or Ready task with an id above 202 needs it; a task up to 202, written before task 201 merged, "
              "passes with or without it.",
              "It rejects a `why` that is not non-empty text, and a Proposed or Ready task with an id above 202 whose "
              "summary has no `why`; a task up to 202 passes with or without one"]:
        assert s in t, s


def test_run_report_shows_why_first():
    """Should have the report template show each Proposed task with Why as its first part, before What, and step 9 say an older task's Why comes from its motivation."""
    report = report_template()
    needs = report[report.index("### Needs you"):]
    assert "(Proposed): <title>. Ready, change or drop.\n  - Why: <summary's why>\n  - What:\n" in needs
    assert ("A task up to 202, written before its summary had a why, shows Why written from its `motivation`"
            in text("commands/manage.md"))


# --- task 79: the owner's skills, named once, and one set of review words --------------------------

def frontmatter_skills(doc):
    return checks.frontmatter_skills((SKILL / doc).read_text())


def test_builder_preloads_coding_principles_and_invokes_writing_for_agents():
    """Should preload coding-principles in the builder and keep its Skill-tool instruction for writing-for-agents."""
    assert frontmatter_skills("agents/builder.md") == ["coding-principles"]
    assert ("When the task creates or edits a skill (a `SKILL.md`, or a file under a skill's folder that its "
            "`SKILL.md` points to), invoke the skill `writing-for-agents` with the Skill tool "
            "before you write") in text("agents/builder.md")


def test_reviewer_preloads_its_two_skills_and_says_where_its_own_form_wins():
    """Should preload reviewing-code and coding-principles in the reviewer, keep its tools, and say the spec is done_means and the file's form decides."""
    raw = (SKILL / "agents/reviewer.md").read_text()
    assert frontmatter_skills("agents/reviewer.md") == ["reviewing-code", "coding-principles"]
    assert re.search(r"^tools: Read, Grep, Glob$", raw, re.M)
    t = text("agents/reviewer.md")
    assert "The skill decides what you look for." in t
    assert "The task's `done_means` is the spec its Spec section checks the change against." in t
    assert "Wherever the skill asks for another form, this file's verdict line, labels and reply form decide." in t


def test_manage_start_ends_the_run_on_a_skill_not_in_the_repo():
    """Should have step 1 run checks.py skills-in-repo before run-start and end the run on its exit 1 with its output as the reason."""
    s = step("commands/manage.md", "## 1. Start", "## 2. Take")
    assert s.index("Then `checks.py skills-in-repo`") < s.index("Then `checks.py run-start`")
    assert "on exit 1, end the run with its output as the reason" in s
    assert "is not among the skills this session lists" not in s


# The third label used as a label; built so that this file's own source does not match it.
OLD_LABEL = re.compile(r"\*\*outside\*\*|outside[ ]problem|(minor|blocking),?[ ](and|or)[ ]outside|never[ ]outside", re.I)


def test_no_file_of_the_skill_folder_uses_outside_as_a_label():
    """Should leave no file of the manager's folder, tests included, using outside as a review label."""
    files = [p for p in SKILL.rglob("*") if p.is_file() and not {"__pycache__", ".pytest_cache"} & set(p.parts)]
    assert len(files) > 5
    found = {str(p.relative_to(SKILL)): OLD_LABEL.findall(" ".join(p.read_text(errors="ignore").split()))
             for p in files}
    assert {k: v for k, v in found.items() if v} == {}


@pytest.mark.parametrize("sample", ["- **{w}**: there before the branch", "Minor and {w} problems never fail it.",
                                    "labels each problem blocking, minor or {w} the change",
                                    "not the {w} problems", "label it blocking or minor, never {w},"])
def test_old_label_check_catches_each_old_use(sample):
    """Should flag each use of the old third label the task removed, so the folder check above can fail."""
    assert OLD_LABEL.search(sample.format(w="out" "side"))  # split, so this file holds no old use


@pytest.mark.parametrize("sample", ["lies outside its change", "named in `outside_problems`", "an outside system",
                                    "`outside_needs` quoted", "a change outside the task's scope"])
def test_old_label_check_passes_other_senses_of_the_word(sample):
    """Should not flag outside in its other senses, which the task keeps."""
    assert not OLD_LABEL.search(sample)


@pytest.mark.parametrize("doc, sentence", [
    ("agents/reviewer.md", "- **pre-existing**: there before the branch, and the diff leaves it as it was."),
    ("agents/reviewer.md", "label it blocking or minor, never pre-existing"),
    ("SKILL.md", "labels each problem blocking, minor or pre-existing; `agents/reviewer.md` defines the labels."),
    ("commands/manage.md", "Minor and pre-existing problems never fail it."),
    ("commands/manage.md", "From the pre-existing problems, the minor ones"),
    ("commands/manage.md", "For each minor and pre-existing problem"),
    ("commands/manage.md", "not the blocking problems, not the pre-existing problems, not the verdict"),
])
def test_docs_name_the_third_label_pre_existing(doc, sentence):
    """Should name the third label pre-existing wherever the reviewer, SKILL.md and the manager's command name it."""
    assert sentence in text(doc)


# --- task 99: the risk starts with its level -----------------------------------------------------

RISK_MEANINGS = [
    "- `Low.` A check would catch the worst case, or reverting one merge undoes it; nothing the owner "
    "decided or measured changes.",
    "- `Medium.` It changes how a skill or the manager decides, or a product rule; a wrong result could "
    "pass review unnoticed, and reverting one merge still undoes it.",
    "- `High.` It changes a protected measuring file, a baseline or the owner's recorded answers, spends "
    "money with no cap or above a cap the owner set, or cannot be undone by reverting one merge. Spending "
    "under a cap the owner set is stated in cost, not here (owner, 2026-11-27).",
]


def test_task_fields_says_the_risk_starts_with_a_level_and_gives_each_meaning_once():
    """Should say in references/task-fields.md that the risk starts with Low., Medium. or High., give each of the three meanings exactly once, and say which tasks lint holds to it."""
    t = text("references/task-fields.md")
    assert "- **Risk:** starts with its level, `Low.`, `Medium.` or `High.`, then the worst outcome if it goes wrong" in t
    for meaning in RISK_MEANINGS:
        assert t.count(meaning) == 1, meaning
    assert "A Proposed or Ready task with an id above 99 needs the level; a task up to 99 passes with or without it." in t
    assert ("It rejects a Proposed or Ready task with an id above 99 whose summary `risk` starts with none of `Low.`, "
            "`Medium.` and `High.`; a task up to 99 passes with or without one") in t


def test_manage_and_builder_name_the_three_levels_and_point_at_the_reference():
    """Should have the manager's command and the builder name the three levels where they say how a summary is written, and point at the reference for their meanings."""
    d = step("commands/manage.md", "**Every task you draft.**", "## 1. Start")
    assert ("`risk` starts with `Low.`, `Medium.` or `High.`, the level whose meaning `references/task-fields.md` "
            "gives") in d
    assert ("and `risk` starting with `Low.`, `Medium.` or `High.`, the level whose meaning that reference gives") \
        in text("agents/builder.md")


def test_no_file_but_the_reference_states_the_risk_meanings():
    """Should state the meanings of the three levels in references/task-fields.md alone, in no other .md file of the repo's skills or its root."""
    repo = SKILL.parents[2]
    meanings = [m.split(".` ", 1)[1] for m in RISK_MEANINGS]
    docs = [p for p in [*(repo / ".claude" / "skills").rglob("*.md"), *repo.glob("*.md")]
            if p != SKILL / "references/task-fields.md" and "tests" not in p.relative_to(repo).parts]
    found = {str(p.relative_to(repo)): [m for m in meanings if m in " ".join(p.read_text().split())] for p in docs}
    assert {k: v for k, v in found.items() if v} == {}


# --- task 108: a reviewer's command that fails goes back to a reviewer -----------------------------

def test_reviewer_step_5_cites_the_matched_line_and_tests_the_line_itself():
    """Should have the reviewer cite, for each command, the file and line it will match on the branch, and test the line of done_means itself, with the two cases of 2026-11-23."""
    s = step("agents/reviewer.md", "5. If `verified_by` includes `script`", "A command recheck comes after")
    assert "Cite the file and line, on the branch as it stands, that the command will match" in s
    assert "Make the command test the line of `done_means` itself, not a stand-in narrower than the line." in s
    assert "task 104's `grep -A4` read four lines after a heading, and the line it looked for was the fifth" in s
    assert "task 105's list of allowed modules stood in for it, and failed when a fix pass added `import re`" in s
    assert "every command you name has the file and line it will match" in s
    commands = text("agents/reviewer.md").split("- **Commands:**", 1)[1]
    assert "the part of `done_means` it tests, and the file and line it will match (`path:12`)" in commands


def test_reviewer_answers_a_command_recheck_command_or_work():
    """Should give the reviewer the command recheck's brief and its two reply forms, COMMAND with a corrected command and WORK, each with the file and line."""
    t = text("agents/reviewer.md")
    r = t[t.index("A command recheck comes after"):t.index("Return, first line exactly")]
    assert "the command, its output, the line of `done_means` it stands for, the diff and the worktree" in r
    assert "is the command at fault, or the work?" in r
    assert "`RECHECK: COMMAND` when the line holds and the command missed it; then under **Command:** a corrected command" in r
    assert "`RECHECK: WORK` when the line does not hold; then under **Why:** the file and line that show it." in r
    assert "in place of the Return below" in r


def test_manage_step_5_rechecks_a_failed_reviewer_command_once():
    """Should have step 5 send a failed reviewer's command to one fresh reviewer with the command, its output, the line and the diff, run a corrected command once, recheck each command once, never edit it, and leave a verify.txt failure as the work's."""
    s = step("commands/manage.md", "**A reviewer's command that fails (command recheck).**", "On a fail: ")
    assert "Never correct the command yourself or run another in its place, and do not yet count it as a fail" in s
    assert ("dispatch a fresh `manager-reviewer` for a command recheck with the task file's path, the command, its exit "
            "code and output, the line of `done_means` it stands for, quoted, `git diff <working branch>...<branch>` "
            "and `<worktree>`") in s
    assert "`RECHECK: COMMAND`, with a corrected command and the file and line that show why, or `RECHECK: WORK`" in s
    assert "On `COMMAND`, run the corrected command once in the worktree. Exit 0 counts as the reviewer's command passing" in s
    assert "Any other exit is a failed step 5, and so is `WORK`." in s
    assert ("One command recheck per command: a corrected command, or a command already rechecked, that fails later is "
            "a failed step 5 with no recheck.") in s
    assert ("A command of a skill's, eval folder's or product folder's `verify.txt` is not the reviewer's: "
            "`checks.py verify` runs it, it gets no recheck, and its failure is the work's") in s
    assert "here or in step 5a" in s
    assert "gets its command recheck (below) before it counts" in step("commands/manage.md", "- **reviewer**, **script:**", "- **advisor:**")
    assert "after its command recheck (step 5) when it has not had one" in step("commands/manage.md", "## 5a. One fix pass", "## 6.")


def test_manage_logs_each_recheck_and_saves_its_reply():
    """Should log each command recheck as one decided_for_you entry with both commands and the reason, and save its reply under tasks/reviews/ in the merge and the park."""
    s = step("commands/manage.md", "**A reviewer's command that fails (command recheck).**", "On a fail: ")
    assert "Step 7 or 8 saves the reply word for word to `tasks/reviews/<id>-recheck-<k>.md`" in s
    assert ("one `decided_for_you` entry: `chosen` the ruling with that file, the reviewer's command and its exit code, "
            "and on `COMMAND` the corrected command and its exit code; `rejected` the other ruling; `why` the reply's "
            "reason in one sentence") in s
    for start, end in [("## 7. Merge", "## 8. Park"), ("## 8. Park", "## 9. End")]:
        part = step("commands/manage.md", start, end)
        assert "each command recheck's reply as step 5 says" in part, start
        assert "each command recheck" in part.split("each command recheck's reply", 1)[1], start


def test_skill_rule_3_says_who_runs_the_reviewers_commands():
    """Should say in SKILL.md rule 3, in one sentence, that the manager runs the reviewer's commands, never edits one, and has a failed one rechecked once, and name the recheck file in Records."""
    rule3 = step("SKILL.md", "3. The builder never verifies", "4. One merge commit per task.")
    assert ("The manager runs the commands the reviewer names and never edits one: when one fails, a fresh reviewer is "
            "asked once whether the command or the work is at fault, and a corrected command it gives runs once in its "
            "place, while a failed command of a skill's, eval folder's or product folder's "
            "`verify.txt` is the work's (step 5 of `commands/manage.md`).") in rule3
    assert "`tasks/reviews/<id>-recheck-<k>.md`" in text("SKILL.md").split("## Records", 1)[1]
