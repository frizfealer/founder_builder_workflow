"""Task 249: the comment review, a second dispatch of the reviewer for the comment lines a branch
added or changed in code files. checks.py comments decides whether one runs and gives its list;
the text checks show each rule is where its reader meets it, not that an agent follows it."""
import re

import pytest

import checks
from conftest import BASE, SKILL
from test_deletion import cli

REPO = SKILL.parents[2]


def branch(repo, before, after):
    """BASE gains the files of before; task/001, cut from it, writes the files of after (None
    deletes one). Returns the branch's name."""
    for path, body in before.items():
        repo.write(path, body)
    if before:
        repo.commit("before")
    repo.git("switch", "-q", "-c", "task/001", BASE)
    for path, body in after.items():
        if body is None:
            (repo.path / path).unlink()
        else:
            repo.write(path, body)
    repo.commit("task 1: work")
    repo.git("switch", "-q", BASE)
    return "task/001"


# Each case: the files on the working branch, the files the branch writes, and the comment lines
# (path, line) checks.py comments gives for it.
HAS_LINES = {
    "a new TypeScript file with a line comment": (
        {}, {"web/a.ts": "// Kept apart so the tests can load it.\nexport const a = 1;\n"},
        [("web/a.ts", 1)]),
    "a block comment over three lines in a .tsx file": (
        {"web/b.tsx": "export const b = 1;\n"},
        {"web/b.tsx": "/**\n * The b, in metres.\n */\nexport const b = 1;\n"},
        [("web/b.tsx", 1), ("web/b.tsx", 2), ("web/b.tsx", 3)]),
    "a sentence of an existing comment changed": (
        {"web/c.ts": "// The old reason.\nrun();\n"}, {"web/c.ts": "// The new reason.\nrun();\n"},
        [("web/c.ts", 1)]),
    "a comment at the end of a changed line of Python": (
        {"s/d.py": "x = 1\n"}, {"s/d.py": "x = 2  # in metres\n"}, [("s/d.py", 1)]),
    "a Python docstring added": (
        {"s/e.py": "def f():\n    return 1\n"},
        {"s/e.py": 'def f():\n    """Gives one, the\n    count of a fresh list."""\n    return 1\n'},
        [("s/e.py", 2), ("s/e.py", 3)]),
    "a SQL line comment in a new migration": (
        {}, {"m/1_t.sql": "-- Up Migration\nCREATE TABLE t (a int);\n"}, [("m/1_t.sql", 1)]),
    "a shell comment after the shebang": (
        {}, {"bin/go.sh": "#!/bin/sh\n# Run from the repo's root.\necho \"$#\"\n"}, [("bin/go.sh", 2)]),
    "a CSS block comment": (
        {}, {"web/look.css": "/* The column the list sits in. */\nmain { width: 30em; }\n"},
        [("web/look.css", 1)]),
    "a YAML comment after a value with an apostrophe": (
        {}, {"web/render.yaml": "name: don't\n# Why the plan is free.\nplan: free\n"},
        [("web/render.yaml", 2)]),
}

NO_LINES = {
    "a change to a text page": (
        {"docs/a.md": "# Notes\n"}, {"docs/a.md": "# Notes\n\n# A heading, not a comment\n",
                                     "examples/p/x.feature": "# language: en\nFeature: x\n",
                                     "tasks/notes.txt": "// not code\n"},
        []),
    "a change to code with no comment": (
        {"web/a.ts": "export const a = 1;\n"}, {"web/a.ts": "export const a = 2;\n"}, []),
    "comment markers inside strings": (
        {}, {"web/u.ts": "const url = \"http://x/*y*/\";\nconst t = `a // b\nc`;\n",
             "s/q.py": "s = \"# not a comment\"\n"},
        []),
    "code changed beside a comment the branch left as it was": (
        {"web/c.ts": "// Why a is one.\nexport const a = 1;\n"},
        {"web/c.ts": "// Why a is one.\nexport const a = 2;\n"}, []),
    "a comment line the branch only deleted, beside one it kept": (
        {"web/c.ts": "// Why a is one.\n// A line to drop.\nexport const a = 1;\n"},
        {"web/c.ts": "// Why a is one.\nexport const a = 1;\n"}, []),
    "a commented file the branch deleted": (
        {"web/c.ts": "// Why a is one.\nexport const a = 1;\n"}, {"web/c.ts": None}, []),
}


@pytest.mark.parametrize("name", list(HAS_LINES) + list(NO_LINES))
def test_comments_lists_the_comment_lines_the_branch_added_or_changed(repo, name):
    """Should list each comment line of a code file the branch added or changed, and none for a branch whose change holds no such line."""
    before, after, expected = {**HAS_LINES, **NO_LINES}[name]
    found = checks.comment_lines(repo.path, branch(repo, before, after), BASE)
    assert [(p, n) for p, n, _ in found] == expected


def test_comments_exit_code_tells_a_branch_with_lines_from_one_without(repo):
    """Should exit 0 and print <path>:<line>: <text> for a branch with comment lines, 1 for one without, and 2 for a name that is no commit."""
    repo.git("branch", "task/002", BASE)
    name = branch(repo, {}, {"web/a.ts": "// Kept apart so the tests can load it.\nexport const a = 1;\n"})
    code, out, _ = cli(repo, "comments", name)
    assert code == 0
    assert out.splitlines()[0] == "web/a.ts:1: // Kept apart so the tests can load it."
    assert "1 comment line(s) in 1 code file(s)" in out
    code, out, _ = cli(repo, "comments", "task/002")
    assert code == 1 and "no comment line" in out
    code, out, _ = cli(repo, "comments", "task/none")
    assert code == 2 and "is not a commit" in out


# --- the text -----------------------------------------------------------------------------------

def text(doc):
    return " ".join((SKILL / doc).read_text().split())


def section(doc, start, end):
    t = text(doc)
    return t[t.index(start):t.index(end)]


COMMENT_REVIEW = ("agents/reviewer.md", "A comment review is a dispatch of its own", "Return, first line exactly")


@pytest.mark.parametrize("sentence", [
    # a dispatch of its own, beside the review, the command recheck and the re-check
    "A comment review is a dispatch of its own, for the comments of a branch and nothing else.",
    "the list `checks.py comments` printed, one comment line per entry as `<path>:<line>: <text>`, and the worktree",
    "in place of steps 1 to 5 and the Return below",
    # only the listed lines, each sentence on its own, by the two sections it points to
    "Judge the listed lines and only those, by `coding-principles`' \"Document What Code Cannot Say\" and "
    "\"Put Knowledge in One Place\".",
    "judge each sentence on its own",
    # its reply form, not a verdict
    "Reply in this form, which is not a verdict, in place of the Return below:",
    "First line exactly `COMMENTS: <n> findings`.",
    "one line per finding: the file, the line or lines (`path:12` or `path:12-14`), the sentence quoted, and one "
    "line of reason",
])
def test_reviewer_has_a_comment_review_section(sentence):
    """Should give the reviewer a comment review of its own: its brief, what it judges and how, and a reply form that is not a verdict."""
    assert sentence in section(*COMMENT_REVIEW)


def test_comment_review_points_to_coding_principles_without_restating_it():
    """Should restate no rule of the two coding-principles sections it points to: no bullet of either is in the comment review's section, nor half of one."""
    rules = (REPO / ".claude/skills/coding-principles/SKILL.md").read_text()
    parts = [rules.split(f"### {name}", 1)[1].split("\n### ", 1)[0]
             for name in ("Document What Code Cannot Say", "Put Knowledge in One Place")]
    sentences = [s.strip() for p in parts for s in re.split(r"(?<=[.:;])\s+|\n- ", " ".join(p.split("\n")))
                 if len(s.split()) >= 6]
    assert len(sentences) > 10
    words = section(*COMMENT_REVIEW)
    assert [s for s in sentences if s in words or " ".join(s.split()[:6]) in words] == []


def test_no_agent_file_is_added_for_the_comment_review():
    """Should keep the manager's agent files and their links, the deploy builder's (task 275) among them, and none for the comment review."""
    assert sorted(p.name for p in (SKILL / "agents").iterdir()) == [
        "advisor.md", "builder.md", "deployer.md", "reviewer.md"]
    links = sorted(p.name for p in (REPO / ".claude/agents").iterdir() if p.name.startswith("manager-"))
    assert links == ["manager-advisor.md", "manager-builder.md", "manager-deployer.md", "manager-reviewer.md"]


STEP_5 = ("commands/manage.md", "**The comments (comment review).**", "Keep every advisor reply verbatim")


@pytest.mark.parametrize("sentence", [
    "Each time this step starts, whatever the task's verifiers, run `checks.py comments <branch>` in the main "
    "folder first; step 4's `checks.py verify` has exited 0 on the branch's last commit by then.",
    "dispatch a fresh `manager-reviewer` for a comment review, in the same message as the reviewer when the task has "
    "one, with the list the script printed, as it printed it, "
    "and `<worktree>` as the place to read the files, and nothing else: not the builder's report, not the task file, "
    "not the diff, not the other review or its reply.",
    "On exit 1 the branch has none: dispatch no comment review.",
    "it passes or fails nothing, causes no retry, parks nothing and creates no Proposed task.",
    "Its findings are minor, always, and only step 5a uses them.",
    "Count its tokens on the task with `checks.py tokens <id> <n>`, as for every agent.",
    "Step 7 or 8 saves the reply word for word to `tasks/reviews/<id>-comments-<k>.md`",
    "a name `checks.py review`, `read` and `miss` do not read; it gets no `read.json` entry.",
])
def test_manage_step_5_dispatches_a_comment_review_only_for_a_branch_with_comment_lines(sentence):
    """Should have step 5 run checks.py comments after verify passed, dispatch a fresh reviewer for a comment review with the list and the worktree alone, none without lines, count its tokens and save its reply under a name review does not read."""
    assert sentence in section(*STEP_5)


def test_manage_step_5a_puts_comment_findings_on_the_one_fix_list():
    """Should have step 5a sort a comment review's findings with checks.py unmerged onto the review's fix list, for the same fix pass and re-check, and send none to a Proposed task; and the park sort them the same way."""
    s = section("commands/manage.md", "## 5a. One fix pass", "## 6.")
    assert ("Sort each finding of the latest comment review the same way, beside them: exit 0 puts it on the same fix "
            "list, as a minor finding; on exit 1 it stays in its saved reply, and goes to no Proposed task.") in s
    assert ("A comment review's finding on the list is quoted as the comment review wrote it, and nothing else of "
            "its reply.") in s
    park = section("commands/manage.md", "Whenever the task parks, at this step or a later one", "## 5a.")
    assert ("A finding of the latest comment review is sorted the same way, except that on exit 1 it stays in its "
            "saved reply and goes to no Proposed task.") in park
    for start, end in [("## 7. Merge", "## 8. Park"), ("## 8. Park", "## 9. End")]:
        assert "each comment review's reply as step 5 says too" in section("commands/manage.md", start, end), start


def test_skill_rule_3_says_a_comment_review_finding_is_minor_always():
    """Should say in SKILL.md rule 3 that a comment review's findings are minor, join the one fix pass, and fail, retry, park and propose nothing; and name its file in Records."""
    rule3 = section("SKILL.md", "3. The builder never verifies", "4. One merge commit per task.")
    assert "(`checks.py comments`) also gets a comment review" in rule3
    assert ("Its findings are minor, always: they join the review's minor findings on the one fix pass's list, and "
            "none fails a review, causes a retry, parks a task or creates a Proposed task.") in rule3
    assert "`tasks/reviews/<id>-comments-<k>.md`" in text("SKILL.md").split("## Records", 1)[1]


# --- the trials' record (line 6) ------------------------------------------------------------------

RECORD = SKILL / "measurements/comment-review-2026-12-13.md"
NINE = set(range(1, 10))
# The five of the nine that coding-principles' comment rules cover; the record says why the rest are not.
COVERED = {4, 5, 6, 7, 9}
MARK = 4


def numbers(field, body):
    m = re.search(rf"^- {field}: (.*)$", body, re.M)
    return {int(n) for n in m.group(1).split(",")} if m and m.group(1).strip() != "none" else set()


def trial(t, k):
    return t.split(f"## Trial {k}\n", 1)[1].split("\n## ", 1)[0]


SECTIONS = {1: "earlier", 2: "earlier", 3: "current", 4: "current"}


def test_record_judges_line_6_on_two_trials_of_the_section_as_it_now_stands():
    """Should keep the two trials of the earlier section and hold two trials of the section as it now stands, each marked with its section, each of the latter reporting at least 4 of the five findings the comment rules cover."""
    t = RECORD.read_text()
    marked = {int(k): s for k, s in re.findall(r"^## Trial (\d+)\n\n- Section: (earlier|current)$", t, re.M)}
    assert marked == SECTIONS
    for k in (k for k, s in SECTIONS.items() if s == "current"):
        assert len(numbers("Reported", trial(t, k)) & COVERED) >= MARK, f"trial {k}"


def test_record_says_which_findings_are_outside_the_mark_and_when_the_mark_changed():
    """Should say that findings 1, 2, 3 and 8 are outside coding-principles' comment rules and the mark, and that the owner changed the mark after the results were seen."""
    t = " ".join(RECORD.read_text().split())
    assert ("Findings 1, 2, 3 and 8 are outside those rules and outside the mark: each is a plan, a history or "
            "a date in a comment") in t
    assert "at least 4 of the 5 findings of `tasks/misses/2026-12-12-234.md` that the comment rules of `coding-principles` cover, numbers 4, 5, 6, 7 and 9" in t
    assert "The mark was changed by the owner after the results were seen (2026-12-13" in t


@pytest.mark.parametrize("k", sorted(SECTIONS))
def test_record_holds_each_trial_with_its_reply_tokens_and_which_of_the_nine_it_reported(k):
    """Should hold each trial with its section, its tokens, its reply verbatim as a comment review starts it, and for each of the nine findings one result that agrees with the trial's lists and the Result table, under both marks."""
    t = RECORD.read_text()
    body = trial(t, k)
    tokens = int(re.search(r"^- Tokens: (\d+)$", body, re.M).group(1))
    assert tokens > 0
    reply = body.split("### Reply, verbatim\n\n```\n", 1)[1].split("\n```", 1)[0]
    assert re.match(r"COMMENTS: \d+ findings\n- ", reply)
    lists = {r: numbers(f, body) for r, f in
             [("reported", "Reported"), ("partly", "Partly"), ("not reported", "Not reported")]}
    assert sorted(n for s in lists.values() for n in s) == sorted(NINE)
    rows = dict(re.findall(r"^\| (\d) \| (reported|partly|not reported) \|", body, re.M))
    assert {int(n): r for n, r in rows.items()} == {n: r for r, s in lists.items() for n in s}
    result = re.search(rf"^\| {k} \| {SECTIONS[k]} \| (\d+) \| (\d) of 9 \| (\d) of 9 \| (\d) of 5 \| (met|not met) \| (met|not met) \|$",
                       t, re.M)
    assert result, f"no Result row for trial {k}"
    assert int(result.group(1)) == tokens
    assert int(result.group(2)) == len(lists["reported"])
    assert int(result.group(3)) == len(lists["reported"]) + len(lists["partly"])
    covered = len(lists["reported"] & COVERED)
    assert int(result.group(4)) == covered
    assert result.group(5) == ("met" if covered >= MARK else "not met")
    assert result.group(6) == ("met" if len(lists["reported"]) >= 6 else "not met")
