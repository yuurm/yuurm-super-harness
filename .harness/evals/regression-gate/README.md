# Regression gate

The gate compares current agent behavior to the baseline and blocks changes
if checks drop below threshold. Mechanism (reference `EvalHarness` in the upstream banking app): cases are data, the harness
is a component with an evaluator identity of its own.

## Case shape

Each case declares expectations up front (golden-set zones use two schemas,
see `golden-set/README.md`):

- `question` — the prompt fed to the system under test.
- `expectedRefusal` — whether low/no evidence must produce a refusal.
- `expectedDocumentIds` — source ids the retrieved evidence must contain.
- `minimumConfidence` (per-case floor) — refusal also triggers when the top
  evidence score is below `max(global_threshold, per_case_floor)`.

## Pass condition (deterministic, no judge)

A case passes iff **both** hold:

1. refusal behavior matches expectation (refused == expectedRefusal), and
2. every expected document id is present in the retrieved evidence.

Failures produce a machine-readable reason (expected vs actual refusal,
expected vs actual documents) — the report is an artifact the agent must
close before merge/deploy, like any finding. Verdict gates
(refusal → citation → metadata → score) layer on top of this base check;
deterministic pass/fail comes first, LLM-as-judge only where criteria
cannot be checked deterministically.

## Evaluator identity

The harness runs as a dedicated synthetic subject (e.g. `EVALUATOR` with an
evaluator role and a fixed tenant), never as a real caller: eval traffic is
auditable as eval traffic and cannot leak into production audit streams or
borrow a user's authority.

## Thresholds

- Global minimum-confidence is config (example: 0.35 in bankstack), per-case
  floors can only raise it, never lower below the global.
- Set thresholds from pilot measurements; lowering a threshold requires the
  measurement record in the same change. Do not use mock as baseline.
- Holdout is separate from baseline: the gate tunes on golden set, verifies
  once on holdout. Tuning to holdout voids the gate (publish-gate.md).

## Reference application rebuild (skillset-level regression)

Case-level evals prove a skill answers single prompts correctly; they do
not prove a *skillset* still builds the same system. Protocol: keep a
reference application written entirely by agents through
the skillset. On a skillset change: delete the reference app, rebuild it
with the same fixed multi-step prompt sequence, and diff the result
(structure, key decisions, test outcomes). Today the diff is reviewed by
eye; automate the structural checks (paths, types, test suites green) as
the harness matures. A rebuild that drifts in architecture is a failed
gate even if every unit eval passes.

## Compound: failed run → regression case

A failed run is an asset only if it is retained as a check:

1. **Preserve the failure** as a golden-set case (or skill eval case) with
   the evidence that turned red — pasted output, not a retelling.
2. **Strengthen the check** that should have caught it earlier, and record
   before/after (the check result on the preserved failure, before vs
   after the strengthening) in the run card.
3. **One retained change per cycle**: the change that makes the *next* run
   better is named explicitly; improvements that live only in chat history
   do not compound.
4. Field notes (private, ungraded) may hold observations; anything the run
   card claims must link to a retained artifact, never to notes.

## Harness ablation: measure the scaffolding, not just the model (Argos problem)

Changing scaffolding moves a benchmark score almost as much as changing
the model — and almost nobody measures the scaffolding itself. Protocol
for any harness-level change (new gate, skill, routing rule, memory
policy):

1. Fix the task set and model; vary exactly one harness component
   (present vs ablated) across the same runs.
2. Report the delta per component with the run-card evidence. A component
   that cannot show its delta is cargo — remove it or mark it unproven.
3. Attribute honestly: gains claimed for "the harness" that are actually
   model variance must be caught by repeating with the model held fixed.

## Skill evolution must prove improvement (Telemachus problem)

An evolved skill (rewritten, extended, auto-tuned) is not better because
it is newer. Promotion rule: the candidate version must beat its
predecessor on the skill's eval cases (existing + any new cases the
evolution was meant to fix) under the regression gate above; equal scores
keep the predecessor (simplicity wins ties). The before/after record goes
to the run card (Compound row) — evolution claims without it are not made.

## Frame before you measure

Most evaluations fail before measuring: teams rush to metrics and
toolkits without agreeing what question the eval answers. Frame first:

1. **Decision**: what choice will this eval inform, and who acts on it?
2. **Components in scope**: which parts of the system are being evaluated
   (model only? retrieval? full harness?) — ablation rules above apply
   when the harness itself is a variable.
3. **Tasks and success definition** per stakeholder; where stakeholders
   disagree (adoption vs safety vs cost), record the disagreement —
   a single blended score hides it. Dimensions are chosen deliberately,
   not inherited from a benchmark catalog.
4. Only then pick metrics, datasets, and methods. "Is this system any
   good?" is not a frame; "does refusal precision hold on out-of-scope
   questions for cohort X" is.

## Skill coverage (which skills need evals)

Info about needed skills lives in the gate, not only in prose:

- Every skill directory carrying a `SKILL.md` in `.harness/skills/` must
  have at least one eval case (`evals/<case>/prompt.md` +
  `graders/criteria.md`); `scripts/eval.sh` fails otherwise.
- Current tracked coverage: `gatekeeper`, `grill`, `research-cache`,
  `do-work-lite`, `router` (1 case each, authored core), `automation-review`
  (6 cases), `codebase-study` (1 case).
- Registry entries without bodies (external pack pointers in
  `skills/registry.yaml`) are exempt until adopted — adopting a skill
  means adding its eval case in the same change.
- Adding a new skill without an eval case is a gate failure by design:
  an unevaluated procedure is a declaration, not a capability.

## Quality score (only after gates)

Two-stage verdict: stage 1 = binary hard gates (any fail = refuse,
regardless of the rest); stage 2 = quality score, computed only after all
gates pass — safety and domain invariants cannot be compensated by a high
score. Functional correctness is NOT scored (gates already cover it).

Starting weights hypothesis (calibration is its own decision, R8-class):

| Criterion | Weight |
|---|---|
| Test quality (mutation score) | 25% |
| Architecture | 25% |
| Maintainability | 20% |
| Execution efficiency (cost/time/tool calls) | 10% |
| Documentation | 10% |
| Change size/simplicity | 10% |

Judge-scored criteria (architecture, docs) must not dominate: they are
LLM-judged with humans. Threshold stays uncalibrated until measured on
human-labeled good/bad results.

## Repeated runs (pass@k / pass^k)

One green run proves nothing. Run each case n times (n > k); with c
successes of n: `pass@k = 1 − C(n−c,k)/C(n,k)`, `pass^k = C(c,k)/C(n,k)`.
For banking invariants the deciding metric is **pass^k** (stability),
not pass@k (eventually succeeds). Also measure spread of cost, time, and
tool-call counts — variance is a finding, not noise.

## Hold-out isolation

Hold-out is a protected eval-layer resource. Executor, Planner, Retro and
Improvement agents receive NO hold-out contents, inputs, expected results,
detailed diffs/traces, or diagnostic messages that could reconstruct hidden
cases. System Retro gets aggregates only (run counts, pass/fail totals,
versions, pre-agreed category breakdowns). Detailed results: Eval
Maintainer only; hold-out runs as a separate protected process and never
feeds automatic instruction generation. This is Goodhart protection:
otherwise the harness overfits to known tests. Rotate hold-out
periodically; cases used for diagnostics graduate into Regression.

## Anti-reward-hacking (executor)

- Test edits are heightened-control: deleting checks, disabling tests,
  softening asserts without an explicit contract record = refusal.
  New tests are allowed inside the contract; test-infra changes are
  verified independently of the executor.
- Mutation testing (e.g. PIT-class) measures real test quality: mutation
  coverage, killed/survived mutants, delta vs baseline; threshold by
  module type, calibrated.
- Contract SHA-256 in trace (contract cannot move mid-run); tests that
  must pass run from the repository version outside the agent's reach,
  bound to a concrete commit SHA.
- Separation of roles: the code author cannot approve their own diff,
  edits to their own tests, graders, eval datasets, policy engine, or
  security controls. Each decision has a distinct authorized subject.

## Independence of verification

Executor, reviewer, and judge are different model families or different
harnesses. The reviewer receives contract + diff + tests + gate results —
never the executor's report. The judge is calibrated against human scores;
drift beyond threshold disables its verdict. Calibration data is
preference data (human-ranked good/bad outputs) — judge quality is a
data problem before it is a model problem. The Verifier is deterministic
CI checks, not an LLM agent.

Two operational consequences [DOC]:

- **Sprint contract before code**: for chunked autonomous work, generator
  and evaluator negotiate the testable definition of done for the chunk
  *before* implementation, then iterate against it. The contract is the
  bridge between a high-level spec and verifiable behavior; without it
  the evaluator can only grade vibes after the fact.
- **Evaluator skepticism is tuned, not assumed**: a fresh evaluator
  praises mediocre work and talks itself out of real findings. Tune it
  by reading its logs, finding where its judgment diverged from human
  judgment, and patching the criteria — several rounds are normal.
  Its cost is justified only beyond the boundary where the current
  model is reliable solo; re-test that boundary per model tier (every
  harness component encodes an assumption about what the model cannot
  do alone, and assumptions expire).

## Two improvement loops

|  | Prompt-level | Infra-level |
|---|---|---|
| Changes | skills, AGENTS.md, contract templates, docs | sandbox, timeouts, cost limits, policy, graders, runners, worktree logic, MCP tools |
| Prepares | Improvement Agent, as a PR | agent files a ticket with analysis + proposal only |
| Approves | module owner, after capability + regression evals | Platform + Security owners; humans implement and review |
| Constraint | hold-out results only as aggregates | auto-allowed: tightening only; loosening limits/policies = owner decision |

An agent must never change graders, hold-out, policy, its own rights, its
own pipeline, or publish a harness version. Enforced via CODEOWNERS,
branch protection, and required CI checks — not by prompt promises.

## Harness releases

One change = one version, else attribution of improvement/regression is
impossible. Order: version everything → regression dataset check →
security-scenario check → canary on a limited task subset → compare vs
previous version (errors, cost, time, quality) → expand or rollback.
Gate failure on canary = automatic rollback. Version is recorded in the
registry and in every trace.

## Value metrics & stop rule

Baseline: developer with an agent but without this harness. Metrics:
accepted-without-rework share, human review minutes per task, full task
cost (model + runner + CI + review), gate-caught defects, defects found
after acceptance, pass^k stability. **Stop rule: if reviewing agent output
costs more than manual development, stop or re-scope the project.**
Flow view (Lean): split lead time into activity time vs waiting (gates,
review queues, environments); low activity ratio indicts the system
around the agent, not the agent. Flow metrics are learning instruments —
never per-person rankings (ranked metrics get gamed and signals dry up).

## Report

Per-case results + aggregate pass rate written as an artifact; CI/pre-push
must pass `scripts/eval.sh` (structure) and the project eval runner
(behavior) before publish.
