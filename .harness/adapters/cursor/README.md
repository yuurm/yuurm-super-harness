# Cursor adapter

Cursor adapter — a thin layer between the super-harness and Cursor (IDE).

## Entry wiring

- Modern path: `.cursor/rules/*.mdc` — the generator writes `super-harness.mdc`
  with frontmatter `alwaysApply: true` (the rule is active in every session) and pointers
  to AGENTS.md/.harness. The generator keeps the legacy `.cursorrules` as a compatible pointer.
- Cursor also reads the root AGENTS.md natively; harness rules are not duplicated in .mdc —
  .mdc only connects the sources of truth.
- Scoped rules per folder (.cursor/rules with glob patterns) — the place for project
  refinements per subsystem; the constitution remains single.

## Settings

- `.cursor/rules/` — project rules (in the repository); Cursor user rules —
  outside the repository. Priority: project rules > user rules on conflict — harness
  policies from .harness are not overridden by the user layer (verify the load order in the UI).

## Rules

- The adapter does not carry business logic, does not own zones, and does not replace contracts.
- Check: a Cursor session in the project → the agent applies the verify gates from AGENTS.md;
  the super-harness rule is visible in the list of active rules.
