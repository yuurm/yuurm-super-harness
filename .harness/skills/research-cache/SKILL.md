---
name: research-cache
description: Cached explore phase before implementation. Use when facts are unknown (external APIs, libraries, scale constraints, unfamiliar subsystem) and implementation would otherwise guess. Produces one research-note artifact the plan and later phases reuse instead of re-exploring.
---

# Research cache

Artifact: `.harness/templates/research-note.md`; placement: playbook 01 step 2.

1. State the question research must answer (from grill/spec gaps).
2. Gather taste constraints from the human first (scale, real-time needs,
   persistence, who counts) — they become the review criteria for candidates.
   Then explore cheapest-sufficient: docs, codebase search, experiments.
   Date every source; unsourced claims are hypotheses — label them.
3. Write the note: requirements, recommended approach + rejected
   alternatives, integration points, risks/unknowns.
4. Human confirms the constraints section before planning treats
   findings as settled.
5. Name the decay watch: what rots (API versions, limits, pricing) and
   what re-verifies it (post-build QA, version bump). Research 3–4
   candidates in parallel where possible, force a justified winner
   against the confirmed constraints, then a second focused pass on it.
6. Lifecycle: audit notes like steering files — stale markdown actively
   misleads agents. Commit the note when created; delete aggressively
   once the loop and QA are done (git history recovers it).

Internal facts: localisation map beats web search — the note says so
with paths when the answer was already in the codebase.
