# Publish gate

Validation gate before deploying or publishing an artifact. A gate, not a
suggestion: no step is skipped, no deployment without passing, every
deployment audited against the gate. Criteria: secret-gate and plan-verifier checks, plus the golden-set
verdict gates.

## Gate steps

1. **Verify** — `scripts/verify.sh`: structural contract, schemas, mirror
   sync; project lint/compile/tests/static analysis on top.
2. **Plan check** — where a plan artifact exists (templates/plan.md), it is
   verified before execution artifacts publish: every planned step maps to
   an output, every acceptance criterion to a check (traceability).
3. **Evals** — `scripts/eval.sh`: golden set vs new run, verdict gates in
   order refusal → citation → metadata → score, regression gate vs
   baseline, holdout untouched by tuning.
4. **Policy** — `scripts/check-policy.sh`: secrets scan, absolute local
   paths, boundary violations, risky operations without approval.
5. **Secret gate (hard fail)** — any credential-shaped string in the diff
   (keys, tokens, private-key blocks) blocks publish regardless of other
   checks; rotation is a human task, never an agent fix-up commit.
6. **Approval** — risky operations (write outside scope, delete, deploy,
   payment, PII) per `routing.yaml` approval_gate: explicit human approval
   recorded in the audit trail. Reference pattern (two-phase, from
   upstream spring-ai-banking app `BillPaymentService`): *prepare* validates
   and authorizes, then mints a short-lived confirmation token bound to the
   caller subject and the exact operation parameters; *confirm* re-checks
   authorization, consumes the token once, executes, and audits. An agent
   may prepare; only the authorized caller confirms.
7. **FinOps** — cost report reviewed: token/latency/cache within budget,
   or an accepted variance recorded.
8. **Audit** — complete record (subject, tenant, tool, resource, outcome)
   attached to the deployment; missing record = failed gate.

## Done is an exit code, not an opinion

Every harness run ends when the model stops calling tools. Nothing at that
boundary checks the work by default — "done" is a property of the model's
output, not of the result. The gate exists to move that decision:

- **The exit code is the Definition of Done.** The model's opinion never
  touches the exit condition. The smallest form is a shell loop outside the
  agent: `until ./check.sh; do <agent> "fix the first failure"; done` —
  the check script, not the agent, decides completion.
- **Evidence hierarchy**: deterministic check output > LLM judge opinion.
  `/goal`-style judges are a starting point (opinion); promote any criterion
  that can be checked deterministically to a real check. A judge verdict is
  never the sole gate evidence.
- **When to skip the gate**: read-only or trivially reversible tasks with
  no state change (exploration, summaries) may skip steps 1–5 — the skip
  decision and its reason are recorded in the run report, not assumed.

## Receipt binding (the gate signs, the worker cannot)

Completion is recorded by a host-owned gate, not declared by the worker:

- The gate **reruns the agreed checks itself** and signs a receipt bound to
  (run id, contract/spec hash, checked code state, timestamp). The worker's
  "done" is an opinion; only the receipt records completion.
- Receipts are **refused when forged, replayed, or stale** (contract changed
  since signing, code changed since signing, receipt from another run).
- A receipt proves the checks *ran* — not that they were *adequate*. Every
  gate pass therefore carries a blind-spot statement: what this evidence
  still does not prove (see templates/run-card.md). Naming the blind spot
  is part of passing, not an admission of failure.

## Gate rules

- Holdout stays separate from baseline; a gate tuned to holdout is void.
- A failed gate produces findings mapped to spec acceptance criteria —
  fix the work, never weaken the gate in the same change.
- Dev deploy may auto-pass steps 1–5; prod publish always requires 6+8.
