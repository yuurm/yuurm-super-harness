# Domain wiki: verified facts as the knowledge substrate

An internal wiki (business domain, codebase, tooling, decisions) is
formed from **verified fact records**, not from accumulated prose.
Every factual claim that future agents will rely on is one record with
a status, a source, and a re-verification trigger; everything else is
opinion (AGENTS.md Contracts: unlabeled factual claims are opinions).

Three layers [DOC] (compiled-synthesis pattern, retrieval-pipeline.md):

- **Raw sources** — regulations, specs, code, docs, traces. Immutable;
  the authority. Precise values live here and are read, not summarized.
- **Wiki** — synthesized pages grouped by scope (domain area, service,
  concept), generated from the fact registry below. The map, never the
  only answer: exact facts fall through to raw sources.
- **Schema** — this contract: fact format, status discipline, lint ops.

## Fact registry

Machine-readable registry: `.harness/contracts/domain-facts.json`,
schema-validated by `scripts/verify.sh` like `feature_list.json`.

```json
{
  "facts": [
    {
      "id": "DF-001",
      "claim": "<one declarative sentence, present tense>",
      "scope": "<domain area / service / concept it belongs to>",
      "status": "DOC | POC | UNVERIFIED | ARCH",
      "source": "<pointer: path, doc section, decision id, trace id>",
      "verified_at": "YYYY-MM-DD",
      "verified_by": "<how checked: doc review, bench run, test path>",
      "affects": ["BR-001"],
      "decay_trigger": "<event that forces re-verification>",
      "supersedes": null
    }
  ]
}
```

## Status discipline

- **[DOC]** — checked against a primary source (named in `source`).
  Never proof it holds in our contour.
- **[POC]** — verified by running here (`verified_by` names the run,
  bench, or test). The only status that may drive automation.
- **[UNVERIFIED]** — suspected, not checked. Legitimate only as an
  explicit placeholder with a `decay_trigger` naming what will settle it
  (usually a tech-debt research item, state/tech-debt.json).
- **[ARCH]** — recommendation, not a fact. Kept in the registry so the
  reasoning is visible, never cited as evidence.

[DOC]/[POC] without `source` + `verified_at` is a gate failure: a
status claim that cannot be audited back to its evidence is decoration.

## Rules

- **Fact ≠ rule.** Facts describe what is true; business rules
  (business-rules.md) prescribe what must hold. A fact promotes to a
  rule only with a `verified_by` test/eval/gate and a rule id; rules
  cite the facts they rest on.
- **Ingest**: a new source is read once, its load-bearing claims become
  fact records (or updates), contradictions are recorded, never silently
  overwritten. One source touching many facts is normal.
- **Supersede, don't rewrite**: a corrected claim sets `supersedes` on
  the new record; the old record stays with its history. Silent edits
  destroy the audit trail of why behavior changed.
- **Lint** (scheduled, playbook 04 drift sensors): facts whose
  `decay_trigger` fired, [UNVERIFIED] facts older than their trigger,
  orphan facts (empty `affects` and no scope consumers), duplicates
  claiming the same thing, [DOC] claims whose source moved.
- **Query**: answer orientation/synthesis questions from wiki pages,
  exact-value questions from raw sources (retrieval-pipeline hybrid
  rule). Good answers that contain new verified claims are filed back
  as fact updates in the same change.
- Facts are **contract-zone content**: no secrets, PII, or full payloads
  in claims (audit-model summaries-only rule applies); references by id.

## Seeding a project wiki

1. Start from the domain invariant map (business-rules.md) and the
   codebase-study audit: each mandatory invariant implies facts.
2. Seed from authoritative sources first (regulation/product decisions,
   contracts, tests), status [DOC] with pointers; mark everything not
   yet checked [UNVERIFIED] with a trigger instead of guessing.
3. Open tech-debt research items (state/tech-debt.json) for each
   [UNVERIFIED] fact that blocks a decision.

The scaffold ships two format examples in domain-facts.json
(scaffold-level, not domain truth) — replace them per project.
