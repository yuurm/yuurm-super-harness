# Yuurm Super Harness — Knowledge base

Yuurm Super Harness is a scaffold for enterprise agentic development. It is not a stack. It provides abstractions and placeholders. It does not ship a concrete model/vault/workflow stack. Those live in adapters, not in the contract zones.

This repo is the knowledge base for super-harness. It contains:

- `.harness/` — the brain: AGENTS.md, playbooks, contracts (business rules, models), state tracking, policies.
- `.harness/adapters/` — thin adapters for major agent tools (one brain, many interfaces).
- `scripts/verify.sh` (+ `.ps1`) — single verification entry point for editors, pre-commit and CI.
- `scripts/check-policy.sh` — hard policy gates (secrets, paths, boundaries).
- `.github/workflows/verify.yml` — CI running the same entry point.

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
- **Agent patterns**: Errand, Guardrail, Resampler, Voter, Retriever, Router — by symptoms, not by default.
- **Self-improving agents**: act → signal → search → apply; offline-first; deploy gate; only reversible artifacts online.
- **Context window narrowing**: order (remove duplication → prompt caching → compress history → on-demand retrieval → token budget + model routing).
- **Codebase study**: overview-then-zoom-in, 5W, domain reading rules, end-of-session ritual.

## Quick start

0. New project? Instantiate the scaffold: `python3 tools/harness_init.py <dest> --adapters claude-code,codex-cli,cursor,copilot`.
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

## License

MIT (root `LICENSE`; sole copyright holder Yuurm, 2026). Per-component license records and vendoring rules:
`.harness/contracts/licenses.md` (root `LICENSE` travels into
generated projects).
