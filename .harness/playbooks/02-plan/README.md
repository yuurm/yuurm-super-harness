# Playbook 02 — Plan

Write the plan for the task.

## Steps

1. **Destination vs journey**: the spec (PRD) is the destination and does
   not change mid-flight; the plan is the journey and may be re-cut.
   Every phase prompt carries **both documents whole** — phases must not
   step on each other (duplicate work, conflicting changes).
2. **Prototype the riskiest assumption** (optional, throwaway): a
   disposable slice/prototype validates direction before plan commits;
   its findings feed the plan, its code does not ship.
3. Break down the spec into **tracer-bullet vertical slices**: each phase
   goes end-to-end through all layers (service + route + UI) with the
   thinnest data, gets feedback, then expands — never horizontal
   layer-by-layer phases (feedback arrives too late, details rot).
   Diagnostic: a plan produced instantly with no questions is suspect.
4. Define ordering and dependencies (blocking graph between slices).
5. Define routing for each step.
6. Define approval gates.
7. Define failure handling.
8. Define run report format.
9. Fresh context per phase: each phase starts a clean session briefed
   with spec + plan (run-brief template), so one phase's noise does not
   poison the next.

## Rules

- Plan is a contract, not a suggestion.
- Plan is written before implementation.
- Plan is auditable, not implicit.
- Placeholder: replace with your plan implementation.
