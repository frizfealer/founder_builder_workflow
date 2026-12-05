# learning/

The HTML pages in this folder are for humans: they explain how the project works so a person can learn it.

AI agents can ignore this folder when building the project. Nothing here is a spec, a rule or an input to any build, test or script. The sources of truth are the files the pages were made from, such as each skill's `SKILL.md` under `.claude/skills/`.

## Pages

Open any page in a browser. Each has a **Simple** tab (the big picture, read first) and a **Full guide** tab (the details, and the points where the skill's files are unclear or disagree).

They follow the order the skills are used in:

1. `agent-spec-skill.html`: agent-spec, which writes the agent's behavior contract (the spec).
2. `bdd-test-skill.html`: agent-spec-to-pytest-bdd, which turns the spec's scenarios into tests.
3. `architecture-notes-skill.html`: develop-architecture-notes, a first pass before to-tickets and a pass for each tracer after it.
4. `to-tickets-skill.html`: to-tickets, which cuts the build into small tasks.
5. `implementation-and-review-skills.html`: coding-principles and reviewing-code, how a task is built and reviewed.
6. `manage-skill-visual.html`: manage (`/manage`), which runs the tasks unattended. Its Full guide is also in 繁體中文.

Older single-view pages:

- `manage-verification-guide.html`: how `/manage` verifies a task (2026-12-04).
- `agent-spec-skill-guide.html`: an earlier agent-spec page (2026-12-01), replaced by `agent-spec-skill.html`.
- `merge-trend.html`: a chart of merges on `re-create-from-scratch`, Nov 5 – Dec 5 2026.
