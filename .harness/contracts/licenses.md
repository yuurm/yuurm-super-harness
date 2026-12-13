# License registry

Every external component this scaffold touches is recorded here before
use: what it is, its license, whether anything was taken, and what
obligations follow. Unknown license = not taken, until verified.

## Registry

| Component | License | Taken? | Obligations / notes |
|---|---|---|---|
| This scaffold (contracts, playbooks, templates, scripts, own skills: gatekeeper, grill, research-cache, do-work-lite, router, automation-review) | MIT (root `LICENSE`); sole copyright holder: Yuurm (2026) | — (own content) | Copyright + license notice must accompany copies or substantial portions. Sole ownership means the license may be changed at any time without third-party consent — record any such change here with date. The MIT grant covers own content only; third-party rows below keep their own terms |
| `codebase-study` skill templates subset | **[UNVERIFIED]** — no LICENSE/NOTICE file in repo | Vendored templates subset | Provenance unrecorded in-repo; resolve before any external distribution (state/tech-debt.json TD-009) |
| Workflow skills pack (external pointers in skills/registry.yaml) | Upstream terms apply at install site | No — pointers only (`external: true`) | Adopting a body into this repo requires a registry row + attribution in the same change |
| Superpowers skill pack (adapter tier) | Upstream terms apply at install site | No — pointer only, not vendored | Same adoption rule as above |
| Terminal multiplexer runtime (herdr adapter) | AGPL / commercial [DECISION R4] | No — adapter is structural docs only, no binary or code | Legal decision before any corporate use; copyleft never enters by default |
| Fleet meta-harness orchestrator class (tool-registry row) | Apache-2.0 upstream [DOC] | No — mechanisms distilled in own words (meta-harness.md, secrets-model.md); no code, schema text, or docs copied | If a runtime is adopted (R6 pilot), pin version, keep its LICENSE/NOTICE, run conformance bench |
| Research sources (papers, vendor engineering posts, talks) | © their authors | Facts and ideas paraphrased only | No verbatim text/code copying; pointers in tool-registry.md / domain-facts.json carry the provenance |

## Rules

- **No record, no vendoring.** Copying external code, text, or assets
  into this repo requires a registry row first: component, license
  (prefer SPDX identifier), source pointer, attribution location.
- **License text travels with the copy.** Vendored material keeps its
  LICENSE/NOTICE files adjacent; stripping notices is a policy finding.
- **Copyleft gate.** AGPL/GPL-family terms are never adopted by default:
  a named legal/owner decision (decisions-open.md) precedes any use,
  mirroring R4.
- **Distillation ≠ copy.** Patterns re-expressed in own words and
  notation carry no license obligation, but must not reproduce source
  text, code, or distinctive expressive structure. When in doubt,
  record the source as a pointer and rewrite from the idea.
- **Drift review.** The registry is re-checked on the scheduled drift
  pass (playbook 04): upstream license changes, new vendored files
  without rows, TD-009-style unverified entries.
