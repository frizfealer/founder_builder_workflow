---
name: reviewing-code
description: Review a code change for correctness, spec compliance, and design quality, using the coding-principles skill as the criteria. Use when the user asks to review a diff, branch, pull request, or work in progress.
---

# Reviewing Code

Load the `coding-principles` skill and use its principles as review criteria.
Prefer a fresh context (a separate agent or new session) over the session that
wrote the code; a separate reviewing agent must load the principles itself.

- Report these separately; don't let a clean result on one hide another:
  1. Correctness and security: what breaks.
  2. Spec: requirements missing, partial, or implemented wrong, and behavior
     nobody asked for. If there is no spec or request to check against, say
     so rather than inferring one from the code.
  3. Design: whether the change leaves the affected code understandable and
     easy to change.
- Design red flags: unrelated changes, duplicated knowledge, rules without one
  clear owner, leaked implementation details, pass-through abstractions (ones
  that fail the deletion test), use-case-specific rules in general-purpose
  mechanisms, unnecessary coupling, behavior changes (features or bug fixes)
  without a test that fails when the behavior breaks, and changes that
  contradict nearby comments or documented invariants.
- Precedence: the repo's documented standards, then `coding-principles`, then
  reviewer preference.
- Don't repeat findings from linters, formatters, or type checkers the repo
  already runs. A problem no configured tool catches is still a finding.
- Tool checks (mutator, dryer, crapper; test strength, duplication,
  complexity): only when the user asks for one, follow
  [`tool-checks.md`](tool-checks.md).
- Report a problem as the change's only when the change introduces it or
  makes it worse. Report a problem that was there before, and that the change
  leaves as it was, as pre-existing, and don't require redesign the change
  doesn't need.
- Each finding cites its file and line (for a missing requirement, the spec
  line), the rule or principle, and a concrete scenario: what breaks, or which
  likely change becomes harder. If you can't name one, it's a preference;
  label it as such or drop it.
- Verify each finding against the code before reporting it. Report each root
  cause once, under the first section it fits. An empty review is a valid
  result.
- Report findings; don't apply fixes unless asked.
