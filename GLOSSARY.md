# Founder-builder workflow

The words the workflow's skills share or show the owner. Each entry names the one file that
defines the word; that file is the authority, and the entry says no more than it does.
`checks.py glossary` checks every entry.

## Language

### Review labels

**blocking**:
The reviewer's label for a problem in the change that makes the review fail.
defined in: .claude/skills/manage/agents/reviewer.md

**minor**:
The reviewer's label for a problem in the change that is not blocking.
defined in: .claude/skills/manage/agents/reviewer.md

**pre-existing**:
The reviewer's label for a problem that was there before the branch and that the diff leaves as it was.
defined in: .claude/skills/manage/agents/reviewer.md

### What needs the owner

**owner-fact**:
The reason something needs the owner when only he knows the answer; he gives it.
defined in: .claude/skills/manage/SKILL.md

**permission**:
The reason something needs the owner when it wants something only he allows; he allows or refuses.
defined in: .claude/skills/manage/SKILL.md

**your-action**:
The reason something needs the owner when only he can do the next step.
defined in: .claude/skills/manage/SKILL.md

**failed**:
The reason something needs the owner when the work did not pass; he changes the task, retries or drops it.
defined in: .claude/skills/manage/SKILL.md

### Spec defects

**finding**:
A defect a reviewer reports in an agent spec, in one of three classes: Lies, Gap or Unclear.
defined in: .claude/skills/agent-spec/references/verification.md

**Lies**:
The class of finding where the spec states something the owner's answers or the inputs contradict or do not support.
defined in: .claude/skills/agent-spec/references/verification.md

**Gap**:
The class of finding where something the owner said, or a case the agent will meet, has no rule.
defined in: .claude/skills/agent-spec/references/verification.md

**Unclear**:
The class of finding where the owner could misread a line.
defined in: .claude/skills/agent-spec/references/verification.md

### The manager's terms

**task**:
One file `tasks/<id>.json` of the repo's task list.
defined in: .claude/skills/manage/SKILL.md

**working branch**:
The branch `re-create-from-scratch`, from which each task's own branch is cut.
defined in: .claude/skills/manage/SKILL.md

**protected path**:
A pattern in the manager's `protected-paths.txt`.
defined in: .claude/skills/manage/SKILL.md

**review tag**:
The tag `review/<date>` the owner sets on the working branch after each review.
defined in: .claude/skills/manage/SKILL.md

**batch**:
The tasks a manager run takes together.
defined in: .claude/skills/manage/SKILL.md
