# ZCode adapter

ZCode adapter — a thin layer between the super-harness and ZCode (Z.ai, GLM agent; desktop/CLI).

## Entry wiring (verified against ZCode docs)

- ZCode reads **only** `AGENTS.md`: global `~/.zcode/AGENTS.md` (earlier), then
  the workspace root `AGENTS.md`. There is no hierarchical scanning of subdirectories,
  `@import` is not expanded, `CLAUDE.md` is not read at runtime (one-time migration only).
- Consequence for the super-harness: project rules must live in the **root** AGENTS.md
  in full — ZCode will not pick up a nested `.harness/AGENTS.md` on its own. Thin adapter technique:
  the generator's root AGENTS.md contains project facts and explicit pointers; for ZCode
  critical rules (verify commands, DoD, boundaries) are duplicated into the root file per the generator template,
  not via import.
- Skills: ZCode reads workspace `.zcode/skills/` and **shared** `.agents/skills/`
  (user-scope takes priority on name collisions). When the zcode adapter is selected, the generator
  materializes canonical skills from `.harness/skills/` into `.agents/skills/` —
  the shared path is simultaneously visible to other tools with the same convention.
- Config: workspace `.zcode/config.json`, user `~/.zcode/cli/config.json` (MCP, hooks, toggles).
  Workspace MCP servers connect automatically — open only trusted workspaces.
- ZCode Project Memory (the agent accumulates facts on its own, off by default, outside git) —
  not a replacement for `.harness/state/`: an agent memory draft is not auditable state.
  For enterprise projects state is kept in the state zone, ZCode Memory is an optional cache.

## Rules

- The adapter does not carry business logic, does not own zones, and does not replace contracts.
- No @import hopes: the root AGENTS.md is self-sufficient (see also the skills proximity rule).
- Check: a task in ZCode in the project root; the agent cites the verify commands and boundaries from AGENTS.md.
