"""Task 211's check: exit 0 when every point of its done_means that a program can test holds.

Run from the repo root:
    uv run --no-project --with playwright python examples/habit_tracker/prototype/check.py

1. The two copied skill folders hold exactly the source's files at the commit their SOURCE names:
   the repo, folder and commit are read from SOURCE, and each file's git blob id is compared with
   the one in GitHub's tree of that commit (needs the network; two GitHub API calls).
2. checks.py skills-in-repo exits 0.
3. main-screen.html opens from the file with no server, shows three versions behind one switcher
   (arrows and keys, wrapping, ?variant= kept in the URL), each with the same six habits and 90
   days, and a check-in made in one version shows in the others.
4. The three differ in structure: each has its own layout elements and its own first heading.
5. The reference app's name is in no tracked file outside tasks/, and the prototype folder holds no
   picture but the screenshots and loads nothing from outside the file.
6. The screenshots exist, one per version at 360px and at 1280px wide (task 253), are PNGs and differ.
7. tasks.py lint and checks.py glossary exit 0.
"""
import hashlib
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                           check=True, cwd=Path(__file__).parent).stdout.strip())
HERE = ROOT / "examples/habit_tracker/prototype"
SCRIPTS = ROOT / ".claude/skills/manage/scripts"

# per copied folder, the files it takes from the source repo's root besides the folder: its licence
COPIES = {".claude/skills/prototype": {"LICENSE"}, ".claude/skills/frontend-design": set()}
# sha256 of the reference app's name, lowercased with no space, so this file does not hold the name
REFERENCE_NAME = "13c8a9579e7bcdfc6a07f102a9313ec3d892d02570ceb1821826791553f5700e"
HABITS = ["Walk 20 minutes", "Glass of water first thing", "Read 10 pages", "Stretch before bed",
          "No phone after 10 pm", "Spanish practice"]
# per version: its first heading, and the element only it has with how many of them it shows
VERSIONS = {
    "A": ("Today list", "Saturday 5 December", ".va-check", 6),
    "B": ("Habit sheet", "Your last 90 days", ".vb-cell", 6 * 90),
    "C": ("Day calendar", "Every day since 7 September", ".vc-day", 90),
}

fails = []


def expect(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        fails.append(what)


def blob(path):
    return subprocess.run(["git", "hash-object", str(path)], capture_output=True, text=True,
                          check=True).stdout.strip()


def source_blobs(repo, commit, folder, extra):
    """{path in the copy: git blob id} of the source's files, read from GitHub's tree of the commit."""
    url = f"https://api.github.com/repos/{repo}/git/trees/{commit}?recursive=1"
    with urllib.request.urlopen(url, timeout=30) as response:
        tree = json.load(response)
    assert not tree["truncated"], f"GitHub cut the tree of {repo} at {commit} short"
    blobs = {t["path"]: t["sha"] for t in tree["tree"] if t["type"] == "blob"}
    files = {p.removeprefix(folder + "/"): b for p, b in blobs.items() if p.startswith(folder + "/")}
    return files | {p: blobs[p] for p in extra}


# 1. the copies, against the source itself at the repo, folder and commit SOURCE names
for folder, extra in COPIES.items():
    source = (ROOT / folder / "SOURCE").read_text()
    named = re.search(r"^Source: https://github\.com/([\w.-]+/[\w.-]+), folder (\S+?)/?$", source, re.M)
    commit = re.search(r"\bcommit ([0-9a-f]{40})\b", source)
    expect(bool(named and commit), f"{folder}/SOURCE names the source repo, its folder and a full commit")
    if not (named and commit):
        continue
    repo, source_folder = named.groups()
    try:
        blobs = source_blobs(repo, commit[1], source_folder, extra)
    except OSError as e:  # no network, or GitHub refused (its unauthenticated limit is 60 calls an hour)
        expect(False, f"{folder}: read the source's files from GitHub ({e})")
        continue
    files = {p.relative_to(ROOT / folder).as_posix() for p in (ROOT / folder).rglob("*") if p.is_file()}
    expect(files == set(blobs) | {"SOURCE"},
           f"{folder} holds {repo} {source_folder}'s files and SOURCE, nothing else")
    expect(all(blob(ROOT / folder / f) == b for f, b in blobs.items() if f in files),
           f"{folder}: every file is {repo}'s text at {commit[1][:7]}")


# 2 and 7. the repo's own checks
def run(*args):
    r = subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, cwd=ROOT)
    return r.returncode == 0


expect(run(SCRIPTS / "checks.py", "skills-in-repo"), "checks.py skills-in-repo exits 0")
expect(run(SCRIPTS / "tasks.py", "lint"), "tasks.py lint exits 0")
expect(run(SCRIPTS / "checks.py", "glossary"), "checks.py glossary exits 0")

# 3 and 4. the prototype in a browser, opened from the file as a double click opens it
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.goto((HERE / "main-screen.html").as_uri())
    expect(page.evaluate("HABITS.length === 6 && DAYS === 90 && dates.length === 90"),
           "the data is six habits and 90 days")
    seen = []
    for step in range(4):  # A, B, C, then wrap to A
        key = page.evaluate("document.body.dataset.variant")
        name, heading, element, count = VERSIONS[key]
        seen.append(key)
        text = page.inner_text("#root")
        expect(page.inner_text("#label") == f"{key} ({name})", f"{key}: the switcher says {key} ({name})")
        expect(page.inner_text("#root h1") == heading, f"{key}: its first heading is {heading!r}")
        expect(page.locator(element).count() == count, f"{key}: shows {count} of {element}")
        expect(all(h in text for h in HABITS), f"{key}: shows all six habits")
        expect(sum(page.locator(VERSIONS[k][2]).count() > 0 for k in VERSIONS) == 1,
               f"{key}: no element of another version is on the page")
        if step:
            expect(f"?variant={key}" in page.url, f"{key}: the URL keeps ?variant={key}")
        if step < 3:
            page.keyboard.press("ArrowRight")
    expect(seen == ["A", "B", "C", "A"], "the right arrow key goes A, B, C and wraps to A")
    page.click("#prev")
    expect(page.evaluate("document.body.dataset.variant") == "C", "the left arrow button wraps from A to C")
    page.click('.vc-toggle[data-toggle="read"]')  # check in Read 10 pages today, in C
    page.click("#prev")
    expect("3 of 6 done today" in page.inner_text("#root"), "a check-in made in C shows in B")
    page.goto((HERE / "main-screen.html").as_uri())
    expect("2 of 6 done today" in page.inner_text("#root"), "a reload starts over: state is in memory only")
    browser.close()

# 5. nothing of the reference app
tracked = subprocess.run(["git", "ls-files"], capture_output=True, text=True, cwd=ROOT, check=True).stdout.split()
hits = []
for path in tracked:
    if path.startswith("tasks/") or not (ROOT / path).is_file():
        continue
    try:
        words = re.findall(r"[a-z]+", (ROOT / path).read_text().lower())
    except UnicodeDecodeError:
        continue
    candidates = set(words) | {a + b for a, b in zip(words, words[1:])}
    if any(hashlib.sha256(w.encode()).hexdigest() == REFERENCE_NAME for w in candidates):
        hits.append(path)
expect(not hits, f"the reference app's name is in no tracked file outside tasks/ {hits or ''}")
here = HERE.relative_to(ROOT).as_posix()
expect({f"{here}/{p.name}" for p in HERE.iterdir() if p.is_file()} <= set(tracked),
       "every file of the prototype folder is tracked by git")
pictures = sorted(p.name for p in HERE.iterdir() if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".ico"})
# shoot.py's names: version-<x>-360.png at 360px wide, version-<x>.png at 1280px
SHOTS = sorted(f"version-{k}{suffix}.png" for k in "abc" for suffix in ("-360", ""))
expect(pictures == SHOTS, "the prototype folder holds no picture but the six screenshots")
html = (HERE / "main-screen.html").read_text()
expect(not re.search(r"https?://|<img|url\(|<link|@import|src=", html), "main-screen.html loads nothing from outside itself")

# 6. the screenshots
shots = [(HERE / name).read_bytes() for name in SHOTS]
expect(all(s.startswith(b"\x89PNG") for s in shots) and len(set(shots)) == len(SHOTS), "six different PNG screenshots")

print(f"\n{'FAIL' if fails else 'pass'}: {len(fails)} failed")
sys.exit(1 if fails else 0)
