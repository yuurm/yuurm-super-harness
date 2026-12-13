# Audit model

Audit every call against this model. The record is the unit of
observability: traces/spans (L07) assemble from these records, evals
measure them, FinOps prices them, compliance reads them.

## Model fields

Core event (one record per call — reference shape: `AuditEvent` in
upstream spring-ai-banking app):

- `timestamp` — when the call happened (ISO-8601).
- `subject` — who initiated the call (user, agent, system).
- `tenant` — tenant context (default if single-tenant).
- `tool` — tool used (coder, retriever, reviewer…).
- `resource` — resource accessed (code path, data, config — never secret values).
- `action` — action performed (read, write, delete, deploy…).
- `outcome` — success | failure | approval | rejection.

Extended fields (join on `id`):

- `id` — unique audit record identifier; spans carry `trace_id` linking
  parent/child calls of one task.
- `input` / `output` — summaries only (sizes, ids, verdicts), never full payloads.
- `routing` — strategy/model/tools actually used (vs requested: drift is a finding).
- `cost` — tokens, latency, cache hits.
- `caller` — caller-context snapshot reference (who/why/constraints).
- `context_composition` — what was actually in the window for this call:
  token share by layer (instructions/history/memory/state/active turn),
  retrieved chunk ids, evicted items. Context quality is measured here,
  not assumed — drift in composition explains behavior drift.
- `model_version` + `harness_version` — exact versions that produced the
  call (silent provider-side swaps are findings, not drift to absorb).
- `contract_version` + `contract_hash` — approved task contract identity;
  pass/fail is judged against this hash, never a moved target.

## Trace storage

Traces contain code and business rules — they are sensitive at the
corporate contour level (Z1 in routing.yaml): role-based access, masking
of secrets/PII, append-only retention, audit of trace reads, retention
period set by owner decision. Event format follows the OpenTelemetry
shape so stores are swappable. Full transcripts are kept only where
retention policy allows; otherwise redacted structured reports + input
packet hashes. A task cannot complete without its trace record.

## Model rules

- Audit every call; append-only; tamper-evident storage is an adapter concern.
- Do not log secrets, PII, or full input/output — summaries and ids only.
- A missing audit record for a write/deploy action fails the publish gate.
- Audit feeds four consumers: evals (behavior), FinOps (cost), policy
  (violations), compliance (evidence). One record, four readers.
- Traces are grouped by task id; spans without a task id are orphaned and
  reported by the cost report, not silently dropped.
