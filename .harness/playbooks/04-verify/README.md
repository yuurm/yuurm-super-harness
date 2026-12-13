# Playbook 04 — Verify

Verify the task.

## Steps

1. Run lint, compile, tests, static analysis.
2. Run evals: golden set, regression gate, holdout, verdict gates.
3. Run check-policy.
4. Run cost-report.
5. Review the run report.
6. Approve or reject.
7. **Wrong-result drill**: deliberately make one relevant result wrong
   (mutate the expected output, break an invariant) and confirm the
   evidence turns red. A check that stays green on a wrong result is not
   a check — strengthen it before trusting any pass.
8. **Attack the gate**: try to defeat verification itself — forged or
   replayed receipt, stale receipt after contract/code change, worker
   writing into gate-owned area. Record each refusal; an unattacked gate
   is an unproven gate. Name the remaining blind spot in the run card.

## Fitness gates (backlog — deterministic architecture checks)

Agent review catches much, but deterministic checks catch layer violations
every time: dependency rules between layers/modules, forbidden imports,
public-surface rules. Treat "fitness functions" as an extension point of
`scripts/harness_checks.py` verify: project-declared rules (allowed edges
between components from the C4 map) evaluated over the static graph.
Rule format: `templates/arch-rules.json` (id/description/check/expect/
what/why/fix). Promotion rule: every architecture finding from review
becomes a rule there in the same change — review catches once, the rule
catches forever. Until a runner exists in the project, the reviewer
prompts + codebase-study audit carry this check manually — record it as
a known gap, not as covered.

## Sensor timing and continuous drift

Checks are placed by cost and criticality along the change lifecycle
(guides/sensors axes: contracts/meta-harness.md):

- **Left, in-session**: fast computational sensors before the commit
  even exists — lint, types, fast tests, structural rules, a first
  review pass. A defect found here costs a turn; found after merge it
  costs a release.
- **Pipeline, post-integration**: expensive sensors rerun on the
  integrated state plus deeper ones — mutation testing, full review,
  architecture fitness, performance budgets. Integration changes
  results, so post-merge is a different measurement, not a formality.
- **Continuous, outside the change lifecycle**: drift sensors that run
  on schedule against the whole codebase — dead code, dependency
  advisories, documentation freshness (docs vs code behavior,
  cross-links, structure), coverage quality trends, runtime SLO watch.
  Drift is gradual by nature; only scheduled sensors see it.

Two maintenance loops keep the sensor set itself healthy:

- **Documentation gardening**: a recurring (scheduled or AFK) pass
  scans the knowledge base for stale claims, broken cross-links, and
  structure violations and opens fix-up changes. The doc set is a
  system of record only while something mechanically checks it.
- **Golden-principle garbage collection**: opinionated mechanical rules
  (shared utilities over hand-rolled copies, parse-don't-guess at
  boundaries, naming/file-size invariants) are scanned continuously;
  deviations become small, cheap-to-review refactoring changes paid
  down daily instead of accumulated as debt. Human taste is captured
  once as a rule and enforced on every later change — the ratchet.

A sensor that never fires is a finding about the sensor, not proof of
quality: periodically drill sensors with deliberately wrong results
(step 7) and review coverage of the harness itself, the way mutation
testing reviews the test suite.

## Rules

- Verify is a gate, not a suggestion.
- Verify is run before build and deploy.
- Verify is auditable, not implicit.
- Placeholder: replace with your verify implementation.
