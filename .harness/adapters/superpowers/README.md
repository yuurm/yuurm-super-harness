# Superpowers integration adapter (external skill pack)

Superpowers (obra/superpowers, MIT) — an external skill framework for coding agents:
composable skills on top of harness instructions (Claude Code plugin, Codex, OpenCode, etc. —
installation is host-specific). This is **not part of the scaffold and is not vendored**:
the adapter describes how to connect an external pack without losing super-harness contracts.

## What it provides (methodology on top of skills)

Superpowers workflow: brainstorming → writing-plans → using-git-worktrees →
subagent-driven-development / executing-plans → test-driven-development (RED-GREEN-REFACTOR)
→ requesting-code-review → finishing-a-development-branch; plus systematic-debugging,
verification-before-completion, dispatching-parallel-agents and the meta writing-skills.
A session bootstrap hook forces the agent to check skill applicability before a task.

## Mapping onto super-harness playbooks

| Superpowers | Harness playbook/zone |
|---|---|
| brainstorming | 01 Spec (intent/spec from templates/) |
| writing-plans | 02 Plan (plan.md, traceability) |
| using-git-worktrees | execution layer (parallel sessions, isolation) |
| subagent-driven-development / executing-plans | 03 Implement + handoff-contract |
| test-driven-development | 03 Implement (RED-GREEN inside the task) |
| requesting-code-review | 06 Review (+ reviewer prompt templates) |
| verification-before-completion | 04 Verify (verify.sh gate) |
| finishing-a-development-branch | 06 Deploy + publish-gate |

## Integration rules (important)

- **Instruction priority**: user/project instructions (AGENTS.md) are always
  above skills (Superpowers' own rule). A skill conflict with a harness zone is a defect
  of the skill/adapter, fixed here, not by weakening the zone. Known collisions: the brainstorming HARD-GATE
  versus already agreed procedures — the project AGENTS.md explicitly records
  what proceeds without brainstorming.
- **Registration**: the external pack is registered in `skills/registry.yaml` as an optional tier
  with version/source; must-have harness skills (automation-review) are not replaced.
- **Evals**: changing the external pack version runs through the regression gate (golden set +
  zone skill evals); "skills are not guardrails": a weak agent will ignore a skill, the verify/policy gates
  remain the deterministic floor.
- **Installation**: per host separately (Claude Code — marketplace plugin; others — per their
  instructions); pack secrets/access — in environment secrets, not in the repository.

## Check

After installation: a "add a feature" task passes brainstorming→plan→TDD→review→finish,
while the verify.sh gate and .harness zones remain the source of rules (not the pack's skills).
