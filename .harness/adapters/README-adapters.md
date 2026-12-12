# Adapters list (placeholder)

Adapters are thin layers between the super-harness and concrete tools or models.

## Adapter types

- **Model adapters** — Claude Code, Codex CLI, Cursor.
- **Tool adapters** — search, code, review, decision-making.
- **Channel adapters** — CLI, IDE, API, etc.

## Rules

- Adapters do not carry business logic.
- Adapters do not own contract zones.
- Adapters do not replace contracts.
- Adapters are pluggable, not hard-wired.
- Placeholder: replace with your own implementation.

## List

- `.harness/adapters/claude-code/` — Claude Code.
- `.harness/adapters/codex-cli/` — Codex CLI.
- `.harness/adapters/cursor/` — Cursor.
- `.harness/adapters/opencode/` — OpenCode (channel; AGENTS.md natively + opencode.json instructions).
- `.harness/adapters/qwen-code/` — Qwen Code (channel; QWEN.md pointer + auto-loaded AGENTS.md).
- `.harness/adapters/zcode/` — ZCode/Z.ai (channel; root AGENTS.md only, skills in .agents/skills/).
- `.harness/adapters/deepseek-harness/` — DeepSeek (model; OpenAI-compatible provider for routing.yaml tiers).
- `.harness/adapters/pi-code/` — Pi coding agent (channel; hierarchical AGENTS.md, skills in .pi/skills/ and .agents/skills/, trust model).
- `.harness/adapters/superpowers/` — Superpowers (external skill pack obra/superpowers: connect as an optional tier, mapping to playbooks; not vendored).
- `.harness/adapters/herdr/` — Herdr (optional execution runtime/agent multiplexer: agent start/prompt/wait, handoff between harnesses; not required, not wired into the core).
