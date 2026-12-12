# Qwen Code adapter

Qwen Code adapter — a thin layer between the super-harness and Qwen Code (CLI from Alibaba, a fork of Gemini CLI).

## Entry wiring (verified against Qwen Code docs)

- By default Qwen Code reads **both** files: `QWEN.md`, then `AGENTS.md`
  (chains are built by name: first all QWEN.md files from the repository root, then all AGENTS.md files;
  global ones — from `~/.qwen/`). The super-harness project `AGENTS.md` is picked up without duplication.
- The generator writes a thin `QWEN.md` — a pointer to AGENTS.md/.harness (not a copy of the rules:
  AGENTS.md is loaded anyway; duplicating text in two files is a source of desync).
  Qwen supports `@import` in markdown, but pointer text is safer (on older versions
  importing an already-loaded AGENTS.md produced a duplicate in context).
- Project settings: `.qwen/settings.json` (JSON). The `context.fileName` field **replaces**
  the list of context file names (does not append to it): `["QWEN.md", "AGENTS.md"]` is the default as an explicit list.
  Changing the list is not recommended: AGENTS.md is the common denominator of all adapters.
- Local personal instructions: `.qwen/QWEN.local.md` — in .gitignore, do not commit to the repository.

## Other

- Qwen Code skills/extensions live in `~/.qwen/skills/` (user) — canonical harness skills
  (`.harness/skills/`) are materialized there by the project adapter when needed;
  the adapter itself does not own contract zones.
- Model — Qwen via DashScope/compatible providers; keys only from the environment.

## Rules

- The adapter does not carry business logic, does not own zones, and does not replace contracts.
- Rules live in AGENTS.md and .harness/; QWEN.md remains a pointer.
- Check: launching `qwen` in the project root, the loaded context files indicator >= 2
  (QWEN.md + AGENTS.md), `/memory` shows the chain.
