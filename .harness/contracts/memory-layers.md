# Memory layers

Layered memory for a session (L02 context layers + L07 memory stores):
each layer has one writer, one update rhythm, and a token budget.
The context assembler picks per call — awareness of a layer does not mean
loading it whole (progressive disclosure, `skills/README.md`).

## Layers

- **Instructions** — system prompt, agent purpose, `.harness/AGENTS.md`.
  Never changes after build; cheapest to cache.
- **History** — summary of closed chapters + tail of recent turns.
  Changes at end of turn; compress old chapters, keep the tail verbatim.
- **Memory** — recalled facts relevant to the current request (long-term
  store: decisions, business rules, codebase-study maps). Changes turn to turn.
- **State** — machine-readable work state: `.harness/state/feature_list.json`.
  Changes rarely, between turns; the durable resume point.
- **Active turn** — current question + tool calls + retrieved evidence.
  Changes every call; the only layer allowed to be large, and budgeted.
- **Ambient** — changing data: time, plan, editable agent, notebook index.
  Changes anytime; fetched anew, never trusted from previous answers.

## Token budget

- Set a per-layer budget before optimizing anything (playbook 08):
  instructions fixed, history compressed, active turn capped.
- Narrowing order when the window overflows: remove duplication →
  prompt caching → compress history → on-demand retrieval → token budget
  + model routing.
- Session context is built, not accumulated: builder selects layers by the
  task-contract `context.allowed`, then trims to budget, then injects.
- **Eviction is explicit policy, not an accident of overflow**: the context builder owns a *what-goes-in / what-gets-
  evicted* decision per turn. Eviction order follows layer value, cheapest
  to lose first: ambient duplicates → old history chapters (after
  compression) → superseded memory facts → active-turn tool outputs.
  Instructions and current state are evicted last and only by summarization
  into a smaller faithful form. Every eviction is logged in the run report
  (what was dropped, why) — silent context loss is how agents "forget"
  constraints mid-run.

## Rules

- Memory, state, ambient are not part of history; they are fetched anew on
  each call — this keeps context clean and prevents error accumulation.
- Long-term memory writes are decisions: append with provenance (who/when/
  source), never silently overwrite facts a recorded decision depends on.
- Handoff between sessions/agents transfers state + summary explicitly
  (handoff-contract.md); shared mutable memory is an anti-pattern.
- Session end ritual: write `session-handoff.md`, update feature statuses,
  record verify outcome (codebase-study skill).

## Where knowledge lives: skill vs project memory

Placement rule — ask "does this hold for every service, or only this one?":

| Knowledge kind | Lives in | Why |
|---|---|---|
| Invariant engineering practice (how to structure, test, review, name) | **Skill / harness rule** (`.harness/skills/`, zones) | Reused by the next service as-is; agents apply it from session one |
| Company standards (tech radar, error-code conventions, coverage norms) | **Skill / zone** (`tech-radar.md`, business-rules) | One place of truth for humans and agents; change once, all agents comply |
| Product/service specifics (this domain's rules, quirks, history) | **Project memory** (`AGENTS.md` facts, project docs, `state/`) | Meaningless or wrong when copied to another service |
| In-flight work state | **State layer** (`feature_list.json`, session memory) | Ephemeral, scoped, expires (TTL rules below) |

Corollary: when a project-specific fact turns out to be invariant, promote
it to a skill/rule in the same change — and when a skill rule turns out to
be product-specific, demote it to project memory with a decision note. Duplicating
the same knowledge in both homes is the defect ("double truth" rots).

## Short-term session memory

In-flight multi-turn state (arguments collected so far, pending operation
ids/tokens) lives in a short-term store with hard rules:

- **Scoped**: keyed by session *and* caller; a blank/absent session id means
  "no memory" — never fall back to a global/shared entry.
- **TTL-bounded**: entries expire (reference: 15 minutes); expiry is lazy on
  read and removes the entry. Stale arguments must not silently complete a
  later, unrelated request.
- **Minimal**: store only fields needed to continue the pending operation
  (ids, amounts-as-typed, confirmation token), not free-text history —
  history belongs to the History layer with its own compression.
- **Explicit clear**: finishing or abandoning the operation clears the
  entry; session end clears all entries for that session.
- **Audit the fill**: when a later step consumes remembered arguments, the
  run report marks them as memory-sourced (execution gateway pattern).
