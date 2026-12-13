# Task contract

A task contract defines the interface between the caller and the harness for a single task.

## Contract fields

- `id` — unique task identifier.
- `type` — task type (spec, plan, implement, verify, build, review, deploy, evals, finops).
- `input` — input specification: required fields, types, constraints.
- `output` — output specification: required fields, types, constraints.
- `acceptance_criteria` — acceptance criteria: conditions for success.
- `timeout` — maximum execution time.
- `retry_policy` — retry policy: max retries, backoff, idempotency.
- `approval_policy` — approval policy: required approvals, risky operations.
- `routing` — routing hints: complexity, model, tools, handoff targets.
- `context` — context scope: what context the task may access.
- `audit` — audit scope: what to audit (subject, tenant, tool, resource, outcome).
- `risk_level` — R0/R1/R2 (see Risk levels); drives approval depth.
- `version` + `contract_hash` — set at approval: version number and SHA-256
  of the approved contract, written into every trace of the run.
- `owners` — author, domain owner, technical reviewer, acceptor (acceptor
  must differ from the code author).

## Contract example

```yaml
id: task-001
type: implement
input:
  spec: <spec-id>
  constraints: []
output:
  code: <path>
  tests: <path>
acceptance_criteria:
  - tests pass
  - lint passes
  - compile passes
timeout: 30m
retry_policy:
  max_retries: 3
  backoff: exponential
  idempotency: true
approval_policy:
  risky_operations: []
routing:
  complexity: medium
  model: placeholder-balanced
  tools: [coder]
context:
  allowed: [instructions, history, memory, state, active_turn, ambient]
audit:
  subject: user-001
  tenant: tenant-001
  tool: coder
  resource: code-001
  outcome: success
```

## Owners and lifecycle

| Role | Responsibility |
|---|---|
| Author (human or Planner) | Contract draft |
| Domain Owner | Business invariants and acceptance criteria |
| Technical Reviewer | Scope, constraints, verifiability |
| Acceptor | Human acceptance; never the code author |

Lifecycle: Draft → Domain Review → Technical Review → Approved →
Execution → Gates → Acceptance → Done. An approved contract is immutable:
compute its SHA-256, fix version + author, write the hash into the trace.
Changed requirements = new contract version + new run with re-approval.
The Executor may never edit an approved contract.

## Risk levels (approval is delegated by level)

- **R0** — docs, tests, refactoring outside the core: automatic gates + one review.
- **R1** — service changes without ledger/calculations: gates + Domain Owner.
- **R2** — ledger core, calculations, EOD/EOM/BOD, DB schemas: gates +
  Domain Owner + architect + two independent reviews. In MVP, R2 stays
  out of autonomous mode: the agent proposes, a human implements or
  accepts line by line.

## Verifiability (replace vague wording with checks)

"Existing flow is preserved" is not an acceptance criterion. Substitute:
characterization tests + golden dataset; reconciliation (postings match
balances and turnovers); re-run does not change final balances; existing
integration tests unchanged and not disabled. Human-only confirmations
(e.g. architecture review approved) are recorded in the contract as
human acts, never presented as automated gates.

## Database migrations

- Production migrations are forbidden for agents.
- Dev migrations only in an isolated DB, always through review.
- A schema change raises the task to **R2**.
- DB unique constraints are the last line of idempotency defense —
  adding them is a separate, reviewed decision.

## Definition of Done

A task is accepted only when ALL hold: every hard gate passed; tests not
weakened; quality score ≥ calibrated threshold (evals/regression-gate);
human acceptance from someone who did not write the code; result recorded
with contract hash + harness version.

## Contract rules

- Task contract is a contract, not a suggestion.
- Do not change the contract mid-execution without a new task.
- Do not mix instructions and data in the contract.
- Audit every call against the contract.
- Holdout separate from baseline.
