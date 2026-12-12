# Plan: <feature name>

> Playbook 02. Derived from spec.md; each step names the artifact it produces
> and the acceptance criteria it covers (traceability).

- **Feature id**: feature-XXX
- **Spec**: <path>

## Steps

| # | Step | Artifact | Covers | Gate |
|---|------|----------|--------|------|
| 1 | ... | <path> | AC-1 | tests/lint |
| 2 | ... | <path> | AC-2 | eval case E-00X |

## Issue decomposition (when plan maps to a backlog)

- Tracer-bullet slices as issues, each end-to-end through all layers:
  <issue refs in dependency order>
- Blocking graph: <issue A blocks B, C; parallel-safe set: ...>
- QA issue (mandatory, last): verify the built feature against the spec's
  numbered stories and the research-note decay watch.

## Risks and mitigations

- <risk> -> <mitigation / fallback>

## Verification plan

- Unit/integration tests: <paths>
- Eval cases: <golden-set ids or "none - justify">
- Policy gates: <boundaries touched>
- Manual/human review trigger: <deploy, PII, payment, ... per routing.yaml approval_gate>
