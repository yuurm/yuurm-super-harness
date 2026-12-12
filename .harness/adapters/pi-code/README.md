# Pi Code adapter

Pi Code adapter — a thin layer between the super-harness and Pi coding agent
(@mariozechner/pi-coding-agent, a minimal CLI agent, MIT).

## Entry wiring (verified against Pi docs)

- Pi natively reads `AGENTS.md` (or CLAUDE.md) hierarchically: global
  `~/.pi/agent/AGENTS.md`, then from the current folder up to parents — all found
  files are concatenated. The generator's project AGENTS.md is picked up without entry files;
  `--no-context-files` disables discovery (do not use in enterprise projects).
- In one folder the priority is: `AGENTS.override.md` > `AGENTS.md` > `CLAUDE.md`.
  An override file — only for local exceptions, not for project policy.
- Global context — `~/.pi/agent/AGENTS.md` (personal preferences);
  project rules are not moved into the global file (knowledge placement rule).

## Settings and skills

- Project: `.pi/settings.json` (loaded only after trusting the project folder);
  global: `~/.pi/agent/settings.json`. Pi's trust model is part of policy:
  an untrusted project does not execute local config/skills — the enterprise requirement is closed natively.
- Skills: Pi implements the Agent Skills specification — `.pi/skills/` (project) and shared
  `~/.agents/skills/` + `.agents/skills/` (cwd up to the repository root). With the pi-code adapter, the generator
  materializes canonical skills from `.harness/skills/` into `.agents/skills/`
  (shared path with zcode; .pi/skills is an alternative if the project wants a Pi-specific set).
- MCP: Pi has no built-in MCP (servers connect via extensions) — harness zone retrieval tools,
  when needed, are implemented by an extension in the project adapter, not in zones.

## Rules

- The adapter does not carry business logic, does not own zones, and does not replace contracts.
- Check: `pi` in the project root → the agent cites the DoD/verify commands from AGENTS.md;
  the automation-review skill is visible in the available list.
