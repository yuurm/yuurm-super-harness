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

## Rules

- Verify is a gate, not a suggestion.
- Verify is run before build and deploy.
- Verify is auditable, not implicit.
- Placeholder: replace with your verify implementation.
