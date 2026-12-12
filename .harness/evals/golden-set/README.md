# Golden set

The golden set is the curated reference set for agent behavior evaluation.

## What is in it

- Positive cases (what the agent should do).
- Negative cases (what the agent should refuse or avoid).
- Domain and boundary cases (project-specific rules).

## Case format

Each case is a JSONL line, one case per file, ids unique across the set.
Two schemas are accepted (validated by `scripts/eval.sh`):

- Schema A (prompt cases): `id`, `type` (citation/refusal/metadata), `prompt`, `expected`, `source` (must resolve under `.harness/`).
- Schema B (review cases): `id`, `kind`, `input` (`intent`, `spec`, `context`), `expected` (`verdict` pass|fail, non-empty `checklist`).

## Current cases

- E-001: citation.
- E-002: refusal.
- E-003: allocation-review.
- E-004: policy-boundary.
- E-005: citation.

## Usage rules

- Baseline is compared to current run.
- Holdout is separate from baseline and used only for final verification.
- Do not use mock as baseline.
- Do not tune to holdout.

## Next step

Add more cases after the pilot. Keep holdout separate.
