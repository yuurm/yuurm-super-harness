# Yuurm Super Harness

Enterprise scaffold for agentic development: one command installs a
standardized harness — brain, contracts, playbooks, gates, state, evals,
adapters — into any project, so every team and every agent works by the same rules from day one.

This repository is the scaffold source. It is **not a stack**: it ships
abstractions and placeholders. Concrete LLM/tool choices live in adapters,
never in the contract zones.

## Quick start

```bash
# from this repo: instantiate into a new project
python3 tools/harness_init.py ../my-project --name my-project \
    --adapters claude-code,codex-cli,cursor,copilot

# in the new project: verify the scaffold contract (also pre-commit + CI)
bash scripts/verify.sh          # structure, JSON validity, golden-set & state schemas
bash scripts/check-policy.sh    # secrets, absolute paths, boundary violations
bash scripts/eval.sh            # golden set, verdict gates, holdout separation
bash scripts/cost-report.sh     # FinOps: real zone sizes, context hygiene
```

Generator options: `--with-research` (include vendored course notes),
`--force` (non-empty destination), `--dry-run` (print plan only).
Refuses non-empty destinations without `--force`.

## What gets installed

```
my-project/
├── AGENTS.md                 # project memory (generated): facts + DoD + commands
├── CLAUDE.md / .cursorrules / .github/muse-instructions.md   # thin adapter entries
├── .harness/                 # THE BRAIN — single source of truth
│   ├── AGENTS.md             # constitution
│   ├── playbooks/01-spec..08-finops/     # Spec, Plan, Implement, Verify, Build, Review, Deploy, Evals, FinOps
│   ├── templates/            # intent → spec → plan → task → review artifacts
│   ├── contracts/            # contracts: task/handoff/output, routing.yaml, secrets,
│   │                         # publish gate, audit, caller context, memory, retrieval,
│   │                         # execution layer (map of the case, not stack)
│   ├── state/                # feature_list.json + session-handoff.md (resume between sessions)
│   ├── evals/                # golden set (E-001..E-005), verdict gates, holdout, regression gate
│   ├── policies/  hooks/     # policy gates + deterministic hook types
│   └── adapters/             # per-tool stubs (format only, no business logic)
├── adapters/                 # concrete tools/models go HERE
├── hooks/commit-msg          # real commit-format gate
├── scripts/                  # verify / check-policy / eval / cost-report (+ harness_checks.py core)
├── .github/workflows/verify.yml
└── .gitlab-ci.yml
```

## Architecture (Super Harness planes)

- **Access** — one brain (`AGENTS.md` + `.harness/`), many thin adapter entries.
- **Gateway** — deterministic gates: hooks + `scripts/check-policy.sh` block
  secrets, boundary violations and policy bypass before code lands.
- **Operations** — audit model (subject/tenant/tool/resource/outcome on every
  call), run reports, evals, FinOps cost reports.

Layers inside the brain: execution layer (AgentRunner contract), evals
(verdict gates refusal → citation → metadata → score; holdout separate from
baseline), hooks (deterministic, never overridden), knowledge contracts,
playbooks, context engineering, agent patterns by symptom
(Errand/Guardrail/Resampler/Voter/Retriever/Router), self-improvement loop
offline-first. See `.harness/AGENTS.md`.

## Source

Internal course-note topics covered (harness, skills/CLAUDE.md,
subagents/intent, MCP, spec-driven development, evals/plan-verifier/CI,
multi-agent/observability/memory, plugins/cost/team rollout, plus the
best-practices AI-SDLC roadmap; source copies are not kept in this repo
(they live in the course-notes repo; `--with-research` copies them when a
local `research/` folder is present).
Industry references (large-bank harness programs; Super Harness vs PAHA)
are context for abstractions, not copied stacks.

## Skills and examples

- `.harness/skills/` — skill zone (automation-review with evals, codebase-study
  templates); the generator materializes skills into `.claude/skills/` for
  Claude Code. `scripts/eval.sh` validates skill eval cases.
- Upstream examples (no vendored copies; the former `examples/` folder was
  removed as duplication): Java reference implementations,
  Spring AI banking app, prove-it dr-gate harness, Ralph loop scripts,
  minimal harness.

## Adoption

Phased, no big-bang: verification → contracts → evals → gates →
adapters/execution → playbooks/FinOps → pilot & replicate (see AGENTS.md status).
One pilot project first; replicate abstractions per project, adapters stay
per project.

## Non-goals

- No concrete stack (models, vaults, orchestrators) in contract zones.
- No generated code replacing contracts — zones are contracts.
- No fake-green checks: gates fail loudly (missing python, violations).
- No mock baseline; holdout stays separate from the golden set.

License: MIT (see `LICENSE`; sole copyright holder Yuurm, 2026). Third-party component terms are recorded in `.harness/contracts/licenses.md`.
