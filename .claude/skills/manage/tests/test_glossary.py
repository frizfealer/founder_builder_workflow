"""Task 94: checks.py glossary, the check of the repo's GLOSSARY.md, and the glossary itself."""
import re

import pytest

import checks
from conftest import BASE, SKILL

ROOT = SKILL.parents[2]

GOOD = """# Workflow

The words the skills share.

## Language

### Labels

**blocking**:
The reviewer's label for a problem that fails the review.
defined in: docs/reviewer.md

**Lies**:
The class of finding where the spec states something the inputs do not support.
defined in: docs/spec.md
"""


def write_repo(tmp_path, glossary):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/reviewer.md").write_text("- **blocking**: a problem that fails the review.\n")
    (tmp_path / "docs/spec.md").write_text("- **Lies.** The spec states something.\n")
    path = tmp_path / "GLOSSARY.md"
    path.write_text(glossary)
    return path


def run(path, capsys):
    code = checks.main(["glossary", str(path)])
    return code, capsys.readouterr().out


def test_glossary_passes_a_good_file(tmp_path, capsys):
    """Should exit 0 when every entry has its three parts, points at a file holding its word, and no word repeats."""
    code, out = run(write_repo(tmp_path, GOOD), capsys)
    assert code == 0, out
    assert "2 entries" in out


def test_glossary_fails_a_file_that_does_not_exist(tmp_path, capsys):
    """Should exit 1 naming the entry whose defined in: file does not exist."""
    code, out = run(write_repo(tmp_path, GOOD.replace("docs/spec.md", "docs/gone.md")), capsys)
    assert code == 1
    assert re.search(r"FAIL entry 'Lies'.*docs/gone\.md.*does not exist", out), out
    assert "'blocking'" not in out


def test_glossary_fails_a_file_without_the_word(tmp_path, capsys):
    """Should exit 1 naming the entry whose file does not contain its word, a longer word that holds it included."""
    path = write_repo(tmp_path, GOOD)
    (tmp_path / "docs/reviewer.md").write_text("Label it minor, or pre-existing; nonblocking is not the word.\n")
    code, out = run(path, capsys)
    assert code == 1
    assert re.search(r"FAIL entry 'blocking'.*docs/reviewer\.md does not define 'blocking'", out), out
    assert "'Lies'" not in out


def test_glossary_fails_a_file_that_uses_the_word_but_does_not_define_it(tmp_path, capsys):
    """Should exit 1 when the word shows only in running text, not as a line's bold or code term or a heading's first word."""
    path = write_repo(tmp_path, GOOD)
    (tmp_path / "docs/reviewer.md").write_text("Label it **blocking**, or say blocking.\n- **blocking review:** x\n")
    code, out = run(path, capsys)
    assert code == 1
    assert re.search(r"FAIL entry 'blocking'.*docs/reviewer\.md does not define 'blocking'", out), out


@pytest.mark.parametrize("definition", ["  - `blocking`, *always*: x\n", "## Blocking labels\n", "* **Blocking.** x\n"])
def test_glossary_passes_each_form_of_definition(tmp_path, capsys, definition):
    """Should exit 0 when the word is a line's code or bold term, or a heading's first word, in any case."""
    path = write_repo(tmp_path, GOOD)
    (tmp_path / "docs/reviewer.md").write_text(definition)
    code, out = run(path, capsys)
    assert code == 0, out


def test_glossary_fails_an_entry_whose_file_cannot_be_read(tmp_path, capsys):
    """Should exit 1 naming the entry and its file when that file is not UTF-8 text, and still check the other entries."""
    path = write_repo(tmp_path, GOOD)
    (tmp_path / "docs/spec.md").write_bytes(b"- **Lies.** \xff\xfe\n")
    code, out = run(path, capsys)
    assert code == 1
    assert re.search(r"FAIL entry 'Lies'.*cannot read docs/spec\.md", out), out
    assert out.count("FAIL") == 1
    assert "GLOSSARY.md" not in out


def test_glossary_passes_an_avoid_line(tmp_path, capsys):
    """Should exit 0 when an entry carries the domain-modeling skill's _Avoid_: line, after its meaning or its defined in: line."""
    avoid = (GOOD.replace("fails the review.\n", "fails the review.\n_Avoid_: hard fail\n")
             .replace("docs/spec.md\n", "docs/spec.md\n_Avoid_: false\n"))
    code, out = run(write_repo(tmp_path, avoid), capsys)
    assert code == 0, out


def test_glossary_fails_a_word_with_two_entries(tmp_path, capsys):
    """Should exit 1 naming the second entry of a word, whatever its case."""
    second = "\n**Blocking**:\nThe label that fails a review.\ndefined in: docs/reviewer.md\n"
    code, out = run(write_repo(tmp_path, GOOD + second), capsys)
    assert code == 1
    assert re.search(r"FAIL entry 'Blocking'.*a second entry for the word", out), out
    assert out.count("FAIL") == 1


@pytest.mark.parametrize("broken, part", [
    ("**blocking**:\n", "word"),
    ("The reviewer's label for a problem that fails the review.\n", "meaning"),
    ("defined in: docs/reviewer.md\n", "defined in"),
])
def test_glossary_fails_an_entry_missing_a_part(tmp_path, capsys, broken, part):
    """Should exit 1 naming the entry that lacks its word, its one line of meaning or its defined in: line."""
    code, out = run(write_repo(tmp_path, GOOD.replace(broken, "")), capsys)
    assert code == 1
    fail = [line for line in out.splitlines() if line.startswith("FAIL")]
    assert len(fail) == 1, out
    assert ("entry at line 9" if part == "word" else "entry 'blocking'") in fail[0]
    assert {"word": "no **<word>**: line first", "meaning": "no line of meaning",
            "defined in": "no defined in: <file> line last"}[part] in fail[0]


def test_glossary_fails_two_lines_of_meaning(tmp_path, capsys):
    """Should exit 1 naming an entry with more than one line of meaning."""
    longer = GOOD.replace("fails the review.\n", "fails the review.\nIt is set by the reviewer.\n")
    code, out = run(write_repo(tmp_path, longer), capsys)
    assert code == 1
    assert re.search(r"FAIL entry 'blocking'.*2 lines of meaning", out), out


def test_glossary_cannot_run_without_its_file(tmp_path, capsys):
    """Should exit 2 when the glossary file is missing or has no ## Language section."""
    assert checks.main(["glossary", str(tmp_path / "GLOSSARY.md")]) == 2
    path = write_repo(tmp_path, GOOD.replace("## Language", "## Words"))
    assert checks.main(["glossary", str(path)]) == 2


# The words of step (c) of task 94's notes, each with the file that defines it.
WORDS = {
    ".claude/skills/manage/agents/reviewer.md": ["blocking", "minor", "pre-existing"],
    ".claude/skills/manage/SKILL.md": ["owner-fact", "permission", "your-action", "failed", "task",
                                       "working branch", "protected path", "review tag", "batch"],
    ".claude/skills/agent-spec/references/verification.md": ["finding", "Lies", "Gap", "Unclear"],
}


def test_repo_glossary_lists_the_shared_words_and_passes():
    """Should keep GLOSSARY.md at the repo's root with exactly the words of task 94, each pointing at its file, and pass checks.py glossary."""
    path = ROOT / checks.GLOSSARY
    ok, msg = checks.check_glossary(path)
    assert ok, msg
    entries = {lines[0]: lines[2] for _, lines in checks.glossary_entries(path.read_text())}
    expected = {f"**{w}**:": f"defined in: {f}" for f, words in WORDS.items() for w in words}
    assert entries == expected


def test_repo_glossary_fails_when_a_definition_is_deleted(tmp_path):
    """Should fail the glossary on a copy of the repo whose SKILL.md lost its Terms bullet for Batch, though the word stays in its text."""
    for source in WORDS:
        (tmp_path / source).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / source).write_text((ROOT / source).read_text())
    skill = tmp_path / ".claude/skills/manage/SKILL.md"
    text, n = re.subn(r"^- \*\*Batch:\*\*.*\n(?:  .*\n)*", "", skill.read_text(), flags=re.M)
    assert n == 1 and re.search(r"\bbatch\b", text)
    skill.write_text(text)
    (tmp_path / checks.GLOSSARY).write_text((ROOT / checks.GLOSSARY).read_text())
    ok, msg = checks.check_glossary(tmp_path / checks.GLOSSARY)
    assert not ok
    assert msg.count("FAIL") == 1 and "'batch'" in msg, msg


def test_consult_prints_the_owner_fact_condition_of_skill_md(repo, monkeypatch, capsys):
    """Should print for owner-fact the condition SKILL.md's list of the four reasons gives, word for word."""
    s = " ".join((SKILL / "SKILL.md").read_text().split())
    condition = s.split("- `owner-fact`: ")[1].split(". He gives the answer.")[0]
    assert condition.startswith("only he knows the answer:") and "taste" in condition
    monkeypatch.chdir(repo.path)
    assert checks.main(["consult", "1", "owner-fact", "--base", BASE]) == 0
    assert f"before parking as owner-fact: {condition}" in capsys.readouterr().out
