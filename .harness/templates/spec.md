# Spec: <feature name>

> Contract, not a suggestion (task-contract.md). Written before the plan.
> Every acceptance criterion must be testable; verify refutes, never assumes.

- **Feature id**: feature-XXX (matches `.harness/state/feature_list.json`)
- **Intent**: <link to intent.md or problem statement>
- **Scope**: <in scope>
- **Out of scope**: <explicit>

## Behavior

<Externally observable behavior. Inputs, outputs, edge cases, failure modes.>

## Module awareness checkpoint (before acceptance criteria freeze)

- Major modules this touches, sketched: <...>
- Deep-module opportunities (hide more behind a simpler interface): <...>
- Seams where a wrapper/SDK+handler split isolates change: <...>
- Checkpoint with requester: <date/person or "not needed — why">

## Acceptance criteria

Examples over abstractions (Podlodka SDD practice): every criterion carries
at least one concrete example (real-shaped input/output data), not only an
abstract rule — examples are what reviewers and agents can verify against.

- [ ] AC-1: <given/when/then + concrete example data, verifiable by test or eval case id>
- [ ] AC-2: ...

## Constraints from zones

- Routing hints (complexity, tools): <...>
- Context allowed (instructions / data isolation): <...>
- Audit scope (subject, tenant, tool, resource, outcome): <...>
- Policy boundaries (paths it may touch, risky operations): <...>

## Open questions

- <decision needed + owner + decision-record link once decided>
