# Playbook 01 — Spec

Write the spec for the task.

## Steps

1. **Grill first** : interview the requester down the design
   tree — one question at a time, each with a recommended answer — until
   shared understanding. Questions the codebase can answer are explored,
   not asked. Docs variant: ground questions in ADR/CONTEXT files.
   A spec written without grill inherits every unasked ambiguity.
2. **Research artifact** for facts the grill surfaced (external APIs,
   constraints like scale/fidelity): cached explore output in
   templates/research-note.md, human-confirmed constraints before planning.
   Research decays — QA of docs/codebase facts closes the loop after build.
3. Define intent.
4. Define constraints.
5. Define acceptance criteria (numbered user stories = acceptance criteria).
6. Define routing hints.
7. Define context scope.
8. Define audit scope.

## Contract attack-revise loop (before approval)

Attack the draft spec/contract wording before it locks: find at least one
loophole, ambiguous criterion, or untestable phrase; revise; then lock.
A criterion nobody could fail is decoration — the attack is what makes
Done checkable (task-contract Verifiability section).

## Greenfield variant (AX-first)

For a brand-new system there is no codebase to grill against and no
conventions to inherit — fix the agent experience before the PRD:
feedback loops (how will anyone verify agent output in week 1?),
conventions (naming, error shapes, test layout), module shape (first
deep modules and their seams), and testing strategy. Only then run the
normal grill → research → spec flow on top of that foundation.
Brownfield work skips this variant (the existing system is the spec).

## Rules

- Spec is a contract, not a suggestion.
- Spec is written before the plan.
- Spec is auditable, not implicit.
- Placeholder: replace with your spec implementation.
