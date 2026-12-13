# Playbook 08 — FinOps

FinOps is cost and context management, not just "save tokens". It is a step
after deploy, not a gate: measure first, optimize second, never by eye.

## Preflight: multiplier before volume

AI multiplies whatever practices exist — strong ones become quality at
scale, weak ones become legacy faster (the "not a silver bullet" rule:
a bad monolith does not become good microservices; weak process does not
become strong with agents). Before scaling generation volume, run a
preflight:

1. Audit base engineering practices with the codebase-study audit protocol.
2. Fix the worst gaps with skills/standards (tech radar, templates, rules)
   — in the skillset, not in per-task prompts.
3. Only then increase parallel sessions/agents; re-measure cost *and*
   quality together (FinOps never optimizes cost alone).

## Steps

1. Measure tokens, latency, cache, paths (`bash scripts/cost-report.sh`).
2. Measure cost against the routing budget in `.harness/contracts/routing.yaml`.
3. Compare measured cost/quality against budget.
4. Optimize only where measurements show waste.
5. Produce the cost report (run report per execution layer contract).

## Context economics

Token price is not the task price. Measure the *effective* cost:

- **Stable prefix or pay 10x**: cached input is ~10x cheaper than fresh
  input; changing anything at the prompt prefix (instructions, tool
  schemas order, memory header) invalidates the cache for the whole run.
  Keep the prefix byte-stable per run; put volatile data last.
- **Cheap model, expensive task**: a weaker model retries and errs more;
  total cost per solved task can exceed the strong model's (measured
  example: $0.08 vs $0.04 despite lower sticker price). Compare models
  by cost-per-passed-gate (eval verdict), never by per-token price.
- **Effective input cost** = cached_tokens × cache_price + fresh_tokens ×
  input_price; cache hit rate is a first-class FinOps metric alongside
  raw tokens (cost-report should surface it when the harness exposes it).
- **Provider features are priced**: web search, file search, compaction
  bought per call vs built in the gateway (own retrieval/compaction) —
  buy-vs-build per feature, recorded like tech-radar decisions.
- **Tools eat tokens too**: load only needed tools, compress tool results
  before they enter context (retrieval-pipeline compression step applies
  to tool outputs, not only retrieved docs).

## Flow metrics: measure the system, not the person (Lean distillation)

Token cost is not the whole economics — lead time is. Track the ratio:

- **Lead time** (intake → accepted) vs **activity time** (agent actually
  working): the gap is waiting — queues for gates, human review, test
  environments, handoffs between agents. A healthy pipeline shows a high
  activity ratio; a low one means the system around the agent, not the
  agent, is the bottleneck (canonical example: 23d lead, 3d activity, 13%).
- **Visibility first**: log the four timestamps per feature (intake,
  work started, active work finished, accepted). Waiting states that are
  not timestamped do not exist for improvement purposes.
- **Anti-gaming**: flow metrics are for learning, never per-person or
  per-agent ranking — the moment a metric ranks people, signals stop
  (people hide problems instead of surfacing them). Measure the system;
  fix queues and handoffs, not individuals.
- **Control charts over thresholds**: separate normal variation from real
  signals before reacting; one bad run is weather, a shifted distribution
  is climate. Retro (playbook 07) consumes these numbers.

## Rules

- **Routing by complexity**: simple tasks use a cheaper model; complex tasks
  use a powerful one. Do not overpay for simple tasks; do not save where it
  hurts quality.
- **Context hygiene**: only the context the session needs. Extra context goes
  to long-term memory, not into the active window (memory-layers.md).
- **Compression**: structural compression of context, not just "shorten the text".
- **Parallelism**: parallel sessions without control damage quality; bound them.
- **Token budget**: measure before you optimize — numbers, not impressions.
- FinOps is auditable, not implicit: every optimization lands with its measurement.

## Not goals

- Do not optimize without measurements.
- Do not cut context at the cost of quality without checking evals.
- Do not treat concrete models/costs as universal until an adapter is configured.
