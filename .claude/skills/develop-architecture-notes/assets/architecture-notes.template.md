# Architecture Notes

## Scope

**Capabilities covered by the vision:** <the capability each spec folder's index.md states; mark roadmap capabilities that have no rules in rules.md yet>

**Next thin tracer:** <one end-to-end slice from to-tickets, or "not selected yet" after the first pass>

**Non-goals for this tracer:**
- <explicit non-goal>

## Drivers

- **D1 — <driver>** — Source: `<Agent Spec rules.md R-xx / claims.md C-xx / Quality WHAT / constraint / ADR reference / implicit, confirmed by <who> / implicit, unconfirmed>`

## Architecture Vision

```text
<small low-resolution responsibility / interaction sketch, optional>
```

<3–7 short statements explaining the responsibilities and interactions that matter across the capabilities in scope.>

## External systems

- **<system name, exactly as its row of the Systems table in the spec's claims.md has it>** — <the responsibility that reaches it, and the tools it uses, or none when no tool does>

## Significant Decisions

### AD-1 — <short decision name>

**Decision:** We will <selected direction>.

**Why / Trade-off:** <what this buys and which drivers need it; what it gives up; what this tracer therefore cannot prove>

**Status:** Proposed | Accepted

**Revisit when:** <observable condition/evidence that would justify reopening it>

## Risks / Unknowns

- **R1 — <risk or unknown>**
  - **Why safe to defer:** <why separate tickets cannot answer this in conflicting ways (first pass), or why this tracer can be built without inventing the answer (tracer pass)>
  - **Resolve before:** <a named later tracer | the observable event that makes this blocking>
  - **Learn by:** research | prototype | tracer evidence | engineering eval | expert review | ask the user | later human decision
  - **Next evidence:** <specific next observation or source>
