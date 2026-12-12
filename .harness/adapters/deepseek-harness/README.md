# DeepSeek model adapter

DeepSeek harness adapter — a model (not channel) adapter: DeepSeek models via
OpenAI-compatible API (`https://api.deepseek.com`, key — only from environment/secret store).
It generates no entry files into the project: the provider is connected in the config of a specific
tool (OpenCode/Qwen Code/ZCode/any OpenAI-compatible client).

## Routing mapping (placeholder names, specifics depend on available models)

Corresponds to routing.yaml tiers (`simple/medium/complex/code/research`):

| routing.yaml tier | Role in the DeepSeek family (example) |
|---|---|
| simple / medium | fast chat tier (deepseek-chat) |
| complex / research | reasoning tier (deepseek-reasoner) |
| code | chat tier with harness prompt code specialization |

Model names are not fixed here as a standard: the project adapter maps tiers onto
actually available models and records the mapping in its own config/adapter documentation.

## Connection example (OpenCode)

```jsonc
// opencode.json (fragment; keys — from env, not from the file)
{
  "provider": {
    "deepseek": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "DeepSeek",
      "options": { "baseURL": "https://api.deepseek.com" },
      "models": { "deepseek-chat": {}, "deepseek-reasoner": {} }
    }
  }
}
```

## Provider doorway principle

The vendor boundary is **one narrow doorway**: a single function/file knows
a vendor exists (base URL, auth, model names, error shapes); everything
above it — loop, tools, routing tiers, gates — is vendor-blind and never
learns which company answered. Practical consequences: swapping vendor =
rewriting the doorway file only; reasoning-vs-chat differences are
normalized at the doorway (response shape, usage accounting), not leaked
into prompts or zones. Model tier names in routing.yaml stay abstract
(`simple/medium/complex`) precisely so the doorway can remap them.

## Bundle, not model

You choose a **serving bundle**, not a model name: weights + revision,
precision (FP / KV dtype), engine (vLLM/SGLang/Ollama-class), batch/KV
limits, gateway, hardware/replicas. The same model in different bundle
configs behaves differently — pin the bundle in the adapter config
(model revision and quant included), and treat bundle changes as routing
changes subject to evals.

For self-hosted/local tiers the same doorway applies with local runtimes
(llama.cpp/vLLM-class): local wins on marathon workloads (long loops,
night batches), privacy/no-egress, offline, and fixed-version control;
cloud wins sprint latency via parallelism within subscription limits.
Selection evidence is three-layered: quality evals (can it solve the
task), serving benchmarks (standard load), production load eval over
*real request profiles* (distribution of context lengths/output shapes,
agent = chain of tool calls) judged by SLO (TTFT/TPOT p95, degradation
ratio under load), never by raw tokens/sec or the mythical average request.

## Adaptation ladder: prompting before parameters

Behavior change climbs a ladder; do not jump rungs without measuring the
previous one:

1. **In-context rung** (no weight updates): zero-shot → few-shot →
   many-shot (50-200 examples when long context makes it cost-effective)
   → RAG (ICL with a retrieval step in front, not a separate technique).
   Run the few-shot baseline first and record its held-out number —
   frontier ICL closes much of the gap to fine-tuning, and the math
   changes roughly every six months, so re-baseline on a schedule.
2. **Validation discipline on this rung**: held-out test set +
   run-to-run variability measurement (a prompt that flips answers
   between runs is brittle, not unlucky). Example selection matters:
   skewed example folders bias outputs toward majority classes.
3. **Parameter rung** (only when ICL economics or quality break):
   PEFT (LoRA/QLoRA) → SFT → distillation from a stronger teacher →
   preference optimization. Graduate when per-request example tokens
   dominate cost at volume or held-out quality plateaus below target.

## Drift, versioning, rollback (sustaining discipline)

A deployed model degrades even when nobody touches it — the world moves
(new questions, category changes, base-model/tokenizer updates underneath).
Minimum operating discipline for any adapted/self-hosted deployment:

- **JSON registry** (start simple; migrate to a managed registry only past
  ~10-15 versions): tag encodes name-version-date-technique-base-data;
  record technique, base model, data hash, checkpoint path, eval metrics
  at registration, status (registered/active/retired), timestamp.
- **Drift detection**: canary prompts (fixed inputs re-run on schedule,
  compared to saved baselines) catch silent quality erosion that latency/
  error monitors cannot see; watch domain specifics (naming the right
  internal tool, house format), not only aggregate accuracy.
- **Rollback readiness**: previous checkpoint located and redeployable in
  minutes; the 2 a.m. question "which version runs and where is the last
  good one" must be answerable from the registry alone.
- **Cadence**: scheduled retrain/re-baseline reviews; safety monitoring
  (periodic red-team) is part of maintenance, not a launch task.

## Rules

- The adapter does not carry business logic, does not own zones, and does not replace contracts;
  it is only transport of models between routing.yaml tiers and the provider.
- Secrets: `DEEPSEEK_API_KEY` from the environment/secret store; values never enter the repository
  (secrets-model.md, check-policy gate).
- Data sovereignty: an external API is an explicit project decision (publish-gate policy /
  approval for PII); for closed contours tiers are mapped onto local models by the same adapter.
- Call audit (model, tier, tokens) goes into the common harness audit; provider-specific
  fields do not leak into contract zones.
