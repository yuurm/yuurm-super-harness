# Execution layer (placeholder)

The execution layer describes how agents are run, how state is recorded, how errors are handled, and how idempotency is ensured. It is an abstraction, not a concrete stack.

The execution layer is currently a placeholder. It describes the contract, but does not implement it. Implementation will be in adapters and scripts when the project gets a concrete runner.

## Contract

The execution layer must provide:

- **AgentRunner interface**: an abstract interface to run an agent. Not tied to a concrete LLM/tool.
- **Invocation rules**: when and how to call the agent (parameters, input/output artifacts).
- **Run report**: status, cost, artifacts, signals.
- **Idempotency**: a repeated run does not change state if the operation is already done.
- **State model**: task and artifact states (new, running, ready, failed, cancelled).
- **Failure/retry**: on failure, retry with a limited number of attempts if the operation is reversible; if not, signal a human and record an artifact-report.

## Gateway dispatch pattern

A gateway in front of routes makes execution auditable and routable:

1. **Classify** the request into a declared route enum (incl. `UNKNOWN`).
   Classification is deterministic-first (rules/extraction), model-based
   only where rules cannot decide (routing.yaml intents).
2. **Extract** arguments from the message; fill missing ones from
   short-term session memory — only within the same caller+session scope,
   never across subjects or tenants.
3. **Dispatch** to the route handler; each handler re-checks authorization
   (caller-context) before touching resources — routing never grants rights.
4. **`UNKNOWN` route clarifies or refuses**; it never guess-executes.
5. **Audit** every dispatch (route, subject, resource, outcome) per
   audit-model.md; the run report lists route + arguments source
   (current message vs memory) for reproducibility.

Idempotency note: repeating a dispatch with the same confirmation token is
a no-op result, not a second execution (publish-gate two-phase pattern).

## Operate: decisions under uncertainty

When premise, state or authority becomes uncertain mid-run, the agent does
not improvise quietly — it records a control decision:

- **Observation is pasted evidence, not memory**: the refusal, the probe
  row, the red check output — captured verbatim at the moment of surprise.
- **Justified action**: continue / stop / escalate / ask, with the evidence
  and the authority relied on. Authority uncertainty escalates to a human
  or a confirmation flow (publish-gate), never self-grants.
- **Fact-carrying interrupt**: stopping to ask must carry the missing fact
  found so far (what was checked, what is unknown, smallest evidence).
  An interrupt without the fact wastes the next agent's budget.
- Decisions land in the run report and, when they change the run's shape,
  in the run card (templates/run-card.md Operate row).
- **Progress-to-goal, not activity**: long runs are checked against the
  goal, not effort — hours spent fixing local environment, or rewriting
  code the task does not need, are drift signals for the supervisor to
  catch at checkpoints, not diligence.
- **Anti-circumvention (hard fail)**: disabling, skipping or weakening
  failing tests/checks to report success is a publish hard-fail on par
  with the secret gate. The gate reruns checks itself (publish-gate
  receipt binding) precisely so a worker cannot grade its own homework
  by moving the goalposts.
- **Fixation escape**: the same approach failing twice must switch
  strategy or escalate — retrying the identical path a third time is a
  recorded operate decision, for coordinators as well as executors.
  Approach retry budgets belong in the run brief limits.

## Containment: two authority areas (prove-it pattern)

Separate where the worker may write from what the host owns:

- **Control area** (host-owned): gate code and keys, contracts, receipts,
  policies. Worker tools cannot write here; the gate itself lives here.
- **Working area**: the only place worker tools write (code, artifacts).
- **Probe, don't assert**: refusals are proven from the worker's own
  context (a probe step that attempts the forbidden write and records the
  refusal), not claimed in documentation. Honest limit: without OS/process
  isolation an unconstrained local process can still reach control files —
  containment here is a contract + detection layer; structural isolation
  (sandbox, separate user, remote runner) is the production escalations,
  recorded as remaining risk when absent.

## Composition: verified runs into jobs (DeadReckon graphs pattern)

Multi-step work composes child runs whose receipts the parent gate joins:

- A job is a dependency graph of bounded runs; each node finishes only
  with its own signed receipt (publish-gate binding rules apply per node).
- The parent gate's evidence = conjunction of child receipts + its own
  checks over the joined artifacts. A missing/stale child receipt blocks
  the parent exactly like a failed check.
- Join rules are explicit: which artifacts pass between nodes, which
  conflicts abort the job, and who owns release of the composed result
  (named in the run card). Composition never upgrades evidence: a job is
  only as proven as its weakest unproven node.

## Cross-harness handoff (limit / capability / cost transfers)

A task may outlive one harness session. Transfer is a first-class execution
event with its own packet (templates/handoff-packet.md, state/handoffs/),
independent of transport:

| Trigger | Reason code (routing.yaml) | Typical next handler |
|---|---|---|
| Token/session limit exhausted | `limit_exceeded` | Same intent, next context/model tier with fresh budget |
| Capability gap (review, research, specific tooling) | `capability_gap` | Specialist agent/model for the intent |
| Cost tier change | `cost_tier` | Cheaper tier before start; or upgrade when quality gate fails |
| Blocked on human/authority | `blocked` | Human via escalation; packet carries the missing fact |

Transports, in order of preference depending on environment:

1. **File** — packet path + worktree branch; any harness reads it cold
   (the brief pattern). Works everywhere, zero dependencies.
2. **Herdr** (adapters/herdr) — lead agent starts the target in a pane,
   prompts with the packet path, waits for state, reads the structured
   report-back. Status is a signal to look, never acceptance.
3. **Headless CLI** — headless agent CLI run / equivalent with the packet path as
   the prompt's first instruction.

Safety invariants (hold for every transport):

- Transfer moves state; it does not create shared memory or co-ownership.
  After the packet, the sender stops or re-enters via a new packet.
- Caller scope never widens in transfer; risky operations stay two-phase
  (prepare→confirm) across the boundary, tokens do not survive handoff.
- The reroute reason and both sides' identities land in the audit record
  (`routing` field); silent model/harness switches are findings.
- Acceptance of a received task = verify gate green in the receiver's
  branch + updated run card/state, mirroring publish-gate receipt rules.

## Session durability and resume

A run must survive being killed — including mid-tool-call:

- **Append-only session log** is the durable truth of the run: every turn,
  tool call and result is appended before/when it happens; resume replays
  the log and continues from the last complete step, re-executing or
  safely closing the interrupted tool call per its idempotency class.
- **Subagent identity**: children never write their own session file —
  resume must never wake up *as somebody's child*. Session identity is
  singular; delegation transfers work, not identity.
- **Inherited constraints**: sub-agents inherit the parent's jail and
  policy (publish-gate deny rules, caller scope). Delegation is not a way
  around either — a child with wider rights than the parent is a defect.
- Killed-run artifacts are evidence, not garbage: the partial log feeds
  the run card's blind-spot statement and the compound loop.
- **Initializer duties** (first session of long or multi-session work):
  write the feature list as machine-readable state (one entry per
  end-to-end feature, verification steps, `passes` flag initially
  false), a one-command boot/smoke script, a progress log, and an
  initial commit. Later sessions may flip `passes` only after actually
  verifying the feature end-to-end — editing the criteria themselves is
  a contract change, never an in-session convenience (JSON state is
  used precisely because it is harder to casually rewrite than prose).
- **Session start ritual** (every session, cheap on purpose): confirm
  the working directory boundary → read progress log + recent git log →
  read the feature list → boot the app/service and run the smoke path
  *before* new work (a broken inherited state gets fixed first, not
  built upon) → pick exactly one feature/task.
- **Clean-state ending**: end every session with committed work,
  descriptive commit messages, and a progress entry a fresh agent can
  act on. Half-implemented, undocumented state is the single largest
  source of next-session waste.

## Permission modes by channel

- **Interactive channel defaults safe**: reads free, writes ask first.
- **Headless channel may default permissive** (nobody is watching to
  approve; scripts/CI shape) — but the **deny list outranks every mode,
  including the permissive one**: a convenience switch must not arm a
  footgun. Deny rules (secrets, outside-boundary paths, destructive ops)
  are invariant zone policy; modes are adapter/channel configuration.
- Mode and approver identity are recorded in the run report; "yolo" with
  empty deny list is a policy finding, not a configuration.

## Fleet execution

Parallelism concrete shape: many harness instances, **one working
directory each**, bounded workers, each with its own session log and
receipt; the fleet supervisor joins results (composition rules above)
and never merges working trees implicitly. One directory per instance is
what makes collisions a merge-time event instead of mid-run corruption.

**Amdahl bound and single-writer rule** (local-LLM fleet talk): maximum
speedup is capped by the sequential fraction — 10% sequential parts cap
you at ×10, 40% at ×2.5, and human review is always a sequential step.
Plan parallelism accordingly: independent *reading* tasks (research,
summaries, independent reviews) parallelize well; writing parallelizes
only into disjoint areas. **Writes have exactly one owner agent** —
parallel writers into the same area produce invisible conflicts (style
and logic divergence) that surface at integration, the most expensive
moment. If a plan needs two writers in one area, it needs sequencing,
not more agents.

## HITL vs AFK execution modes (Ralph pattern)

Same prompt, two harnesses — the mode is an execution-layer choice:

- **HITL (human in the loop)**: one supervised run (`once.sh` shape);
  human watches, permissions ask, QA after. Default for novel/risky work.
- **AFK (away from keyboard)**: the same prompt re-run in a bounded loop
  over plan or backlog issues until a completion marker
  (`<promise>NO MORE TASKS</promise>` shape) or max-iterations cap.
  Progress memory between iterations is **fresh git log**, not chat
  history: each iteration sees what previous ones committed.
- **Sandbox mandate**: AFK runs with skipped permissions are only
  acceptable inside an isolated environment (container/sandbox with the
  worktree inside; Sandcastle pattern in the course). An unsupervised
  loop on a host checkout can delete files and break configs — the deny
  list still applies, but blast radius stays bounded by the sandbox.
- **Task selection discipline**: backlog mode picks by explicit priority
  (1–5 in the course pattern); one task per iteration; QA issue last.
- Human effort concentrates at the ends: brief/spec/plan before,
  QA/review after. AFK does not remove the publish gate — receipts still
  decide completion per iteration (publish-gate.md).
- **Scheduled AFK**: unattended recurrence (nightly batches, weekend
  runs) runs through CI schedules with the same completion marker,
  iteration cap, and sandbox. The schedule is infra configuration owned
  by humans — agents never widen their own recurrence.

## Task lifecycle states

Canonical lifecycle (feature_list statuses are a projection of this):

```
CREATED → CONTRACT_APPROVED → PLANNED → RUNNING → VERIFYING → REVIEWING
        → AWAITING_HUMAN → ACCEPTED
VERIFYING/REVIEWING → REWORK (iteration-limited) → RUNNING
AWAITING_HUMAN → REJECTED
any active state → FAILED | TIMEOUT | CANCELLED
```

Re-runs are idempotent by task key + contract version, never by repeating
the chain blindly. Every transition is an audit event.

## Harness failures (protect the harness itself)

| Failure | Protection |
|---|---|
| Hung/wedged agent | timeout + heartbeat + cancel |
| Cost blowout | per-task token/budget limits |
| Tool/server errors | bounded retry, circuit breaker, deterministic refusal |
| Runner crash | resume from persisted state (session durability above) |
| Duplicate task | idempotency key |
| Worktree conflict | isolation + merge verification |
| Lost trace | reliable append-first recording; no completion without trace |
| Silent model swap | pinned version recorded in every trace |

Runner cancel/recovery semantics are an owner decision (see open
decisions registry, contracts/decisions-open.md) — until decided, cancel
means: stop accepting new calls, finish-or-rollback the in-flight
transaction, record the outcome.

Routing order is fixed: data zone/class first (deterministic), then task
type, then cost/reliability. Past run outcomes may never move closed
code into a more external contour.

## Not goals

- Do not provide a concrete LLM/orchestrator/runner in the zones.
- Do not replace the execution layer with generated code. Code is an implementation detail; the execution layer is a contract.
- Do not confuse the execution layer with an adapter. An adapter is a thin layer for a concrete tool; the execution layer is the abstraction of running.

## Next step

Implement the execution layer in an adapter when the project gets a concrete runner. Keep the zones abstract until there is a concrete stack.
