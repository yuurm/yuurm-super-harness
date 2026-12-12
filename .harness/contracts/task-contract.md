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

## Contract rules

- Task contract is a contract, not a suggestion.
- Do not change the contract mid-execution without a new task.
- Do not mix instructions and data in the contract.
- Audit every call against the contract.
- Holdout separate from baseline.
