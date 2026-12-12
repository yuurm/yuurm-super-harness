# codebase-study (templates subset)

Study an unknown
codebase overview-then-zoom-in (tour → product story → git history →
schema/API/architecture maps → domain prompts) and land the result as
project memory.

`templates/` holds the three project-memory templates:
`AGENTS.md.template` (full), `CLAUDE.md.template`, `.cursorrules.template`.
Use them when bootstrapping `AGENTS.md` in a new project (generator writes
a minimal one; replace it with the template adapted to the project facts),
and run the study as a session ritual: end-of-session note into
`.harness/state/session-handoff.md`.

## Audit protocol (same skillset over legacy code)

Studying is not only for onboarding: run the skillset as an auditor over an
existing service. Use `audit-template.md` — findings by type (layer leakage,
anemic model, primitive obsession, meaningless mutation, empty tests,
hold-technology usage) become tech-debt entries in `.harness/state/`, and
standards gaps feed back into skills/tech-radar. Optionally prove the target
shape by rewriting one bounded slice on a separate branch.

## Repo agent-ready audit (discover / act / prove)

Most agent failures are the repo's, not the model's: the repo is the
interface the agent meets cold, every session. Audit that interface in
three moves:

- **Discover** what the agent actually sees: which instruction files load
  (per harness — root AGENTS.md always; nested only where supported),
  whether docs still match code, whether one entrypoint exists
  (scripts-to-rule-them-all: `scripts/verify.sh` and friends, same locally
  and in CI). Dead links and stale docs are findings, not trivia.
- **Act** by encoding conventions where the agent will find them:
  *soft rules* in AGENTS.md/zones for judgement calls, *hard constraints*
  in linters, type checks and gates for invariants — promotion soft→hard
  is the default direction when a rule is repeatedly violated.
- **Prove** with adversarial reviews: agents check other agents'
  diffs against these rules (reviewer prompt templates), and the audit itself is
  re-run after fixes. Fix the repo once; every future run starts warm.

## Deep modules: the design target 

Codebases agents love are built from **deep modules**: large, meaningful
chunks with a small interface and much implementation hidden behind it.
The agent cannot build a mental map the way a human does — shallow modules
(interface nearly as complex as implementation) force file-by-file tracing
through import chains and multiply cognitive load. Working split this
implies: humans design interfaces and seams (where the payoff is);
agents implement inside them. Shared vocabulary matters — deep module,
interface, seam, grey box (unknown internals) — use it in plans, PRDs and
reviews so both sides mean the same thing. Audit finding "shallow module"
above maps to a deepening refactor issue (deepen behind the existing
interface; prove with an end-to-end integration test through the seam),
not to a rewrite.

## Localisation map

Keep `localisation-map.md` current per service: where entry points, use
cases, domain, persistence and adapters live. If a change cannot be
localised from the map, record structure drift as a finding.
