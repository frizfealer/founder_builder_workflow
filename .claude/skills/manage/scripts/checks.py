#!/usr/bin/env python3
"""The manager's mechanical checks. Run from inside the repo.

  checks.py protected <task-id> <branch>   files <branch> changes against the working branch,
                                           checked against protected-paths.txt, and each file it
                                           deletes or renames against the task's may_delete, and the
                                           task files it adds: one Proposed task naming its
                                           outside_problems, or, when the task's adds_tasks is
                                           true, any number of Proposed tasks that pass lint;
                                           exit 1 on a failure
  checks.py merge-limit                    task merges on the working branch since the latest
                                           review tag, against limits.json; exit 1 at the limit;
                                           exit 2 when it cannot count: the clone holds no review
                                           tag while origin holds one, or origin cannot be reached
                                           to tell, or a shallow clone's history stops before its
                                           review tags; the line names the git fetch to run first
  checks.py review <task-id>               the task's latest saved review reply in the working
                                           tree; exit 1 when none exists or its first line is
                                           not "VERDICT: PASS" (only for a task verified by
                                           reviewer or script)
  checks.py record-read <reply> <commit>   write the commit a saved reply (tasks/reviews/<id>-<n>.md
                                           or tasks/advice/<id>-<n>.md) read, as a full id, under
                                           "<id>-<n>" in the read.json beside it; exit 2 when it
                                           cannot (no such reply or commit, another commit recorded)
  checks.py read <task-id> <branch>        one line for the task's latest review reply: no read.json
                                           entry, or it read another commit than the branch's last,
                                           or that one. Reports only: exit 0 in all three, 2 when it
                                           cannot run
  checks.py miss <task-id>                 one line per review reply that passed a commit an advisor
                                           reply starting RULING: FAILS read too, unless a file in
                                           tasks/misses/ names it already; nothing when there is none
  checks.py needs <task-id>                run the check of each of the task's outside_needs;
                                           exit 1 with a one-line reason at the first that fails
  checks.py builder <task-id>              the agent that builds the task: manager-deployer for a
                                           deploy task (one with deploys), manager-builder for any
                                           other; exit 1 for a deploy task that depends on a task
                                           not Done, or when the deploy builder's definition was not
                                           on the working branch as the run started; 2 when the
                                           working branch holds no file for the task
  checks.py before-deploy <task-id> <live commit>
                                           during a run: whether the working branch's last commit
                                           may go live in place of <live commit>, the full id Render
                                           gives. Exit 1, naming the park reason, when a migration
                                           added since does anything but create a table, add a
                                           column or add an index, when the product's render.yaml
                                           names an environment variable its DEPLOY.md does not
                                           record as entered, or when the push would carry a change
                                           to another product's render.yaml; 2 when it cannot tell.
                                           It records its verdict, which push-hook reads
  checks.py unmerged <branch> <path>[:<line>[-<line>]]...
                                           whether every finding is on a file new on <branch>, or on
                                           lines <branch> added or changed since it left the working
                                           branch, so it is the task's own (its fix pass, or its
                                           for_retry); exit 1 when any is not
  checks.py comments <branch>              each comment line of a code file that <branch> added or
                                           changed since it left the working branch, one per line
                                           as <path>:<line>: <text>, the comment review's list;
                                           exit 0 when there is one, 1 when there is none (no
                                           comment review), 2 when <branch> names no commit
  checks.py decisions [<since>]            each line the working branch added or changed since
                                           <since> in a page that decision-pages.txt lists, <since>
                                           by default the last commit with a line of its message
                                           starting "manage: run report", one per line as
                                           <path>:<line>: <text>, the advisor's input for job (f);
                                           exit 0 when there is one, 1 when there is none (no
                                           advisor for it), 2 when it cannot run (no such commit,
                                           no run report commit, no decision-pages.txt)
  checks.py superseded <branch>            exit 0 when the branch is superseded, so the manager may
                                           delete it with git branch -D: named task/<id> or
                                           task/<id>-<n>, task <id> Done and merged on the working
                                           branch, checked out in no worktree; prints its last commit
                                           and, when the working branch cannot reach it, the git tag
                                           kept/<branch with / as -> command to run first.
                                           Exit 1 otherwise, with the conditions that failed, the
                                           files that differ, and a recommendation; 2 for no branch
  checks.py owner <task-id>                exit 1 while the task waits for the owner's check
                                           (a line verified by you, owner_verified is empty); the
                                           message names only the owner's lines
  checks.py advice <task-id>               for each line the advisor verifies (and you do not), the
                                           latest saved advisor reply on it in the working tree; exit 1
                                           when one has none or its first line is not "RULING: HOLDS"
  checks.py consult <task-id> <reason> [<branch>]
                                           before a park: exit 0 when the advisor is consulted first,
                                           1 when the task always parks without it, 2 for a reason not
                                           in the list, 3 when it cannot decide (no task file on the
                                           working branch, no such branch). The always-park conditions
                                           the repo shows are checked, whatever the reason, the paid
                                           claude-api check included; <branch> is the task's branch,
                                           left out when there is none
  checks.py skills                         every skill the agent files in agents/ name, one per line:
                                           each frontmatter skills list, and each instruction to
                                           invoke a skill with the Skill tool
  checks.py skills-in-repo                 exit 1 naming each skill that skills prints and that has
                                           no SKILL.md under .claude/skills/<name>/, a name with a
                                           plugin prefix (plugin:skill) always among them; 0 when
                                           each has one
  checks.py drafts <task-id>               the Proposed tasks that hard-depend on the task and have
                                           an empty done_means, one id per line (the manager drafts
                                           their fields, the advisor reviews the draft)
  checks.py report-form <file>             the newest run of a run report (tasks/RUNS.md): exit 1
                                           naming each Needs you item, but a Proposed task shown by
                                           its summary, that lacks one of the five parts of step 9
                                           (Question, Recommended, Leaves open, If you say no,
                                           Reason naming one of the four reasons, with its Why) or
                                           whose Recommended holds two answers joined by
                                           " or ", and, in a run after 2026-12-04 13:52, each
                                           Proposed task shown by its summary whose first part
                                           is not a non-empty Why; while a run is active, also naming each
                                           product spec a merged task changed whose fallback line, as it
                                           is, the newest run lacks under "### Fallback row"; 0
                                           otherwise, a Needs you with no item included; 2 when it
                                           cannot read the file or a run in it, a newest run with
                                           no "### Needs you" heading included, or when check.py
                                           cannot load a spec's model
  checks.py fallback [<spec> <from> <to>]  for the spec folder <spec> (any folder holding a
                                           model.py) at two commits: the number of chart states in
                                           which the fallback step is the agent's only step at each,
                                           or that its model.py names no FALLBACK, so check.py
                                           counts none, and the chart states <to> adds, or "no
                                           change", from agent-spec's check.py (fallback_states).
                                           With no argument, during a run: that line for each
                                           product spec (a folder holding a model.py and a
                                           rules.md, not under eval/ or a tests/ folder) changed
                                           since run-start, the run report's lines under
                                           "### Fallback row". Exit 2 when neither commit holds
                                           <spec>/model.py, when check.py cannot load a model, or
                                           with no argument when no run is active
  checks.py glossary [<file>]              the glossary, GLOSSARY.md at the repo's root by default:
                                           exit 1 naming each entry that lacks its word, its one
                                           line of meaning or its "defined in: <file>" line (an
                                           "_Avoid_:" line is skipped), points at a file that does
                                           not exist, cannot be read or does not define the word as
                                           a line's bold or code term or a heading's first word, or
                                           repeats a word; 0 otherwise; 2 when it cannot read the
                                           glossary or it has no "## Language" heading
  checks.py run-start | run-end            mark a manager run active / no longer active. run-start
                                           also removes each leftover worktree under build/worktrees/
                                           that holds no uncommitted change, reports the others, and
                                           reports each task left In progress, with a recommendation.
                                           It exits 1 and marks nothing while a worktree's .git file
                                           and the repo's record of it do not name each other
  checks.py main-folder                    during a run: exit 1 unless the main folder is on the
                                           working branch with no change to a tracked file, and every
                                           commit the working branch gained since run-start is the
                                           manager's
  checks.py try-merge <task-id> <worktree> [<command>...]
                                           during a run: merge the working branch into the task's
                                           worktree without committing, give the task files the
                                           branch adds their ids as new-tasks does, run each command
                                           there, undo the merge. It runs every command of the
                                           task's verify record on the branch's last commit too,
                                           and each command once, as reviewer-commands compares
                                           them. Exit 0 when it merges and every command passes;
                                           on a conflict or a failing command, exit 1 the first time
                                           in this run (rebuild once) and 3 after that (park); exit 2
                                           when it cannot run (no active run, uncommitted changes).
                                           When the working branch changed only files under tasks/
                                           since the branch was cut, it makes no trial merge and
                                           runs no command, says so and exits 0
  checks.py new-tasks <branch>             step 7, in the main folder's open merge of <branch>: give
                                           each task file the branch adds the next free id on the
                                           working branch, in the order of their ids, rewrite each
                                           depends_on among them to match, give a path it leaves
                                           the working branch's file back, and stage it all; prints
                                           each move. Exit 0, 1 when a conflict is left in another
                                           file, 2 when no merge of <branch> is open
  checks.py verify <task-id> <branch> <worktree> [<command>...]
                                           after each builder, before any advisor or reviewer: for
                                           each skill folder, eval/<name>/ folder and product
                                           folder (examples/<name>/ with a verify.txt) the branch's
                                           diff against the working branch touches, in the folder
                                           or at a path its reads.txt lists, the
                                           commands of its verify.txt as the working branch holds
                                           it, each once, tasks.py lint when no list held it, then
                                           each command given that does not repeat those, as
                                           reviewer-commands compares them, all run
                                           in the worktree; prints each with its exit code, the
                                           end of its output and the file under build/verify/ in
                                           the worktree that holds all of it, a "pictures:" line
                                           for each product whose folder build/pages/<product>/ in
                                           the worktree holds files after its commands ran, each
                                           existing test file the diff changes, each
                                           command's wall time, and a "slower:" line
                                           for each command it flags as slow (when: SKILL.md, the
                                           verify bullet), a report that changes no exit code.
                                           During a run it then records, in the run's state and in
                                           the history kept beside it, the branch's last commit,
                                           passed or failed, each command's time and exit code,
                                           and, for each given command not run, the listed ones
                                           that stand for it, replacing the task's earlier record
                                           in the run's state. Exit 0 when every command exits
                                           0, 1 when one fails, 2 when it cannot run (no task file on
                                           the working branch, no such branch, the worktree not at the
                                           branch's last commit or holding uncommitted changes)
  checks.py reviewer-commands <task-id> <branch> <worktree> <file>
                                           during a run: the commands a reviewer named, one per line
                                           of <file> (a blank or # line is skipped), run in the
                                           worktree, but for each one that repeats the task's verify
                                           record (when: SKILL.md, the reviewer-commands bullet):
                                           for that one it prints the recorded commands, exit codes
                                           and commit. A command push-hook refuses is not run and
                                           fails. Exit 0 when every command passes, run or recorded,
                                           1 when one fails, 2 when it cannot run (no active run, no
                                           such <file> or no command in it, no task file on the
                                           working branch, no such branch, or the worktree not at
                                           the branch's last commit)
  checks.py stale <skill> <branch>         exit 1 when the working branch changed, since <branch>
                                           left it, what a result of eval/<skill>/ watches: that
                                           folder, and of the skill its grading.json names (else
                                           <skill>) the paths its reads.txt lists, or the whole
                                           skill folder when it lists none; exit 2 when <skill> is
                                           neither a skill folder nor an eval whose grading.json
                                           names its skill, or reads.txt lists a path that skill
                                           folder does not hold
  checks.py tokens [<task-id> <n>]         during a run: add n agent tokens to the task's count; with
                                           no arguments, print each task's count and the total
  checks.py push-hook                      Claude Code PreToolUse hook: while a run is active, refuse
                                           git push unless it is the deploy builder's push of the
                                           working branch on a commit before-deploy passed, git
                                           clean, a forced branch deletion unless it is
                                           git branch -D <name> alone and superseded passes for it, a
                                           git merge of a task branch unless protected, owner, review,
                                           advice and merge-limit pass for its task and its verify
                                           record says passed on its last commit, the run report's
                                           commit (a git commit naming tasks/RUNS.md) unless
                                           report-form passes on it and, when its Needs you holds an
                                           item of the five-part form, the commit names this run's
                                           tasks/advice/run-<date>-<time>.md, and claude -p or
                                           ant unless the command names the worktree of a task that
                                           needs claude-api (reads the hook's JSON on stdin)

--base <branch> replaces the working branch (the tests use it).

A task merge is a merge commit on the working branch's first-parent line whose subject starts
"Merge task <id>:". A review tag is any tag named review/<anything>, e.g. review/2026-11-20.
The protected-path list and the task's "may edit" are read from the working branch, never from
the task's branch, so a branch cannot grant itself an edit; what the branch changed in its own
task file is read against that file's copy at the fork point. needs, owner and consult read the
task file from the working branch too; a task file the working branch does not hold is an error.
verify reads each skill's, eval folder's and product folder's verify.txt and reads.txt from the
working branch for the same reason: a task cannot shorten the list that judges it.
"""
import ast
import fnmatch
import io
import json
import os
import posixpath
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import tokenize
from datetime import datetime
from pathlib import Path

from deploy import blueprint_names, entered_names, migration_faults
from tasks import TAGS_FILE, TRIAL_READS, line_verifiers, lint, load_all, parse_tags, waiting_on, watched_paths
from tasks import written_lines
from tasks import write as write_task

WORKING_BRANCH = "re-create-from-scratch"
SKILL_DIR = ".claude/skills/manage"
PROTECTED_LIST = f"{SKILL_DIR}/protected-paths.txt"
LIMITS = f"{SKILL_DIR}/limits.json"
TASKS_DIR = "tasks"
# The only fields of its own task file a task branch may change; every other field is the
# working branch's copy. So a task branch cannot set owner_verified (the owner's) or for_retry
# (the manager writes it on the working branch when it parks the task).
MANAGER_FIELDS = {"status", "finished", "tokens", "needs_you", "decided_for_you"}
REVIEW_TAG_GLOB = "review/*"
# The fetches that bring a clone the owner's review tags, and a shallow clone the history they mark.
FETCH_REVIEW_TAGS = "git fetch origin 'refs/tags/review/*:refs/tags/review/*'"
UNSHALLOW = "git fetch --unshallow origin"
TASK_MERGE = re.compile(r"^Merge task \d+:")
REVIEWS_DIR = f"{TASKS_DIR}/reviews"  # <id>-<n>.md, one per reviewer reply, n from 1
REVIEW_PASS = "VERDICT: PASS"
ADVICE_DIR = f"{TASKS_DIR}/advice"  # <id>-<n>.md, one per advisor reply, n from 1
ADVICE_HOLDS = "RULING: HOLDS"
ADVICE_LINE = re.compile(r"^JOB: a \((\d+)\)$")  # second line of a reply that verifies line (n)
MARKER = "manage-run-active"  # in the git common dir, so every worktree of the clone sees it
# The run's state, one "<key> <value>" line each after the marker's first line (the start time):
# "start <commit>" the working branch at run-start, "merge-failed <id>" for each failed try-merge,
# "tokens <id> <n>" for each agent result, "verify <id> <commit> passed|failed" for each run of
# checks.py verify, of which the task's last one is its record, "deploy <id> <commit> passed|refused" for
# each run of checks.py before-deploy, of which the run's last one counts.
WORKTREES = "build/worktrees"  # the task worktrees, under the main folder; build/ is git-ignored
# The commits the manager makes on the working branch between run-start and run-end. Every one
# but a task merge changes only files under tasks/.
MANAGER_COMMIT = re.compile(r"^task \d+: (in progress|parked|drafted from task \d+)$")


def git(repo, *args, check=True):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r


def show(repo, rev, path):
    """File content at rev, or None when the file does not exist there."""
    r = git(repo, "show", f"{rev}:{path}", check=False)
    return r.stdout if r.returncode == 0 else None


# --- protected paths -------------------------------------------------------------------------

def matches(pattern, path):
    """Segment-wise glob: * stays within one segment; a trailing / covers the whole folder."""
    folder = pattern.endswith("/")
    pat = pattern.rstrip("/").split("/")
    seg = path.split("/")
    if folder:
        return len(seg) > len(pat) and all(fnmatch.fnmatchcase(s, p) for s, p in zip(seg, pat))
    return len(seg) == len(pat) and all(fnmatch.fnmatchcase(s, p) for s, p in zip(seg, pat))


def parse_list(text):
    rules = []
    for n, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) != 2 or parts[0] not in {"named", "append-only"}:
            raise ValueError(f"{PROTECTED_LIST}:{n}: expected '<named|append-only> <pattern>'")
        rules.append((parts[0], parts[1]))
    return rules


def outside_problem_fails(repo, fork, problems):
    """Why a Proposed task's outside_problems does not name, for each problem, a file that existed
    at the fork point and the problem; empty when it does."""
    if not isinstance(problems, list) or not problems:
        return ["it has no outside_problems naming the earlier file and the problem"]
    fails = []
    for p in problems:
        if not (isinstance(p, dict) and set(p) == {"file", "problem"}
                and all(isinstance(p[k], str) and p[k].strip() for k in p)):
            fails.append(f"{p!r} is not {{\"file\": <path>, \"problem\": <text>}}")
        elif git(repo, "cat-file", "-e", f"{fork}:{p['file']}", check=False).returncode != 0:
            fails.append(f"{p['file']} did not exist when the branch left the working branch")
    return fails


def check_protected(repo, task_id, branch, base=WORKING_BRANCH):
    """Failures (strings) for the files <branch> changes since it left <base>. Empty means pass."""
    own = f"{TASKS_DIR}/{task_id:03d}.json"
    task_text = show(repo, base, own)
    if task_text is None:
        return [f"{own} does not exist on {base}"]
    the_task = json.loads(task_text)
    may_edit = the_task["may_edit"]
    may_delete = the_task.get("may_delete", [])
    adds_tasks = the_task.get("adds_tasks") is True
    list_text = show(repo, base, PROTECTED_LIST)
    if list_text is None:
        return [f"{PROTECTED_LIST} does not exist on {base}"]
    rules = parse_list(list_text)
    fork = git(repo, "merge-base", base, branch).stdout.strip()
    out = git(repo, "diff", "--name-status", "--no-renames", "-z", fork, branch).stdout
    fields = out.split("\0")[:-1]
    changes = list(zip(fields[0::2], fields[1::2]))

    fails, proposed = [], []
    for status, path in changes:
        # With --no-renames a rename is a D of the old path and an A of the new one. D means the
        # file existed at the fork point, so one the branch added and then removed never shows.
        if status == "D" and not any(matches(e, path) for e in may_delete):
            fails.append(f"{path}: deleted or renamed, though it existed on {base} when the branch "
                         f"left it; the task's may_delete does not name it")
        if path.startswith(f"{TASKS_DIR}/") and path.endswith(".json"):
            if path == own and status == "M":
                try:
                    mine = json.loads(show(repo, branch, path))
                except json.JSONDecodeError:
                    mine = None
                if not isinstance(mine, dict):
                    fails.append(f"{path}: not a JSON object")
                    continue
                # Against the copy at the fork point, so a field the owner set on the working
                # branch after the branch left it (owner_verified) is not the branch's change.
                theirs = json.loads(show(repo, fork, path))
                changed = sorted(k for k in set(mine) | set(theirs)
                                 if k not in MANAGER_FIELDS and mine.get(k) != theirs.get(k))
                if changed:
                    fails.append(f"{path}: a task branch may change only {sorted(MANAGER_FIELDS)} "
                                 f"of its own task; it changed {changed}")
                continue
            if status == "A":
                try:
                    new = json.loads(show(repo, branch, path))
                except json.JSONDecodeError:
                    new = {}
                if not (isinstance(new, dict) and new.get("status") == "Proposed"):
                    fails.append(f"{path}: a new task file must have status Proposed")
                    continue
                proposed.append(path)
                if adds_tasks:  # a slicing task's slices: linted together after the loop
                    continue
                why = outside_problem_fails(repo, fork, new.get("outside_problems"))
                if why:
                    fails.append(f"{path}: a task branch adds a Proposed task only for a problem that "
                                 f"existed before the branch, outside its change, and the task's "
                                 f"outside_problems names that earlier file and the problem: "
                                 f"{'; '.join(why)}")
                continue
            fails.append(f"{path}: a task branch changes only its own task file ({own}) "
                         f"and adds Proposed tasks")
            continue
        hit = [rule for rule, pat in rules if matches(pat, path)]
        if "append-only" in hit:
            if status == "A":
                continue
            if status == "M" and show(repo, branch, path).startswith(show(repo, fork, path)):
                continue
            fails.append(f"{path}: history is append-only; an existing file was changed or removed")
        elif "named" in hit and not any(matches(e, path) for e in may_edit):
            fails.append(f"{path}: protected, and the task's may edit does not name it")
    if adds_tasks:
        fails += new_tasks_lint_fails(repo, base, branch, proposed)
    elif len(proposed) > 1:
        fails.append(f"{', '.join(proposed)}: a task run adds at most one Proposed task, unless the "
                     f"task's adds_tasks is true; the branch adds {len(proposed)}")
    return fails


def new_tasks_lint_fails(repo, base, branch, paths):
    """tasks.py lint's problems in the task files at <paths> on <branch>, each with its path: their
    tags against <base>'s tasks/tags.txt, a depends_on against the tasks <base> holds and these."""
    tags = parse_tags(show(repo, base, f"{TASKS_DIR}/{TAGS_FILE}") or "")
    added = {Path(p).name: json.loads(show(repo, branch, p)) for p in paths}
    return [f"{TASKS_DIR}/{e}" for e in lint(added, tags, task_ids(repo, base))]


# --- the ids of the task files a branch adds --------------------------------------------------

TASK_FILE = re.compile(rf"^{TASKS_DIR}/(\d+)\.json$")


def task_ids(repo, rev):
    """The id of each task file in tasks/ at rev."""
    out = git(repo, "ls-tree", "--name-only", rev, f"{TASKS_DIR}/").stdout.splitlines()
    return {int(m[1]) for p in out if (m := TASK_FILE.match(p))}


def new_task_ids(repo, branch, base):
    """{old path: (new path, task)} for each task file <branch> adds since it left <base>, taken in
    the order of their ids: the next free ids on <base>, in that order, each task's id and each
    depends_on that names one of these tasks rewritten to the new ids. Another branch merged
    meanwhile may have taken the ids the builder wrote."""
    fork = git(repo, "merge-base", base, branch).stdout.strip()
    out = git(repo, "diff", "--name-only", "--no-renames", "--diff-filter=A", "-z", fork, branch,
              "--", f"{TASKS_DIR}/").stdout
    added = sorted((int(m[1]), p) for p in out.split("\0") if (m := TASK_FILE.match(p)))
    free = max(task_ids(repo, base), default=0) + 1
    ids = {old: free + n for n, (old, _) in enumerate(added)}
    placed = {}
    for old, path in added:
        t = json.loads(show(repo, branch, path))
        t["id"] = ids[old]
        if isinstance(t.get("depends_on"), list):  # a malformed one is left for lint to name
            t["depends_on"] = [d | {"id": ids[d["id"]]} if isinstance(d, dict) and isinstance(d.get("id"), int) and d["id"] in ids else d
                               for d in t["depends_on"]]
        placed[path] = (f"{TASKS_DIR}/{ids[old]:03d}.json", t)
    return placed


def place_new_tasks(folder, branch, base):
    """In <folder>'s open merge of <branch> with <base>, whichever side is checked out: move each
    task file <branch> adds to its id from new_task_ids, with its depends_on rewritten, and give
    the path it leaves <base>'s file back, or remove it when <base> has none; stage every change, so
    a clash of ids is no longer a conflict. Safe to rerun in the same merge: it reads only the two
    commits. Returns [(old path, new path)] for each task file that changed."""
    placed = new_task_ids(folder, branch, base)
    changed = {old: (new, t) for old, (new, t) in placed.items()
               if new != old or t != json.loads(show(folder, branch, old))}
    for old in changed:
        theirs = show(folder, base, old)
        if theirs is None:
            git(folder, "rm", "-q", "-f", "--ignore-unmatch", "--", old)  # a rerun finds it gone
        else:
            (Path(folder) / old).write_text(theirs)
            git(folder, "add", "--", old)
    for new, t in changed.values():
        write_task(folder, t)
        git(folder, "add", "--", new)
    return [(old, new) for old, (new, _) in changed.items()]


def merge_open_of(folder, branch):
    """Whether <folder> holds an open merge whose other side is <branch>'s last commit."""
    head = git(folder, "rev-parse", "-q", "--verify", "MERGE_HEAD", check=False).stdout.strip()
    return bool(head) and head == git(folder, "rev-parse", branch).stdout.strip()


def check_new_tasks(repo, branch, base=WORKING_BRANCH):
    """(code, message) for step 7, in the main folder's open merge of <branch>: place_new_tasks, then
    0 when no conflict is left, 1 naming the files still in conflict, 2 when no merge of <branch>
    is open."""
    if not merge_open_of(repo, branch):
        return 2, f"no merge of {branch} is open here; run it right after git merge --no-ff --no-commit {branch}"
    moved = place_new_tasks(repo, branch, base)
    lines = [f"{old} -> {new}" for old, new in moved] or [f"the task files {branch} adds keep their ids"]
    left = git(repo, "diff", "--name-only", "--diff-filter=U").stdout.split()
    if left:
        return 1, "\n".join(lines + [f"FAIL the merge still conflicts in {', '.join(left)}"])
    return 0, "\n".join(lines)


# --- outside needs --------------------------------------------------------------------------

# The fixed set of outside needs (tasks.py OUTSIDE_NEEDS names the same), each with the one
# command that checks it; exit 0 is a pass. claude-api: one call to the smallest model with one
# output token (about 0.00001 USD) through the ant CLI, which uses the owner's `ant auth login`
# (or ANTHROPIC_API_KEY when it is set), the credentials a builder's SDK picks up. Its output is
# captured and only a one-line reason, with anything shaped like a credential masked, is printed.
NEED_CHECKS = {
    "claude-api": ["ant", "messages", "create", "--model", "claude-haiku-5-5", "--max-tokens", "1",
                   "--message", '{role: user, content: "Hi"}'],
}
NEED_TIMEOUT = 60  # seconds
CREDENTIAL = re.compile(r"sk-ant-[\w-]+")


def task_on(repo, task_id, base):
    """The task's file as the working branch holds it."""
    text = show(repo, base, f"{TASKS_DIR}/{task_id:03d}.json")
    if text is None:
        raise ValueError(f"{TASKS_DIR}/{task_id:03d}.json does not exist on {base}")
    return json.loads(text)


def check_needs(repo, task_id, base=WORKING_BRANCH, commands=NEED_CHECKS):
    """(ok, one-line message): run the check of each outside need in turn; stop at the first failure."""
    needs = task_on(repo, task_id, base).get("outside_needs", [])
    if not needs:
        return True, f"task {task_id} has no outside needs"
    for need in needs:
        if need not in commands:
            return False, f"{need}: not a known outside need (known: {', '.join(sorted(commands))})"
        try:
            r = subprocess.run(commands[need], capture_output=True, text=True, timeout=NEED_TIMEOUT)
        except FileNotFoundError:
            return False, f"{need}: the check cannot run, {commands[need][0]} is not installed"
        except subprocess.TimeoutExpired:
            return False, f"{need}: the check had no answer within {NEED_TIMEOUT} s"
        if r.returncode != 0:
            said = " ".join(CREDENTIAL.sub("<credential>", r.stderr + " " + r.stdout).split())[:300]
            return False, f"{need}: the check failed (exit {r.returncode}): {said}"
    return True, f"task {task_id}: every outside need passed ({', '.join(needs)})"


# --- the skills the agent files name -----------------------------------------------------------

AGENTS_DIR = f"{SKILL_DIR}/agents"
# How an agent file names a skill it loads only when a task needs it (agents/builder.md).
SKILL_TOOL_CALL = re.compile(r"invoke\s+the\s+skill\s+`([^`]+)`\s+with\s+the\s+Skill\s+tool", re.I)


def frontmatter_skills(text):
    """The names of the frontmatter's skills list, which Claude Code loads into the agent at its
    start: `skills: a, b` or `skills: [a, b]`, or `skills:` with one `- name` line under it per
    skill. A file whose first `---` has no closing `---` has no frontmatter."""
    lines = text.splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        return []
    head = lines[1:lines.index("---", 1)]
    for i, line in enumerate(head):
        if line.startswith("skills:"):
            inline = line[len("skills:"):].strip().removeprefix("[").removesuffix("]")
            if inline:
                return [s.strip() for s in inline.split(",")]
            items = []
            for item in head[i + 1:]:
                if not item.strip().startswith("-"):
                    break
                items.append(item.strip()[1:].strip())
            return items
    return []


def agent_skills(repo):
    """Every skill the manager's agent files name, sorted, each once: each file's frontmatter
    skills list and each instruction in it to invoke a skill with the Skill tool."""
    names = set()
    for p in (Path(repo) / AGENTS_DIR).glob("*.md"):
        text = p.read_text()
        names |= set(frontmatter_skills(text)) | set(SKILL_TOOL_CALL.findall(text))
    return sorted(names)


def check_skills_in_repo(repo):
    """Whether each skill agent_skills names has its SKILL.md under the repo's .claude/skills/<name>/.
    A name with a plugin prefix (`plugin:skill`) counts as missing whatever the folders hold: a
    cloud session loads the repo's .claude/skills/ but not the plugins, and Claude Code starts an
    agent without a skill it cannot find and says nothing."""
    names = agent_skills(repo)
    fails = []
    for name in names:
        if ":" in name:
            fails.append(f"FAIL skill {name} has a plugin prefix: name the copy under {SKILLS_DIR}/ instead")
        elif not (Path(repo) / SKILLS_DIR / name / "SKILL.md").is_file():
            fails.append(f"FAIL skill {name} is not in the repo: no {SKILLS_DIR}/{name}/SKILL.md")
    if fails:
        return False, "\n".join(fails)
    return True, f"every skill the agent files name has its SKILL.md under {SKILLS_DIR}/: {', '.join(names)}"


# --- findings on unmerged work ---------------------------------------------------------------

FINDING = re.compile(r"^(.+):(\d+)(?:-(\d+))?$")  # <path>:<line> or <path>:<first>-<last>


def diff_hunks(repo, fork, branch, path):
    """(start, count) of each hunk of path's diff from fork to branch, on branch's side: count 0 is
    a pure deletion after line start."""
    out = git(repo, "diff", "-U0", "--no-renames", fork, branch, "--", path).stdout
    for m in re.finditer(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", out, re.M):
        yield int(m.group(1)), int(m.group(2) or 1)


def changed_lines(repo, fork, branch, path):
    """The numbers of the lines of path on branch that the branch added or changed since fork. A
    pure deletion counts the two lines on either side of it."""
    lines = set()
    for start, count in diff_hunks(repo, fork, branch, path):
        lines.update(range(start, start + count) if count else (start, start + 1))
    return lines


def check_unmerged(repo, branch, findings, base=WORKING_BRANCH):
    """(ok, message): ok when every finding is the branch's own, one line per finding. A finding is
    <path>, <path>:<line> or <path>:<first>-<last>, with line numbers of the branch's copy. It is
    the branch's own when the file did not exist when the branch left base, or when a line it names
    is one the branch added or changed since then (its diff against the fork point)."""
    def exists(rev, path):
        return git(repo, "cat-file", "-e", f"{rev}:{path}", check=False).returncode == 0

    fork = git(repo, "merge-base", base, branch).stdout.strip()
    out, ok = [], True
    for finding in findings:
        m = FINDING.match(finding)
        path, named = ((m.group(1), set(range(int(m.group(2)), int(m.group(3) or m.group(2)) + 1)))
                       if m and not exists(branch, finding) else (finding, None))
        if not exists(branch, path):
            ok = False
            out.append(f"{finding}: on {base}, not on {branch}" if exists(base, path)
                       else f"{finding}: on neither {branch} nor {base}")
        elif not exists(fork, path):
            out.append(f"{finding}: the file is new on {branch}")
        elif named is None:
            ok = False
            out.append(f"{finding}: on {base} before {branch} left it, and the finding names no line")
        elif named & changed_lines(repo, fork, branch, path):
            out.append(f"{finding}: on lines {branch} added or changed")
        else:
            ok = False
            out.append(f"{finding}: on lines {branch} did not change; the file is on {base}")
    verdict = (f"every finding is on lines {branch} added or changed: it is the task's own, for its "
               f"fix pass, or its for_retry when it parks" if ok
               else f"not every finding is on lines {branch} added or changed: a problem that existed "
                    f"before the branch goes to the Proposed task")
    return ok, "\n".join(out + [verdict])


# --- comment lines a branch added or changed, for the comment review ----------------------------

# The code files a comment review reads, by suffix, and how each marks a comment: line markers,
# block markers, and the quotes inside which neither counts. A text page (.md, .json, .txt,
# .feature) has no entry, so a branch that changes only text pages starts no comment review.
# Nor has .html: most .html files here are text pages with <!-- --> comments, and an entry would
# start a comment review for each; the price is that the few .html files that hold script get
# none. Python is read by its own tokenizer and parser instead (python_comment_lines), so its
# docstrings count.
SLASH_COMMENTS = {"line": ("//",), "block": (("/*", "*/"),), "quotes": "'\"`"}
HASH_COMMENTS = {"line": ("#",), "block": (), "quotes": "'\""}
COMMENT_SYNTAX = {
    **dict.fromkeys((".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"), SLASH_COMMENTS),
    ".css": {"line": (), "block": (("/*", "*/"),), "quotes": "'\""},
    ".sql": {"line": ("--",), "block": (("/*", "*/"),), "quotes": "'"},
    **dict.fromkeys((".sh", ".bash", ".yml", ".yaml", ".toml"), HASH_COMMENTS),
}


def scanned_comment_lines(text, syntax):
    """The numbers of the lines of text that hold part of a comment, by syntax's markers. A quote
    other than a backtick ends at its line's end, so an apostrophe in a text value cannot hide the
    rest of the file; # starts a comment only at a line's start or after a space, as in a shell."""
    lines, i, line = set(), 0, 1
    while i < len(text):
        c = text[i]
        if c == "\n":
            line, i = line + 1, i + 1
            continue
        block = next((b for b in syntax["block"] if text.startswith(b[0], i)), None)
        marker = next((m for m in syntax["line"] if text.startswith(m, i)
                       and (m != "#" or i == 0 or text[i - 1].isspace())), None)
        if block:
            end = text.find(block[1], i + len(block[0]))
            end = len(text) if end == -1 else end + len(block[1])
        elif marker:
            end = text.find("\n", i)
            end = len(text) if end == -1 else end
        elif c in syntax["quotes"]:
            end = i + 1
            while end < len(text) and text[end] != c and (c == "`" or text[end] != "\n"):
                end += 2 if text[end] == "\\" else 1
            line += text.count("\n", i, end)
            i = end + 1 if end < len(text) and text[end] == c else end
            continue
        else:
            i += 1
            continue
        last = line + text.count("\n", i, end)
        lines.update(range(line, last + 1))
        line, i = last, end
    if text.startswith("#!"):
        lines.discard(1)
    return lines


def python_comment_lines(text):
    """The numbers of the lines of Python source that hold a # comment or a module's, class's or
    function's docstring; by the markers alone when the source does not parse."""
    try:
        lines = {t.start[0] for t in tokenize.generate_tokens(io.StringIO(text).readline)
                 if t.type == tokenize.COMMENT}
        tree = ast.parse(text)
    except (SyntaxError, tokenize.TokenError, ValueError):
        return scanned_comment_lines(text, HASH_COMMENTS)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.body:
            first = node.body[0]
            if (isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant)
                    and isinstance(first.value.value, str)):
                lines.update(range(first.lineno, first.end_lineno + 1))
    if text.startswith("#!"):
        lines.discard(1)
    return lines


def comment_lines(repo, branch, base=WORKING_BRANCH):
    """[(path, line, text)] for each comment line of a code file that branch added or changed since
    it left base, in path and line order, with the line as branch holds it. A line counts when it
    holds part of a comment and is on branch's side of the diff against the fork point; a comment
    the branch only deleted counts nothing. Raises ValueError when branch names no commit."""
    tip = git(repo, "rev-parse", "-q", "--verify", f"{branch}^{{commit}}", check=False).stdout.strip()
    if not tip:
        raise ValueError(f"{branch} is not a commit")
    fork = git(repo, "merge-base", base, tip).stdout.strip()
    paths = git(repo, "diff", "--name-only", "--no-renames", "--diff-filter=d", fork, tip).stdout.split("\n")
    out = []
    for path in sorted(p for p in paths if p):
        suffix = Path(path).suffix.lower()
        if suffix != ".py" and suffix not in COMMENT_SYNTAX:
            continue
        text = show(repo, tip, path)
        if text is None:
            continue
        comments = python_comment_lines(text) if suffix == ".py" else scanned_comment_lines(text, COMMENT_SYNTAX[suffix])
        added = {n for start, count in diff_hunks(repo, fork, tip, path) for n in range(start, start + count)}
        source = text.splitlines()
        out += [(path, n, source[n - 1].strip()) for n in sorted(comments & added)]
    return out


def check_comments(repo, branch, base=WORKING_BRANCH):
    """(found, message): found when branch added or changed a comment line in a code file; the
    message lists each as <path>:<line>: <text>, then a count."""
    found = comment_lines(repo, branch, base)
    if not found:
        return False, f"no comment line in a code file added or changed on {branch} since it left {base}"
    files = len({p for p, _, _ in found})
    return True, "\n".join([f"{p}:{n}: {t}" for p, n, t in found] +
                           [f"{len(found)} comment line(s) in {files} code file(s) added or changed on "
                            f"{branch} since it left {base}"])


# --- the owner's decisions added since the last run, for the advisor's job (f) ------------------

DECISION_PAGES = f"{SKILL_DIR}/decision-pages.txt"
RUN_REPORT_COMMIT = "^manage: run report"  # step 9's commit; git log --grep anchors ^ to any line of a message


def decision_page_patterns(repo, base=WORKING_BRANCH):
    """The patterns of DECISION_PAGES as base holds it, [] when it holds none. Raises ValueError when
    base holds no DECISION_PAGES file."""
    text = show(repo, base, DECISION_PAGES)
    if text is None:
        raise ValueError(f"{base} holds no {DECISION_PAGES}")
    return [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]


def last_report_commit(repo, base=WORKING_BRANCH):
    """The newest commit on base with a line of its message starting 'manage: run report', its
    subject or a line of its body, as git log --grep matches. Raises ValueError when base has none."""
    commit = git(repo, "log", "-1", "--format=%H", f"--grep={RUN_REPORT_COMMIT}", base).stdout.strip()
    if not commit:
        raise ValueError(f"no run report commit on {base}; give the commit to read from")
    return commit


def decision_lines(repo, since, base=WORKING_BRANCH):
    """[(path, line, text)] for each non-blank line that base holds and since did not, in a page of
    DECISION_PAGES: a line added or changed, in path and line order. A page new since then, a renamed
    one included, gives all its lines. Raises ValueError when since names no commit or base holds no
    DECISION_PAGES file."""
    start = git(repo, "rev-parse", "-q", "--verify", f"{since}^{{commit}}", check=False).stdout.strip()
    if not start:
        raise ValueError(f"{since} is not a commit")
    patterns = decision_page_patterns(repo, base)
    paths = git(repo, "diff", "--name-only", "--no-renames", "--diff-filter=d", start, base).stdout.split("\n")
    out = []
    for path in sorted(p for p in paths if p and any(matches(pat, p) for pat in patterns)):
        text = show(repo, base, path).splitlines()
        added = sorted({n for s, count in diff_hunks(repo, start, base, path) for n in range(s, s + count)})
        out += [(path, n, text[n - 1].strip()) for n in added if text[n - 1].strip()]
    return out


def check_decisions(repo, since=None, base=WORKING_BRANCH):
    """(found, message): found when a page of DECISION_PAGES gained a line on base since the commit
    since, the last run report's commit by default; the message lists each as <path>:<line>: <text>,
    then a count. Raises ValueError like last_report_commit and decision_lines."""
    since = since or last_report_commit(repo, base)
    found = decision_lines(repo, since, base)
    short = git(repo, "rev-parse", "--short", since).stdout.strip()
    if not found:
        return False, f"no line added to a page of {DECISION_PAGES} on {base} since {short}"
    pages = len({p for p, _, _ in found})
    return True, "\n".join([f"{p}:{n}: {t}" for p, n, t in found] +
                           [f"{len(found)} line(s) added to {pages} page(s) of {DECISION_PAGES} on {base} "
                            f"since {short}"])


# --- leftover task branches ------------------------------------------------------------------

TASK_BRANCH = re.compile(r"^task/(\d+)(?:-\d+)?$")  # task/<id> or task/<id>-<n>, id padded or not
TASK_MERGE_ID = re.compile(r"^Merge task (\d+):")


def main_folder(repo):
    """The path of the repo's main folder, the first worktree git lists, from any of its worktrees."""
    return git(repo, "worktree", "list", "--porcelain").stdout.splitlines()[0][len("worktree "):]


def checked_out(repo, branch):
    """The path of each worktree, the main folder included, that has branch checked out."""
    paths, path = [], None
    for line in git(repo, "worktree", "list", "--porcelain").stdout.splitlines():
        if line.startswith("worktree "):
            path = line[len("worktree "):]
        elif line == f"branch refs/heads/{branch}":
            paths.append(path)
    return paths


def task_merge(repo, task_id, base):
    """The newest merge of task_id on base's first-parent line, or None."""
    for line in git(repo, "log", "--merges", "--first-parent", "--format=%H %s", base).stdout.splitlines():
        commit, subject = line.split(" ", 1)
        m = TASK_MERGE_ID.match(subject)
        if m and int(m.group(1)) == task_id:
            return commit
    return None


def kept_case(repo, branch, tip, base):
    """Whether git keeps the branch's last commit once the branch is deleted: reachable from base,
    already held by its kept/ tag, or neither, with the git tag command that keeps it. The tag is
    kept/<branch with / as ->, which never matches REVIEW_TAG_GLOB, so the task limit ignores it."""
    if git(repo, "merge-base", "--is-ancestor", tip, base, check=False).returncode == 0:
        return f"Its last commit is reachable from {base}, so it needs no tag."
    tag = "kept/" + branch.replace("/", "-")
    held = git(repo, "rev-parse", "-q", "--verify", f"refs/tags/{tag}^{{commit}}", check=False).stdout.strip()
    if held == tip:
        return f"Its last commit is not reachable from {base}, and the tag {tag} already keeps it."
    return (f"Its last commit is not reachable from {base}: tag it first, git tag {tag} {tip}, so git "
            f"keeps it once the branch is deleted.")


def check_superseded(repo, branch, base=WORKING_BRANCH):
    """(ok, one-line message). ok only when all three hold: the branch is named task/<id> or
    task/<id>-<n>; task <id> is Done on base and its merge is on base; no worktree has the branch
    checked out. Then the manager may delete it with git branch -D, and the message gives its last
    commit and kept_case: the git tag command to run first when base cannot reach that commit.
    Otherwise the message makes the case for the owner: each condition that failed, how
    many files differ from base and how many exist only on the branch, and a recommendation with
    its reason. Raises ValueError when branch is not a branch."""
    tip = git(repo, "rev-parse", "-q", "--verify", f"refs/heads/{branch}^{{commit}}", check=False).stdout.strip()
    if not tip:
        raise ValueError(f"{branch} is not a branch")
    failed, rec = [], None
    m = TASK_BRANCH.match(branch)
    task_id = int(m.group(1)) if m else None
    if m is None:
        failed.append("(1) its name is not task/<id> or task/<id>-<n>")
        rec = "keep: it is not named for a task, so the manager never deletes it; it is yours to keep or delete"
    else:
        text = show(repo, base, f"{TASKS_DIR}/{task_id:03d}.json")
        status = json.loads(text)["status"] if text is not None else None
        merge = task_merge(repo, task_id, base)
        if status is None:
            failed.append(f"(2) no task {task_id} exists on {base}")
            rec = f"keep: no task {task_id} on {base} says the branch's work is done"
        elif status != "Done":
            failed.append(f"(2) task {task_id} is {status} on {base}, not Done")
            rec = f"keep: task {task_id} is not merged, and the branch may hold the work its next run builds on"
        elif merge is None:
            failed.append(f"(2) task {task_id} is Done on {base}, but no merge 'Merge task {task_id}:' is on it")
            rec = (f"keep: without the task's merge on {base}, the branch's work may not have reached it; "
                   f"check where it went")
        else:
            merged = f"task {task_id} is Done and merged in {merge[:7]} on {base}"
    worktrees = checked_out(repo, branch)
    if worktrees:
        failed.append(f"(3) it is checked out in {', '.join(worktrees)}")
    if not failed:
        return True, (f"branch {branch} is superseded: {merged}, and no worktree has it checked out. "
                      f"Last commit {tip}; once deleted, git branch {branch} {tip} restores it. "
                      f"{kept_case(repo, branch, tip, base)}")

    def files(*flags):
        out = git(repo, "diff", "--name-only", "--no-renames", "-z", *flags, base, branch).stdout
        return [p for p in out.split("\0") if p]

    differ, only = len(files()), len(files("--diff-filter=A"))
    if rec is None and only:  # only (3) failed: the task merged
        rec = (f"keep until you have looked at the {only} file(s) only on the branch: {merged}, "
               f"but those files never reached {base}")
    elif rec is None and worktrees == [main_folder(repo)]:  # git never removes the main folder
        rec = (f"delete, once the main folder {worktrees[0]} is switched back to {base} (look at any "
               f"uncommitted change there first): {merged}, and no file exists only on the branch")
    elif rec is None:
        rec = (f"delete, once git worktree remove {worktrees[0]} has removed its worktree (git refuses "
               f"while it holds uncommitted changes; look at those first): {merged}, and no file exists "
               f"only on the branch")
    return False, (f"branch {branch} (last commit {tip[:7]}) is not confirmed superseded, so it is not "
                   f"deleted. Failed: {'; '.join(failed)}. {differ} file(s) differ from {base}, "
                   f"{only} exist only on the branch. Recommended: {rec}")


# --- the owner's check -----------------------------------------------------------------------

def check_owner(repo, task_id, base=WORKING_BRANCH):
    """(ok, message). ok is False while verified_by includes you and owner_verified is empty."""
    t = task_on(repo, task_id, base)
    lines = [n for n, v in line_verifiers(t).items() if "you" in v]
    if not lines:
        return True, f"task {task_id} has no line for the owner to check"
    if t.get("owner_verified"):
        return True, f"task {task_id}: the owner checked it on {t['owner_verified']}"
    which = (f"line(s) {', '.join(f'({n})' for n in lines)} of done_means"
             if written_lines(t["done_means"]) else "its done_means")
    return False, f"task {task_id} waits for the owner's check of {which}; owner_verified is empty"


# --- the advisor -----------------------------------------------------------------------------

def check_advice(repo, task_id):
    """(ok, message). ok only when, for every line the advisor verifies, the highest-numbered saved
    reply whose second line is "JOB: a (<line>)" starts RULING: HOLDS. A line the owner verifies too
    is his, never the advisor's, so it needs no reply. Read from the working tree, during the merge,
    like check_review."""
    t = json.loads((Path(repo) / TASKS_DIR / f"{task_id:03d}.json").read_text())
    lines = [n for n, v in line_verifiers(t).items() if "advisor" in v and "you" not in v]
    if not lines:
        return True, f"task {task_id} has no line for the advisor"
    latest = {}  # line -> (n, file name, first line)
    for p in (Path(repo) / ADVICE_DIR).glob(f"{task_id:03d}-*.md"):
        n = p.stem.split("-", 1)[1]
        text = p.read_text().splitlines()
        m = ADVICE_LINE.match(text[1].strip()) if n.isdigit() and len(text) > 1 else None
        if m and int(n) > latest.get(m.group(1), (0,))[0]:
            latest[m.group(1)] = (int(n), p.name, text[0].strip())
    fails = []
    for line in lines:
        if line not in latest:
            fails.append(f"line ({line}): no advisor reply saved in {ADVICE_DIR}/{task_id:03d}-<n>.md "
                         f"with second line 'JOB: a ({line})'")
        elif latest[line][2] != ADVICE_HOLDS:
            fails.append(f"line ({line}): {ADVICE_DIR}/{latest[line][1]} first line is "
                         f"{latest[line][2]!r}, not {ADVICE_HOLDS!r}")
    if fails:
        return False, "\n".join(fails + ["Merge nothing."])
    return True, "; ".join(f"line ({line}): {ADVICE_DIR}/{latest[line][1]} {ADVICE_HOLDS}" for line in lines)


# The reason of every park, the word commands/manage.md passes to checks.py consult: what the owner
# must do (task 68's notes). A reason in ALWAYS_PARK parks without the advisor; a reason in CONSULT
# consults the advisor first, which cannot override a check: after NO PARK the check that failed
# runs again, and the merge hook still refuses a merge whose checks fail.
ALWAYS_PARK = {
    "permission": "the task wants something it is not allowed; the owner allows or refuses",
    "your-action": "only the owner can do the next step: check his line, fix a login or credit, or "
                   "run the task himself",
}
CONSULT = {
    "owner-fact": "only he knows the answer: a fact about the owner's product or an outside system that "
                  "the repo does not hold, or what he wants, his taste the first time a format appears "
                  "included; he gives the answer",
    "failed": "the work did not pass; the owner changes the task, retries or drops it",
}
# The always-park conditions the repo shows: each parks under its reason, whatever reason is given.
CONDITIONS = {
    "protected": ("permission", "the protected-path check failed"),
    "runs-as-you": ("your-action", "the task runs as you"),
    "owner": ("your-action", "a line whose verifier is you waits for the owner's check"),
    "needs": ("your-action", "an outside-need check failed"),
    "merge-limit": ("your-action", "the task limit is reached"),
}


def always_park_conditions(repo, task_id, branch=None, base=WORKING_BRANCH, commands=NEED_CHECKS):
    """{condition: message} for each always-park condition the repo shows that holds now, read from
    the task file on base, the task's branch when there is one, and the merges since the review tag.
    Money, accounts, owner's fields, Ready and the never list have no state to read: label only."""
    held = {}
    if task_on(repo, task_id, base)["runs_as"] == "you":
        held["runs-as-you"] = f"task {task_id} runs as you"
    ok, msg = check_owner(repo, task_id, base)
    if not ok:
        held["owner"] = msg
    if branch is not None:
        fails = check_protected(repo, task_id, branch, base)
        if fails:
            held["protected"] = f"checks.py protected fails on {branch}: {fails[0]}"
    ok, msg = check_needs(repo, task_id, base, commands)
    if not ok:
        held["needs"] = msg
    ok, msg = check_merge_limit(repo, base)
    if not ok:
        held["merge-limit"] = msg
    return held


def check_consult(repo, task_id, reason, branch=None, base=WORKING_BRANCH, commands=NEED_CHECKS):
    """(ok, message). ok when the advisor is consulted before the park; False when the task always
    parks without it: the reason is an always-park one, or an always-park condition holds whatever
    the reason, and then it parks under the condition's reason, permission when two conditions'
    reasons differ, and the message names each condition's cause.
    Raises ValueError for a reason in neither list, or a task file base does not hold."""
    if reason not in ALWAYS_PARK and reason not in CONSULT:
        raise ValueError(f"{reason!r} is not a park reason; use one of {sorted(ALWAYS_PARK | CONSULT)}")
    held = always_park_conditions(repo, task_id, branch, base, commands)
    if held:
        # One reason, permission before your-action: the owner first allows or refuses the task.
        held = sorted(held.items(), key=lambda cm: CONDITIONS[cm[0]][0] != "permission")
        why = "; ".join(f"{CONDITIONS[c][1]} ({m})" for c, m in held)
        return False, f"task {task_id}: always park, without the advisor, as {CONDITIONS[held[0][0]][0]}: {why}"
    if reason in ALWAYS_PARK:
        return False, f"task {task_id}: always park, without the advisor, as {reason}: {ALWAYS_PARK[reason]}"
    return True, f"task {task_id}: consult the advisor (job b) before parking as {reason}: {CONSULT[reason]}"


def drafts(repo, task_id):
    """Ids of the Proposed tasks that hard-depend on task_id and have an empty done_means."""
    return sorted(t["id"] for t in load_all(repo).values()
                  if t["status"] == "Proposed" and not t["done_means"].strip()
                  and any(d["id"] == task_id and not d["soft"] for d in t["depends_on"]))


# --- merge limit -----------------------------------------------------------------------------

def review_tags_missing(repo, base):
    """Why the task merges cannot be counted when no review tag reaches base, or None when they can
    be, so that every task merge base shows counts. None in three cases: the repo holds no review
    tag and origin answers that it holds none; the repo holds no review tag and has no origin
    remote; the repo holds review tags, none on base's line, and is not shallow. A clone that
    fetched branches only, as a cloud session's does, holds none of the owner's review tags, and a
    shallow one's history may stop before the tags it holds: counting there would count from the
    clone's cut. Asks origin only when the repo holds no review tag, and gives a reason when origin
    cannot be reached, since an offline clone without tags cannot tell origin's tags from none."""
    here = git(repo, "tag", "--list", REVIEW_TAG_GLOB).stdout.split()
    if here:
        if git(repo, "rev-parse", "--is-shallow-repository").stdout.strip() == "true":
            return (f"cannot count the task merges: this clone is shallow, and its history stops before "
                    f"its review tags ({', '.join(here)}), so none reaches {base}. Fetch the history "
                    f"with {UNSHALLOW}, then count again.")
        return None  # the review tags are on other lines than base's
    if git(repo, "config", "--get", "remote.origin.url", check=False).returncode != 0:
        return None
    # GIT_TERMINAL_PROMPT=0: a login origin asks for fails at once instead of waiting for an answer.
    r = subprocess.run(["git", "-C", str(repo), "ls-remote", "--refs", "origin", f"refs/tags/{REVIEW_TAG_GLOB}"],
                       capture_output=True, text=True, env=os.environ | {"GIT_TERMINAL_PROMPT": "0"})
    if r.returncode != 0:
        return (f"cannot count the task merges: this clone holds no review tag, and origin cannot be "
                f"reached to tell whether it holds one ({' '.join(r.stderr.split())}). Fetch them with "
                f"{FETCH_REVIEW_TAGS} once origin answers, then count again.")
    there = r.stdout.splitlines()
    if there:
        return (f"cannot count the task merges: this clone holds no review tag, and origin holds "
                f"{len(there)}, so a count here would start at the clone's cut, not at the latest "
                f"review. Fetch them with {FETCH_REVIEW_TAGS}, then count again.")
    return None


def task_merges_since_review(repo, base=WORKING_BRANCH):
    """(count, tag or None): task merges on base's first-parent line since the nearest review tag;
    every task merge base shows when no review tag exists anywhere. Raises RuntimeError, saying
    which git fetch to run, when review tags exist that this repo lacks or whose history it lacks,
    or origin cannot be reached to tell (review_tags_missing), or when git cannot count. Origin is
    asked only when no review tag reaches base: a clone that holds an older review tag but not the
    latest counts from the older one, too many."""
    r = git(repo, "describe", "--tags", "--abbrev=0", "--match", REVIEW_TAG_GLOB, base, check=False)
    tag = r.stdout.strip() if r.returncode == 0 else None
    if tag is None:
        missing = review_tags_missing(repo, base)
        if missing:
            raise RuntimeError(missing)
    rng = f"{tag}..{base}" if tag else base
    subjects = git(repo, "log", "--merges", "--first-parent", "--format=%s", rng).stdout.splitlines()
    return sum(1 for s in subjects if TASK_MERGE.match(s)), tag


def check_merge_limit(repo, base=WORKING_BRANCH):
    """(ok, message). ok is False when the count has reached the limit. Raises RuntimeError when it
    cannot count (task_merges_since_review)."""
    limit = json.loads((Path(repo) / LIMITS).read_text())["task_merges_per_review"]
    count, tag = task_merges_since_review(repo, base)
    since = f"since {tag}" if tag else "with no review tag yet (all of them)"
    if count >= limit:
        return False, f"{count} task merge(s) on {base} {since}; the limit is {limit}. Merge nothing more."
    return True, f"{count} task merge(s) on {base} {since}; the limit is {limit}."


# --- review file -----------------------------------------------------------------------------

def check_review(repo, task_id):
    """(ok, message). ok only when the task's highest-numbered review reply starts VERDICT: PASS.
    A task verified by neither reviewer nor script has no reviewer, so it needs no reply."""
    t = json.loads((Path(repo) / TASKS_DIR / f"{task_id:03d}.json").read_text())
    verifiers = set().union(*line_verifiers(t).values())
    if not {"reviewer", "script"} & verifiers:
        return True, f"task {task_id} is verified by {sorted(verifiers)}; no reviewer runs, no review reply needed"
    replies = saved_replies(repo, REVIEWS_DIR, task_id)
    if not replies:
        return False, f"no review reply saved for task {task_id} (expected {REVIEWS_DIR}/{task_id:03d}-1.md)"
    latest = replies[max(replies)]
    first = first_line(latest)
    rel = f"{REVIEWS_DIR}/{latest.name}"
    if first != REVIEW_PASS:
        return False, f"{rel}: first line is {first!r}, not {REVIEW_PASS!r}. Merge nothing."
    return True, f"{rel}: {REVIEW_PASS}"


# --- the commit each reply read --------------------------------------------------------------

# In REVIEWS_DIR and ADVICE_DIR: {"<id>-<n>": "<full commit id>"}, the key the reply's file name
# without .md, the commit the branch's last commit when the manager dispatched the reply's agent.
# A reply that read no branch (job d, a park with no branch) has no entry. Only reported, never a
# refusal: checks.py read logs a missing or older entry at the merge.
READ_FILE = "read.json"
REPLY_FILE = re.compile(r"^\d+-\d+\.md$")
ADVICE_FAILS = "RULING: FAILS"
MISSES_DIR = f"{TASKS_DIR}/misses"  # <date>-<id>.md, one per miss, in the form of its README.md


def saved_replies(repo, folder, task_id):
    """{n: path} of the task's saved replies <id>-<n>.md in folder, in the working tree."""
    out = {}
    for p in (Path(repo) / folder).glob(f"{task_id:03d}-*.md"):
        n = p.stem.split("-", 1)[1]
        if n.isdigit():
            out[int(n)] = p
    return out


def first_line(path):
    lines = path.read_text().splitlines()
    return lines[0].strip() if lines else ""


def read_entries(repo, folder):
    """folder's read.json in the working tree as {key: commit}, {} when there is none. Raises
    ValueError when it is not one JSON object of text values."""
    p = Path(repo) / folder / READ_FILE
    if not p.exists():
        return {}
    try:
        entries = json.loads(p.read_text())
    except json.JSONDecodeError as e:
        raise ValueError(f"{folder}/{READ_FILE} is not valid JSON ({e})")
    if not (isinstance(entries, dict) and all(isinstance(v, str) for v in entries.values())):
        raise ValueError(f"{folder}/{READ_FILE} is not one object of \"<id>-<n>\": \"<commit>\" entries")
    return entries


def record_read(repo, reply, commit):
    """Write the commit the saved reply's agent read, as a full id, under the reply's key in the
    read.json beside it, in the working tree; the reply itself is left as saved. Writing the same
    entry again changes nothing. Raises ValueError when reply is not a saved reply of REVIEWS_DIR or
    ADVICE_DIR, commit names no commit, or the key already holds another commit."""
    folder, _, name = reply.rpartition("/")
    if folder not in (REVIEWS_DIR, ADVICE_DIR) or not REPLY_FILE.match(name):
        raise ValueError(f"{reply} is not {REVIEWS_DIR}/<id>-<n>.md or {ADVICE_DIR}/<id>-<n>.md")
    if not (Path(repo) / reply).is_file():
        raise ValueError(f"{reply} is not saved; save the reply before its entry")
    full = git(repo, "rev-parse", "-q", "--verify", f"{commit}^{{commit}}", check=False).stdout.strip()
    if not full:
        raise ValueError(f"{commit} is not a commit")
    entries = read_entries(repo, folder)
    key = name.removesuffix(".md")
    if entries.get(key, full) != full:
        raise ValueError(f"{folder}/{READ_FILE} already records {entries[key]} for {key}, not {full}")
    entries[key] = full
    ordered = dict(sorted(entries.items(), key=lambda kv: [int(x) for x in kv[0].split("-")]))
    (Path(repo) / folder / READ_FILE).write_text(json.dumps(ordered, indent=2) + "\n")
    return f"{folder}/{READ_FILE}: {key} read {full}"


def check_read(repo, task_id, branch):
    """One line for the task's highest-numbered review reply: its read.json entry is missing, or
    names another commit than branch's last commit, or names that commit. Read from the working
    tree, during the merge, like check_review. Raises ValueError when branch is not a branch, no
    review reply is saved, or read.json is not valid."""
    tip = git(repo, "rev-parse", "-q", "--verify", f"refs/heads/{branch}^{{commit}}", check=False).stdout.strip()
    if not tip:
        raise ValueError(f"{branch} is not a branch")
    replies = saved_replies(repo, REVIEWS_DIR, task_id)
    if not replies:
        raise ValueError(f"no review reply saved for task {task_id} in {REVIEWS_DIR}/")
    latest = replies[max(replies)]
    rel = f"{REVIEWS_DIR}/{latest.name}"
    read = read_entries(repo, REVIEWS_DIR).get(latest.stem)
    if read is None:
        return (f"task {task_id}: {rel} has no entry in {REVIEWS_DIR}/{READ_FILE}, so the commit it "
                f"read is not recorded")
    if read != tip:
        return f"task {task_id}: {rel} read {read}, not {branch}'s last commit {tip}"
    return f"task {task_id}: {rel} read {tip}, {branch}'s last commit"


def check_miss(repo, task_id):
    """One line per review reply of the task that starts VERDICT: PASS and whose recorded commit an
    advisor reply starting RULING: FAILS read too, naming both; empty when there is none. A pair
    that one file in MISSES_DIR already names, the review reply and one of those advisor replies,
    is left out, so a park and a later merge of the same task write the miss once; a miss naming
    only the review reply is about another problem and leaves the pair in."""
    reviews, advice = read_entries(repo, REVIEWS_DIR), read_entries(repo, ADVICE_DIR)
    misses = [p.read_text() for p in (Path(repo) / MISSES_DIR).glob("*.md")
              if p.name != "README.md"]
    failed = {}  # commit -> the advisor replies that failed it
    for _, p in sorted(saved_replies(repo, ADVICE_DIR, task_id).items()):
        if p.stem in advice and first_line(p) == ADVICE_FAILS:
            failed.setdefault(advice[p.stem], []).append(f"{ADVICE_DIR}/{p.name}")
    out = []
    for _, p in sorted(saved_replies(repo, REVIEWS_DIR, task_id).items()):
        rel, commit = f"{REVIEWS_DIR}/{p.name}", reviews.get(p.stem)
        if commit not in failed or first_line(p) != REVIEW_PASS:
            continue
        if not any(rel in m and any(a in m for a in failed[commit]) for m in misses):
            out.append(f"task {task_id}: {rel} passed {commit}, and {', '.join(failed[commit])} failed it")
    return out


# --- the run report ----------------------------------------------------------------------------

RUNS_FILE = f"{TASKS_DIR}/RUNS.md"  # one report per run, newest first (commands/manage.md, step 9)
RUN_HEADING = re.compile(r"^## Run (.*)$", re.M)  # "## Run <YYYY-MM-DD> <H:MM>"
# A Proposed task shown by its summary: its first line names it, its sub-bullets hold the summary,
# Why first in a run after WHY_AFTER_RUN (why_faults).
PROPOSED_ITEM = re.compile(r"^task \d+ \(Proposed\):")
# The last run written before the report showed a Proposed task's why (task 201), named the way
# newest_run names a run, so that text order is time order. In each later run every Proposed task
# shows Why first, whatever its id, since the manager writes the report fresh in each run.
WHY_AFTER_RUN = "2026-12-04-1352"
SUMMARY_PARTS = ("What", "Outcome", "Scope", "Risk", "Cost")
# An item's last part, "Reason: <reason>, <its condition>. Why: <the manager's reason>": the
# reason is one of the four of SKILL.md (What needs the owner), the words consult reads.
REASONS = sorted(ALWAYS_PARK | CONSULT)
REASON_PART = re.compile(rf"^`?(?:{'|'.join(map(re.escape, REASONS))})`?(?![\w-]).*\bWhy: \S")


def newest_run(text):
    """(run, heading, body) of the newest run of a run report's text: run is its heading's date and
    time as "<date>-<HHMM>", the name its advisor reply takes (ADVICE_DIR/run-<run>.md), heading the
    heading's line, body the text after it up to the next run. Raises ValueError when the text holds
    no run heading, or when the first one, the newest run's, holds no date and time: an older run
    is never read in its place."""
    m = RUN_HEADING.search(text)
    if not m:
        raise ValueError("it holds no '## Run <date> <time>' heading")
    try:
        run = datetime.strptime(m.group(1).strip(), "%Y-%m-%d %H:%M").strftime("%Y-%m-%d-%H%M")
    except ValueError:
        raise ValueError(f"its newest run's heading, '{m.group(0)}', is not '## Run <YYYY-MM-DD> <H:MM>'") from None
    rest = text[m.end():]
    end = re.search(r"^## ", rest, re.M)
    return run, m.group(0), rest[:end.start()] if end else rest


def section_items(body, heading):
    """The lines of each top-level bullet under the line `heading` of a run's body, up to the next
    heading, stripped, the bullet's own line first, its indented lines after; a bullet that only
    says none is no item. None when the body holds no such line."""
    section = re.search(rf"^{re.escape(heading)}[ \t]*$", body, re.M)
    if not section:
        return None
    body = body[section.end():]
    end = re.search(r"^##", body, re.M)
    items = []
    for line in (body[:end.start()] if end else body).splitlines():
        if line.startswith("- "):
            items.append([line[2:].strip()])
        elif line[:1] in (" ", "\t") and line.strip() and items:
            items[-1].append(line.strip())
    return [i for i in items if i[0].rstrip(".").strip().lower() != "none"]


def needs_you_items(text):
    """(run, items) of the newest run of a run report's text: run as newest_run gives it, items as
    section_items gives them under the run's "### Needs you". Raises ValueError like newest_run, and
    when the newest run holds no "### Needs you" heading: a mistyped section heading is never read
    as a section with no item."""
    run, heading, body = newest_run(text)
    items = section_items(body, "### Needs you")
    if items is None:
        raise ValueError(f"its newest run, '{heading}', holds no '### Needs you' heading")
    return run, items


def item_faults(item):
    """None for a Proposed task shown by its summary; else each part of the five-part form of
    step 9 that the item lacks, and a Recommended of two answers joined by ' or '; [] when it has
    all five. Each part is a sub-bullet "- <label>: <text>" of the item."""
    parts = {}
    for line in item[1:]:
        if line.startswith("- "):
            label, _, value = line[2:].partition(":")
            parts.setdefault(label.strip(), value.strip())
    if PROPOSED_ITEM.match(item[0]) and all(p in parts for p in SUMMARY_PARTS):
        return None
    faults = []
    question = parts.get("Question", "")
    if not (question.endswith("?") and question.count("?") == 1):
        faults.append("lacks Question: one sentence ending in ?")
    recommended = parts.get("Recommended", "")
    if not recommended:
        faults.append("lacks Recommended: one answer")
    elif " or " in recommended:
        faults.append("its Recommended holds two answers joined by ' or '")
    if not parts.get("Leaves open"):
        faults.append("lacks Leaves open: what the recommended answer leaves open, or nothing")
    if not parts.get("If you say no"):
        faults.append("lacks If you say no: what changes")
    if not REASON_PART.match(parts.get("Reason", "")):
        faults.append(f"lacks Reason: one of {', '.join(REASONS)}, then Why: <the manager's reason>")
    return faults


def why_faults(item):
    """For a Proposed task shown by its summary (item_faults gives None): [] when its first part is
    "- Why: <text>", the summary's why; else the fault."""
    label, _, value = item[1][2:].partition(":") if item[1].startswith("- ") else ("", "", "")
    if label.strip() == "Why" and value.strip():
        return []
    return ["lacks Why: the summary's why, as its first part, before What"]


def report_form(text):
    """(run, items, fails) for the newest run of a run report's text: run and items as
    needs_you_items gives them, and one line for each item with a fault, naming the item and its
    faults. Raises ValueError like needs_you_items."""
    run, items = needs_you_items(text)
    fails = []
    for k, item in enumerate(items, 1):
        faults = item_faults(item)
        if faults is None:
            faults = why_faults(item) if run > WHY_AFTER_RUN else []
        if faults:
            head = item[0] if len(item[0]) <= 80 else item[0][:77] + "..."
            fails.append(f"item {k} ({head}): {'; '.join(faults)}")
    return run, items, fails


def check_report_form(path, repo=".", base=WORKING_BRANCH):
    """(ok, message) for the newest run of the report file at path; while a run is active in repo,
    its fallback lines too (fallback_faults). Raises OSError or UnicodeDecodeError when the file
    cannot be read, ValueError like needs_you_items, RuntimeError like fallback_states_at."""
    text = Path(path).read_text()
    run, items, fails = report_form(text)
    start = run_start_commit(repo)
    if start is not None:
        specs, faults = fallback_faults(repo, text, start, base)
        fails += faults
    if fails:
        return False, "\n".join([f"{path}: the newest run, {run}, is not in the form of step 9:"] + fails)
    fallback = (f"no manager run is active, so its '{FALLBACK_HEADING}' lines are not checked" if start is None
                else f"a line under '{FALLBACK_HEADING}' for each of the {len(specs)} product spec(s) a "
                     f"merged task changed")
    return True, (f"{path}: the newest run, {run}, holds {len(items)} item(s) under Needs you, each in "
                  f"the form of step 9, and {fallback}")


# --- the fallback row of a product spec ---------------------------------------------------------

# Every spec has a fallback row, the last row of "What the agent does", which takes a case no other
# row matches with no question to the owner (owner, 2026-12-02). agent-spec's check.py lists, as
# fallback_states in its --json output, the chart states in which that row's step is the agent's
# only step; the run report gives their number for each product spec a merged task changed, so a
# spec that leans on the fallback more and more is seen (task 183). The number is check.py's, read
# from that skill's script in this checkout, never counted here a second way; the manager's
# reads.txt lists the script, so a change to it runs the manager's tests.
AGENT_SPEC_CHECK = Path(__file__).resolve().parents[2] / "agent-spec/scripts/check.py"
FALLBACK_HEADING = "### Fallback row"
# A product spec is a folder that holds a model.py and a rules.md, the policy model check.py walks
# and the rules it holds to; not one under eval/ (trial output) or a tests/ folder (fixtures).
SPEC_FILES = ("model.py", "rules.md")


def spec_folders(repo, rev):
    """Every product spec folder rev holds, as paths from the repo's root."""
    files = set(git(repo, "ls-tree", "-r", "-z", "--name-only", rev).stdout.split("\0"))
    folders = {os.path.dirname(f) for f in files if os.path.basename(f) == SPEC_FILES[0]}
    return {d for d in folders if d and all(f"{d}/{n}" in files for n in SPEC_FILES)
            and not d.startswith(f"{EVAL_DIR}/") and "tests" not in d.split("/")}


def changed_specs(repo, start, end):
    """The product spec folders, at start or at end, holding a file that differs between the two, sorted."""
    changed = git(repo, "diff", "--name-only", "-z", start, end).stdout.split("\0")
    return sorted(d for d in spec_folders(repo, start) | spec_folders(repo, end)
                  if any(p.startswith(f"{d}/") for p in changed))


def holds_model(repo, spec, rev):
    """Whether rev holds a model.py in the folder spec, a path from the repo's root."""
    return bool(git(repo, "ls-tree", "--name-only", rev, "--", f"{spec}/{SPEC_FILES[0]}").stdout)


def fallback_states_at(repo, spec, rev):
    """check.py's fallback_states for the spec folder as rev holds it: {chart state: reachable
    states}, in check.py's order; {} when rev holds no model.py in the folder; None, as check.py
    gives it, when the model names no FALLBACK, so no count is made. Raises RuntimeError when
    check.py cannot give it: the model fails to load or to walk, or check.py does not finish."""
    if not holds_model(repo, spec, rev):
        return {}
    with tempfile.TemporaryDirectory() as tmp:
        names = git(repo, "ls-tree", "-r", "-z", "--name-only", rev, "--", f"{spec}/").stdout.split("\0")
        for name in filter(None, names):
            out = Path(tmp, name)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(git(repo, "show", f"{rev}:{name}").stdout)
        result = Path(tmp, "check.json")
        try:
            r = subprocess.run([sys.executable, "-B", str(AGENT_SPEC_CHECK), str(Path(tmp, spec)), "--json",
                                str(result)], capture_output=True, text=True, timeout=VERIFY_TIMEOUT)
        except subprocess.TimeoutExpired:
            raise RuntimeError(f"check.py did not finish on {spec} at {rev} in {VERIFY_TIMEOUT} s") from None
        if not result.is_file():
            raise RuntimeError(f"check.py wrote no result for {spec} at {rev}: {(r.stderr or r.stdout).strip()[-300:]}")
        res = json.loads(result.read_text())
    if res["error"]:
        raise RuntimeError(f"check.py cannot read {spec} at {rev}: {res['error']}")
    return res["fallback_states"]


def fallback_line(repo, spec, start, end):
    """The run report's line for the spec folder between two commits: the number of chart states in
    which the fallback step is the agent's only step at each, or, at a commit whose model names no
    FALLBACK, that check.py counts none, and the chart states end adds; or "no change" when the two
    list the same states. Any folder holding a model.py at either commit counts; the product-spec
    filter is changed_specs'. Raises ValueError when neither commit holds one, such as for a
    mistyped path, RuntimeError like fallback_states_at."""
    if not (holds_model(repo, spec, start) or holds_model(repo, spec, end)):
        raise ValueError(f"neither {start} nor {end} holds {spec}/{SPEC_FILES[0]}")
    before, after = fallback_states_at(repo, spec, start), fallback_states_at(repo, spec, end)
    states = lambda s: f"{len(s)} chart state{'' if len(s) == 1 else 's'}"
    said = lambda s: ("model.py names no FALLBACK, so check.py counts no chart state for the fallback row"
                      if s is None else f"the fallback row is the agent's only step in {states(s)}")
    if (before is None, set(before or {})) == (after is None, set(after or {})):
        return f"{spec}: no change; {said(after)}"
    added = ", ".join(s for s in after or {} if s not in (before or {})) or "none"
    if before is None or after is None:
        return f"{spec}: before, {said(before)}; after, {said(after)}; added: {added}"
    return (f"{spec}: the fallback row is the agent's only step in {states(before)} before and "
            f"{states(after)} after; added: {added}")


def run_start_commit(repo):
    """The working branch's commit at run-start, or None when no run is active in repo."""
    m = marker_path(repo)
    return dict(run_state(repo)).get("start") if m is not None and m.exists() else None


def fallback_faults(repo, text, start, end):
    """(specs, faults): the product specs changed between start and end, as changed_specs gives
    them, and one line for each whose fallback_line the newest run of the report's text does not
    hold, as it is, under FALLBACK_HEADING. Raises ValueError like newest_run, RuntimeError like
    fallback_states_at."""
    _, _, body = newest_run(text)
    held = {i[0] for i in section_items(body, FALLBACK_HEADING) or []}
    lines = {spec: fallback_line(repo, spec, start, end) for spec in changed_specs(repo, start, end)}
    return list(lines), [f"lacks under '{FALLBACK_HEADING}' the line for {spec}: {line}"
                         for spec, line in lines.items() if line not in held]


# --- the glossary ------------------------------------------------------------------------------

# At the repo's root, where the domain-modeling skill of the mattpocock-skills plugin reads it. An
# entry is three lines: the word, one line of meaning, and the one file that defines the word,
# which stays the authority (task 94). That skill's format adds an "_Avoid_:" line to an entry;
# the check skips it, so the owner can edit the file through the skill.
GLOSSARY = "GLOSSARY.md"
GLOSSARY_SECTION = "## Language"
GLOSSARY_WORD = re.compile(r"^\*\*(.+)\*\*:$")
GLOSSARY_SOURCE = re.compile(r"^defined in: (\S.*)$")
GLOSSARY_AVOID = "_Avoid_:"


def glossary_defines(text, word):
    """Whether text defines word, in any case, the way the files the glossary points at do: as the
    term a line starts with, after an optional "- " or "* ", in bold (**word**, **word:**,
    **word.**) or code (`word`), or as a heading's first word. A word that shows only in running
    text is not defined there."""
    w = re.escape(word)
    term = rf"^[ \t]*(?:[-*][ \t]+)?(?:\*\*{w}[:.]?\*\*|`{w}`)|^#+[ \t]+{w}(?!\w)"
    return re.search(term, text, re.I | re.M) is not None


def glossary_entries(text):
    """[(line number, lines)] for each entry: each run of non-blank lines below the '## Language'
    heading, headings skipped. Raises ValueError when there is no such heading."""
    lines = text.splitlines()
    if GLOSSARY_SECTION not in lines:
        raise ValueError(f"no {GLOSSARY_SECTION!r} heading")
    start = lines.index(GLOSSARY_SECTION) + 1
    entries, current = [], None
    for n, line in enumerate(lines[start:], start + 1):
        if not line.strip() or line.startswith("#"):
            current = None
            continue
        if current is None:
            current = (n, [])
            entries.append(current)
        current[1].append(line.rstrip())
    return entries


def check_glossary(path):
    """(ok, message) for the glossary file at path; each entry's file is read relative to the
    glossary's folder and must define the word as glossary_defines says. An entry's file that
    cannot be read fails that entry. Raises OSError or UnicodeDecodeError when the glossary itself
    cannot be read, ValueError like glossary_entries."""
    root = Path(path).parent
    entries = glossary_entries(Path(path).read_text())
    fails, seen = [], {}
    for n, lines in entries:
        lines = [line for line in lines if not line.startswith(GLOSSARY_AVOID)]
        word = GLOSSARY_WORD.match(lines[0])
        source = GLOSSARY_SOURCE.match(lines[-1])
        name = f"entry {word.group(1)!r} (line {n})" if word else f"entry at line {n}"
        meaning = len(lines) - bool(word) - bool(source)
        missing = []
        if not word:
            missing.append("no **<word>**: line first")
        if meaning == 0:
            missing.append("no line of meaning")
        elif meaning > 1:
            missing.append(f"{meaning} lines of meaning")
        if not source:
            missing.append("no defined in: <file> line last")
        if missing:
            fails.append(f"{name}: {'; '.join(missing)}")
            continue
        word, source = word.group(1), source.group(1).strip()
        if word.lower() in seen:
            fails.append(f"{name}: a second entry for the word, after line {seen[word.lower()]}")
            continue
        seen[word.lower()] = n
        target = root / source
        if not target.is_file():
            fails.append(f"{name}: defined in {source}, which does not exist")
            continue
        try:
            text = target.read_text()
        except (OSError, UnicodeDecodeError) as e:
            fails.append(f"{name}: cannot read {source}: {e}")
            continue
        if not glossary_defines(text, word):
            fails.append(f"{name}: {source} does not define {word!r} as a line's bold or code term "
                         f"or a heading's first word")
    if fails:
        return False, "\n".join(f"FAIL {f}" for f in fails)
    return True, f"{path}: {len(entries)} entries, each pointing at a file that defines its word"


# --- active run and the hook -------------------------------------------------------------------

def marker_path(cwd):
    r = git(cwd, "rev-parse", "--path-format=absolute", "--git-common-dir", check=False)
    return Path(r.stdout.strip()) / MARKER if r.returncode == 0 else None


def run_state(repo):
    """The marker's "<key> <value>" lines as (key, value) pairs; raises ValueError when no run is active."""
    m = marker_path(repo)
    if m is None or not m.exists():
        raise ValueError("no manager run is active; checks.py run-start marks one")
    return [tuple(line.split(" ", 1)) for line in m.read_text().splitlines()[1:] if " " in line]


def add_state(repo, key, value):
    """Append one line to the run's state. Each line is one small append (O_APPEND), so tasks that
    write side by side, at the same moment too, never lose each other's lines."""
    run_state(repo)
    with marker_path(repo).open("a") as f:
        f.write(f"{key} {value}\n")


def leftover_worktrees(repo):
    """(path, branch or None) of each worktree under the main folder's WORKTREES."""
    main = Path(git(repo, "rev-parse", "--show-toplevel").stdout.strip()).resolve()
    under = main / WORKTREES
    out, path, branch = [], None, None
    for line in git(repo, "worktree", "list", "--porcelain").stdout.splitlines() + [""]:
        if line.startswith("worktree "):
            path, branch = Path(line[len("worktree "):]), None
        elif line.startswith("branch refs/heads/"):
            branch = line[len("branch refs/heads/"):]
        elif not line and path is not None:
            if path.resolve().is_relative_to(under):
                out.append((path, branch))
            path = None
    return out


def link(file):
    """The path a worktree's .git file or a record's gitdir file names; git reads a relative one
    from the file's own folder."""
    return (file.parent / file.read_text().strip().removeprefix("gitdir: ")).resolve()


def broken_links(repo):
    """(what is wrong with each, the git worktree repair command that mends them all) for each
    worktree whose .git file and the repo's record of it, .git/worktrees/<name>/gitdir, do not
    name each other: each folder directly under the main folder's WORKTREES whose .git is a file,
    and each folder a record names that exists, wherever it is. A record whose folder is gone is
    git worktree prune's to remove. Reads folders as well as records because a record can name a
    path that does not exist here (a worktree made where the repo sits at another path), and then
    leads to no folder. The command names only the folders no record names: given a folder whose
    .git file names another repo's record, git worktree repair rewrites that repo's record, while
    without folders it rewrites each recorded folder's .git file from this repo's record (git 2.50)."""
    records = marker_path(repo).parent.resolve() / "worktrees"
    named = {link(f): f.parent for f in records.glob("*/gitdir")}  # each .git file a record names
    files = {f.resolve() for f in (Path(main_folder(repo)) / WORKTREES).glob("*/.git") if f.is_file()}
    whys, unrecorded = [], []
    for f in sorted(files | {f for f in named if f.parent.is_dir()}):
        if not f.is_file():
            whys.append(f"worktree {f.parent}: it has no .git file, and {named[f] / 'gitdir'} names {f}")
            continue
        target = link(f)
        if target.parent == records and (target / "gitdir").is_file() and link(target / "gitdir") == f:
            continue
        rec = target if target.parent == records else named.get(f, records / target.name)
        back = rec / "gitdir"
        whys.append(f"worktree {f.parent}: its .git file names {target}, and {back} "
                    + (f"names {link(back)}" if back.is_file() else "does not exist"))
        if f not in named:
            unrecorded.append(str(f.parent))
    return whys, " ".join(["git worktree repair", *unrecorded])


def tasks_on(repo, base):
    """Every task file the working branch holds, keyed by id."""
    names = git(repo, "ls-tree", "--name-only", base, f"{TASKS_DIR}/").stdout.split()
    return {t["id"]: t for t in (json.loads(show(repo, base, n)) for n in names if n.endswith(".json"))}


def run_start(repo, base=WORKING_BRANCH):
    """(ok, message). Refuses, in one line, while a worktree's links are broken (broken_links).
    Else marks the run active with the working branch's commit, then clears what an earlier run
    left: removes each worktree under WORKTREES with no uncommitted change (its branch stays), and
    reports each other one and each task left In progress."""
    m = marker_path(repo)
    if m.exists():
        return False, f"a manager run is already marked active since {m.read_text().splitlines()[0]} ({m})"
    whys, repair = broken_links(repo)
    if whys:
        return False, (f"run not started: {'; '.join(whys)}; the two must name each other. "
                       f"Recommended: from the repo's folder on your computer, run {repair}, then "
                       f"start the run again. If you veto: no run starts while they do not")
    tip = git(repo, "rev-parse", base).stdout.strip()
    m.write_text(f"{datetime.now().isoformat(timespec='seconds')}\nstart {tip}\n")
    lines = [f"run marked active ({m})"]
    git(repo, "worktree", "prune")
    for path, branch in leftover_worktrees(repo):
        held = f"branch {branch}" if branch else "no branch"
        if git(path, "status", "--porcelain").stdout.strip():
            lines.append(f"worktree {path} ({held}) holds uncommitted changes; left as it is. "
                         f"Recommended: commit or discard them, then delete the worktree with "
                         f"git worktree remove. If you veto: it stays, and runs leave it alone")
            continue
        r = git(repo, "worktree", "remove", str(path), check=False)
        lines.append(f"removed leftover worktree {path}; {held} stays" if r.returncode == 0
                     else f"worktree {path} ({held}) not removed: {r.stderr.strip()}")
    for t in sorted(tasks_on(repo, base).values(), key=lambda t: t["id"]):
        if t["status"] != "In progress":
            continue
        own = git(repo, "branch", "--list", "--format=%(refname:short)",
                  f"task/{t['id']:03d}", f"task/{t['id']:03d}-*").stdout.split()
        work = f"the work on {own[-1]}" if own else "nothing; it has no task branch"
        lines.append(f"task {t['id']} is In progress, left by an earlier run; its branches: "
                     f"{', '.join(own) or 'none'}. Recommended: set it to Ready again, and the next "
                     f"run rebuilds it from {work}. If you veto: set it to Backlog; its branches stay")
    return True, "\n".join(lines)


def run_end(repo):
    m = marker_path(repo)
    m.unlink(missing_ok=True)
    return True, "run no longer active"


def check_main_folder(repo, base=WORKING_BRANCH):
    """(ok, message). ok while the main folder is on base with no change to a tracked file, and each
    commit on base's first-parent line since run-start is the manager's: a task merge, or one of
    MANAGER_COMMIT that changes only files under tasks/. A builder that worked in
    the main folder instead of its worktree fails it."""
    start = dict(run_state(repo)).get("start")
    head = git(repo, "symbolic-ref", "--short", "-q", "HEAD", check=False).stdout.strip()
    fails = []
    if head != base:
        fails.append(f"the main folder is on {head or 'a detached HEAD'}, not {base}")
    changed = git(repo, "status", "--porcelain", "--untracked-files=no").stdout.splitlines()
    if changed:
        fails.append(f"the main folder has uncommitted changes to tracked files: "
                     f"{', '.join(c[3:] for c in changed)}")
    for line in git(repo, "rev-list", "--first-parent", "--parents", f"{start}..{base}").stdout.splitlines():
        commit, *parents = line.split()
        subject = git(repo, "log", "-1", "--format=%s", commit).stdout.strip()
        if len(parents) > 1:
            if not TASK_MERGE.match(subject):
                fails.append(f"{commit[:7]} {subject!r}: a merge on {base} that is not a task merge")
            continue
        files = git(repo, "diff-tree", "--no-commit-id", "--name-only", "-r", commit).stdout.split()
        if not MANAGER_COMMIT.match(subject):
            fails.append(f"{commit[:7]} {subject!r}: not a commit the manager makes on {base}")
        elif any(not f.startswith(f"{TASKS_DIR}/") for f in files):
            fails.append(f"{commit[:7]} {subject!r}: changes files outside {TASKS_DIR}/")
    if fails:
        return False, "\n".join(fails + [
            f"End the run: dispatch, merge and park nothing more. A task whose agent is still running "
            f"stays In progress, with its branch and worktree, for the next run-start to report. "
            f"Commit the run report only while the main folder is on {base}, and then only "
            f"tasks/RUNS.md with the files step 9 commits beside it, never together with a file an agent "
            f"changed."])
    return True, f"the main folder is on {base}, unchanged but for the manager's commits since run-start"


def changed_since_cut(worktree, base=WORKING_BRANCH):
    """(cut point, paths): the commit where the worktree's branch left base, and every path base changed
    since, a renamed file under both its names."""
    fork = git(worktree, "merge-base", base, "HEAD").stdout.strip()
    out = git(worktree, "diff", "--name-only", "--no-renames", "-z", fork, base).stdout
    return fork, out.split("\0")[:-1]


def check_try_merge(repo, task_id, worktree, commands, base=WORKING_BRANCH):
    """(code, message): merge base into the task's worktree with --no-commit, run each command there
    (a shell command, from the worktree), then undo the merge. The commands are those of the task's
    verify record, when it is on the worktree's commit, and then those of commands that repeat none
    of them (repeated), so each runs once. 0 when it merges and every command
    exits 0. On a conflict or a failing command: 1 the first time for the task in this run, so the
    task goes back to its builder once, on the updated working branch; 3 after that, and it parks.
    When base changed only files under TASKS_DIR since the branch was cut (changed_since_cut), 0 with
    no trial merge and no command: outside TASKS_DIR the real merge gives the files the commands passed
    on. A command that reads TASKS_DIR, as TASK_LINT does, may still give another result after the real
    merge; that is accepted (task 273). A lint problem shows in the lint that opens the next run; nothing
    in that step shows another command's failure."""
    state = run_state(repo)
    commit, runs = recorded_runs(repo, task_id)
    on_head = commit == git(worktree, "rev-parse", "HEAD").stdout.strip()
    todo = list(dict.fromkeys(cmd for _, cmd, _ in runs)) if on_head else []
    for cmd in commands:
        if not repeated(cmd, todo):
            todo.append(cmd)
    if git(worktree, "status", "--porcelain", "--untracked-files=no").stdout.strip():
        raise ValueError(f"{worktree} has uncommitted changes to tracked files; its builder commits everything")
    fork, changed = changed_since_cut(worktree, base)
    if all(path.startswith(f"{TASKS_DIR}/") for path in changed):
        return 0, (f"task {task_id}: no trial merge and no command run: since the branch was cut at {fork[:7]}, "
                   f"{base} changed only files under {TASKS_DIR}/ ({len(changed)} file(s))")
    fail = None
    r = git(worktree, "merge", "--no-ff", "--no-commit", base, check=False)
    merging = git(worktree, "rev-parse", "-q", "--verify", "MERGE_HEAD", check=False).returncode == 0
    try:
        if merging:  # the task files the branch adds take the ids step 7's checks.py new-tasks gives them
            place_new_tasks(worktree, "HEAD", base)
        files = git(worktree, "diff", "--name-only", "--diff-filter=U", check=False).stdout.split()
        if files or (r.returncode != 0 and not merging):
            fail = f"merging {base} conflicts in {', '.join(files) or '(git: ' + r.stderr.strip() + ')'}"
        else:
            for cmd in todo:
                c = subprocess.run(cmd, shell=True, cwd=worktree, capture_output=True, text=True)
                if c.returncode != 0:
                    tail = "\n".join((c.stdout + c.stderr).strip().splitlines()[-20:])
                    fail = f"on the merge with {base}, {cmd!r} exits {c.returncode}:\n{tail}"
                    break
    finally:
        if merging:
            git(worktree, "merge", "--abort")
    if fail is None:
        return 0, f"task {task_id}: merges with {base} and every check passes ({len(todo)} command(s))"
    first = ("merge-failed", str(task_id)) not in state
    add_state(repo, "merge-failed", task_id)
    if first:
        return 1, (f"task {task_id}: {fail}\nRebuild once: a fresh builder on a branch cut from the "
                   f"updated {base}, with this output as the fault to fix.")
    return 3, f"task {task_id}: {fail}\nIt failed once already in this run: park it (reason failed)."


# --- the commands before the review ------------------------------------------------------------

SKILLS_DIR = ".claude/skills"
EVAL_DIR = "eval"  # an eval folder may hold a verify.txt, as a skill folder does, or have none
PRODUCTS_DIR = "examples"  # a folder under it that holds a verify.txt on the working branch is a product folder
VERIFY_LIST = "verify.txt"  # in a skill, eval or product folder: one command per line, run from the worktree root
# Beside a verify.txt in a skill or product folder: the paths outside the folder its commands read,
# one per line, relative to the repo's root, a path ending in / covering the folder (task 157). An
# eval folder's reads.txt is tasks.TRIAL_READS: its paths are relative to its skill's folder.
READS_LIST = "reads.txt"
# Where a product's commands save pictures of its pages, <worktree>/build/pages/<product>/; the
# reviewer reads them (task 255). The product's code holds the same path, and nothing checks the two
# agree: the habit tracker's is OUT in examples/habit_tracker/scenarios/pages/fit.spec.ts.
PAGES_DIR = "build/pages"
# Where check_verify saves the whole output of each command it ran, <worktree>/build/verify/<nn>.txt
# in the order they ran, for the reviewer, whose brief quotes the paths; each run replaces the last.
OUTPUTS_DIR = "build/verify"
VERIFY_TIMEOUT = 600  # seconds per command; one that has not exited by then fails
OUTPUT_TAIL = 20  # lines of each command's output printed
# The command every pass runs, whatever the diff touches, and the label it has when no list that runs
# holds it. Spelled as the manager's own verify.txt spells it, so a pass that runs that list runs it once.
TASK_LINT = f"python3 {SKILL_DIR}/scripts/tasks.py lint"
EVERY_PASS = "every pass"


def verify_commands(text):
    """The commands of a verify.txt, or the paths of a reads.txt: every line that is neither blank
    nor a # comment."""
    return [line.strip() for line in text.splitlines() if line.strip() and not line.strip().startswith("#")]


def covers(listed, path):
    """Whether a path of a reads.txt covers a changed path: the folder for one ending in /, else the
    file itself."""
    return path.startswith(listed) if listed.endswith("/") else path == listed


def in_pathspec(spec, path):
    """Whether a literal git pathspec covers a changed path, as `git diff -- spec` matches an eval's
    watched paths in check_stale: a folder with or without its trailing /, or the file itself."""
    return path.startswith(spec) if spec.endswith("/") else path == spec or path.startswith(f"{spec}/")


def is_test(path):
    """A file under a tests/ folder, or one named test_*.py."""
    parts = path.split("/")
    return "tests" in parts[:-1] or fnmatch.fnmatchcase(parts[-1], "test_*.py")


def touched(changes, root):
    """The names of the folders directly under root that hold a path of changes."""
    depth = root.count("/") + 1
    return sorted({p.split("/")[depth] for _, p in changes
                   if p.startswith(f"{root}/") and p.count("/") > depth})


def subfolders(repo, rev, root):
    """The names of the folders directly under root at rev."""
    out = git(repo, "ls-tree", "-d", "--name-only", f"{rev}:{root}", check=False).stdout
    return out.split("\n")[:-1]


def reads_fault(repo, rev, listed):
    """Why a path of a reads.txt watches nothing at rev, or None when rev holds it as written: a
    folder for a path ending in /, else a file."""
    kind = git(repo, "cat-file", "-t", f"{rev}:{listed.rstrip('/')}", check=False).stdout.strip()
    want = "tree" if listed.endswith("/") else "blob"
    if kind == want:
        return None
    if not kind:
        return "which it does not hold"
    return "a folder there: end it with / to cover the folder" if kind == "tree" else "a file there, not a folder"


def verify_plan(repo, branch, base=WORKING_BRANCH):
    """(changes, lines, commands) for check_verify, running nothing. changes: (status, path) of the
    branch's diff against its fork point from base. The folders whose verify.txt runs are each skill
    folder under SKILLS_DIR, eval folder under EVAL_DIR and product folder under PRODUCTS_DIR (one
    whose verify.txt base holds) that the diff touches, or one of whose reads.txt's paths it
    touches; a skill's or a product's reads.txt is READS_LIST, matched by covers, an eval's is
    tasks.TRIAL_READS, resolved by tasks.watched_paths and matched by in_pathspec as check_stale
    matches it. Every list is read from base. commands: (label, command) of their verify.txt,
    skills first, then evals, then products, each command once however many lists hold it, and last
    TASK_LINT when none of them is that command. lines:
    what was found, with one line for each touched folder with no verify.txt on base, one for each
    path of a skill's or a product's reads.txt that the branch does not hold as written, and one for
    each eval's reads.txt that watched_paths refuses on base, with its reason (every path its
    skill's folder does not hold, on that one line)."""
    fork = git(repo, "merge-base", base, branch).stdout.strip()
    out = git(repo, "diff", "--name-status", "--no-renames", "-z", fork, branch).stdout
    fields = out.split("\0")[:-1]
    changes = list(zip(fields[0::2], fields[1::2]))
    paths = [p for _, p in changes]
    skills = touched(changes, SKILLS_DIR)
    evals = touched(changes, EVAL_DIR)
    products = [name for name in subfolders(repo, base, PRODUCTS_DIR)
                if show(repo, base, f"{PRODUCTS_DIR}/{name}/{VERIFY_LIST}") is not None]
    lines = [f"skill folders the diff touches: {', '.join(skills) or 'none'}",
             f"eval folders the diff touches: {', '.join(evals) or 'none'}"]
    by_reads = {}  # folder: the paths of its reads.txt the diff touches
    candidates = ([(name, f"{SKILLS_DIR}/{name}", "skill") for name in subfolders(repo, base, SKILLS_DIR)]
                  + [(name, f"{EVAL_DIR}/{name}", "eval") for name in subfolders(repo, base, EVAL_DIR)]
                  + [(name, f"{PRODUCTS_DIR}/{name}", "product") for name in products])
    for name, folder, kind in candidates:
        if kind == "eval":
            listed = verify_commands(show(repo, base, f"{folder}/{TRIAL_READS}") or "")
            if not listed:
                continue
            try:
                watch = [p for p in watched_paths(repo, name, base) if p != f"{folder}/"]
            except ValueError as e:
                lines.append(f"{folder}/{TRIAL_READS}: {e}, so it adds no path to watch")
                continue
        else:
            watch = verify_commands(show(repo, base, f"{folder}/{READS_LIST}") or "")
            for p in watch:
                fault = reads_fault(repo, branch, p)
                if fault:
                    lines.append(f"{folder}/{READS_LIST} lists {p}, {fault} on {branch}")
        match = in_pathspec if kind == "eval" else covers
        hit = [w for w in watch if any(match(w, p) for p in paths)]
        if hit:
            by_reads[folder] = hit
    touched_products = sorted(n for n in products if any(p.startswith(f"{PRODUCTS_DIR}/{n}/") for p in paths))
    lines.append(f"product folders the diff touches: {', '.join(touched_products) or 'none'}")
    lines.append("folders a path of whose reads.txt the diff touches: "
                 + (", ".join(f"{f}/ ({', '.join(h)})" for f, h in by_reads.items()) or "none"))
    def run(kind, own):
        return sorted(set(own) | {n for n, f, k in candidates if k == kind and f in by_reads})

    folders = ([(n, f"{SKILLS_DIR}/{n}") for n in run("skill", skills)]
               + [(f"{EVAL_DIR}/{n}", f"{EVAL_DIR}/{n}") for n in run("eval", evals)]
               + [(f"{PRODUCTS_DIR}/{n}", f"{PRODUCTS_DIR}/{n}") for n in run("product", touched_products)])
    commands = []
    for label, folder in folders:
        text = show(repo, base, f"{folder}/{VERIFY_LIST}")
        if text is None:
            lines.append(f"{folder}/: no {VERIFY_LIST} on {base}, so no command of its own runs")
            continue
        for c in verify_commands(text):
            if c not in (listed for _, listed in commands):
                commands.append((label, c))
    if not repeated(TASK_LINT, [c for _, c in commands]):
        commands.append((EVERY_PASS, TASK_LINT))
    return changes, lines, commands


def pictures_lines(worktree, commands):
    """One "pictures:" line for each product folder of commands (label, command) whose folder under
    PAGES_DIR in the worktree holds files, naming the folder and every file in it, whichever run
    saved it; no line for a product whose folder holds no file."""
    lines = []
    for label in dict.fromkeys(label for label, _ in commands if label.startswith(f"{PRODUCTS_DIR}/")):
        product = label.removeprefix(f"{PRODUCTS_DIR}/")
        folder = Path(worktree) / PAGES_DIR / product
        files = sorted(p.name for p in folder.iterdir() if p.is_file()) if folder.is_dir() else []
        if files:
            lines.append(f"pictures: {PAGES_DIR}/{product}/ ({label}): {', '.join(files)}")
    return lines


def tip_in_worktree(repo, branch, worktree):
    """The full id of branch's last commit; raises ValueError when there is no such branch or the
    worktree is not at that commit."""
    tip = git(repo, "rev-parse", "-q", "--verify", f"refs/heads/{branch}^{{commit}}", check=False).stdout.strip()
    if not tip:
        raise ValueError(f"{branch} is not a branch")
    head = git(worktree, "rev-parse", "HEAD", check=False)
    if head.returncode != 0:
        raise ValueError(f"{worktree} is not a git worktree: {head.stderr.strip()}")
    if head.stdout.strip() != tip:
        raise ValueError(f"{worktree} is at {head.stdout.strip()[:7]}, not at {branch}'s last commit {tip[:7]}")
    return tip


def run_command(cmd, worktree):
    """(exit code, whole output) of a shell command run from the worktree; the exit code is None when
    it was still running after VERIFY_TIMEOUT and was killed with every process it started."""
    # its own session, so a timeout kills the shell's children (uv, pytest) with it
    p = subprocess.Popen(cmd, shell=True, cwd=worktree, stdin=subprocess.DEVNULL,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         start_new_session=True)
    try:
        said, _ = p.communicate(timeout=VERIFY_TIMEOUT)
        return p.returncode, said
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:  # every process of the group exited after the timeout
            pass
        said, _ = p.communicate()
        return None, said


def result_line(label, cmd, code):
    return f"[{label}] exit {f'none, no exit within {VERIFY_TIMEOUT} s' if code is None else code}: {cmd}"


def indented(said, last=None):
    """last is a number of lines, counted from the end; None keeps every line."""
    return [f"    {line}" for line in said.strip().splitlines()[-last if last else 0:]]


def check_verify(repo, task_id, branch, worktree, extra, base=WORKING_BRANCH):
    """(code, message). For each folder verify_plan finds, a skill, eval or product folder that the
    branch's diff against its fork point from base touches, or one of whose reads.txt's paths it
    touches, the commands of its verify.txt as base holds it, never the branch's or the worktree's
    copy, each command once however many lists hold it, and TASK_LINT; then each command of extra, but
    for one that repeats (repeated) those before extra: it is not run, and the message and the record
    name the ones that stand for it. Each runs as a
    shell command from the worktree, all of them, whatever an earlier one gave. The message has
    verify_plan's lines, one line per command with its exit code, the end of its output and the file
    under OUTPUTS_DIR that holds all of it, pictures_lines' lines, each
    test file the diff changes or deletes that base held at the fork point, each command's wall
    time, and slower_flags' lines, or "slower: none". A flag is a report and changes nothing else.
    Code 0 when every command exits 0, 1 when one does not; either way it writes, last, the task's
    verify record for the branch's last commit (write_verify_record). Raises
    ValueError when it cannot run: no task file on base, no such branch, or the worktree not at the
    branch's last commit or holding uncommitted changes to tracked files, so the commands would not
    run on the branch's work. Untracked files
    are not checked, as in try-merge: a leftover the branch does not hold is there for the commands.
    A command still running after VERIFY_TIMEOUT is killed with every process it started."""
    task_on(repo, task_id, base)
    tip = tip_in_worktree(repo, branch, worktree)
    if git(worktree, "status", "--porcelain", "--untracked-files=no").stdout.strip():
        raise ValueError(f"{worktree} has uncommitted changes to tracked files; its builder commits everything")
    changes, found, commands = verify_plan(repo, branch, base)
    lines = [f"task {task_id}: the commands for {branch}, run in {worktree}", *found]
    listed = [c for _, c in commands]
    stands = {c: repeated(c, listed) for c in extra}
    not_run = {c: by for c, by in stands.items() if by}
    commands += [("given", c) for c in extra if c not in not_run]
    outputs = Path(worktree).absolute() / OUTPUTS_DIR
    if outputs.exists():
        shutil.rmtree(outputs)
    failed, runs, whole = [], [], {}
    for n, (label, cmd) in enumerate(commands, 1):
        started = time.monotonic()
        code, said = run_command(cmd, worktree)
        runs.append((label, cmd, round(time.monotonic() - started, 1), code))
        if code != 0:
            failed.append(cmd)
        whole[outputs / f"{n:02d}.txt"] = said
        lines += [result_line(label, cmd, code), *indented(said, OUTPUT_TAIL),
                  f"    whole output: {outputs / f'{n:02d}.txt'}"]
    if whole:  # written once every command has run, so none of them reads or removes one
        outputs.mkdir(parents=True, exist_ok=True)
        for file, said in whole.items():
            file.write_text(said)
    results = {cmd: result_line(label, cmd, code) for label, cmd, _, code in runs}
    for cmd, by in not_run.items():
        lines.append(f"[given] not run again, the listed commands stand for it: {cmd}")
        lines += [f"    listed: {results[c]}" for c in by]
    lines += pictures_lines(worktree, commands)
    tests = [f"{p} ({'deleted' if s == 'D' else 'changed'})" for s, p in changes if s != "A" and is_test(p)]
    lines.append(f"existing test files the diff changes: {len(tests)}")
    lines += [f"    {t}" for t in tests]
    lines.append("wall time of each command, in seconds:")
    lines += [f"    {seconds} [{label}] {cmd}" for label, cmd, seconds, _ in runs]
    lines += [f"slower: {f}" for f in slower_flags(repo, task_id, [r[:3] for r in runs], base)] or ["slower: none"]
    lines.append(write_verify_record(repo, task_id, tip, not failed, runs, not_run))
    if failed:
        lines.append(f"verify: FAIL, {len(failed)} of {len(commands)} command(s) exit non-zero: "
                     f"{'; '.join(repr(c) for c in failed)}")
        return 1, "\n".join(lines)
    lines.append(f"verify: pass, every command exits 0 ({len(commands)} command(s))")
    return 0, "\n".join(lines)


# The task's verify record: the last "verify <id> <commit> passed|failed <runs>" line of the run's
# state, runs a JSON list of [label, command, seconds, exit code]. The label names the list the
# command came from: a skill's name, eval/<name>, examples/<name>, EVERY_PASS, or "given" for the
# builder's check. A given command not run because listed ones stand for it is {"given": command,
# "listed": [those commands]} in that list; record_fields leaves it out, since the listed ones are
# there with their own times and exit codes.
# The exit code is null for a command that timed out and absent in a record written before task 257.
# Only check_verify writes one, so the merge hook knows the commands passed on what it merges,
# reviewer-commands which of a reviewer's commands repeat one, without running them again, and
# try-merge which commands to run on the merged tree. A new run starts with none. Each record is also
# appended to VERIFY_HISTORY, beside the marker in the git common dir, which no run clears: the
# earlier times slower_flags compares with.
VERIFY_STATE = "verify"
VERIFY_HISTORY = "manage-verify-history"
GROWTH = 1.25  # a command over 25% longer than its earlier time is flagged
GROWTH_FLOOR = 10  # seconds; a shorter time varies by more than 25% from run to run, so is not flagged for growth


def write_verify_record(repo, task_id, commit, passed, runs=(), not_run=None):
    """Record in the run's state that the commands ran on commit, whether all passed, runs,
    (label, command, seconds, exit code) of each, and not_run, {given command: the listed commands
    that stand for it}, replacing the task's earlier record there and
    leaving every other task's; and append the same record to the history, which keeps every record.
    One line for the output. Outside a run nothing is written: no merge hook reads a record then."""
    m = marker_path(repo)
    if m is None or not m.exists():
        return "verify record: none written, no manager run is active"
    result = "passed" if passed else "failed"
    entries = [list(r) for r in runs] + [{"given": c, "listed": found} for c, found in (not_run or {}).items()]
    value = f"{task_id} {commit} {result} {json.dumps(entries)}"
    add_state(repo, VERIFY_STATE, value)
    with (m.parent / VERIFY_HISTORY).open("a") as f:  # one small append, as add_state's
        f.write(f"{value}\n")
    return f"verify record: task {task_id} {result} on {commit}"


def record_fields(value):
    """(task id, commit, "passed" or "failed", runs) of a verify record, runs the commands that ran;
    empty in a record written before task 252, which held none."""
    task_id, commit, result, *entries = value.split(" ", 3)
    return int(task_id), commit, result, [e for e in json.loads(entries[0]) if isinstance(e, list)] if entries else []


def parse_record(value):
    """record_fields with times, [label, command, seconds] of each command, in place of runs."""
    *fields, runs = record_fields(value)
    return *fields, [r[:3] for r in runs]


def last_record(repo, task_id):
    """record_fields of the task's record in this run, or None when it has none."""
    records = [record_fields(value) for key, value in run_state(repo) if key == VERIFY_STATE]
    return next((r for r in reversed(records) if r[0] == task_id), None)


def verify_record(repo, task_id):
    """(commit, "passed" or "failed") of the task's record in this run, or None when it has none."""
    record = last_record(repo, task_id)
    return record and record[1:3]


def recorded_runs(repo, task_id):
    """(commit, [(label, command, exit code)]) of the task's record in this run, (None, []) when it
    has none. The exit code is None where the record holds no exit code."""
    record = last_record(repo, task_id)
    if record is None:
        return None, []
    _, commit, _, runs = record
    return commit, [(r[0], r[1], r[3] if len(r) > 3 else None) for r in runs]


def merged_at(repo, commit, base, line):
    """How many commits base's first-parent line holds after the one that took commit in, so the
    smaller the later; None when base does not hold commit. line maps each commit of that line to
    its index, 0 for base's last commit."""
    after = git(repo, "rev-list", "--ancestry-path", f"{commit}..{base}", check=False).stdout.split()
    held = [line[c] for c in (commit, *after) if c in line]
    return max(held) if held else None


def slower_flags(repo, task_id, times, base=WORKING_BRANCH):
    """One line for each command of times, (folder, command, seconds) from a verify of the task, that
    took over half of VERIFY_TIMEOUT, or at least GROWTH_FLOOR seconds and over GROWTH times its
    earlier time. A command's earlier time is its own, matched by folder and text, in the record of
    the history that holds it, is another task's, passed, and is on the commit base took in last;
    of two records base took in by one merge, the later written. So each command may take its
    earlier time from a different task, and a command with none is flagged only for the timeout.
    Writes nothing."""
    history = marker_path(repo).parent / VERIFY_HISTORY
    records = history.read_text().splitlines() if history.exists() else []
    wanted = {(folder, cmd) for folder, cmd, _ in times}
    line = {c: i for i, c in enumerate(git(repo, "rev-list", "--first-parent", base).stdout.split())}
    earlier = {}  # (folder, command): (merged_at, task id, seconds)
    for value in reversed(records):  # the later written first, so it wins a tie
        other, commit, result, held = parse_record(value)
        hits = [(f, c, s) for f, c, s in held if (f, c) in wanted]
        if other == task_id or result != "passed" or not hits:
            continue
        at = merged_at(repo, commit, base, line)
        for f, c, s in hits:
            if at is not None and ((f, c) not in earlier or at < earlier[(f, c)][0]):
                earlier[(f, c)] = (at, other, s)
    flags = []
    for folder, cmd, seconds in times:
        before = earlier[(folder, cmd)][1:] if (folder, cmd) in earlier else None
        said = f"task {task_id}: [{folder}] {cmd} took {seconds} s, "
        if seconds > VERIFY_TIMEOUT / 2:
            flags.append(said + f"over half of the {VERIFY_TIMEOUT} s limit on one command; "
                         + (f"it took {before[1]} s for task {before[0]}" if before else "no earlier time"))
        elif before and seconds >= GROWTH_FLOOR and seconds > before[1] * GROWTH:
            flags.append(said + f"over {round((GROWTH - 1) * 100)}% longer than the {before[1]} s it "
                         f"took for task {before[0]}")
    return flags


def check_verify_record(repo, task_id, branch):
    """(ok, message). ok only when the task's record says passed and names branch's last commit.
    Reads the record only; runs no command. Raises ValueError when no run is active or branch is
    not a branch."""
    tip = git(repo, "rev-parse", "-q", "--verify", f"refs/heads/{branch}^{{commit}}", check=False).stdout.strip()
    if not tip:
        raise ValueError(f"{branch} is not a branch")
    record = verify_record(repo, task_id)
    if record is None:
        return False, (f"task {task_id} has no verify record in this run: checks.py verify has not run "
                       f"for it since run-start")
    commit, result = record
    # The commit first: a record on another commit, passed or failed, says nothing of this one.
    if commit != tip:
        return False, (f"task {task_id}'s verify record is on another commit, {commit}, not {branch}'s "
                       f"last commit {tip}")
    if result != "passed":
        return False, f"task {task_id}'s verify record says failed, on {branch}'s last commit {tip}"
    return True, f"task {task_id}'s verify record says passed, on {branch}'s last commit {tip}"


# --- the commands a reviewer names -------------------------------------------------------------

# What makes the shell run a command otherwise than as its &&-joined parts, one after the other, so
# that its exit code is not theirs: a pipe, a ;, a bracket, a $ or backtick, a lone &, an escape, a
# second line.
NOT_SPLIT = re.compile(r"[|;()\[\]{}$`&\\\n]")
# Ends a command without changing its exit code or writing a file: >/dev/null, 2>&1 and the like.
QUIET = re.compile(r"(?:\s+(?:[12&]?>\s*/dev/null|2>&1))+$")
PLAIN_FOLDER = re.compile(r"[\w./][\w./@+ -]*")  # no ~, no -, no pattern: cd goes where the text says


def command_parts(command):
    """The (folder, command) pairs a shell command runs, for comparing it with another: split at &&,
    each cd followed, from the worktree's root, as the folder of the parts after it, QUIET's
    redirects left out. One that cannot be told apart so, by NOT_SPLIT, a quote open across an &&, a
    last cd or a cd that is not to a PLAIN_FOLDER, is one pair: the root and its whole text."""
    whole = ((".", command.strip()),)
    folder, parts, last_is_cd = ".", [], False
    for piece in command.split("&&"):
        piece = QUIET.sub("", piece.strip())
        try:
            words = shlex.split(piece)
        except ValueError:
            return whole
        if not words or NOT_SPLIT.search(piece):
            return whole
        last_is_cd = words[0] == "cd"
        if not last_is_cd:
            parts.append((folder, piece))
        elif len(words) == 2 and PLAIN_FOLDER.fullmatch(words[1]):
            folder = posixpath.normpath(posixpath.join(folder, words[1]))
        else:
            return whole
    return whole if last_is_cd else tuple(parts)


def repeated(command, commands):
    """The ones of commands that command repeats, or [] when it runs anything they do not: one with
    the same command_parts, or for each part of command one that runs that part alone. One of
    commands that has several parts stands for all of them together and for no single one, since an
    earlier part (an export, say) can change what a later one tests."""
    held = {}
    for c in commands:
        held.setdefault(command_parts(c), c)
    parts = command_parts(command)
    if parts in held:
        return [held[parts]]
    found = [held.get((part,)) for part in parts]
    return found if all(found) else []


def passed_runs(repo, task_id, tip, worktree):
    """({command: (its label, its exit code) in the record}, a line on what the record covers): the
    commands of the task's verify record, when every one of them exited 0 and the record speaks for
    what the worktree holds: it is on tip and no tracked file has changed since. One that failed, or
    has no exit code, empties it: a failed command can be written in more ways than command_parts
    can match, and its parts may each have passed alone. That costs no run in a manager's run, where
    no reviewer is dispatched after a verify that failed."""
    commit, runs = recorded_runs(repo, task_id)
    if commit is None:
        return {}, "no verify record in this run, so every command is run"
    if commit != tip:
        return {}, f"the verify record is on another commit, {commit}, so every command is run"
    if git(worktree, "status", "--porcelain", "--untracked-files=no").stdout.strip():
        return {}, "the worktree has uncommitted changes to tracked files, so every command is run"
    if any(code != 0 for _, _, code in runs):
        return {}, f"the verify record on {commit} holds a command that did not exit 0, so every command is run"
    return ({c: (label, code) for label, c, code in runs},
            f"a command the verify record on {commit} holds with exit 0 is not run again")


def check_reviewer_commands(repo, task_id, branch, worktree, commands, base=WORKING_BRANCH):
    """(code, message): run each command a reviewer named, as a shell command from the worktree, but
    for each that repeats commands of the task's verify record (passed_runs, repeated): the message
    gives those with the exit code and the commit the record holds. A command push_hook refuses is
    not run and counts as failed: the hook reads the manager's own command, which names only the
    file the commands are in. Code 0 when every command exits 0, run or recorded, 1 when one does
    not. Raises ValueError when it cannot run: no active run, no command, no task file on base, no
    such branch, or the worktree not at its last commit."""
    task_on(repo, task_id, base)
    tip = tip_in_worktree(repo, branch, worktree)
    if not commands:
        raise ValueError(f"the reviewer of task {task_id} named no command")
    # Before any command runs: one may change a tracked file, and passed_runs reads git status.
    held, note = passed_runs(repo, task_id, tip, worktree)
    lines, failed, skipped = [f"task {task_id}: the reviewer's commands for {branch}, in {worktree}", note], [], 0
    stands = {cmd: repeated(cmd, held) for cmd in commands}
    for cmd in commands:
        if stands[cmd]:
            skipped += 1
            lines.append(f"[reviewer] not run again, the verify record on {tip} stands for it: {cmd}")
            lines += [f"    recorded: {result_line(held[c][0], c, held[c][1])}" for c in stands[cmd]]
            continue
        refused, why = push_hook({"cwd": str(worktree), "tool_input": {"command": f"cd {worktree} && {cmd}"}}, base)
        if refused:
            failed.append(cmd)
            lines += [f"[reviewer] not run, the hook refuses it: {cmd}", *indented(why)]
            continue
        code, said = run_command(cmd, worktree)
        if code != 0:
            failed.append(cmd)
        lines += [result_line("reviewer", cmd, code), *indented(said, OUTPUT_TAIL if code == 0 else None)]
    counts = f"{len(commands)} command(s), {skipped} of them from the verify record"
    if failed:
        lines.append(f"reviewer-commands: FAIL, {len(failed)} of {counts}: {'; '.join(repr(c) for c in failed)}")
        return 1, "\n".join(lines)
    lines.append(f"reviewer-commands: pass, every command exits 0 ({counts})")
    return 0, "\n".join(lines)


def check_stale(repo, name, branch, base=WORKING_BRANCH):
    """(ok, message). ok when base has not changed what a result of eval <name> watches
    (tasks.watched_paths: what its trials read of its skill, and eval/<name>/) since branch left
    it; an iterate result measured on an older version parks. Raises ValueError when watched_paths
    cannot tell what to watch."""
    fork = git(repo, "merge-base", base, branch).stdout.strip()
    paths = watched_paths(repo, name, base)
    files = git(repo, "diff", "--name-only", fork, base, "--", *paths).stdout.split()
    if files:
        return False, (f"{base} changed what {name}'s trials read since {branch} left it, so its result "
                       f"was measured on an older version: {', '.join(files)}")
    return True, f"{base} has not changed {', '.join(paths)} since {branch} left it"


def tokens(repo):
    """{task id: agent tokens added in this run}, in the order the tasks were first counted."""
    out = {}
    for key, value in run_state(repo):
        if key == "tokens":
            task_id, n = value.split()
            out[int(task_id)] = out.get(int(task_id), 0) + int(n)
    return out


GIT_OPTS_WITH_ARG = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path"}
# A quoted -m / --message argument that bash runs nothing in is a commit or tag message, not
# commands: a task merge's subject holds the task's title, and a title can name git clean or git
# push. That is a single-quoted argument, or a double-quoted one with no backtick and no $( (an
# escaped \` or \$ is literal). Any other message, a heredoc's included, stays in the scanned text.
# The flag starts a word (-m, or short flags ending in m such as -am), so x-m "..." is not one.
MESSAGE_ARG = re.compile(
    r"""(?<!\S)(?:-[A-Za-z]*m|--message)(?:=|\s+)(?:"(?:[^"\\`$]|\\.|\$(?!\())*"|'[^']*')""")


def simple_commands(command):
    """The words of each simple command of the text, quotes stripped, with every message bash runs
    nothing in replaced: the text split at ; & | newlines, parentheses, backticks and $(."""
    for part in re.split(r"[;&|\n()`]+|\$\(", MESSAGE_ARG.sub("-m _", command)):
        yield [t.strip("'\"") for t in part.split()]


def git_calls(command):
    """(subcommand, the words after it) for each `git ...` the command text runs. Text only: an
    alias or a script is missed."""
    calls = []
    for toks in simple_commands(command):
        for i, t in enumerate(toks):
            if os.path.basename(t) != "git":
                continue
            j = i + 1
            while j < len(toks) and toks[j].startswith("-"):
                j += 2 if toks[j] in GIT_OPTS_WITH_ARG else 1
            if j < len(toks):
                calls.append((toks[j], toks[j + 1:]))
    return calls


def long_option(word, *full):
    """The one of full that word is, or abbreviates the way git reads long options (--del for
    --delete); else word itself."""
    name = word.split("=", 1)[0]
    return next((f for f in full if len(name) > 2 and f.startswith(name)), word)


def forced_deletions(command):
    """The branches each `git branch` of the command text deletes with force (-D, --delete with
    --force, -d with -f, also as one word like -df, and git's abbreviations of the two long
    options), or None when it deletes none with force."""
    names = None
    for sub, words in git_calls(command):
        if sub != "branch":
            continue
        flags = set()
        for w in words:
            if w.startswith("--"):
                flags.add(long_option(w, "--delete", "--force"))
            elif w.startswith("-"):
                flags.update(f"-{c}" for c in w[1:])
        if "-D" in flags or ({"-d", "--delete"} & flags and {"-f", "--force"} & flags):
            names = (names or []) + [w for w in words if not w.startswith("-")]
    return names


def not_alone(command, sub):
    """Why the command is not one `git <sub> ...` call alone, which bash runs as written in the
    repo of the hook's folder; None when it is."""
    if "$" in command or "`" in command:
        return "the command holds $ or a backtick, so bash may run or name more than its text shows."
    parts = [p.split() for p in re.split(r"[;&|\n()]+", command) if p.strip()]
    if len(parts) != 1:
        return "the command runs more than the one git call."
    if os.path.basename(parts[0][0].strip("'\"")) != "git" or parts[0][1:2] != [sub]:
        return (f"git {sub} is not the start of the command: a prefix such as GIT_DIR= or an option "
                f"before {sub} such as -C or --git-dir can point git at another repository.")
    return None


def merged_task_branches(command):
    """The task branches (task/<id>, task/<id>-<n>) each `git merge` of the command text names, or
    None when it runs no git merge."""
    names = None
    for sub, words in git_calls(command):
        if sub == "merge":
            names = (names or []) + [w for w in words if TASK_BRANCH.match(w)]
    return names


def merge_check_fails(repo, task_id, branch, base=WORKING_BRANCH):
    """The six merge-time checks of commands/manage.md for the task, in the main folder: one line
    for each that fails; empty when all pass."""
    def protected():
        fails = check_protected(repo, task_id, branch, base)
        return not fails, fails[0] if fails else ""

    checks = [("protected", protected),
              ("owner", lambda: check_owner(repo, task_id, base)),
              ("review", lambda: check_review(repo, task_id)),
              ("advice", lambda: check_advice(repo, task_id)),
              ("merge-limit", lambda: check_merge_limit(repo, base)),
              ("verify", lambda: check_verify_record(repo, task_id, branch))]
    fails = []
    for name, run in checks:
        try:
            ok, msg = run()
        except Exception as e:  # a check that cannot run has not passed: refuse, never let the merge through
            ok, msg = False, f"{type(e).__name__}: {e}"
        if not ok:
            fails.append(f"checks.py {name} fails: {' '.join(msg.split())}")
    return fails


def report_commit(command):
    """The words of the first `git commit` of the command text that names RUNS_FILE, the run
    report's commit of step 9, as paths; None when it runs none. Text only: a report committed
    without naming its file in the command is missed."""
    for sub, words in git_calls(command):
        paths = [os.path.normpath(w) for w in words]
        if sub == "commit" and RUNS_FILE in paths:
            return paths
    return None


def report_commit_fails(repo, paths, base=WORKING_BRANCH):
    """One line for each reason the run report's commit may not be made, read in the main folder
    repo during a run: report-form fails on RUNS_FILE, its fallback lines included, or the newest
    run's Needs you holds an item of the five-part form and paths, the commit's, name no saved
    ADVICE_DIR/run-<run>.md; empty when neither holds."""
    try:
        text = (Path(repo) / RUNS_FILE).read_text()
        run, items, fails = report_form(text)
        fails += fallback_faults(repo, text, run_start_commit(repo), base)[1]
    except (OSError, UnicodeDecodeError, ValueError) as e:
        return [f"checks.py report-form cannot read {RUNS_FILE} ({type(e).__name__}: {e})"]
    out = [f"checks.py report-form fails on {RUNS_FILE}: {f}" for f in fails]
    reply = f"{ADVICE_DIR}/run-{run}.md"
    if (any(item_faults(i) is not None for i in items)
            and not (reply in paths and (Path(repo) / reply).is_file())):
        out.append(f"no advisor reply of this run is in the commit: run {run}'s Needs you holds an item "
                   f"of the five-part form, so the advisor's reply (job e) is saved as {reply} and named "
                   f"in the git commit beside {RUNS_FILE}")
    return out


# The programs that spend money on the owner's account: headless Claude Code and the ant CLI. A
# word is the program a simple command runs when only VAR=value words, these wrappers, options
# and numbers come before it.
WRAPPERS = {"env", "command", "exec", "nohup", "time", "sudo", "nice", "xargs", "timeout",
            "bash", "sh", "zsh", "uv", "uvx", "npx", "run"}
TASK_WORKTREE = re.compile(r"build/worktrees/task-0*(\d+)(?:-\d+)?(?![\w-])")


def paid_calls(command):
    """'claude -p' or 'ant' for each simple command of the text that runs one of them."""
    found = []
    for toks in simple_commands(command):
        i = 0
        while i < len(toks) and (re.match(r"^\w+=", toks[i]) or os.path.basename(toks[i]) in WRAPPERS
                                 or toks[i].startswith("-") or toks[i].isdigit()):
            i += 1
        program = os.path.basename(toks[i]) if i < len(toks) else ""
        if program == "ant":
            found.append("ant")
        elif program == "claude" and any(w == "--print" or w.startswith("--print=")
                                          or re.fullmatch(r"-[A-Za-z]*p[A-Za-z]*", w) for w in toks[i + 1:]):
            found.append("claude -p")
    return found


def spend_allowed(repo, command, cwd, base=WORKING_BRANCH):
    """(ok, why): ok when the command's text or cwd names the worktree of a task whose file on base
    has claude-api in outside_needs."""
    ids = sorted({int(m.group(1)) for m in TASK_WORKTREE.finditer(f"{command}\n{cwd or ''}")})
    if not ids:
        return False, "the command and its folder name no task worktree (build/worktrees/task-<id>)"
    for task_id in ids:
        text = show(repo, base, f"{TASKS_DIR}/{task_id:03d}.json")
        if text is not None and "claude-api" in json.loads(text).get("outside_needs", []):
            return True, ""
    return False, (f"the outside_needs of task {', '.join(map(str, ids))} on {base} does not name "
                   f"claude-api")


COMMIT_HINT = (" A message that only names the refused command goes in single quotes or in a file "
               "given with -F.")


# --- the deploy builder ------------------------------------------------------------------------

BUILDER, DEPLOYER = "manager-builder", "manager-deployer"
DEPLOYER_FILE = f".claude/agents/{DEPLOYER}.md"
GUIDE = "DEPLOY.md"  # in a product's folder: its deploy guide
BLUEPRINT = "render.yaml"  # Render's description of a product's services, anywhere in the product's folder
MIGRATIONS = "/migrations/"  # a deploy runs the files of a folder of this name on the product's database
DEPLOY_STATE = "deploy"  # the key of before_deploy's verdicts in the run's state


def deployer_unseen(repo, base=WORKING_BRANCH):
    """Why this run's session cannot know the deploy builder, or None: a session reads the agent definitions
    when it starts, so the definition must have been on base at run-start (now, when no run is active). A
    new run in a session older than the definition is not caught here: there the Agent tool answers that
    it does not know the agent."""
    if git(repo, "cat-file", "-e", f"{run_start_commit(repo) or base}:{DEPLOYER_FILE}", check=False).returncode == 0:
        return None
    return (f"{DEPLOYER_FILE} was not on {base} when this run started, and a session sees a new agent "
            f"definition only when it starts after it, so a later run takes this deploy task")


def check_builder(repo, task_id, base=WORKING_BRANCH):
    """(ok, message): the agent that builds the task, from the task's fields on base. DEPLOYER for a deploy
    task, one with deploys, and then ok only when every task it depends on is Done and the session can know
    the agent; BUILDER for any other."""
    t = task_on(repo, task_id, base)
    if not t.get("deploys"):
        return True, BUILDER
    waiting = waiting_on(t, tasks_on(repo, base))
    if waiting:
        return False, (f"task {task_id} deploys {t['deploys']} and depends on task {', '.join(map(str, waiting))}, "
                       f"not Done on {base}: only reviewed and merged work goes live")
    unseen = deployer_unseen(repo, base)
    return (False, f"task {task_id}: {unseen}") if unseen else (True, DEPLOYER)


def deploy_refusals(repo, product, live, tip, base=WORKING_BRANCH):
    """(park reason, why) for each thing that putting tip live in place of live would do and only the owner
    may. Raises ValueError when product has no guide or no Blueprint at tip."""
    def paths(*args):
        return [p for p in git(repo, *args).stdout.split("\0") if p]

    guide = show(repo, tip, f"{product}/{GUIDE}")
    blueprints = [p for p in paths("ls-tree", "-r", "-z", "--name-only", tip, "--", f"{product}/")
                  if p.endswith(f"/{BLUEPRINT}")]
    if guide is None or not blueprints:
        raise ValueError(f"{product} has no {GUIDE if guide is None else BLUEPRINT} on {base}, so nothing says "
                         f"which existing service to redeploy")
    out = []
    for path in paths("diff", "--name-only", "--no-renames", "--diff-filter=A", "-z", live, tip, "--", f"{product}/"):
        if MIGRATIONS in path:
            out += [("permission", f"a migration does more than create a table, add a column or add an index: {f}")
                    for f in migration_faults(path, show(repo, tip, path))]
    entered = entered_names(guide)
    for path in blueprints:
        missing = [n for n in blueprint_names(show(repo, tip, path)) if n not in entered]
        if missing:
            out.append(("your-action", f"{path} names {', '.join(missing)}, which {product}/{GUIDE} does not "
                                       f"record as entered in Render"))
    # The push carries the whole branch, and Render applies a pushed change of a Blueprint that syncs by
    # itself, as the café's does (its DEPLOY.md, step 7); that can create something or cost money.
    origin = f"refs/remotes/origin/{base}"
    pushed = origin if git(repo, "rev-parse", "-q", "--verify", origin, check=False).returncode == 0 else live
    for path in paths("diff", "--name-only", "--no-renames", "-z", pushed, tip):
        if path.endswith(f"/{BLUEPRINT}") and path not in blueprints:
            out.append(("permission", f"the push would also carry a change to {path}, which describes the "
                                      f"services of another product"))
    return out


def before_deploy(repo, task_id, live, base=WORKING_BRANCH):
    """(ok, message) for putting base's last commit live in place of live, the full commit id Render gives.
    Records the verdict on that commit in the run's state, where push_refused reads it. Raises ValueError
    when it cannot tell: not a deploy task in progress, no active run, or base does not hold live."""
    ok, agent = check_builder(repo, task_id, base)
    if not ok or agent != DEPLOYER:
        raise ValueError(f"task {task_id} is no deploy task: it has no deploys" if ok else agent)
    t = task_on(repo, task_id, base)
    if t["status"] != "In progress":
        raise ValueError(f"task {task_id} is {t['status']} on {base}, not In progress")
    run_state(repo)
    tip = git(repo, "rev-parse", base).stdout.strip()
    if not (re.fullmatch(r"[0-9a-f]{40}", live)
            and git(repo, "merge-base", "--is-ancestor", live, tip, check=False).returncode == 0):
        raise ValueError(f"{live!r} is not the full id of a commit {base} holds, so what the deploy would "
                         f"change cannot be told")
    refusals = deploy_refusals(repo, t["deploys"], live, tip, base)
    add_state(repo, DEPLOY_STATE, f"{task_id} {tip} {'refused' if refusals else 'passed'}")
    if refusals:
        reason = "permission" if any(r == "permission" for r, _ in refusals) else "your-action"
        return False, "\n".join([f"refused: {t['deploys']} is not deployed at {tip}; park the task (reason {reason})"]
                                + [f"- {why}" for _, why in refusals])
    return True, (f"passed: {t['deploys']} may go from {live} to {tip}\n"
                  f"the push, alone in its command: git push origin {base}")


def push_refused(event, where, command, base=WORKING_BRANCH):
    """Why a git push during a run is not the deploy builder's one push, or None when it is. where is the
    folder whose repo holds the active run."""
    if event.get("agent_type") != DEPLOYER:  # Claude Code sets it in a subagent's hook input, not the agent
        return f"this call does not come from {DEPLOYER}."
    if command.strip() != f"git push origin {base}":
        return f"its push is the whole command git push origin {base}, with nothing beside it."
    tip = git(where, "rev-parse", base).stdout.strip()
    last = next((v.split() for k, v in reversed(run_state(where)) if k == DEPLOY_STATE), None)
    if last is None or last[1:] != [tip, "passed"]:
        return f"the run's last checks.py before-deploy has not passed on {base}'s last commit, {tip}; run it again."
    return None


def push_hook(event, base=WORKING_BRANCH):
    """(exit code, stderr message) for one PreToolUse event. 2 blocks the call. While a run is
    active it refuses git push unless it is the deploy builder's (push_refused), git clean, a forced
    branch deletion unless it is the manager's cleanup step (git branch -D <name> alone in its
    command, once checks.py superseded passes for it), a git merge of a task branch unless the six merge-time checks pass for the task, the run
    report's commit while report_commit_fails names a reason, and claude -p or ant unless the task
    whose worktree the command names needs claude-api."""
    command = (event.get("tool_input") or {}).get("command", "")
    calls = git_calls(command)
    subs = {sub for sub, _ in calls}
    deleting, merging, paid = forced_deletions(command), merged_task_branches(command), paid_calls(command)
    reporting = report_commit(command)
    if not {"push", "clean"} & subs and deleting is None and merging is None and not paid and reporting is None:
        return 0, ""
    for where in (event.get("cwd"), os.environ.get("CLAUDE_PROJECT_DIR")):
        m = marker_path(where) if where else None
        if m is not None:
            break
    if m is None or not m.exists():
        return 0, ""
    code, msg = 0, ""
    if "push" in subs:
        try:
            why = push_refused(event, where, command, base)
        except Exception as e:  # a check that cannot run has not passed: refuse the push
            why = f"{type(e).__name__}: {e}"
        if why:
            code, msg = 2, ("Refused: a manager run is active, and the owner pushes. "
                            "Leave the push for the owner's review and carry on with the run. The one other "
                            "push is the deploy builder's, and this is not it: " + why)
    elif "clean" in subs:
        code, msg = 2, ("Refused: a manager run is active, and git clean removes untracked files git "
                        "cannot restore. Delete only your own temporary files, by name.")
    elif deleting is not None:
        why = not_alone(command, "branch")
        if why is None:
            why = []
            for name in deleting or ["(no branch named)"]:
                try:
                    ok, said = check_superseded(where, name, base)
                except Exception as e:  # a check that cannot run has not passed: refuse the deletion
                    ok, said = False, f"{type(e).__name__}: {e}"
                if not ok:
                    why.append(said)
            why = " ".join(why) or None
        if why:
            code, msg = 2, ("Refused: a manager run is active, and a branch is deleted with force only "
                            "in the manager's cleanup step: git branch -D <name> alone in its command, "
                            "once checks.py superseded <name> passes. " + why)
    elif merging is not None:
        if "$" in command or "`" in command:
            why = ["the command holds $ or a backtick, so the hook cannot tell which branch it merges."]
        else:
            try:
                repo = main_folder(where)
                why = [f"task {int(TASK_BRANCH.match(b).group(1))} ({b}): {f}" for b in merging
                       for f in merge_check_fails(repo, int(TASK_BRANCH.match(b).group(1)), b, base)]
            except Exception as e:  # the gate could not run: refuse, never let the merge through
                why = [f"the merge checks could not run ({type(e).__name__}: {e}), so none has passed: "
                       f"park the task under failed."]
        if why:
            code, msg = 2, ("Refused: a manager run is active, and a task branch merges only when "
                            "checks.py protected, owner, review, advice and merge-limit pass for its "
                            "task and its checks.py verify record says passed on the branch's last "
                            "commit. Park the task with this output, under the reason for the check "
                            "that failed: permission for checks.py protected, your-action for "
                            "checks.py owner or merge-limit, failed for checks.py review or advice. "
                            "When only checks.py verify fails, with no record or one on another "
                            "commit, run checks.py verify once on the branch's last commit and try "
                            "the merge again; park under failed when it fails, when the record says "
                            "failed, or when the merge is refused a second time. "
                            + " ".join(why))
    elif reporting is not None:
        try:
            why = report_commit_fails(main_folder(where), reporting, base)
        except Exception as e:  # the check could not run: refuse, never let the report through unread
            why = [f"the run report's checks could not run ({type(e).__name__}: {e})"]
        if why:
            # The commit itself is refused, not a command its message names: no message hint.
            return 2, ("Refused: a manager run is active, and the run report commits only when "
                       f"checks.py report-form passes on {RUNS_FILE} and, when the newest run's Needs "
                       "you holds an item of the five-part form, the commit holds this run's advisor "
                       f"reply, {ADVICE_DIR}/run-<date>-<time>.md. Fix what this names once and commit "
                       "again; when it is refused a second time, commit nothing and give the report, "
                       "with this message, in your final message. " + " ".join(why))
    if code == 0 and paid:
        ok, why = spend_allowed(where, command, event.get("cwd"), base)
        if not ok:
            code, msg = 2, (f"Refused: a manager run is active, and {' and '.join(sorted(set(paid)))} "
                            f"spends money on the owner's account: {why}. Stop, run no paid command, "
                            f"and report it under Blocked; the manager parks the task (reason permission).")
    if code and "commit" in subs:
        msg += COMMIT_HINT
    return code, msg


def main(argv):
    base = WORKING_BRANCH
    if "--base" in argv:
        i = argv.index("--base")
        base = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    cmd = argv[0] if argv else ""
    if cmd == "push-hook":
        code, msg = push_hook(json.load(sys.stdin), base)
        if msg:
            print(msg, file=sys.stderr)
        return code
    if cmd == "protected" and len(argv) == 3:
        fails = check_protected(".", int(argv[1]), argv[2], base)
        for f in fails:
            print(f"FAIL {f}")
        print(f"protected paths: {'FAIL' if fails else 'pass'} ({len(fails)} failure(s))")
        return 1 if fails else 0
    if cmd == "merge-limit":
        try:
            ok, msg = check_merge_limit(".", base)
        except RuntimeError as e:  # cannot count: exit 2, never 1, which says the limit is reached
            print(f"FAIL {e}")
            return 2
    elif cmd == "review" and len(argv) == 2:
        ok, msg = check_review(".", int(argv[1]))
    elif cmd == "needs" and len(argv) == 2:
        ok, msg = check_needs(".", int(argv[1]), base)
    elif (cmd, len(argv)) in {("builder", 2), ("before-deploy", 3)}:
        try:
            ok, msg = (check_builder(".", int(argv[1]), base) if cmd == "builder"
                       else before_deploy(".", int(argv[1]), argv[2], base))
        except (ValueError, RuntimeError) as e:
            print(f"FAIL {e}")
            return 2
    elif cmd == "unmerged" and len(argv) >= 3:
        ok, msg = check_unmerged(".", argv[1], argv[2:], base)
    elif cmd == "comments" and len(argv) == 2:
        try:
            ok, msg = check_comments(".", argv[1], base)
        except (ValueError, RuntimeError) as e:
            print(f"FAIL {e}")
            return 2
    elif cmd == "decisions" and len(argv) in (1, 2):
        try:
            ok, msg = check_decisions(".", argv[1] if len(argv) == 2 else None, base)
        except (ValueError, RuntimeError) as e:
            print(f"FAIL {e}")
            return 2
    elif cmd == "superseded" and len(argv) == 2:
        try:
            ok, msg = check_superseded(".", argv[1], base)
        except (ValueError, RuntimeError) as e:
            print(f"FAIL {e}")
            return 2
    elif cmd in {"record-read", "read", "miss"}:
        try:
            if cmd == "record-read" and len(argv) == 3:
                ok, msg = True, record_read(".", argv[1], argv[2])
            elif cmd == "read" and len(argv) == 3:
                ok, msg = True, check_read(".", int(argv[1]), argv[2])
            elif cmd == "miss" and len(argv) == 2:
                ok, msg = True, "\n".join(check_miss(".", int(argv[1])))
                if not msg:
                    return 0
            else:
                print(__doc__)
                return 2
        except (ValueError, RuntimeError) as e:
            print(f"FAIL {e}")
            return 2
    elif cmd == "owner" and len(argv) == 2:
        ok, msg = check_owner(".", int(argv[1]), base)
    elif cmd == "advice" and len(argv) == 2:
        ok, msg = check_advice(".", int(argv[1]))
    elif cmd == "consult" and len(argv) in (3, 4):
        if argv[2] not in ALWAYS_PARK and argv[2] not in CONSULT:
            print(f"{argv[2]!r} is not a park reason; use one of {sorted(ALWAYS_PARK | CONSULT)}")
            return 2
        try:
            ok, msg = check_consult(".", int(argv[1]), argv[2], argv[3] if len(argv) == 4 else None, base)
        except (ValueError, RuntimeError) as e:  # no task file on the working branch, or no branch
            print(f"FAIL consult cannot decide: {e}")
            return 3
    elif cmd == "skills" and len(argv) == 1:
        ok, msg = True, "\n".join(agent_skills("."))
    elif cmd == "skills-in-repo" and len(argv) == 1:
        ok, msg = check_skills_in_repo(".")
    elif cmd == "drafts" and len(argv) == 2:
        ids = drafts(".", int(argv[1]))
        ok, msg = True, "\n".join(map(str, ids)) or f"no Proposed task to draft for task {argv[1]}"
    elif cmd == "report-form" and len(argv) == 2:
        try:
            ok, msg = check_report_form(argv[1], ".", base)
        except (OSError, UnicodeDecodeError, ValueError) as e:
            print(f"FAIL report-form cannot read {argv[1]}: {e}")
            return 2
        except RuntimeError as e:
            print(f"FAIL report-form cannot count the fallback states: {e}")
            return 2
    elif cmd == "fallback" and len(argv) in (1, 4):
        try:
            if len(argv) == 4:
                ok, msg = True, fallback_line(".", argv[1], argv[2], argv[3])
            else:
                start = run_start_commit(".")
                if start is None:
                    raise ValueError("no manager run is active; give <spec> <from> <to>")
                lines = [fallback_line(".", spec, start, base) for spec in changed_specs(".", start, base)]
                ok, msg = True, "\n".join(lines) or "no product spec changed since run-start"
        except (ValueError, RuntimeError) as e:
            print(f"FAIL fallback: {e}")
            return 2
    elif cmd == "glossary" and len(argv) in (1, 2):
        path = argv[1] if len(argv) == 2 else GLOSSARY
        try:
            ok, msg = check_glossary(path)
        except (OSError, UnicodeDecodeError, ValueError) as e:
            print(f"FAIL glossary cannot read {path}: {e}")
            return 2
    elif cmd == "run-start":
        ok, msg = run_start(".", base)
    elif cmd in {"main-folder", "try-merge", "new-tasks", "verify", "reviewer-commands", "stale",
                 "tokens"}:
        try:
            if cmd == "main-folder" and len(argv) == 1:
                ok, msg = check_main_folder(".", base)
            elif cmd == "new-tasks" and len(argv) == 2:
                code, msg = check_new_tasks(".", argv[1], base)
                print(msg)
                return code
            elif cmd == "verify" and len(argv) >= 4:
                code, msg = check_verify(".", int(argv[1]), argv[2], argv[3], argv[4:], base)
                print(msg)
                return code
            elif cmd == "reviewer-commands" and len(argv) == 5:
                try:
                    commands = verify_commands(Path(argv[4]).read_text())
                except OSError as e:
                    raise ValueError(f"reviewer-commands cannot read {argv[4]}: {e}") from e
                code, msg = check_reviewer_commands(".", int(argv[1]), argv[2], argv[3], commands, base)
                print(msg)
                return code
            elif cmd == "try-merge" and len(argv) >= 3:
                code, msg = check_try_merge(".", int(argv[1]), argv[2], argv[3:], base)
                print(msg)
                return code
            elif cmd == "stale" and len(argv) == 3:
                ok, msg = check_stale(".", argv[1], argv[2], base)
            elif cmd == "tokens" and len(argv) == 3:
                add_state(".", "tokens", f"{int(argv[1])} {int(argv[2])}")
                ok, msg = True, f"task {argv[1]}: {tokens('.')[int(argv[1])]} agent tokens in this run"
            elif cmd == "tokens" and len(argv) == 1:
                counts = tokens(".")
                lines = [f"task {i:03d}: {n}" for i, n in counts.items()]
                ok, msg = True, "\n".join(lines + [f"total: {sum(counts.values())}"])
            else:
                print(__doc__)
                return 2
        except (ValueError, RuntimeError) as e:
            print(f"FAIL {e}")
            return 2
    elif cmd == "run-end":
        ok, msg = run_end(".")
    else:
        print(__doc__)
        return 2
    print(msg)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
