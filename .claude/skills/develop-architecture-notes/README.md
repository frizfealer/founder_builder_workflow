# develop-architecture-notes

The Café example in `examples/cafe/` was written from the old one-file spec, before agent-spec wrote a spec folder.

**v0.6.0**

A thin architecture skill for tracer-first development.

Its job is not to finish the architecture. It keeps one Architecture Notes file at two resolutions:

- **First pass**, before `to-tickets`: a low-resolution vision across every capability in the Agent Spec, deciding only what two tickets could otherwise decide in conflicting ways.
- **Tracer pass**, once `to-tickets` has chosen the next tracer, answering:

> **What architecture must be known now so the next thin tracer can be built without accidental significant design decisions?**

## What changed from v0.2

v0.2 mixed architecture guidance with governance, evidence tracking, approval state, implementation conformance, check state, and decision history. v0.3 deliberately removes that machinery.

v0.3 made the canonical artifact a small Markdown document with five sections:

```text
Scope
Drivers
Architecture Vision
Significant Decisions
Risks / Unknowns
```

v0.6.0 adds a sixth, External systems, after Architecture Vision. The current sections are those of [the notes template](assets/architecture-notes.template.md).

There is no YAML schema, architecture validator, readiness state machine, hypothesis ledger, check ledger, implementation-status ledger, or supersession graph.

The primary stopping rule is:

> Can the coding agent build this tracer without inventing an important boundary, owner, dependency direction, failure/data responsibility, deployment shape, or choice that would be costly to change later in code, data, or real-world effects?

If yes, stop designing and build the tracer.

## Relationship to existing skills

`develop-architecture-notes` is intentionally not another `grill-me`.

| Skill | Job |
|---|---|
| `grilling` / `grill-me` | Explore and resolve a genuine human decision tree. |
| `research` | Resolve factual unknowns from primary sources. |
| `prototype` | Answer a question that needs executable evidence. |
| `codebase-design` | Design a module/interface/seam after a boundary is already justified. |
| `wayfinder` | Map a large, foggy, multi-session decision space, used when the product goal or scope itself is unclear. |
| `to-tickets` | Select and split thin tracers. It runs between the first pass and the tracer passes, and reads the Architecture Notes only when their path is passed to it. |
| `develop-architecture-notes` | Select the architecture questions that must be resolved **before this tracer**, synthesize a low-resolution vision, and stop at sufficiency. |

The architecture skill delegates to those primitives when they exist. It does not duplicate their process.

## Agent Spec relationship

The Agent Spec remains behavioral truth. agent-spec writes it as a folder, one capability per folder:

```text
index.md      the capability
claims.md     the Systems table and the claims
rules.md      the rules and the table "What the agent does"
policy.md     the policy page
scenarios.md  the scenarios
model.py      the policy model
```

Architecture Notes are a sibling HOW artifact. A rule can create architectural pressure without uniquely determining the implementation. The notes' External systems section names the systems of the Systems table in `claims.md`, and `scripts/check_systems.py <notes file> <spec folder>` fails when the two lists differ.

The skill never edits the spec. What the design work shows to be wrong or unsettled in it goes to `spec_findings.json` beside the notes, for agent-spec's findings-file update mode; a pass with nothing to report writes an empty list.

## Example invocations

First pass, before `to-tickets`:

```text
/develop-architecture-notes

Agent Spec: docs/spec/ (the spec folder)
No tracer selected yet. Produce the first-pass Architecture Notes for every capability.
```

Then pass both paths to `to-tickets`:

```text
/to-tickets docs/architecture/architecture-notes.md docs/spec/
```

Tracer pass:

```text
/develop-architecture-notes

Agent Spec: docs/spec/ (the spec folder)
Next tracer: Create Reservation happy path through explicit authorization.

Read the relevant Agent Spec, Quality WHAT, existing architecture notes/ADRs,
and affected code. Produce or update docs/architecture/architecture-notes.md.

Resolve only architecture choices that would otherwise force the coding agent
to invent a significant design decision while building this tracer. Defer the rest.
Use research/grilling/prototype/codebase-design only when that specific blocker
needs it. Stop as soon as the tracer is safe to build.

Do not modify Agent Spec, code, tests, ADRs, or deploy anything.
```

## Updating after a tracer

Do not rewrite architecture notes just because a tracer completed. Change them only when evidence changes a driver, materially changes the vision, invalidates/creates a significant decision, or changes an important risk.

Otherwise report:

```text
No architecture change.
Ready for the next scoped decision/tracer.
```

## ADRs

Architecture Notes are the current working architectural view. Use an ADR only when a decision is durable enough that future readers need its context and trade-off history. Do not create an ADR for every note entry.

## Validation

v0.3 intentionally removes the v0.2 schema validator. A schema passing cannot establish architecture quality and was encouraging the artifact to become a governance database.

The package retains:

- a small deterministic package-integrity test;
- tests of `scripts/check_systems.py`, of the café rules `SKILL.md` quotes, and of the findings template;
- authored behavior-eval scenarios for live agent testing.

`verify.txt` lists the commands that must pass for any change to the skill.

See `VALIDATION.md`.
