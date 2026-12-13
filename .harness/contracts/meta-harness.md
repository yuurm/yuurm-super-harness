# Meta-harness contract (super-harness thematic core)

"Meta-harness" names two different things in current practice. Confusing
them produces architecture mistakes, so this contract fixes the terms
and the position of this scaffold between them.

| Sense | What it is | Unit of work |
|---|---|---|
| **Fleet meta-harness** [DOC] | A layer above several agent harnesses that composes, governs, and shares them through one interface | Many harnesses, one control plane |
| **Evolution meta-loop** [DOC] | An outer loop that searches over one harness's own code/config using scores and execution traces of prior candidates | One harness, improved over iterations |

## Layer model

```
contracts (this scaffold: brain, portable across runtimes)
  └─ fleet meta-harness (adapters: concrete orchestrators/runners)
       ├─ harness A (agent CLI/runtime) ── model tier
       ├─ harness B (agent CLI/runtime) ── model tier
       └─ custom agent definition
            └─ workspace (code, docs, state, traces) — shared substrate
```

The scaffold is the contract layer, not a runtime. It must remain usable
with any fleet meta-harness and with none (headless single-harness runs):

- **Sessions, policies, and skills belong to the meta layer**, not to a
  single CLI: they travel when the underlying harness is swapped.
- **One-line swap rule**: changing the harness or model tier for an agent
  definition is a one-field edit, never a rewrite of the definition,
  its tools, or its policies (routing.yaml provider doorway).
- **Uniform runner interface**: every wrapped harness exposes the same
  shape — mission + files in; streamed text, tool calls, and artifacts
  out — so the meta layer never branches on vendor internals. Vendor
  specifics live only in adapters (`.harness/adapters/`).
- **Stateful policy at the meta layer** [ARCH]: cost budgets, permission
  allowlists, and approval gates are enforced by the runner *before* an
  action executes and are not visible as negotiable prompt text to the
  model. A guardrail configured inside one harness does not follow the
  work into another harness; a meta-layer guardrail does.
- **Sandbox per run, worktree per writer** (execution layer): the fleet
  supervisor joins results and verifies merges; it never merges working
  trees implicitly, and parallel writers never share one directory.
- **Collaboration surface**: a human can observe, steer, or take over a
  live session without restarting it; steering is an auditable event,
  not a side channel.

## Policy stacking and verdicts

Meta-layer policies compose across three ownership levels [DOC][ARCH]:

| Level | Owner | Scope |
|---|---|---|
| Server / fleet | platform admin | every session on the fleet |
| Agent definition | agent developer | every run of this agent (template `agent-definition.yaml`) |
| Session | session user | this run only; may only *tighten* |

Verdict algebra is order-independent: **DENY > ASK > ALLOW**, and any
DENY wins regardless of level or declaration order; ASK pauses for an
approver and becomes ALLOW only on approval. A lower level may add
restrictions, never loosen a higher level's DENY — loosening is an
owner decision at that level (two improvement loops). Two policy shapes
worth standardizing [DOC]:

- **Budgets as downgrade gates**, not cliff stops: soft thresholds ASK
  once per crossing; at the hard cap, expensive model tiers are blocked
  while cheaper tiers keep working, so overspend steers routing instead
  of killing the session.
- **Launch-time confinement policies**: sandbox shape is decided by
  policy before spawn, and a harness that cannot enforce the requested
  confinement must fail closed at launch with an explicit
  unsupported-operation error — proceeding unconfined "because the
  adapter cannot" is a silent policy bypass.

## Classifying every control: guides and sensors

Every meta-level control is located on two axes [DOC]:

- **Timing**: *guides* are feedforward — they steer the agent before it
  acts (instructions, maps, constraints, tool shapes). *Sensors* are
  feedback — they observe after it acts and let it self-correct
  (checks, tests, reviews, evals). A harness with only guides repeats
  mistakes it cannot see; with only sensors it never learns prevention.
- **Mechanism**: *computational* controls are deterministic and cheap
  (linters, type checks, structural tests, schema validation) and run
  on every change; *inferential* controls are semantic judgments by a
  model (review agents, judges) — richer, slower, non-deterministic.

Sensor messages are part of the design: a sensor that returns an
actionable remediation ("what is wrong, why, how to fix") closes the
loop in one round trip; a bare PASS/FAIL wastes a turn.

Timing tiers follow cost: fast computational sensors run pre-commit and
in-session; expensive sensors (mutation testing, deep review,
architecture fitness) run in the pipeline after integration; *continuous
drift sensors* run outside the change lifecycle entirely (dead-code and
dependency scans, documentation freshness, runtime SLO watch) — see
playbook 04.

## Evolution meta-loop (improving the harness itself)

Automated or agent-assisted harness improvement is allowed only under
observability discipline [DOC][ARCH]:

1. **Component observability** — harness parts are explicit, file-level,
   revertible units: system prompt, tool descriptions, tool
   implementations, middleware/hooks, skills, sub-agent definitions,
   long-term memory. An edit that cannot be named, diffed, and reverted
   cannot be evaluated. Promotion path stays the two improvement loops
   (evals/regression-gate): prompt-level edits via agent-prepared PR,
   infra-level changes by humans only.
2. **Experience observability** — raw trajectories are distilled into a
   layered evidence corpus (failure categories, not million-token dumps)
   before anyone proposes an edit. Hold-out content never enters the
   evidence corpus beyond aggregates.
3. **Decision observability** — every edit ships with a falsifiable
   prediction: which task classes it should fix, which it might
   regress. The next round grades the prediction against measured
   deltas; an ungraded prediction is trial-and-error.
4. **Known blindness** [DOC]: evolution loops predict their fixes
   better than their regressions. Regression protection therefore stays
   mechanical — golden set + canary + automatic rollback — never the
   proposer's own judgment.
5. **Structural over prose** [DOC]: ablation evidence consistently
   localizes transferable gains in tools, middleware, and memory
   structure, while prose-only prompt edits transfer poorly and can
   regress. Prefer the smallest structural fix (a sensor, a tool shape,
   a state field) before a paragraph of new instructions — the same
   rule as the ratchet: a repeated failure becomes a permanent
   environment fix, not a sterner prompt.

Component payoff is never assumed [DOC]: controlled ablations show the
same component helping, hurting, or merely costing depending on model
strength and context budget, and owned tools going entirely unused.
Adopt, keep, or prune components by measured ablation and usage
telemetry, per model tier — not by fashion.

## Harness-aware evaluation

A result is a property of a quadruple — **model + harness + environment
+ evaluator** — never of the model alone [DOC]. Therefore:

- Every trace records harness version, contract hash, and model version
  (audit-model). A score quoted without its harness version is not
  evidence.
- Harness changes are evaluated like code changes: baseline vs candidate
  on the same golden set, hold-out aggregates, canary rollout, rollback
  on gate failure (regression-gate harness releases).
- Simplification uses **one-component-at-a-time removal**: strip a piece,
  measure, keep or restore. Removing several at once loses attribution
  of what was load-bearing.

## Harnessability

Not every repository is equally governable [ARCH]. Legibility properties
decide which guides/sensors can exist at all:

- typed interfaces and clear module boundaries (structural sensors
  exist only where boundaries are definable);
- a short entry map into maintained docs (the map-vs-manual rule:
  instructions are a table of contents into versioned sources, not a
  monolith that rots);
- per-worktree bootability with local logs/metrics the agent can query —
  work the agent cannot observe, it cannot verify;
- conventions for names, error shapes, and test layout fixed early.

Greenfield work bakes these in from day one (playbook 01 greenfield
variant); brownfield work inventories them in the codebase-study audit
and records missing legibility as a known gap, not as coverage.

## Rules

- The meta layer governs; it does not write product code and does not
  replace contracts. Concrete orchestrators are adapters.
- Policies at the meta layer outrank every per-harness convenience mode
  (deny-over-mode, publish-gate).
- An agent may propose harness edits; it may never publish a harness
  version, edit graders/hold-out, or loosen its own limits.
- "The model got smarter, drop the harness piece" is a hypothesis to
  ablate, not a cleanup to perform on intuition.
