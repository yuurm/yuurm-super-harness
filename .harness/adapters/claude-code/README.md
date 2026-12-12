# Claude Code adapter

Claude Code adapter — a thin layer between the super-harness and Claude Code (CLI).

## Entry wiring

- `CLAUDE.md` in the project root — a thin pointer (generator): Claude Code reads it
  natively together with nested CLAUDE.md files; rules are not duplicated, they live in AGENTS.md/.harness/.
- Claude Code hierarchy: user `~/.claude/CLAUDE.md` → project `CLAUDE.md` → nested
  ones in subdirectories. The project file must point to AGENTS.md and .harness/AGENTS.md.
- `.claude/skills/` — the generator materializes canonical skills from
  `.harness/skills/` here (progressive disclosure: the skill body is loaded on demand).

## Settings

- Project: `.claude/settings.json`; user: `~/.claude/settings.json` (not in the repository).
- By default the generator writes a verification Stop hook — the agent cannot silently
  finish a turn with red gates:

```json
{
  "hooks": {
    "Stop": [
      { "matcher": "", "hooks": [{ "type": "command", "command": "bash scripts/verify.sh" }] }
    ]
  }
}
```

The hook is a tunable default: removing/slowing it down for a project is done by editing the file in the project
(harness zones do not depend on it). Permissions/allowlist — in the same place, per project policy.
## Rules

- The adapter does not carry business logic, does not own contract zones, and does not replace contracts.
- Check: `claude` in the project root → the agent cites the DoD and verify commands from AGENTS.md;
  `/context` shows the loaded files.
