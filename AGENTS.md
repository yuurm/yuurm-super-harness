# Yuurm Super Harness

Yuurm Super Harness is a scaffold for enterprise agentic development. It is not a stack. It provides abstractions and placeholders. It does not ship a concrete model/vault/workflow stack. Those live in adapters, not in the contract zones.

This repo is the knowledge base for super-harness. It contains:

- `.harness/` — the brain: AGENTS.md, playbooks, contracts (business rules, models), state tracking, policies.
- `.harness/adapters/` — thin adapters for major agent tools (one brain, many interfaces).
- `scripts/verify.sh` (+ `.ps1`) — single verification entry point for editors, pre-commit and CI.
- `scripts/check-policy.sh` — hard policy gates (secrets, paths, boundaries).
- `.github/workflows/verify.yml` + `.gitlab-ci.yml` — CI running the same entry points (two provider mirrors).

## Architecture

Super harness has these layers:

- **Execution layer**: AgentRunner interface, invocation rules, run report, idempotency, state model, failure/retry.
- **Evals**: golden set + regression gate + holdout + verdict gates (refusal → citation → metadata → score).
- **Hooks**: deterministic layer (pre-tool-use, post-tool-use, session-start, stop) — do not override.
- **Contracts**: routing.yaml, task_contract, handoff_contract, output contract, secrets model, publish gate, audit model, caller context, memory layers, retrieval pipeline.
- **Playbooks**: 01 Spec, 02 Plan, 03 Implement, 04 Verify, 05 Build, 05 Review, 06 Deploy, 07 Evals, 08 FinOps.
- **Decisions & maps**: decision records with triggers, good-enough + evolvability review; C4-style case maps where useful.
- **FinOps**: routing by complexity, context hygiene, compression, parallelism, token budget, measure before optimize.
- **Context engineering**: selection/writing/compression/isolation; failure taxonomy; isolation sources.
- **Agent patterns**: Errand, Guardrail, Resampler, Voter, Retriever, Router, Decompose-Process-Recompose — by symptoms, not by default. Code agency vs model agency oscillation frames the choice.
- **Self-improving agents**: act → signal → search → apply; offline-first; deploy gate; only reversible artifacts online.
- **Context window narrowing**: order (remove duplication → prompt caching → compress history → on-demand retrieval → token budget + model routing).
- **Codebase study**: overview-then-zoom-in, 5W, domain reading rules, end-of-session ritual.

## Quick start

1. Read `.harness/AGENTS.md` and root `AGENTS.md` for constitution, commands, DoD, zones, hooks, evals, finops, execution layer, skills.
2. Pick the playbook for the current SDD cycle step.
3. Use the contract zones as contracts, not as code.
4. Run `bash scripts/verify.sh` and `bash scripts/eval.sh`.
5. If checks fail, stop.

## Verification

The scaffold ships a verification entry point. It is the same command in editors, pre-commit and CI.

```bash
./scripts/verify.sh
```

## Policy gates

`scripts/check-policy.sh` enforces hard gates before code enters the repo.

- No secrets in files.
- No path or boundary violations.
- No policy bypass in hooks or scripts.

Run it separate from verify. It checks policy, not build.

## Sources

Best-practices and roadmap: `<AI_DEV_SDD_PATH>/notes/best-practices/00-roadmap-overview.md`.

## Adapters

Adapters are thin layers. They translate between the harness and a concrete tool or model.

- They do not carry business logic.
- They do not own the contract zones.
- They do not replace contracts.

If a tool or model is useful, put it in an adapter, not in the contract zones.

## Contracts

- Task contract + execution layer + evals are contracts.
- Audit: every call attached to subject/tenant/tool/resource/outcome.
- Do not mix instructions and data (provenance, isolation).
- Holdout separate from baseline. Do not use mock as baseline.
- Decision record + trigger for each significant decision.
- C4 at context/container/component — map of the case, not stack.
- Claim status labels: **[DOC]** verified by sources, **[POC]** verified by running here, **[UNVERIFIED]** unchecked, **[ARCH]** recommendation, **[DECISION]** needs owner. Unlabeled factual claims are opinions.

## Language note

Super-harness docs are in English. Some knowledge files are in Russian. That is intentional.

## Ecosystem context

This scaffold is informed by enterprise agentic patterns and industry research.

- Russian corporate practice: large-bank harness programs (six-plane platform model close to this scaffold's; Direct/Queued execution modes; AGENTS.md + SKILL.md as SDD and context management; agent factories producing software under contracts).
- Global practice: Super Harness six-plane model vs Portable Agent Harness Architecture (PAHA); multi-agent orchestration patterns (sequential, routing, fan-out/fan-in, dynamic decomposition, verify-and-fix loop); evals from golden sets to live traffic with metrics; SDD as executable spec/contract; Agentic Software Factory conveyor.

These references are sources for abstractions and trends, not for copying a stack into this scaffold.

## Non-goals

- Do not use concrete stacks (specific models, vaults, workflow engines, spec formats). Use abstractions and placeholders.
- Do not replace zones with generated code. Generated code is implementation detail. Zones are contracts.
- Do not big-bang. One small task at a time.
- Do not skip failing checks.

## Next

- Review `.harness/AGENTS.md` and root `AGENTS.md`.
- Review `.harness/contracts/routing.yaml`, `task_contract.md`, `execution/README.md`, `secrets-model.md`, `publish-gate.md`, `audit-model.md`, `caller-context.md`, `memory-layers.md`, `retrieval-pipeline.md`.
- Review `.harness/playbooks/01-spec–08-finops`.
- Review `hooks/` (git gates) and adapter hook registrations.
- Review scripts: `verify.sh/.ps1`, `check-policy.sh`, `eval.sh`, `cost-report.sh`.
- Review adapters for format, not logic.
- Review CI `.github/workflows/verify.yml`.

## Current status

This scaffold is an intermediate state. It is built on abstractions and placeholders, not on a concrete stack.

Implemented (current part):

- Contracts: task_contract, handoff_contract, output-contract, secrets-model, publish-gate, audit-model, caller-context, memory-layers, retrieval-pipeline.
- Contract zones: routing.yaml (placeholder, no concrete models), execution/README.md (AgentRunner contract placeholder), c4/README.md (map-of-case placeholder).
- Evals: golden-set (E-001 citation, E-002 refusal, E-003 allocation-review, E-004 policy-boundary, E-005 citation; one case per file, English, ids unique), regression-gate/README.md (holdout dir optional, id-overlap checked). Validated by scripts/eval.sh.
- Hooks: `hooks/` wired git gates — pre-commit (policy), commit-msg (format), pre-push (verify+policy+eval) — installed via `bash scripts/install-hooks.sh` (core.hooksPath=hooks); lifecycle hook types are adapter-level registrations; this repo has them installed and they fire on its own commits.
- Scripts: verify.sh/.ps1, check-policy.sh, eval.sh, cost-report.sh — real gates backed by scripts/harness_checks.py (stdlib only): structure manifest, JSON/JSONL validity, golden-set schemas, state schema, secrets/absolute-path scan, zone-size cost report. No fake-pass placeholders.
- Generator: tools/harness_init.py instantiates the scaffold into a project in one command (thin adapter entries CLAUDE.md/.cursorrules/muse-instructions.md/AGENTS.md; vendored research excluded by default); tools/test_harness_init.py smoke-tests that a generated project passes its own gates.
- Adapters: `.harness/adapters/` — claude-code (CLAUDE.md + .claude/skills + generated .claude/settings.json Stop-hook verify), codex-cli (AGENTS.md native), cursor (.cursor/rules/*.mdc + legacy .cursorrules), opencode (opencode.json instructions wiring, live-verified with opencode 1.19.3: debug config + headless run reads generated AGENTS.md), qwen-code (QWEN.md pointer; Qwen auto-loads AGENTS.md), zcode (root AGENTS.md only; skills to shared .agents/skills/), pi-code (hierarchical AGENTS.md, .pi trust/settings, shared .agents/skills/), deepseek-harness (model adapter, OpenAI-compatible provider for routing tiers), superpowers (external obra/superpowers skill pack as optional registry tier, mapped to playbooks, not vendored). Generator supports all channel adapters; tools/test_harness_init.py covers the wiring (6 tests).
- Meta-harness thematic core (contracts/meta-harness.md): the two senses disambiguated (fleet orchestration above many harnesses vs outer-loop evolution of one harness); layer model contracts → fleet meta-harness → harnesses → shared workspace; sessions/policies/skills at the meta layer with one-line harness/model swaps and stateful pre-action policies; guides/sensors classified by timing × mechanism with left/pipeline/continuous placement; evolution observability pillars (component/experience/decision) with falsifiable edit predictions and regression-blindness guard; harness-aware evaluation (model+harness+environment+evaluator quadruple, harness version in every trace); harnessability/legibility inventory. Supporting science distilled alongside: context rot/attention budget and compaction-vs-reset discipline (memory-layers), compiled synthesis layer as map-not-answer with measured precise-fact limits (retrieval-pipeline), initializer/session-start ritual/clean-state ending (execution), sprint-contract negotiation and evaluator-skepticism tuning (regression-gate), sensor timing tiers + documentation gardening + golden-principle garbage collection (playbook 04).\n- Verified-facts domain wiki + research backlog: contracts/domain-wiki.md defines internal-wiki formation from a status-labelled fact registry (contracts/domain-facts.json: [DOC]/[POC] require source+verified_at, [UNVERIFIED] requires a decay trigger, supersede-don't-rewrite, scheduled lint; wiki as map over immutable raw sources); state/tech-debt.json is the schema-validated tech-debt/future-research backlog (mandatory research question + revisit trigger; seeded TD-001..007 from current meta-harness/context findings, cross-linked to decisions-open R-ids and fact ids).\n- Navigation layer (contracts/navigation.md): navigator (short entry maps + per-service localisation maps) → index (machine registries incl. contracts/navigation.json, gate-validated: unique ids, live pointers) → codegraph (adapter AST index, [POC]-gated via conformance bench, tracked as TD-008); escalation by question shape, point-never-copy and map-not-manual bound, freshness stamps on maps.\n- License registry (contracts/licenses.md + root LICENSE, propagated to generated projects): per-component records with taken/not-taken status (own content MIT, sole holder Yuurm 2026; codebase-study templates [UNVERIFIED] provenance tracked as TD-009; external skill packs and meta-harness class pointer/distilled-only; multiplexer AGPL DECISION R4), rules no-record-no-vendoring / license-text-travels / copyleft legal gate / distillation-not-copy.\n- Scheme 2.0 alignment: claim status labels ([DOC]/[POC]/[UNVERIFIED]/[ARCH]/[DECISION]) in both constitutions; trust zones Z0–Z3 + data classes fail-closed in routing.yaml; tool registry and open-decisions registry (R1–R17) under contracts/; task-contract owners/lifecycle/risk levels/DB-migration rules/five-condition Done; eval gates-then-score with pass^k, hold-out isolation, anti-reward-hacking, two improvement loops, canary harness releases, value metrics + stop rule; domain invariant map template; trace completeness (model/harness versions, contract hash); task lifecycle states and harness-failure protections in execution layer.
- State: `.harness/state/` (feature_list.json schema-validated, session-handoff.md).
- Templates: `.harness/templates/` (intent, spec, plan, task, review) for the SDD artifact cycle; `*-reviewer.md` specialized reviewer prompts (index: `templates/reviewer-prompts.md`).
- Skills: `.harness/skills/` zone — authored core procedures tracked (gatekeeper must-have, grill, research-cache, do-work-lite, router; one eval case each), codebase-study docs; license records in contracts/licenses.md (automation-review is own work; codebase-study provenance open as TD-009). Generator materializes skills into `.claude/skills/`, `.agents/skills/` (zcode/pi-code) and `.opencode/skills/`; `scripts/eval.sh` validates skill eval cases.
- Contract zones: business-rules (rule records + traceability), retrieval-pipeline (on-demand fetch, context cost, citation check), memory-layers (per-layer token budgets), audit-model (core event + trace fields), publish-gate (secret hard-fail, plan check), caller-context (subject/authorities/tenant), routing.yaml intent map. Sources kept abstract.
- Examples: the `examples/` folder was removed entirely (deduplicated) — upstream references by name only: Java lesson implementations 01/04/05/06/08 (Maven-verified here before dedup), Spring AI banking app, prove-it dr-gate harness (MIT upstream), Ralph scripts. Zone→class mappings live in the respective zones; concrete stacks stay upstream, never in zones.
- Books: Decompose-Process-Recompose pattern (isomorphic decomposition, fragmentation concealment, DPR variants) and code/model agency; retrieval eval-first scope contract (10-20 stakeholder Q-A before code, eval per new search type) + communication expectations/feedback-to-eval loop; deepseek adapter adaptation ladder (ICL rung first, held-out + variability, re-baseline cadence) and drift/versioning/rollback discipline; evals frame-before-measure scoping; caller-context authorization-chain answerability with expiring attenuated delegation. Triaged but not taken: domain books (drug discovery, fraud ML, DOP Java), Aspire/distributed and Coder Cafe general CS (stack/off-topic), Lean/codebase/decision books largely reinforce existing zones (deep modules, good-enough ADR).
- Conferences (slide decks triaged via extraction, media/zips not transcribed): FinOps context economics (stable prefix=cache, cost-per-passed-gate vs sticker price, effective input cost, provider-feature buy-vs-build); execution Amdahl bound + single-writer rule, progress-to-goal checkpoints, anti-circumvention hard-fail (disabling tests), fixation escape; run-brief Definition of Ready; bounded self-review loop (separate reviewer, commit-per-remark, max 3 rounds); localisation-map commit stamp; spec examples-over-abstractions + sync-back step; deepseek adapter bundle-not-model pinning + local tier criteria. Root PDF (Staff-interview book) and sysanalyst course zip judged off-topic, skipped.
- Workflow skills: skills zone imports prototype/write-a-prd/kanban/improve-codebase-architecture/write-a-skill (optional skillset, external bodies not vendored, evals pending adoption) with grill/research/do-work collapsed into authored grill/research-cache/do-work-lite; playbooks grill-first spec + cached research artifact + tracer-bullet multi-phase plans; templates research-note, spec module-awareness checkpoint, plan issues decomposition; execution HITL/AFK Ralph loop (git-log memory, completion marker, sandbox mandate for AFK); codebase-study deep-modules target. Ralph scripts upstream (not copied), claude statusline example in adapter.
- Minimal-harness workshop: execution session durability + deny-over-mode + fleet; retrieval signature-derived tool schemas; caller-context symlink-resolved boundaries; memory explicit eviction; skills one-line-description routing; regression harness-ablation protocol + skill-evolution improvement criterion; provider-doorway principle (deepseek adapter, routing tiers). Upstream code itself is NOT vendored (no upstream LICENSE) — referenced by name only.
- Herdr (optional execution runtime adapter, `.harness/adapters/herdr/`): agent-aware multiplexer for parallel sessions and cross-harness delegation; not in the core. Cross-harness handoff standardized: triggers + transports (file/herdr/headless) + safety in execution layer, packet template (`templates/handoff-packet.md`, state/handoffs/), reroute reason codes in routing.yaml (limit_exceeded/capability_gap/cost_tier/blocked/user_redirect). Binary not present on this machine — wiring is structural/docs-verified, unlike opencode's live check.
- Gate harness: publish-gate done-is-exit-code + receipt binding (forged/replayed/stale refused) + attack-the-gate/wrong-result drills; templates/run-brief.md (cold-start) and run-card.md (evidence-linked, blind spot, release owner); execution operate-under-uncertainty records, control/working containment probes, composition of verified runs; regression compound loop; codebase-study repo agent-ready audit.
- Playbooks: 01–08 in .harness/playbooks/ (English canonical; 08-finops rules merged into playbook 08).

Not implemented (charter for the next phases):

- Concrete execution layer (real AgentRunner/runner adapter).
- Concrete routing rules and model/tool choices (stay in adapters until chosen).
- Holdout content and baseline (after pilot).
- Deterministic policy-as-code implementation (hooks/hooks-config → concrete hooks).
- Golden set beyond current 4 cases.

## License

MIT (root `LICENSE`; sole copyright holder Yuurm, 2026). Per-component records: `.harness/contracts/licenses.md`.
