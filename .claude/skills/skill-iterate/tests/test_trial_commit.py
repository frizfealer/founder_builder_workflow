"""Task 76: /trial commits the new files its run added under results/<set>-k/, in one commit, and
nothing else, without asking the owner.

Runs in a throwaway git repo: the folder pattern and git commands of commands/trial.md step 7 are
read from that file and run as written. A file under results/ that was already committed and has
changed is left out and reported; when the run added no file, step 7 makes no commit.
"""
import re
import shlex
import subprocess
from pathlib import Path

import pytest

from test_grade_commit import status_paths

SKILL = Path(__file__).resolve().parents[1]
TRIAL_MD = SKILL / "commands" / "trial.md"


def step7():
    """The text of step 7 in commands/trial.md, whitespace collapsed."""
    text = TRIAL_MD.read_text()
    return " ".join(re.search(r"^7\. (.*?)^8\. ", text, re.S | re.M).group(1).split())


def step7_commands():
    """The `git ...` spans of step 7, in order."""
    return re.findall(r"`(git [^`]+)`", step7())


def folders(skill, set_name, n):
    """Step 7's <folders>: its results folder pattern filled in for k in 1..n."""
    pattern = re.search(r"`([^`]*<set>-<k>/)`", step7()).group(1)
    return [pattern.replace("<skill>", skill).replace("<set>", set_name).replace("<k>", str(k))
            for k in range(1, n + 1)]


def sort_status(out, dirs):
    """Sort `git status --porcelain` lines as step 7 says: new inside <folders> -> <paths>; any status
    other than new -> <changed>; new outside <folders> -> left out. The wording of the rule is held
    to this code by test_trial_md_states_the_commit_step."""
    paths, changed = [], []
    for line in out.splitlines():
        letters, path = line[:2], status_paths(line)[0]
        new = letters == "??" or "A" in letters
        if not new:
            changed.append(path)
        elif any(path.startswith(d) for d in dirs):
            paths.append(path)
    return paths, changed


def run_step7(repo, skill, set_name, n):
    """Run step 7's commands with <skill>, <set> and <paths> filled in.
    Returns (<paths>, <changed>, the last command's output or None when no commit is made)."""
    lists = {}

    def run(cmd):
        argv = []
        for tok in shlex.split(cmd):
            if tok in lists:
                assert lists[tok], f"{tok} is empty: git would get no path filter"
                argv += lists[tok]
            else:
                argv.append(tok.replace("<skill>", skill).replace("<set>", set_name))
        return repo.git(*argv[1:])

    first, *rest = step7_commands()
    paths, changed = sort_status(run(first), folders(skill, set_name, n))
    if not paths:
        return paths, changed, None
    lists["<paths>"] = paths
    out = ""
    for cmd in rest:
        out = run(cmd)
    return paths, changed, out


class Repo:
    def __init__(self, path):
        self.path = path

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.path), *args], check=True,
                              capture_output=True, text=True).stdout

    def write(self, rel, text):
        p = self.path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A repo with eval/demo: a committed baseline folder b-1 and two committed files outside eval."""
    empty = tmp_path / "gitconfig"
    empty.write_text("")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(empty))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for k, v in {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
                 "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}.items():
        monkeypatch.setenv(k, v)
    r = Repo(tmp_path / "repo")
    r.path.mkdir()
    r.git("init", "-q", "-b", "work")
    r.write("eval/demo/grading.json", "{}\n")
    r.write("eval/demo/results/b-1/trial.json", '{"label": "b-1"}\n')
    r.write("notes.md", "first\n")
    r.write("other.md", "first\n")
    r.git("add", "-A")
    r.git("commit", "-q", "-m", "start")
    return r


def write_trials(repo, set_name, n):
    """Stand-in trial runners and grade.py: each writes its results folder."""
    written = []
    for k in range(1, n + 1):
        for f in ("trial.json", "report.md", "rounds/round0-spec.md", "judge/key_recall.task.md"):
            rel = f"eval/demo/results/{set_name}-{k}/{f}"
            repo.write(rel, f"{set_name}-{k} {f}\n")
            written.append(rel)
    return written


def head(repo):
    return repo.git("rev-parse", "HEAD").strip()


def test_commit_trial_new_folder_beside_dirty_file(repo):
    """Should commit every new file of the set's folders in one commit and leave other dirty, staged and look-alike files out."""
    written = write_trials(repo, "e4", 2)
    repo.git("add", "-N", written[0])  # intent-to-add: status " A", still a new file of this run
    repo.write("eval/demo/results/e4-base-1/trial.json", "another set\n")  # matches e4-* but is not this run's
    repo.write("eval/demo/run-e4-1/scratch.md", "scratch\n")
    repo.write("notes.md", "dirty, not staged\n")
    repo.write("other.md", "dirty and staged\n")
    repo.git("add", "other.md")
    before = head(repo)

    paths, changed, status = run_step7(repo, "demo", "e4", 2)

    assert repo.git("rev-list", "--count", f"{before}..HEAD").strip() == "1"
    assert sorted(repo.git("show", "--name-only", "--format=", "HEAD").split()) == sorted(written)
    assert sorted(paths) == sorted(written)
    assert changed == []
    assert status == ""
    assert repo.git("log", "-1", "--format=%s").strip() == "eval/demo: trial e4"
    left = repo.git("status", "--porcelain", "--untracked-files=all")
    assert " M notes.md" in left and "M  other.md" in left
    assert "?? eval/demo/results/e4-base-1/trial.json" in left
    assert "?? eval/demo/run-e4-1/scratch.md" in left


def test_commit_trial_no_new_file_makes_no_commit(repo):
    """Should make no commit when the run added no file under its results folders, even with other dirty and staged files."""
    write_trials(repo, "s", 2)
    repo.git("add", "-A")
    repo.git("commit", "-q", "-m", "earlier commit of the set")
    repo.write("notes.md", "dirty, not staged\n")
    repo.write("other.md", "dirty and staged\n")
    repo.git("add", "other.md")
    before = head(repo)

    paths, changed, status = run_step7(repo, "demo", "s", 2)

    assert (paths, changed, status) == ([], [], None)
    assert head(repo) == before
    left = repo.git("status", "--porcelain")
    assert " M notes.md" in left and "M  other.md" in left


def test_commit_trial_leaves_out_and_reports_changed_committed_file(repo):
    """Should leave out a file under results that was already committed and has changed, commit the new files, and report the changed one by path."""
    repo.write("eval/demo/results/s-1/trial.json", "committed earlier\n")
    repo.git("add", "-A")
    repo.git("commit", "-q", "-m", "s-1 committed earlier")
    repo.write("eval/demo/results/s-1/trial.json", "rewritten by this run\n")
    repo.write("eval/demo/results/b-1/trial.json", "baseline changed\n")
    new = ["eval/demo/results/s-1/report.md", "eval/demo/results/s-2/trial.json"]
    for p in new:
        repo.write(p, "new\n")
    before = head(repo)

    paths, changed, status = run_step7(repo, "demo", "s", 2)

    assert repo.git("rev-list", "--count", f"{before}..HEAD").strip() == "1"
    assert sorted(repo.git("show", "--name-only", "--format=", "HEAD").split()) == sorted(new)
    assert sorted(changed) == ["eval/demo/results/b-1/trial.json", "eval/demo/results/s-1/trial.json"]
    assert status == ""
    left = repo.git("status", "--porcelain")
    assert " M eval/demo/results/s-1/trial.json" in left and " M eval/demo/results/b-1/trial.json" in left


def test_trial_md_states_the_commit_step():
    """Should say in commands/trial.md step 7 to commit in one commit without asking the owner, sort status lines as sort_status does, stop on an empty <paths> before git add, and report <changed>."""
    step = step7()
    rules = [
        "- status `??`, or an `A` in either of its two letters, with the path inside one of "
        "`<folders>`: a new file of this run; call them `<paths>`.",
        "- any other status: a file that was already committed and has changed. Leave it out of "
        "the commit and report its path; call them `<changed>`.",
        "- status `??` or an `A` in either letter outside `<folders>`: not this run's; leave it out.",
    ]
    sorting = re.search(r"Sort its lines: (.*?) If `<paths>` is empty", step).group(1)
    assert re.split(r" (?=- )", sorting) == rules
    assert [c.split()[1] for c in step7_commands()] == ["status", "add", "commit", "status"]
    assert step7_commands()[0] == "git status --porcelain --untracked-files=all -- eval/<skill>/results/"
    assert 'git commit -m "eval/<skill>: trial <set>" -- <paths>' in step7_commands()
    assert "in one commit" in step and "the owner is not asked" in step
    stop = re.search(r"If `<paths>` is empty[^.]*make no commit", step)
    assert stop and stop.start() < step.index("`git add")
    assert "must print nothing" in step
    assert "every path in `<changed>`" in step
    text = TRIAL_MD.read_text()
    assert text.index("6. Run `/grade") < text.index("7. Commit")


def test_trial_md_keeps_baseline_with_the_owner():
    """Should say in commands/trial.md that making a baseline is the owner's, and keep the sentence on what trials never edit."""
    flat = " ".join(TRIAL_MD.read_text().split())
    assert "Trials never edit the skill, `grading.json`, frozen inputs or baseline folders." in flat
    assert "Making a trial a baseline is the owner's" in flat
    assert "this command never does it" in flat
