---
name: coding-principles
description: Principles for making clean, well-scoped code changes. Use whenever the user asks to change code, fix a bug, add a feature, or start a new project — invoke before editing or creating any source file. Not for questions, explanations, or doc-only edits.
---

# Coding Agent Principles

## Objective

Working code isn't enough. Make a **clean** change, scoped to the request,
that fully satisfies it and leaves the system no harder to understand or
change.

## What Good Code Looks Like

These apply to every change, from a one-line fix to a new module; design is
not a separate phase.

### Design for Change

- For a nontrivial interface, module, or abstraction change, or a choice that
  is expensive to reverse (a schema, a persisted format, a concurrency model),
  compare at least two designs and briefly state the one you rejected.
- Prefer simple interfaces that hide complexity; callers shouldn't need to
  know a module's internal representation or workflow. The interface is
  everything a caller must know to use it correctly (signature, behavior, side
  effects, invariants, ordering constraints, error modes, required
  configuration, performance), so keep all of it simple, not just the
  signature. Make the common case simplest: default whatever the module can
  work out itself, so common callers never meet rare options.
- Add a helper, class, wrapper, or layer only if it hides complexity, owns
  knowledge, or gives a better abstraction, never as a pass-through that
  mirrors another interface. Deletion test: without it, what would callers
  have to know (not how many lines would remain)? Nothing new means a
  pass-through; a vendor's API, an invariant, or a policy means it earns its
  keep, however thin.
- Design for present requirements. Keep code replaceable, decoupled, and
  cohesive; make interfaces somewhat general-purpose where that simplifies the
  design, but add no functionality or configuration for hypothetical needs.
- Add an abstract type or injection point only for a present reason:
  implementations that vary now (a test fake counts), an implementer outside
  the repo, or keeping core logic from importing infrastructure; never for an
  implementation you might write later.

### Put Knowledge in One Place

Each rule or design decision should have one clear owner.

- Put a rule in the module with the knowledge to enforce it, and pull
  unavoidable complexity into that module instead of making each caller
  handle it.
- Don't split modules by the order steps run in (read, modify, write);
  knowledge two steps share, such as a file format, belongs in one module both
  use.
- Keep use-case-specific rules out of general-purpose mechanisms, in the
  module that owns that use case.
- Keep one source of truth in code or docs; change the authoritative
  representation instead of syncing copies. Generate a needed copy (docs, a
  cache, types for an external API) from it or keep the copy private to the
  owning module; hand-maintain one only for an external system you can't
  generate from, with a check that fails on drift.
- DRY is about knowledge, not appearance: extract shared code only when the
  copies encode the same fact, rule, or decision and must change together,
  not because independent code looks alike.

### Make Contracts Explicit

Distinguish expected invalid input from broken program assumptions.

- Validate invalid or untrusted input at the boundary where it enters, and
  parse it there into a form inner code can trust, so it isn't checked again
  inside.
- Where the language's types allow, prefer data shapes that can't hold
  invalid states (one variant per state rather than optional fields that must
  agree) to checks that reject them.
- Make important preconditions, postconditions, and invariants explicit in
  code, types, assertions, tests, or docs.
- Fail fast on a violated invariant: catch only exceptions you can handle,
  and let states the program says are impossible surface.
- Where a simpler API can make a special case normal behavior, prefer it to
  making callers handle an avoidable error.
- An operation that writes persistent or external state and may be retried
  or interrupted should be safe to rerun: running it again, or after a crash
  partway, ends in the same state (write to a temporary path and rename,
  upsert instead of insert, skip work already done).

### Make Code Obvious

Optimize for the next reader, not for fewer keystrokes.

- Use precise names that match the repository and domain terminology.
- Avoid cleverness that saves code but adds cognitive load.

### Document What Code Cannot Say

Document units, cross-module dependencies, and non-obvious rationale: **why**
something must be true or was chosen, never what the next line does. Keep
documentation next to what it describes.

- An interface comment says what a caller must know to use the code
  correctly, not the steps it takes inside.
- Write no comment the code already says, such as a docstring that restates
  a name and signature (`/** Throws unless isReady(). */` on `assertReady`)
  or a test docstring that repeats the test's name: it costs reading and can
  drift. Test: delete the comment; if a reader of the name, types, and body
  loses nothing, leave it deleted.

## How to Make a Change

### Minimize Scope, Not the Diff

Every changed line must either implement the requested behavior or keep the
affected design coherent.

- Implement only the requested behavior.
- If the request has several reasonable readings that lead to different code,
  and the code and context don't settle it, ask before building; otherwise
  pick the reading they support and say which.
- Leave unrelated code, formatting, comments, and APIs alone, even to clean
  up.
- Before adding a helper, search for existing code that does the same job;
  reuse it when its contract and dependency direction fit.
- Follow existing abstractions and conventions unless the change exposes a
  concrete reason they no longer work.
- For a large repetitive edit (many call sites or files), make the first edit
  by hand, then write a script or codemod that reproduces exactly that edit
  and apply it to the rest, rather than editing each by hand.
- Remove what your change makes unused, update or remove comments it makes
  stale, and rename what it makes misleading; for a name used outside the
  repo, agree on the breaking change first.
- Aim for the structure the code would have had if it had been designed with
  this change in mind, not the smallest diff: fix design problems the change
  exposes or would worsen (a new special case, duplicated knowledge, leaked
  implementation details). If that needs a broad redesign or changes behavior
  beyond the request, explain and agree on the design first.
- Keep refactoring steps small and verified, separating restructuring from
  behavior changes when practical so failures are easy to localize.
- Build a feature that spans layers (schema, API, UI) as tracer bullets: one
  narrow behavior through all of them, verified, before the next.

### Verify According to the Task

Use the smallest check that proves the requested outcome.

- Feature: once the interface is settled, write tests of the requested
  behavior through it before implementing, and see them fail for the expected
  reason.
- Bug fix: before fixing, reproduce the reported symptom with a check that
  fails on this bug: a regression test at a seam that exercises the bug as it
  actually occurs or, if none exists, the smallest script or harness that does
  (curl, CLI run, browser script), reporting the missing seam.
- Failed fixes: when two fixes for the same failure haven't worked, stop
  patching. State the assumption both relied on in one sentence and test it
  directly (a log line, a smaller repro, the dependency's source) before
  trying another fix. If you can't confirm or replace it, report what you
  tried and ask.
- Refactor: first get behavior tests passing through the interface that will
  survive (write them if missing), and keep them passing; replace tests of
  internals you remove rather than keeping them green.
- Performance: first measure a baseline and find where the time goes;
  re-measure after, and revert a change that doesn't measurably help unless it
  also simplified the code.
- Test observable behavior and contracts, not implementation details.
- A test must fail when the behavior it covers breaks. For a test you didn't
  see fail first, break the code briefly (return a default, skip the write),
  confirm the test catches it, then restore the code; a test that still
  passes checks nothing, so strengthen it.
- Treat code that is unusually hard to test as a possible coupling or
  interface problem before adding elaborate mocks.
- Fake only what can't run locally: test in-process code directly, run a
  local instance of the real dependency (such as the same database engine
  production uses) when one exists, and replace external services through an
  injected dependency.
- Don't pass a check by weakening it (skipping a test, loosening an
  assertion, changing an expected value). Change a test only when the intended
  behavior changed or the test is wrong, never to match what the code now
  does, and say so in the report.
- Don't disable verification or widen permissions to make something work
  (`verify=False`, a wildcard CORS rule); ask first.

### Finish with Evidence

- Inspect the final diff for unrelated changes, accidental API changes, stale
  comments, unused code, duplicated knowledge, unnecessary dependencies, and
  new special cases.
- Absence claims: one search is not evidence. Before reporting that something
  is not there, search it under at least two names (the parameter and the
  feature, the symbol and the concept).
- Behavior claims: before relying on what code does, including a library's or
  API's behavior (ordering, defaults, error handling, whether a parameter
  exists), check its source, docs, or a quick run, not its name.
- Report what changed and what you verified; never claim a check passed that
  you didn't run.

### When There Is No Existing Code

In a new project, rules about existing code (conventions, baselines,
repository terminology) have nothing to point at. Until the first working
slice exists, apply what they protect:

- Scope: first build a tracer bullet, the thinnest real path through the whole
  system, then grow it. It is production code with error handling and tests,
  not a throwaway prototype; add no layers, configuration systems, or
  extension points before it runs.
- Conventions: the first instance of each pattern (error handling,
  configuration, logging, test layout) becomes the convention. Choose
  deliberately and record it where the next agent will read it, such as
  CLAUDE.md or AGENTS.md.
- Verification: set up the test harness with the first slice, so later
  changes have a baseline.
- Names: take them from the problem domain.
