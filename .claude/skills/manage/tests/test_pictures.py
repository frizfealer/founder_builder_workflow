"""Task 255: when a product's commands save pictures of its pages under build/pages/<product>/ of
the worktree, checks.py verify names that folder, the brief names it to the reviewer, and the
reviewer reads the pictures; a product that saves none gets the output and the brief of before."""
import re

import pytest

import checks
from conftest import SKILL
from test_verify import branch, verify

SAVES = "mkdir -p build/pages/shop && printf x > build/pages/shop/home-360.png && printf x > build/pages/shop/home-1280.png"


@pytest.fixture
def products(repo):
    """The working branch with a product shop whose command saves two pictures of its pages, a
    product plain whose command saves none, and a skill alpha."""
    repo.write("examples/shop/verify.txt", f"{SAVES}\n")
    repo.write("examples/shop/app.py", "x = 1\n")
    repo.write("examples/plain/verify.txt", "echo plain-ran\n")
    repo.write("examples/plain/app.py", "y = 1\n")
    repo.write(".claude/skills/alpha/SKILL.md", "# alpha\n")
    repo.write(".claude/skills/alpha/verify.txt", "echo alpha-ran\n")
    repo.commit("two products and a skill")
    return repo


def without_times(msg):
    """The message with each wall time blanked, the one part that differs from run to run."""
    return re.sub(r"^    [\d.]+ \[", "    <s> [", msg, flags=re.M)


def test_a_product_that_saves_pictures_gets_a_line_naming_their_folder(products, tmp_path):
    """Should print, after the commands, one pictures: line naming the folder under build/pages/ and each file in it, for a product whose commands saved pictures."""
    name, path = branch(products, tmp_path, {"examples/shop/app.py": "x = 2\n"})
    code, msg = verify(products, name, path)
    assert code == 0, msg
    line = "pictures: build/pages/shop/ (examples/shop): home-1280.png, home-360.png"
    assert [l for l in msg.splitlines() if l.startswith("pictures:")] == [line]
    assert msg.index(f"[examples/shop] exit 0: {SAVES}") < msg.index(line) < msg.index("existing test files the diff")


def test_a_product_with_no_pictures_gets_the_output_of_before(products, tmp_path, monkeypatch):
    """Should print, for a product whose commands save no picture, exactly the output checks.py verify printed before pictures, so the brief built from it is the same as before."""
    name, path = branch(products, tmp_path, {"examples/plain/app.py": "y = 2\n"})
    code, now = verify(products, name, path)
    assert code == 0, now
    assert "pictures" not in now and "build/pages" not in now
    monkeypatch.setattr(checks, "pictures_lines", lambda worktree, commands: [])
    assert without_times(verify(products, name, path)[1]) == without_times(now)


@pytest.mark.parametrize("changed", [".claude/skills/alpha/SKILL.md", "examples/plain/app.py"])
def test_pictures_of_a_product_whose_commands_did_not_run_are_not_named(products, tmp_path, changed):
    """Should name no folder of pictures that a product whose commands did not run in this verify left in the worktree."""
    name, path = branch(products, tmp_path, {changed: "changed\n"})
    (path / "build/pages/shop").mkdir(parents=True)
    (path / "build/pages/shop/home-360.png").write_text("x")
    code, msg = verify(products, name, path)
    assert code == 0, msg
    assert "pictures:" not in msg


# --- the skill text --------------------------------------------------------------------------------

def text(doc):
    return " ".join((SKILL / doc).read_text().split())


def test_the_brief_names_the_folder_only_from_a_pictures_line_and_says_so_once():
    """Should have step 5's reviewer bullet name the folder a pictures: line gives, and no folder without one, and say it nowhere else in the manager's files."""
    t = text("commands/manage.md")
    s = t[t.index("- **reviewer**, **script:**"):t.index("- **advisor:**")]
    assert ("When the output of `checks.py verify` has a `pictures:` line, a product's commands saved pictures of its "
            "pages: for each such line, name the folder it gives, under `<worktree>`, as the folder of pictures of that "
            "product's pages; with no such line the brief names no folder.") in s
    for doc in ["commands/manage.md", "SKILL.md", "agents/reviewer.md", "agents/advisor.md", "agents/builder.md"]:
        assert text(doc).count("as the folder of pictures") == (doc == "commands/manage.md"), doc


def test_the_reviewer_reads_the_pictures_judges_them_and_blocks_a_page_that_does_not_fit():
    """Should have the reviewer's step say which pictures it reads, what it judges in each and when a finding is blocking, once, with its tools unchanged."""
    raw = (SKILL / "agents/reviewer.md").read_text()
    t = text("agents/reviewer.md")
    step = t[t.index("**Pages.**"):t.index("5. If `verified_by` includes `script`")]
    assert t.count("**Pages.**") == 1
    assert "When the brief names a folder of pictures of the product's pages" in step
    assert "Read the pictures of each page whose files the diff changes, at every width the folder holds" in step
    assert "all of them when the diff does not tell you which pages those are" in step
    for judged in ["is anything cut off, or wider than the width it was taken at",
                   "does the page open on what the user came for",
                   "is each control big enough to tap at a phone's width", "is the text readable"]:
        assert judged in step, judged
    assert "a page that does not fit a width the spec names, or cannot be used at it" in step
    assert "so on a page the diff changes it is blocking" in step
    assert "A matter of taste is no problem." in step
    assert "Cite the picture and what it shows" in step
    assert "every picture step 4 has you read is judged" in t
    assert re.search(r"^tools: Read, Grep, Glob$", raw, re.M)


# --- the trial's record ----------------------------------------------------------------------------

RECORD = SKILL / "measurements/page-pictures-2026-12-14.md"


def test_the_record_holds_each_reply_whole_and_the_tokens_with_and_without_pictures():
    """Should keep every trial's reply whole under its own heading, each starting with its verdict line, and give the tokens of task 237's reviews with and without pictures and their difference."""
    t = RECORD.read_text()
    replies = dict(re.findall(r"^### (\w\d)\n\n````\n(.*?)````\n", t, re.M | re.S))
    assert sorted(replies) == ["A1", "A2", "A3", "B1", "B2", "B3", "C1", "C2", "C3"]
    for name, reply in replies.items():
        assert re.match(r"VERDICT: (PASS|FAIL)\n", reply), name
        assert "**Problems:**" in reply and "**Commands:**" in reply, name
    rows = dict(re.findall(r"^\| (\w\d) \|.*?\| ([\d,]+) \| \d+ \|$", t, re.M))
    tokens = {name: int(n.replace(",", "")) for name, n in rows.items()}
    assert sorted(tokens) == sorted(replies)
    with_pictures = sum(tokens[n] for n in ["A1", "A2", "A3"]) / 3
    without = sum(tokens[n] for n in ["B1", "B2", "B3"]) / 3
    assert f"| Mean | {round(with_pictures):,} | {round(without):,} |" in t
    assert f"**{round(without - with_pictures):,} tokens fewer**" in t
