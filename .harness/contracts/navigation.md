# Navigation: navigator → index → codegraph

Agents find things in three layers, cheapest first. Escalate only when
the cheaper layer cannot answer the question shape in hand — every
escalation is paid for in tokens, freshness risk, or egress.

| Layer | What it is | Answers | Cost shape |
|---|---|---|---|
| **Navigator** | Short entry map: AGENTS.md pointers, docs index, per-service localisation maps (codebase-study skill). A table of contents, never the content itself | "Where do I start? Which source owns X?" | Resident but tiny; rot risk if pointers die |
| **Index** | Machine-readable registries and catalogs: `navigation.json` (this contract), domain-facts, tech-debt, feature_list, skills registry, routing | "What exists, what is its status, what does it affect?" | Query-priced; validated by gates |
| **Codegraph** | Adapter-level AST index (symbols, call/import edges, blast radius) over the actual code | "How does X reach Y? Who calls this? What breaks if I change it?" | Build/freshness cost + resident-context footprint |

## Escalation by question shape

- Orientation in an unfamiliar area → **navigator** (localisation map
  first; it exists so the agent does not hallucinate structure).
- Known-fact lookup (status, owner, linked rule/decision) → **index**
  registries; [UNVERIFIED] hits route to their decay trigger, not to
  confident answers.
- Exact code/structure questions → grep/read, or **codegraph** when the
  path crosses dynamic dispatch, deep call chains, or impact analysis
  (retrieval-pipeline selection rule governs; this contract does not
  duplicate it).
- Behavior questions with unknown vocabulary → judged semantic search,
  egress permitting (retrieval-pipeline hard constraints).
- Anything the index claims but a source contradicts → the source wins;
  file a fact correction (domain-wiki.md ingest) instead of navigating
  around it.

## The navigation index

`.harness/contracts/navigation.json` is the scaffold-level index:
one entry per navigable artifact (zone, registry, map, adapter), each
with a stable id, a path, and a kind (`navigator` | `index` | `map` |
`codegraph`). Verified by `scripts/verify.sh`: ids unique, kinds valid,
**every path exists** — a dead pointer is rot the gate catches, not
knowledge the agent discovers mid-task.

Rules:

- **Point, never copy.** Index entries and navigator maps reference
  artifacts; duplicating content into the map creates two truths that
  rot at different rates (memory-layers double-truth rule).
- **Map-not-manual bound**: the navigator layer stays short enough to
  load whole. When it stops fitting, the fix is deeper indexing
  (registries, codegraph), not a longer map.
- **Freshness stamps**: per-service localisation maps carry
  `Last verified: <date> · commit <hash>`. A map whose verified commit
  is many changes behind HEAD is orientation debt — re-verify on the
  scheduled drift pass (playbook 04), and treat stale maps as hints,
  not structure.
- **Codegraph is an adapter capability, measured [POC]**: local index,
  auto-synced, egress-free; adoption requires the conformance bench
  (adapters/README-adapters.md) — freshness lag, resident footprint on
  long sessions, blast-radius accuracy vs grep baseline. Until benched,
  codegraph claims stay [DOC] (tool-registry.md) and grep/read remains
  the default sensor.

## Seeding a project

1. Navigator: AGENTS.md pointers + one localisation map per service
   (codebase-study templates), each stamped with date + commit.
2. Index: extend navigation.json with project artifacts (specs dirs,
   domain-facts scopes, generated doc catalogs); gate keeps pointers
   alive from day one.
3. Codegraph: only via adapter bench evidence in a pilot (tech-debt
   TD-008 tracks the evaluation); record the chosen retriever in
   routing.yaml tools.
