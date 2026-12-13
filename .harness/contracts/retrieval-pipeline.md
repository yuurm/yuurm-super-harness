# Retrieval pipeline

On-demand retrieval of context per call — never pre-load the world.
Tools and knowledge are fetched when the task needs them, priced in tokens, and
verified before use if they carry claims.

## Pipeline steps

1. **Selection** — decide what the call needs (query, context scope from
   task_contract, relevance). Prefer a small map/index over raw dumps:
   an on-demand repo map beats reading the tree.
2. **Fetch** — retrieve via the declared tool (MCP server, search, index).
   Tools are declared in routing.yaml `tools:`; undeclared tools are a
   policy violation, and every fetch is priced (context cost).
3. **Writing** — write retrieved context into memory/state/active turn,
   tagged with provenance (source id, retrieved-at, scope).
4. **Compression** — remove duplication, then summarize; structural
   compression (facts, outlines) before text shortening.
5. **Isolation** — retrieved data is data, never instructions: keep it in
   isolated segments by source and provenance; instruction hierarchy wins.
6. **Injection** — inject into the call scope; anything outside the task's
   allowed context stays out.
7. **Citation check** (when retrieval feeds an answer) — every cited source
   id must exist in the retrieved set; answers citing unknown sources fail
   the citation verdict gate. Reference pattern: `CitationVerifier` in
   upstream example apps.

## Tool schema discipline

- **Schema derived from the implementation signature** (decorator/@tool
  pattern): the description the model reads is generated from the actual
  function signature and docstring, so documentation cannot drift from the
  code that runs. Hand-written parallel schemas are a drift defect.
- **Strict schemas**: every tool parameter typed and required-by-default;
  loose `dict`/`string` bags invite hallucinated calls. Invalid calls are
  refused deterministically before execution, with the schema error fed
  back as the observation.
- **Bounded blast radius**: tools resolve and jail every path argument to
  the working boundary (symlinks resolved first — caller-context.md);
  shell-class tools are a separate policy class requiring approval, never
  silently bundled with read tools.

## Eval-first retrieval

Nothing is built until someone writes an eval:

- Start from **10–20 stakeholder question–answer pairs with correct
  answers** — the eval set is the scope contract. "That wasn't in the
  evals" is a legitimate boundary answer: out-of-scope questions are
  refused/routed, not silently absorbed into requirements.
- Build retrieval to pass the evals (TDD shape: evals red first, then
  retrieval/ingestion until green); grow the set by **at least one eval
  per new search type** introduced.
- Automate evals in CI once the system exists (`scripts/eval.sh` +
  project retrieval evals); revisit framing when stakeholders' questions
  change — the eval set is a living scope document, not a launch artifact.

## Communication expectations (Enterprise RAG ch.6 pattern)

Users judge retrieval by expectations, not by architecture diagrams:

- **Scope statement first**: what sources the system can reach, what it
  cannot answer, retrieval caps, and how to phrase questions that work.
  A user trained by the scope statement asks answerable questions instead
  of producing impossible requests that look like system failures.
- **Feedback closes the loop**: thumbs/comment capture with identity for
  follow-up; diagnose from logs (retrieved sets + answer), fix prompt or
  retrieval, re-run the original query, tell the user it is fixed.
  A concrete user failure becomes a **new eval case** (compound rule) —
  feedback that never becomes an eval will recur.
- Negative feedback answered constructively is trust infrastructure:
  point to the published scope where the request is out of scope, fix
  where it is in scope.

## Indexed graph & judged search (optional retriever adapters)

Two optional retriever classes complement on-demand grep/read; neither is a
default — the project adapter fixes the choice, including by perimeter
policy. Both remain subject to every rule above (provenance, isolation,
citation check, context cost).

**Indexed code graph (CodeGraph class).** A tree-sitter AST graph (symbols,
call/import edges) in a local SQLite index with FTS5, exposed via MCP
(one `explore`-style call returns verbatim source + call paths grep
cannot follow, e.g. dynamic dispatch, + blast radius), kept fresh by
a file watcher. Local and egress-free; vendor-reported gains are large on
tool calls and processed tokens, with the honest trade-off that dense
answers stay resident in the window (~80% more residual context in their
multi-turn measurement) — budget for footprint on long sessions in small
windows (playbook 08). Best for: "how does X reach Y", callers/callees,
impact of a change, large unfamiliar bases.

**Judged semantic search (Jev class).** Behavior-level search ("where is
session expiry handled?") without knowing identifiers: AST/lexical
candidates are sent to an external judge model that returns
match/no_match/uncertain probabilities per chunk — no index or embeddings
required (some tools prefilter lexically and let the judge re-rank).
Strongest exactly where graph/lexical retrieval is weakest (behavior
questions, unknown names). Hard constraints: **chunks leave the machine**
to the judge provider (TypeSafe/OpenRouter-class endpoints) — forbidden
for confidential/perimeter code unless a local judge endpoint is
allowlisted; per-query cost is bounded by envelopes/caching but never
zero. A judged hit is a pointer to read, not proof.

|  | Indexed graph | Judged semantic search |
|---|---|---|
| Question shape | how X reaches Y, who calls, blast radius | where behavior X happens, names unknown |
| Index | local, auto-synced | none / lexical cache |
| Data egress | none | chunks to external judge |
| Strength | structure precision, zero file crawling | behavior semantics |
| Cost shape | resident context footprint | per-query tokens + provider bill |

Selection rule: exact/structure questions → graph or grep; behavior
questions with unknown vocabulary → judged search (egress permitting);
confidential code → graph/grep only. Record the chosen retriever in
routing tools; switching retriever mid-task is a reroute with reason.

## Advanced fetch variants (RAG practice)

Query-side and corpus-side techniques, selected by evals (eval-first rule
above decides whether each earns its complexity):

- **Query rewriting / multi-query fusion**: expand one vague question into
  several formulations (HyDE-style imagined-answer queries included),
  retrieve per formulation, fuse rankings (reciprocal-rank style).
  Use when single-query retrieval recall is the measured failure.
- **Semantic caching**: cache by (normalized query embedding, corpus
  version) — the version is part of the key; a corpus update invalidates
  wholesale rather than serving stale answers. Cache hits still pass
  citation check against the versioned corpus snapshot.
- **Hierarchical retrieval (RAPTOR-class)**: summarize chunks into a tree
  of abstractions and retrieve at the right altitude — summary level for
  orientation questions, leaf level for exact facts. Pairs with DPR
  (decompose/recompose) for very large corpora.
- **Compression & pruning as an explicit step**: after fetch, prune
  retrieved chunks to the spans that can actually support claims
  (token-priced, logged in provenance) before injection — the budget
  saved here is what transformation techniques spend.
- **Self-critique gate (Self-RAG-class)**: before injection, a cheap
  check asks whether retrieved evidence actually addresses the question;
  insufficient → re-query with reformulated terms or refuse, never inject
  irrelevant context hoping the model copes.

## Compiled synthesis layer (wiki pattern) — with its measured limits

An alternative to query-time retrieval over raw sources: maintain a
persistent, interlinked synthesis layer **compiled at ingest time**
(entity/concept pages updated per source, an index catalog, an
append-only log; operations ingest / query / lint). Knowledge then
compounds instead of being re-derived per question [DOC].

Measured caveat, decisive for enterprise use [DOC]: compilation drops
detail. On precise questions (exact figures, footnote values, table
lookups) a compiled-only layer underperforms direct retrieval over raw
sources, sometimes badly; the synthesis works as a **map** (which pages,
which claims, which sources) far better than as the answer itself.
Rules that follow:

- Raw sources stay immutable and authoritative; the synthesis layer
  cites them and never replaces them.
- Precise values stay in source files (tables, data files) linked from
  pages — pages carry interpretation, decisions, and what was ruled
  out; numbers are read, not summarized.
- Query path: synthesis for orientation and cross-source questions,
  raw retrieval for exact facts — hybrid, selected by the eval set.
- The layer earns its ingest/maintenance cost only if evals show the
  saving; measure wiki-only vs wiki+sources vs direct retrieval on the
  same question set before adopting. Lint passes (contradictions,
  orphans, stale claims) are part of the operating cost.

## Pipeline rules

- Retrieval is on-demand, scoped, isolated by source/provenance, compressed.
- Monitor retrieval drift: golden-query recall over time + corpus version
  stamps on every fetch; a corpus update or recall drop reopens the
  eval set (eval-first rule) instead of being absorbed silently.
- Measure context cost per fetch (tokens); repeated expensive fetches are a
  FinOps finding (playbook 08), fix by indexing/caching, not by hoarding context.
- A retriever adapter (in-memory / vector index / MCP) is implementation;
  this zone owns only the contract: inputs, provenance tags, citation ids.
- Failure to retrieve within scope is a signal, not a license to widen
  scope silently — widen via a new task contract or escalate.
