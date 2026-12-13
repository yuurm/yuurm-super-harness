# Task contract instance: <task id>

> Fill from `.harness/contracts/task-contract.md`. Do not change mid-execution
> without a new task. Instructions and data are never mixed.

```yaml
id: task-001
type: implement        # spec | plan | implement | verify | build | review | deploy | evals | finops
risk_level: R1         # R0 docs/tests/refactor | R1 services | R2 ledger/EOD/schema (no autonomy in MVP)
version: 1
contract_hash: ""      # SHA-256 once Approved; immutable afterwards, written to trace
owners: { author: <...>, domain: <...>, technical: <...>, acceptor: <not the author> }
input:
  spec: <path-to-spec.md>
  constraints: []
output:
  code: <path>
  tests: <path>
acceptance_criteria:
  - <from spec AC-n>
timeout: 30m
retry_policy: { max_retries: 3, backoff: exponential, idempotency: true }
approval_policy:
  risky_operations: []   # write/delete/deploy/payment/PII need approval per routing.yaml
routing: { complexity: medium, tools: [coder] }
context:
  allowed: [instructions, history, memory, state, active_turn, ambient]
audit: { subject: <...>, tenant: <...>, tool: <...>, resource: <...>, outcome: pending }
```
