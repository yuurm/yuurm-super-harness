# Handoff contract

A handoff contract defines the interface for transferring a task from one agent or zone to another.

## Contract fields

- `id` — unique handoff identifier.
- `from` — source agent or zone.
- `to` — target agent or zone.
- `task_id` — task identifier being handed off.
- `state` — state at handoff: what state is transferred.
- `context` — context at handoff: what context is transferred.
- `output` — output at handoff: what output is transferred.
- `next_action` — next action: what the target should do.
- `acceptance_criteria` — acceptance criteria: conditions for success.
- `timeout` — maximum execution time.
- `retry_policy` — retry policy: max retries, backoff, idempotency.
- `audit` — audit scope: what to audit (subject, tenant, tool, resource, outcome).

## Contract example

```yaml
id: handoff-001
from: agent-001
to: agent-002
task_id: task-001
state:
  - current_step: implement
  - progress: 50%
context:
  - spec
  - constraints
  - output
output:
  code: <path>
  tests: <path>
next_action: verify
acceptance_criteria:
  - tests pass
  - lint passes
  - compile passes
timeout: 30m
retry_policy:
  max_retries: 3
  backoff: exponential
  idempotency: true
audit:
  subject: user-001
  tenant: tenant-001
  tool: handoff
  resource: handoff-001
  outcome: success
```

## Contract rules

- Handoff contract is a contract, not a suggestion.
- Do not change the contract mid-handoff without a new task.
- Do not mix instructions and data in the handoff.
- Audit every handoff against the contract.
- State and context are transferred, not shared.
- Output is transferred, not shared.
