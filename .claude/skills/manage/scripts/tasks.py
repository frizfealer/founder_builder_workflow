#!/usr/bin/env python3
"""The task list: one JSON file per task in tasks/, named <id>.json with the id zero-padded to 3.

Usage, from the repo root:
  tasks.py lint    every field valid, every dependency exists, Ready tasks complete and passing the Ready
                   check (ready_problems), and no task not yet started holding one of
                   EVERY_LIST_WORDINGS in its done_means; exit 1 on a problem
  tasks.py list    all tasks as one table
  tasks.py guess <tag>   the count, middle half and median of the agent tokens of the finished tasks
                   from id 150 on that carry the tag, and the token_guess they give; it reads the
                   tasks that lint clean and says how many it left out; exit 1 when no such task
                   has tokens recorded, 2 when the tag is not in tasks/tags.txt
  tasks.py next    the task the manager should take, or why there is none; exit 1 when there is none
  tasks.py batch [<n>]   up to n takeable tasks that can run at the same time, one per line, in
                   the order next would take them; n defaults to tasks_at_once in limits.json;
                   never more than the task merges left under the task limit since the latest
                   review tag; never a task that may edit a path checks.py stale watches for an
                   iterate task that is Ready, In progress, or Needs you with an unmerged
                   iterate/<skill>/<set> branch; never a deploy task (one with deploys) when the
                   deploy builder's definition was not on the working branch as the run started;
                   exit 1 when there is none, 2 when tasks_at_once is missing or not 1 or more, git
                   cannot count the task merges (the review tags missing in this clone included, as
                   checks.py merge-limit says) or list the iterate branches, or a skill or eval
                   folder's watched paths cannot be told
  tasks.py board [--open]   write build/task-board.html and print the number of tasks per status;
                            --open opens it in the browser
  tasks.py board --serve [--open]   serve the board at http://127.0.0.1:8765/ until Ctrl-C; it
                            reads tasks/ on every request and the page re-checks every few seconds

Run with --root <dir> to read <dir>/tasks/ instead of ./tasks/, and with --base <branch> to count
batch's task merges on <branch> instead of the working branch (the tests use it); any other
subcommand refuses --base with exit 2.
"""
import json
import re
import statistics
import sys
from fnmatch import fnmatchcase
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

TASKS_DIR = "tasks"
TAGS_FILE = "tags.txt"  # in TASKS_DIR, one allowed tag per line
MAX_TAGS = 3
STATUSES = ["Proposed", "Backlog", "Ready", "In progress", "Needs you", "Done", "Dropped"]
CLOSED = {"Done", "Dropped"}
VERIFIERS = {"script", "metrics", "reviewer", "advisor", "you"}
RUNS_AS = {"build", "iterate", "measurement", "you"}
PRIORITIES = ["high", "medium", "low"]
OUTSIDE_NEEDS = ["claude-api"]  # the fixed set; checks.py NEED_CHECKS holds the check for each
BOARD_TEMPLATE = Path(__file__).with_name("board.html")
BOARD_OUT = "build/task-board.html"
BOARD_PORT = 8765
LIMITS = ".claude/skills/manage/limits.json"  # tasks_at_once: the n of batch
SKILLS_DIR = ".claude/skills"  # one folder per skill; an iterate task names one of them
# One folder per eval; a result branch iterate/<name>/<set> is named for one. Its grading.json may
# name its skill ("skill"), and its TRIAL_READS list the paths of that skill its trials read.
EVALS_DIR = "eval"
TRIAL_READS = "reads.txt"
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# A done_means line, written (n) where a line starts: at the start of the text or of a text line,
# or after the . : ; ! or ? that ends the line before. A (n) inside a line is not a line number,
# nor one after an abbreviation that never ends a sentence: e.g., i.e., cf., vs., viz. ("etc."
# can end one, so a (n) after it still counts).
LINE_NUMBER = re.compile(r"(?:^\s*|(?:(?<!\b[eE]\.g)(?<!\b[iI]\.e)(?<!\b[cC]f)(?<!\b[vV]s)(?<!\b[vV]iz)\."
                         r"|[:;!?])['\")\]]*\s+)\((\d+)\)", re.M)

# The owner's fields: set by the owner; the manager may draft them only before Ready.
OWNER_FIELDS = ["done_means", "verified_by", "verifier_of_line", "may_edit", "deploys", "may_delete",
                "adds_tasks", "runs_as", "priority", "depends_on", "tags"]
REQUIRED = ["id", "title", "item", "motivation", "status", "added", "finished", "notes",
            "depends_on", "source_chat", "done_means", "verified_by", "may_edit", "runs_as",
            "priority", "tags", "tokens"]
# needs_you: the parked question. decided_for_you: one entry per decision made without the owner.
# outside_needs: what the task needs from outside systems, checked before a builder starts.
# for_retry: findings on files only the task's branch has. owner_verified: the date the owner checked.
# verifier_of_line: the one verifier of a done_means line, keyed by the line's number.
# may_delete: the paths a task branch may delete or rename that existed when it left the working branch.
# outside_problems: for a Proposed task, each earlier file and the problem in it the task is about.
# summary: the parts the owner reads to say Ready, change or drop (task 71; what, task 73; risk's level,
# task 99; why, task 201).
# adds_tasks: true lets the task's branch add several Proposed tasks, a slicing task's slices (task 158).
# deploys: the product folder whose existing service the task redeploys. Having it makes a task a deploy
# task, the only kind the deploy builder takes (checks.py builder, task 275).
OPTIONAL = ["draft_note", "needs_you", "decided_for_you", "outside_needs", "for_retry", "owner_verified",
            "verifier_of_line", "may_delete", "adds_tasks", "deploys", "outside_problems", "summary", "token_guess"]
# leaves_open: what the recommended answer removes, changes or commits the owner to, with the follow-up
# question that creates and its own recommended answer, or "nothing" (task 111).
NEEDS_YOU_KEYS = ["question", "recommendation", "leaves_open", "if_vetoed"]
# needs_you is written at each park and cleared when the task is Ready again, so a task's id does not
# date it. No task held one while task 111 was built; the ones a manager run that started before task
# 111 merged could still park in the form before it, with no leaves_open, are the ones In progress
# then. Their needs_you passes with or without it; every other needs_you is written after task 111
# and needs it. The exemption does not expire by itself: empty this set once neither task is In
# progress, or a later park of either passes without leaves_open.
NEEDS_YOU_BEFORE_111 = {106, 110}
DECIDED_KEYS = ["chosen", "rejected", "would_change"]
# why: one sentence, the reason for the choice. Optional, since entries written before task 68 have none.
DECIDED_WHY = "why"
SUMMARY_PARTS = ["outcome", "scope", "risk", "cost"]
# A Proposed or Ready task with an id from this one on needs a summary; tasks up to 71 were written
# before task 71 and pass with or without one.
SUMMARY_FROM_ID = 72
# what: the changes the task makes, a list of 1 to 6 non-empty texts. A Proposed or Ready task with an
# id from this one on needs it; tasks up to 73 pass with or without it (task 73).
WHAT = "what"
WHAT_MAX = 6
WHAT_FROM_ID = 74
# risk starts with its level, one of these words and a full stop; references/task-fields.md gives their
# meanings. A Proposed or Ready task with an id from this one on needs it; tasks up to 99 pass as they
# are (task 99).
RISK_LEVELS = ["Low.", "Medium.", "High."]
RISK_FROM_ID = 100
# why: the reason the task is needed, non-empty text, shown first wherever a summary is shown. A Proposed
# or Ready task with an id from this one on needs it; tasks up to 202 were written before task 201 merged
# and pass with or without it. The id, not the added date, marks a task as later: the manager gives every
# task its id, one above the highest, and 202 was the highest when task 201 merged (task 201).
WHY = "why"
WHY_FROM_ID = 203
# token_guess: {"low": <int>, "high": <int>}, the agent tokens a task is guessed to cost, the field lint
# reads where summary's cost holds the sentence for the owner (task 229). A Proposed or Ready task that
# runs as one of TOKEN_GUESS_RUNS_AS and was added after TOKEN_GUESS_AFTER, the day task 229 merged,
# needs it; a task added up to that day passes with or without it. The added date, not the id, marks a
# task as later here: tasks were drafted on the working branch on that day while task 229 was built, so
# no id marked where the rule starts. tests/test_token_guess.py fails when tasks/229.json is Done with
# another finished date, so a later merge moves this date with it.
TOKEN_GUESS = "token_guess"
TOKEN_GUESS_RUNS_AS = {"build", "iterate", "measurement"}
TOKEN_GUESS_AFTER = "2026-12-10"
# No guess goes lower: root DECISIONS.md, "A token guess starts from what finished tasks cost." (owner,
# 2026-12-10). The one place the number is written in the scripts.
TOKEN_GUESS_FLOOR = 200_000
# tasks.py guess reads the finished tasks from this id on, the ones DECISIONS.md counted (owner, 2026-12-10).
GUESS_FROM_ID = 150

# The Ready check (task 229): what stops a builder started by the manager from doing a Ready task,
# found from the text of the task. Each rule is fixed by a past case, a task set Ready that parked
# with no builder able to do it, and must pass every task built without trouble: tests/test_ready_check.py
# replays both on each task file as it stood in the commit that set it Ready. A task that runs as you
# is done in the owner's own session, so no rule applies to it.
# A builder started by the manager has no MCP server (agents/builder.md); task 220's done_means needed one.
# A mention forbids an MCP server and passes when a negation opens its clause, as task 226's line (4),
# "No slice has a builder use an MCP server, spend money, ...", the line DECISIONS.md asks a drafter to
# write, or stands at most three words before it, as "does not use an MCP server". A clause ends at a
# comma, colon, semicolon, a full stop before a space, a numbered line (n), or a word that opens another
# clause, so "No service exists until the builder makes it through Render's MCP server" fails.
MCP = re.compile(r"\bMCP\b")
CLAUSE_END = re.compile(r"[,:;]|\.\s|\(\d+\)|\b(?:until|unless|before|after|once|when|whenever|while|then|so|"
                        r"because|but|if)\b", re.I)
NEGATION_OPENS = re.compile(r"\s*(?:no|not|never|nor|none|nothing|without|cannot)\b", re.I)
NEGATION_NEAR = re.compile(r"(?:\b(?:no|not|never|nor|without|cannot)\b|n't)(?:\s+\S+){0,3}\s*$", re.I)
# A builder that runs to-tickets adds several Proposed tasks, which checks.py protected allows only
# with adds_tasks; task 189's item and notes had a builder run it, with no adds_tasks. The text that has
# the task run it: a form of run, start, invoke or use before to-tickets, or cut ... into slices, the words
# agents/builder.md starts to-tickets on. "can" before either, or "to" before the verb, names the means
# and passes, as task 158's "a builder can cut a build into slices" and "says when to start to-tickets".
RUNS_TO_TICKETS = re.compile(r"(?<!\bcan )(?<!\bto )\b(?:runs?|running|starts?|starting|invokes?|invoking|uses?|"
                             r"using)\s+(?:the\s+)?(?:skill\s+)?`?to-tickets\b"
                             r"|(?<!\bcan )\bcut(?:s|ting)?\s+(?:\S+\s+){0,8}?into\s+slices\b", re.I)

# The wordings lint refuses in the done_means of a task not yet started; references/task-fields.md, "The
# commands a done line names", has the reason and the rule for adding a wording.
EVERY_LIST_WORDINGS = (
    "the commands of each skill's, eval folder's and product folder's verify.txt",
    "every command of every verify.txt",
)
NOT_STARTED = ("Proposed", "Backlog", "Ready")
PRODUCT_FOLDER = re.compile(r"examples/\w[\w.-]*")  # the form of deploys


def task_path(root, task_id):
    return Path(root) / TASKS_DIR / f"{task_id:03d}.json"


def load_all(root):
    """Every task file under <root>/tasks/, keyed by id. Raises ValueError on unreadable JSON."""
    tasks = {}
    for p in sorted((Path(root) / TASKS_DIR).glob("*.json")):
        try:
            t = json.loads(p.read_text())
        except json.JSONDecodeError as e:
            raise ValueError(f"{p.name}: not valid JSON ({e})")
        tasks[p.name] = t
    return tasks


def load_tags(root):
    """The allowed tags from <root>/tasks/tags.txt. Raises ValueError when the file is missing."""
    p = Path(root) / TASKS_DIR / TAGS_FILE
    if not p.exists():
        raise ValueError(f"{TASKS_DIR}/{TAGS_FILE} does not exist")
    return parse_tags(p.read_text())


def parse_tags(text):
    """The allowed tags in the text of tasks/tags.txt: one per non-empty line."""
    return [line.strip() for line in text.splitlines() if line.strip()]


def write(root, task):
    task_path(root, task["id"]).write_text(json.dumps(task, indent=2, ensure_ascii=False) + "\n")


def written_lines(done_means):
    """The line numbers written (n) in done_means, as strings, in the order they first appear."""
    return list(dict.fromkeys(LINE_NUMBER.findall(done_means)))


def line_verifiers(t):
    """{line number: set of verifiers} for a task that lints. A line verifier_of_line names has
    that one verifier; any other line has every verifier in verified_by. A done_means that numbers
    no line is one line, "1"."""
    vol = t.get("verifier_of_line", {})
    return {n: {vol[n]} if n in vol else set(t["verified_by"])
            for n in written_lines(t["done_means"]) or ["1"]}


def _is_str_list(v):
    return isinstance(v, list) and all(isinstance(x, str) for x in v)


def needs_mcp(done_means):
    """True when done_means names an MCP server in a clause that a negation neither opens nor puts close
    before the mention."""
    for clause in CLAUSE_END.split(done_means):
        m = MCP.search(clause)
        if m and not (NEGATION_OPENS.match(clause) or NEGATION_NEAR.search(clause[:m.start()])):
            return True
    return False


def ready_problems(t):
    """The Ready check: what in task t's text stops a builder started by the manager from doing it, each
    saying what to change in the task; [] when nothing does. t holds its fields as lint wants them.
    lint runs it on every Ready task."""
    if t["runs_as"] == "you":
        return []
    errs = []
    if needs_mcp(t["done_means"]) and not t.get("deploys"):  # the deploy builder holds tools of Render's
        errs.append("its done_means needs an MCP server, and a builder started by the manager has none "
                    "(agents/builder.md; task 220): do that step in a session of the owner's first, and keep in "
                    "done_means only what a builder can then check")
    if not t.get("adds_tasks") and any(RUNS_TO_TICKETS.search(t[k]) for k in ["title", "item", "notes"]):
        errs.append("its title, item or notes have a builder run to-tickets or cut a build into slices, which adds "
                    "several Proposed tasks, "
                    "and adds_tasks is not true, so checks.py protected would refuse the branch (task 189): set "
                    "adds_tasks to true, or have the builder add one task")
    return errs


def every_list_wording(done_means):
    """The first of EVERY_LIST_WORDINGS that done_means holds, compared without backticks, in any case and
    with each run of spaces as one space, or None."""
    text = " ".join(done_means.replace("`", "").lower().split())
    return next((w for w in EVERY_LIST_WORDINGS if w in text), None)


def lint_task(name, t, allowed_tags):
    """Problems in one task, ignoring cross-task references."""
    errs = []
    if not isinstance(t, dict):
        return [f"{name}: not a JSON object"]
    missing = [k for k in REQUIRED if k not in t]
    unknown = [k for k in t if k not in REQUIRED and k not in OPTIONAL]
    if missing:
        errs.append(f"{name}: missing fields {missing}")
    if unknown:
        errs.append(f"{name}: unknown fields {unknown}")
    if missing:
        return errs
    e = errs.append
    if not isinstance(t["id"], int) or isinstance(t["id"], bool) or t["id"] < 1:
        e(f"{name}: id must be a positive integer")
    elif name != f"{t['id']:03d}.json":
        e(f"{name}: file name must be {t['id']:03d}.json")
    for k in ["title", "item", "motivation", "notes", "source_chat", "done_means", "added", "finished"]:
        if not isinstance(t[k], str):
            e(f"{name}: {k} must be a string")
    if "draft_note" in t and not isinstance(t["draft_note"], str):
        e(f"{name}: draft_note must be a string")
    if isinstance(t["title"], str) and not t["title"].strip():
        e(f"{name}: title is empty")
    status = t["status"]
    if status not in STATUSES:
        e(f"{name}: status {status!r} is not one of {STATUSES}")
    if isinstance(t["added"], str) and not DATE.match(t["added"]):
        e(f"{name}: added must be YYYY-MM-DD")
    if isinstance(t["finished"], str):
        if status in CLOSED and not DATE.match(t["finished"]):
            e(f"{name}: a {status} task needs finished as YYYY-MM-DD")
        if status not in CLOSED and t["finished"]:
            e(f"{name}: finished is set but status is {status}")
    if not _is_str_list(t["verified_by"]) or not set(t["verified_by"]) <= VERIFIERS:
        e(f"{name}: verified_by must be a list drawn from {sorted(VERIFIERS)}")
    vol = t.get("verifier_of_line", {})
    if not isinstance(vol, dict):
        e(f"{name}: verifier_of_line must be an object from a line number of done_means to one verifier")
    else:
        written = written_lines(t["done_means"]) if isinstance(t["done_means"], str) else []
        bad_keys = [k for k in vol if k not in written]
        bad_values = [v for v in vol.values() if not (isinstance(v, str) and v in VERIFIERS)]
        if bad_keys:
            e(f"{name}: verifier_of_line keys {bad_keys} are not line numbers written (n) in done_means")
        if bad_values:
            e(f"{name}: verifier_of_line values {bad_values} are not verifiers; use one of {sorted(VERIFIERS)}")
        unmapped = [n for n in written or ["1"] if n not in vol]
        if unmapped and _is_str_list(t["verified_by"]) and {"advisor", "you"} <= set(t["verified_by"]):
            e(f"{name}: verified_by has advisor and you, so line(s) {unmapped} would go to both, and the "
              f"advisor never rules on a line of yours; map each of them to one verifier in verifier_of_line")
    if not _is_str_list(t["may_edit"]):
        e(f"{name}: may_edit must be a list of paths")
    if not _is_str_list(t.get("may_delete", [])):
        e(f"{name}: may_delete must be a list of paths")
    if not isinstance(t.get("adds_tasks", False), bool):
        e(f"{name}: adds_tasks must be true or false")
    if "deploys" in t:
        if not (isinstance(t["deploys"], str) and PRODUCT_FOLDER.fullmatch(t["deploys"])):
            e(f"{name}: deploys must be the folder of the product it redeploys, written examples/<name>")
        if t["runs_as"] != "build":
            e(f"{name}: a task with deploys must run as build, for the deploy builder; it runs as {t['runs_as']!r}")
    if t["runs_as"] not in RUNS_AS | {""}:
        e(f"{name}: runs_as {t['runs_as']!r} is not one of {sorted(RUNS_AS)}")
    if t["priority"] not in PRIORITIES + [""]:
        e(f"{name}: priority {t['priority']!r} is not one of {PRIORITIES}")
    tags = t["tags"]
    if not _is_str_list(tags) or not 1 <= len(tags) <= MAX_TAGS:
        e(f"{name}: tags must be a list of 1 to {MAX_TAGS} tags from {TASKS_DIR}/{TAGS_FILE}")
    else:
        unknown_tags = [x for x in tags if x not in allowed_tags]
        if unknown_tags:
            e(f"{name}: tags {unknown_tags} are not in {TASKS_DIR}/{TAGS_FILE}")
    deps = t["depends_on"]
    if not isinstance(deps, list) or not all(
        isinstance(d, dict) and set(d) == {"id", "soft"} and isinstance(d["id"], int)
        and isinstance(d["soft"], bool) for d in deps
    ):
        e(f"{name}: depends_on must be a list of {{\"id\": <int>, \"soft\": <bool>}}")
    tok = t["tokens"]
    if tok is not None and not (
        isinstance(tok, dict) and set(tok) == {"agents", "main_session"}
        and isinstance(tok["agents"], int) and tok["agents"] >= 0
        and (tok["main_session"] == "not recorded" or isinstance(tok["main_session"], int))
    ):
        e(f"{name}: tokens must be null or {{\"agents\": <int>, \"main_session\": <int> | \"not recorded\"}}")
    if status == "Ready":
        for k in ["done_means", "verified_by", "runs_as", "priority"]:
            if not t[k]:
                e(f"{name}: a Ready task needs {k}")
        if all(isinstance(t[k], str) for k in ["title", "item", "notes", "done_means"]):
            for problem in ready_problems(t):
                e(f"{name}: a Ready task a builder cannot do: {problem}")
    if status in NOT_STARTED and isinstance(t["done_means"], str):
        wording = every_list_wording(t["done_means"])
        if wording:
            e(f"{name}: done_means holds {wording!r}, which has an agent run the lists of folders the task does not "
              f"touch: name the commands `checks.py verify` runs for the task's branch instead")
    ny = t.get("needs_you")
    keys = set(NEEDS_YOU_KEYS)
    if (isinstance(ny, dict) and "leaves_open" not in ny
            and isinstance(t["id"], int) and t["id"] in NEEDS_YOU_BEFORE_111):
        keys.discard("leaves_open")
    if ny is not None and not (isinstance(ny, dict) and set(ny) == keys
                               and all(isinstance(ny[k], str) and ny[k].strip() for k in ny)):
        e(f"{name}: needs_you must hold non-empty {NEEDS_YOU_KEYS} (leaves_open: what the recommended "
          f"answer leaves open, or nothing)")
    if status == "Needs you" and not ny:
        e(f"{name}: a Needs you task needs needs_you ({', '.join(NEEDS_YOU_KEYS)})")
    dfy = t.get("decided_for_you")
    if dfy is not None and not (isinstance(dfy, list) and all(
        isinstance(d, dict) and set(d) - {DECIDED_WHY} == set(DECIDED_KEYS)
        and all(isinstance(d[k], str) for k in DECIDED_KEYS)
        and (DECIDED_WHY not in d or isinstance(d[DECIDED_WHY], str) and d[DECIDED_WHY].strip())
        for d in dfy
    )):
        e(f"{name}: decided_for_you must be a list of {DECIDED_KEYS}, each with an optional "
          f"{DECIDED_WHY!r} of non-empty text")
    needs = t.get("outside_needs", [])
    if not _is_str_list(needs) or not set(needs) <= set(OUTSIDE_NEEDS) or len(set(needs)) != len(needs):
        e(f"{name}: outside_needs must be a list of distinct values from {OUTSIDE_NEEDS}")
    if not _is_str_list(t.get("for_retry", [])):
        e(f"{name}: for_retry must be a list of strings")
    op = t.get("outside_problems")
    if op is not None and not (isinstance(op, list) and op and all(
        isinstance(p, dict) and set(p) == {"file", "problem"}
        and all(isinstance(p[k], str) and p[k].strip() for k in p) for p in op
    )):
        e(f"{name}: outside_problems must be a non-empty list of {{\"file\": <path>, \"problem\": <text>}}")
    new_draft = (isinstance(status, str) and status in {"Proposed", "Ready"} and isinstance(t["id"], int)
                 and not isinstance(t["id"], bool))
    all_parts = [WHY, WHAT] + SUMMARY_PARTS
    if "summary" in t:
        sm = t["summary"]
        if not isinstance(sm, dict):
            e(f"{name}: summary must be an object with the parts {all_parts}")
        else:
            lacking = [k for k in SUMMARY_PARTS if k not in sm]
            empty = [k for k in SUMMARY_PARTS if k in sm and not (isinstance(sm[k], str) and sm[k].strip())]
            extra = [k for k in sm if k not in all_parts]
            if lacking:
                e(f"{name}: summary lacks the part(s) {lacking}")
            if empty:
                e(f"{name}: summary part(s) {empty} must be non-empty text")
            if extra:
                e(f"{name}: summary has part(s) {extra}; its parts are {all_parts}")
            if WHY in sm:
                if not (isinstance(sm[WHY], str) and sm[WHY].strip()):
                    e(f"{name}: summary {WHY} must be non-empty text")
            elif new_draft and t["id"] >= WHY_FROM_ID:
                e(f"{name}: a {status} task with an id above {WHY_FROM_ID - 1} needs a summary {WHY}: the "
                  f"problem, how it was found, what happens if the task is not done, and whether the problem "
                  f"was observed or is only a risk")
            if WHAT in sm:
                w = sm[WHAT]
                if not (isinstance(w, list) and 1 <= len(w) <= WHAT_MAX
                        and all(isinstance(x, str) and x.strip() for x in w)):
                    e(f"{name}: summary {WHAT} must be a list of 1 to {WHAT_MAX} non-empty texts")
            elif new_draft and t["id"] >= WHAT_FROM_ID:
                e(f"{name}: a {status} task with an id above {WHAT_FROM_ID - 1} needs a summary {WHAT}, "
                  f"a list of 1 to {WHAT_MAX} sentences")
            risk = sm.get("risk")
            if (new_draft and t["id"] >= RISK_FROM_ID and isinstance(risk, str) and risk.strip()
                    and not risk.startswith(tuple(RISK_LEVELS))):
                e(f"{name}: a {status} task with an id above {RISK_FROM_ID - 1} needs a summary risk that "
                  f"starts with {', '.join(RISK_LEVELS[:-1])} or {RISK_LEVELS[-1]}")
    elif new_draft and t["id"] >= SUMMARY_FROM_ID:
        needed = ([WHY] if t["id"] >= WHY_FROM_ID else []) + ([WHAT] if t["id"] >= WHAT_FROM_ID else [])
        e(f"{name}: a {status} task with an id above {SUMMARY_FROM_ID - 1} needs a summary "
          f"({', '.join(needed + SUMMARY_PARTS)})")
    ov = t.get("owner_verified", "")
    if not (isinstance(ov, str) and (ov == "" or DATE.match(ov))):
        e(f"{name}: owner_verified must be YYYY-MM-DD, or empty")
    how = (f"the middle half `tasks.py guess <tag>` prints for one of its tags, its low not under "
           f"{TOKEN_GUESS_FLOOR:,}")
    if TOKEN_GUESS in t:
        g = t[TOKEN_GUESS]
        if not (isinstance(g, dict) and set(g) == {"low", "high"}
                and all(isinstance(g[k], int) and not isinstance(g[k], bool) for k in g)):
            e(f"{name}: {TOKEN_GUESS} must be {{\"low\": <int>, \"high\": <int>}}, {how}")
        elif g["low"] > g["high"]:
            e(f"{name}: {TOKEN_GUESS} low {g['low']:,} is above its high {g['high']:,}; write {how}")
        elif new_draft and g["low"] < TOKEN_GUESS_FLOOR:
            e(f"{name}: {TOKEN_GUESS} low {g['low']:,} is under the floor of {TOKEN_GUESS_FLOOR:,} no guess goes "
              f"below (root DECISIONS.md); raise it to at least that")
    elif (new_draft and isinstance(t["runs_as"], str) and t["runs_as"] in TOKEN_GUESS_RUNS_AS
          and isinstance(t["added"], str) and t["added"] > TOKEN_GUESS_AFTER):
        e(f"{name}: a {status} task that runs as {t['runs_as']} and was added after {TOKEN_GUESS_AFTER} needs "
          f"{TOKEN_GUESS}, {{\"low\": <int>, \"high\": <int>}}: {how}")
    return errs


def lint(tasks, allowed_tags, other_ids=()):
    """Problems in the tasks; a depends_on may name one of them or one of other_ids, the ids of tasks
    held elsewhere (checks.py protected lints the tasks a branch adds against the working branch's)."""
    errs = []
    for name, t in tasks.items():
        errs += lint_task(name, t, allowed_tags)
    if errs:
        return errs
    ids = {t["id"] for t in tasks.values()} | set(other_ids)
    for name, t in tasks.items():
        for d in t["depends_on"]:
            if d["id"] not in ids:
                errs.append(f"{name}: depends on task {d['id']}, which does not exist")
            if d["id"] == t["id"]:
                errs.append(f"{name}: depends on itself")
    return errs


def finished_tokens(tasks, tag):
    """The tokens.agents, in order, of the finished tasks from GUESS_FROM_ID on that carry tag: Done, run
    by agents (runs_as in TOKEN_GUESS_RUNS_AS), with tokens recorded. Assumes the tasks lint clean."""
    return sorted(t["tokens"]["agents"] for t in tasks.values()
                  if t["id"] >= GUESS_FROM_ID and t["status"] == "Done" and tag in t["tags"]
                  and t["runs_as"] in TOKEN_GUESS_RUNS_AS and t["tokens"] is not None)


def spread(values):
    """(first quartile, median, third quartile) of a non-empty list of numbers, by the default method of
    statistics.quantiles; one value is all three."""
    if len(values) == 1:
        return values[0], values[0], values[0]
    q1, median, q3 = statistics.quantiles(values, n=4)
    return round(q1), round(median), round(q3)


def guess_lines(tasks, tag):
    """What tasks.py guess <tag> prints, or [] when no finished task carries the tag."""
    values = finished_tokens(tasks, tag)
    if not values:
        return []
    q1, median, q3 = spread(values)
    low = max(q1, TOKEN_GUESS_FLOOR)
    floor_note = f" (its low raised to the floor of {TOKEN_GUESS_FLOOR:,})" if low > q1 else ""
    return [f"tag {tag}: {len(values)} finished task(s) from id {GUESS_FROM_ID} on",
            f"middle half: {q1:,} to {q3:,}",
            f"median: {median:,}",
            f"token_guess: {json.dumps({'low': low, 'high': max(q3, low)})}{floor_note}"]


def waiting_on(t, by_id):
    """The ids of the tasks, not Done, that t may not start before: of its hard dependencies, and for a
    deploy task of the soft ones too, since it puts live only what is reviewed and merged."""
    return [d["id"] for d in t["depends_on"]
            if (t.get("deploys") or not d["soft"]) and by_id[d["id"]]["status"] != "Done"]


def ranked(tasks):
    """(takeable tasks in the order to take them, None), or ([], reason). Takeable: Ready, and
    waiting_on no task. Order: priority, then most open dependents, then lowest id. Assumes the
    tasks lint clean."""
    by_id = {t["id"]: t for t in tasks.values()}
    ready = [t for t in by_id.values() if t["status"] == "Ready"]
    if not ready:
        return [], "no task is Ready"
    takeable, blocked = [], []
    for t in ready:
        waiting = waiting_on(t, by_id)
        (blocked if waiting else takeable).append((t, waiting))
    if not takeable:
        lines = [f"task {t['id']} waits on {', '.join(map(str, w))}" for t, w in blocked]
        return [], "every Ready task has a hard dependency that is not Done: " + "; ".join(lines)
    takeable = [t for t, _ in takeable]
    takeable.sort(key=lambda t: (PRIORITIES.index(t["priority"]), -dependents(tasks, t), t["id"]))
    return takeable, None


def dependents(tasks, t):
    """How many open tasks depend on t, hard or soft."""
    return sum(1 for o in tasks.values() if o["status"] not in CLOSED
               and any(d["id"] == t["id"] for d in o["depends_on"]))


def pick_next(tasks):
    """(task, None) for the task to take, or (None, reason). Assumes the tasks lint clean."""
    takeable, why = ranked(tasks)
    if not takeable:
        return None, why
    t = takeable[0]
    return t, (f"Ready, every hard dependency Done, priority {t['priority']}, "
               f"{dependents(tasks, t)} open task(s) depend on it; {len(takeable)} task(s) could be taken")


def overlaps(p, q):
    """Whether two may_edit patterns can name one path. Matched one segment at a time, either
    pattern's * against the other's segment; a pattern ending in / covers everything under it."""
    a, b = p.rstrip("/").split("/"), q.rstrip("/").split("/")
    if not all(fnmatchcase(x, y) or fnmatchcase(y, x) for x, y in zip(a, b)):
        return False
    if len(a) == len(b):
        return True
    return (p if len(a) < len(b) else q).endswith("/")


def iterate_skill(t, skills):
    """The one name of skills an iterate task's title or item names, as a whole name; None when it
    names none or more than one, and then the task counts as iterating every skill. The wait rule
    passes eval folders' names too, so eval/manage-reviewer names manage-reviewer."""
    text = f"{t['title']} {t['item']}"
    found = {s for s in skills if re.search(rf"(?<![\w-]){re.escape(s)}(?![\w-])", text)}
    return found.pop() if len(found) == 1 else None


def conflict(a, b, skills):
    """Why tasks a and b cannot run at the same time, or None when they are independent: no hard
    dependency between them either way, no protected path named in both may_edit, and not two
    iterate tasks on one skill. Tags are not part of the test."""
    for x, y in ((a, b), (b, a)):
        if any(d["id"] == y["id"] and not d["soft"] for d in x["depends_on"]):
            return f"task {x['id']} hard-depends on task {y['id']}"
    shared = sorted({p for p in a["may_edit"] for q in b["may_edit"] if overlaps(p, q)})
    if shared:
        return f"tasks {a['id']} and {b['id']} both may edit {', '.join(shared)}"
    if a["runs_as"] == b["runs_as"] == "iterate":
        sa, sb = iterate_skill(a, skills), iterate_skill(b, skills)
        if sa is None or sb is None or sa == sb:
            which = sa if sa == sb else "one skill, as far as the script can tell"
            return f"tasks {a['id']} and {b['id']} both iterate {which}"
    return None


def hard_dependencies(by_id, t):
    """The ids of the tasks t hard-depends on, directly or through a chain of hard dependencies.
    by_id maps each id to its task. Stops at a cycle, which lint does not refuse beyond one task
    depending on itself."""
    found, todo = set(), [t]
    while todo:
        for d in todo.pop()["depends_on"]:
            if not d["soft"] and d["id"] not in found:
                found.add(d["id"])
                todo.append(by_id[d["id"]])
    return found


def waits_on_iterate(t, tasks, watched, kept):
    """Why t waits for an open iterate task, or None: t may edit a path the iterate task's result
    watches (watched, from watched_paths, keyed by eval or skill name), so its merge would make that
    result stale (tasks 115 and 143). An iterate task is open when it is Ready or In progress, or
    Needs you while kept (from kept_branches) holds a result branch of its name. An iterate task
    never waits for this, and two tasks a chain of hard dependencies orders, either way, are left to
    it: holding t there would leave every task of the chain blocked."""
    if t["runs_as"] == "iterate":
        return None
    by_id = {x["id"]: x for x in tasks.values()}
    for o in sorted(by_id.values(), key=lambda o: o["id"]):
        if o["runs_as"] != "iterate" or o["status"] not in {"Ready", "In progress", "Needs you"}:
            continue
        if o["id"] in hard_dependencies(by_id, t) or t["id"] in hard_dependencies(by_id, o):
            continue
        skill = iterate_skill(o, list(watched))
        names = [skill] if skill else list(watched)
        state = o["status"]
        if state == "Needs you":
            names = [s for s in names if kept.get(s)]
            if not names:
                continue
            state += f" with its result branch {', '.join(b for s in names for b in kept[s])} kept"
        paths = sorted({p for p in t["may_edit"] for s in names for w in watched[s] if overlaps(p, w)})
        if paths:
            which = skill or "every skill, as far as the script can tell"
            return (f"waits on iterate task {o['id']} on {which}, which is {state}, since task {t['id']} "
                    f"may edit {', '.join(paths)} and its merge would make that result stale")
    return None


def pick_batch(tasks, n, skills, room, kept, watched=None, no_deploy=None):
    """(tasks to take now, why). Goes down ranked(): a task joins when it waits on no open iterate
    task (waits_on_iterate, with kept from kept_branches and watched from watched_paths for each
    skill and eval name; without watched, whole_watch of each skill and its own eval) and
    conflicts with none already taken, up to n and up to room, the task merges left under the task
    limit, so no task is built that cannot merge. no_deploy, from checks.deployer_unseen, is why no
    deploy task can be taken now, or None. Assumes the tasks lint clean."""
    takeable, why = ranked(tasks)
    if not takeable:
        return [], why
    if watched is None:
        watched = {s: whole_watch(s, s) for s in skills}
    taken, left = [], []
    for t in takeable:
        wait = waits_on_iterate(t, tasks, watched, kept)
        if wait:
            left.append(f"task {t['id']}: {wait}")
            continue
        if no_deploy and t.get("deploys"):
            left.append(f"task {t['id']}: {no_deploy}")
            continue
        if len(taken) == n:
            left.append(f"task {t['id']}: {n} task(s) at once is the limit")
            continue
        if len(taken) >= room:
            left.append(f"task {t['id']}: the task limit leaves room for {max(room, 0)} more task "
                        f"merge(s) before the next review tag")
            continue
        clash = next((c for c in (conflict(t, o, skills) for o in taken) if c), None)
        if clash:
            left.append(f"task {t['id']}: {clash}")
        else:
            taken.append(t)
    return taken, (f"{len(taken)} of {len(takeable)} takeable task(s), at most {n} at once"
                   + ("; left for later: " + "; ".join(left) if left else ""))


def merges_left(root, base=None):
    """task_merges_per_review in limits.json minus the task merges on base (the working branch when
    None) since the latest review tag, counted as checks.py merge-limit counts them. Raises
    RuntimeError when git cannot count or the review tags are missing here (the message names the
    git fetch to run), and ValueError, with one line naming the key and the file,
    when the file cannot be read or the key is missing or not an integer."""
    import checks  # checks imports this module, so it cannot be imported at the top
    try:
        limit = json.loads((Path(root) / LIMITS).read_text()).get("task_merges_per_review")
    except (OSError, ValueError, AttributeError) as e:
        raise ValueError(f"task_merges_per_review cannot be read from {LIMITS}: {' '.join(str(e).split())}")
    if not isinstance(limit, int) or isinstance(limit, bool):
        raise ValueError(f"task_merges_per_review in {LIMITS} must be an integer; it is "
                         f"{'missing' if limit is None else repr(limit)}")
    return limit - checks.task_merges_since_review(root, base or checks.WORKING_BRANCH)[0]


def kept_branches(root, base=None):
    """{skill: [branch, ...]} for each iterate/<skill>/<set> branch, the name /iterate gives a result
    branch, that base (the working branch when None) has not merged. Raises RuntimeError when git
    cannot list them."""
    import checks  # checks imports this module, so it cannot be imported at the top
    out = checks.git(root, "branch", "--list", "--no-merged", base or checks.WORKING_BRANCH,
                     "--format=%(refname:short)", "iterate/*/*").stdout
    kept = {}
    for b in sorted(out.split()):
        kept.setdefault(b.split("/")[1], []).append(b)
    return kept


def watched_paths(root, name, base=None):
    """The paths, as base (the working branch when None) holds them, whose change since a result
    branch iterate/<name>/<set> left base makes that result stale, since its trials read them
    (task 143): of the skill folder of the skill eval/<name>/grading.json names, or else of
    <name>'s own skill folder, the paths
    eval/<name>/reads.txt lists, relative to that folder, or the whole folder when it lists none;
    then eval/<name>/. Raises ValueError when <name> is neither a skill folder nor an eval whose
    grading.json names its skill, or when reads.txt lists a path that skill folder does not hold:
    either way nothing real would be watched in its place."""
    import checks  # checks imports this module, so it cannot be imported at the top
    rev = base or checks.WORKING_BRANCH

    def held(path):
        return checks.git(root, "cat-file", "-e", f"{rev}:{path.rstrip('/')}", check=False).returncode == 0

    eval_dir = f"{EVALS_DIR}/{name}/"
    try:
        skill = json.loads(checks.show(root, rev, f"{eval_dir}grading.json") or "{}").get("skill")
    except (ValueError, AttributeError):
        skill = None
    if not (isinstance(skill, str) and skill):
        if not held(f"{SKILLS_DIR}/{name}"):
            raise ValueError(f"{name} is neither a skill folder nor an eval whose grading.json names its "
                             f"skill, so what its trials read is unknown")
        skill = name
    skill_dir = f"{SKILLS_DIR}/{skill}/"
    listed = [line.strip() for line in (checks.show(root, rev, f"{eval_dir}{TRIAL_READS}") or "").splitlines()
              if line.strip() and not line.strip().startswith("#")]
    missing = [p for p in listed if not held(skill_dir + p)]
    if missing:
        raise ValueError(f"{eval_dir}{TRIAL_READS} lists {', '.join(missing)}, which {skill_dir} does not "
                         f"hold on {rev}")
    return [skill_dir + p for p in listed] + [eval_dir] if listed else whole_watch(skill, name)


def whole_watch(skill, name):
    """What a result of eval <name> on <skill> watches when eval/<name>/reads.txt lists nothing:
    the whole skill folder and the eval folder."""
    return [f"{SKILLS_DIR}/{skill}/", f"{EVALS_DIR}/{name}/"]


def skill_names(root):
    return sorted(p.name for p in (Path(root) / SKILLS_DIR).iterdir() if p.is_dir())


def eval_names(root):
    evals = Path(root) / EVALS_DIR
    return sorted(p.name for p in evals.iterdir() if p.is_dir()) if evals.is_dir() else []


def tasks_at_once(root):
    """tasks_at_once in limits.json. Raises ValueError, with one line naming both, when the file
    cannot be read or the key is missing or not an integer of 1 or more."""
    try:
        n = json.loads((Path(root) / LIMITS).read_text()).get("tasks_at_once")
    except (OSError, ValueError, AttributeError) as e:
        raise ValueError(f"tasks_at_once cannot be read from {LIMITS}: {' '.join(str(e).split())}")
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError(f"tasks_at_once in {LIMITS} must be an integer of 1 or more; it is "
                         f"{'missing' if n is None else repr(n)}")
    return n


def _cell(v):
    if isinstance(v, list):
        return ",".join(f"{d['id']}{'~' if d['soft'] else ''}" if isinstance(d, dict) else str(d) for d in v)
    return str(v)


def table(tasks):
    cols = [("id", "id"), ("status", "status"), ("priority", "pri"), ("runs_as", "runs as"),
            ("verified_by", "verified by"), ("depends_on", "depends on"), ("title", "title")]
    rows = [[_cell(t[k]) for k, _ in cols] for t in sorted(tasks.values(), key=lambda t: t["id"])]
    widths = [max([len(h)] + [len(r[i]) for r in rows]) for i, (_, h) in enumerate(cols)]
    out = ["  ".join(h.ljust(w) for (_, h), w in zip(cols, widths)).rstrip()]
    out.append("  ".join("-" * w for w in widths))
    out += ["  ".join(c.ljust(w) for c, w in zip(r, widths)).rstrip() for r in rows]
    out.append("depends on: ~ marks a soft dependency")
    return "\n".join(out)


def board_data(tasks, allowed_tags, error=None):
    """What the board page shows. error is set when the tasks cannot be read or do not lint."""
    return {"statuses": STATUSES, "priorities": PRIORITIES, "tags": allowed_tags,
            "tasks": sorted(tasks.values(), key=lambda t: t["id"]), "error": error}


def board_page(data):
    # A "<" inside the JSON could end the <script> element early; \u003c parses back to "<".
    blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    return BOARD_TEMPLATE.read_text().replace("__BOARD_DATA__", blob)


def live_board_data(root):
    """board_data for the task files as they are now on disk."""
    try:
        tasks, allowed_tags = load_all(root), load_tags(root)
    except ValueError as e:
        return board_data({}, [], str(e))
    errs = lint(tasks, allowed_tags)
    if errs:
        return board_data({}, allowed_tags, f"the tasks do not lint ({len(errs)} problem(s)): {errs[0]}")
    return board_data(tasks, allowed_tags)


def board_server(root, port):
    """A local server: / is the board page, /tasks.json the task data, both read fresh per request."""
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            path = self.path.split("?")[0]
            if path == "/":
                body, kind = board_page(live_board_data(root)), "text/html"
            elif path == "/tasks.json":
                body, kind = json.dumps(live_board_data(root), ensure_ascii=False), "application/json"
            else:
                self.send_error(404)
                return
            raw = body.encode()
            self.send_response(200)
            self.send_header("Content-Type", f"{kind}; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def log_message(self, *args):
            pass

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def board(root, tasks, allowed_tags):
    """Write the board page under <root> and return (its path, {status: count})."""
    out = Path(root) / BOARD_OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(board_page(board_data(tasks, allowed_tags)))
    counts = {s: sum(1 for t in tasks.values() if t["status"] == s) for s in STATUSES}
    return out, counts


def main(argv):
    root = "."
    if "--root" in argv:
        i = argv.index("--root")
        root = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    base = None
    if "--base" in argv:
        i = argv.index("--base")
        base = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    flags = set(argv[1:])
    if argv[:1] == ["board"] and len(flags) == len(argv) - 1 and flags <= {"--open", "--serve"}:
        argv = argv[:1]
    else:
        flags = set()
    n = None
    if argv[:1] == ["batch"] and len(argv) == 2 and argv[1].isdigit() and int(argv[1]) > 0:
        n, argv = int(argv[1]), argv[:1]
    tag = None
    if argv[:1] == ["guess"] and len(argv) == 2:
        tag, argv = argv[1], argv[:1]
    if (len(argv) != 1 or argv[0] not in {"lint", "list", "next", "batch", "board", "guess"}
            or (argv[0] == "guess" and tag is None) or (base is not None and argv[0] != "batch")):
        print(__doc__)
        return 2
    if "--serve" in flags:
        try:
            server = board_server(root, BOARD_PORT)
        except OSError as e:
            print(f"FAIL cannot serve on 127.0.0.1:{BOARD_PORT} ({e})")
            return 1
        url = f"http://127.0.0.1:{BOARD_PORT}/"
        print(f"serving the task board at {url}; Ctrl-C stops it")
        if "--open" in flags:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        server.server_close()
        return 0
    try:
        tasks = load_all(root)
        allowed_tags = load_tags(root)
    except ValueError as e:
        print(f"FAIL {e}")
        return 1
    if argv[0] == "guess":
        if tag not in allowed_tags:
            print(f"FAIL {tag!r} is not a tag of {TASKS_DIR}/{TAGS_FILE}: {', '.join(allowed_tags)}")
            return 2
        # A drafter runs guess for a task lint fails until it has its token_guess, so guess reads the tasks
        # that lint clean on their own and does not wait for the rest.
        clean = {name: t for name, t in tasks.items() if not lint_task(name, t, allowed_tags)}
        lines = guess_lines(clean, tag)
        print("\n".join(lines) if lines else f"no finished task from id {GUESS_FROM_ID} on carries the tag {tag}")
        if len(clean) < len(tasks):
            print(f"left out {len(tasks) - len(clean)} task(s) that fail tasks.py lint")
        return 0 if lines else 1
    errs = lint(tasks, allowed_tags)
    if argv[0] == "lint":
        for err in errs:
            print(f"FAIL {err}")
        print(f"{len(tasks)} task(s), {len(errs)} problem(s)")
        return 1 if errs else 0
    if errs:
        print(f"the tasks do not lint ({len(errs)} problem(s)); run tasks.py lint")
        return 1
    if argv[0] == "list":
        print(table(tasks))
        return 0
    if argv[0] == "board":
        out, counts = board(root, tasks, allowed_tags)
        for s, n in counts.items():
            print(f"{s}: {n}")
        print(f"{len(tasks)} task(s); wrote {out}")
        if "--open" in flags:
            webbrowser.open(out.resolve().as_uri())
        return 0
    if argv[0] == "batch":
        import checks  # as in merges_left
        try:
            n = n or tasks_at_once(root)
            room = merges_left(root, base)
            kept = kept_branches(root, base)
            skills = skill_names(root)
            watched = {s: watched_paths(root, s, base) for s in sorted(set(skills) | set(eval_names(root)))}
            no_deploy = checks.deployer_unseen(root, base or checks.WORKING_BRANCH)
        except (ValueError, RuntimeError) as e:
            print(f"FAIL {e}")
            return 2
        taken, why = pick_batch(tasks, n, skills, room, kept, watched, no_deploy)
        for t in taken:
            print(f"task {t['id']}: {t['title']}")
        print(f"why: {why}" if taken else f"no task to take: {why}")
        return 0 if taken else 1
    t, why = pick_next(tasks)
    if t is None:
        print(f"no task to take: {why}")
        return 1
    print(f"task {t['id']}: {t['title']}\nwhy: {why}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
