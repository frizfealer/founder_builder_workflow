# Misses

A miss is a problem in what a task added or changed, found after a review of that commit passed.
Each one is a case for a later test of the manager's reviewer: the task file, the commit the
reviewer read, and what was wrong.

One file per miss, `<date>-<task id>.md` (`2026-11-21-074.md`, id zero-padded to 3; add `-2` for a
second miss of the same task on the same day). Files are append-only: a task branch adds one and
changes none (`.claude/skills/manage/protected-paths.txt`).

The manager writes one in one case a script can see: `checks.py miss <id>` prints a review reply
starting `VERDICT: PASS` and an advisor reply starting `RULING: FAILS` that read the same commit,
as `tasks/reviews/read.json` and `tasks/advice/read.json` record it. The owner, or Claude in chat,
adds every other miss.

## Form

```markdown
# Miss: task <id>, <date>

- **Task:** `tasks/<id>.json`, <title>
- **Review reply:** `tasks/reviews/<id>-<n>.md`, the reply that passed it
- **Commit:** <full commit id the reply read, from tasks/reviews/read.json>, or `not recorded`
- **What was wrong:** <one sentence>
- **Found by:** <who> (<the manager, the owner, Claude in chat>), <how>: <the reply, check or
  use that showed it, with its file when there is one, e.g. `tasks/advice/<id>-<n>.md`>
```

Name the review reply by its path, `tasks/reviews/<id>-<n>.md`, and the advisor reply that found
the miss by its path when there is one: `checks.py miss` prints no pair that one file here already
names both of, so it does not print a miss already written.
