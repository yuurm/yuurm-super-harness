# Codex CLI adapter

Codex CLI adapter — a thin layer between the super-harness and Muse (OpenAI).

## Entry wiring

- Codex natively reads `AGENTS.md`: from the project root down the directory tree
  (files closest to the current folder take priority). No separate entry file is needed —
  the generator writes the project AGENTS.md, and that is the Codex entry point.
- Nested AGENTS.md files in subdirectories work as scoped rules; the harness constitution
  lives in `.harness/AGENTS.md` and is connected via the root pointer.

## Settings

- User config: `~/.codex/config.toml` (model, approval policies, sandbox) —
  outside the repository, not part of the scaffold.
- Project trust/approval decisions are fixed in the user config; in the repository there are
  only AGENTS.md and .harness — the risk policy lives in routing.yaml approval_gate
  and publish-gate.md, not in native flags (they only enforce the decision).
- Skills: Codex supports Agent Skills in common paths (`.agents/skills/`);
  canonical skills are materialized there when needed (as for zcode/pi-code).

## Rules

- The adapter does not carry business logic, does not own zones, and does not replace contracts.
- Check: `codex` in the project root → the agent names the verify commands from AGENTS.md
  and the write boundaries from publish-gate.
