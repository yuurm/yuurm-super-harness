# Evaluation reference

## Framework fields

**Problem** — what hurts, how much time or money it eats, and for whom.

**Target action** — what will change because of the result. A person's decision:
call the client, take a topic into the cycle, roll back a release. Or an action
of the system itself with a verifiable result: the ticket went to the right
queue, the reference data matches. For monitoring — who intervenes and under
what condition; "if everything is fine, I do nothing" is acceptable. "A summary
of the important", "so that it is visible" — this is knowledge, not an action:
the benefit of such a result cannot be verified.

**Facts** — what data is needed and from where. Everything that is obtained by a
query, API, or export and computed by a formula is collected by ordinary code
before the model; the model receives ready figures. Links: what is glued
together by key in code (id, handle, link), and what the model will have to
guess from text — a guessed link produces attribution errors, name this.
Completeness: search silently truncates results, history does not start from the
very beginning, part of the work lives in closed channels. An incomplete source
looks like an absence of facts, so code before the model checks that the
mandatory data arrived: an empty export stops the run instead of turning into
"no problems".

**Procedure** — whether the steps repeat every time. They repeat — a workflow
with a model; different sources and order each time — an agent. Plus the stopping
condition: what counts as a finished result, how many steps, time, or money may
be spent, when to admit that the data is not enough and hand the task to a
person.

**Context and memory** — what else needs to be known: past decisions, metric
definitions, who is who. Where it comes from and who updates it. Memory between
runs: a run journal is always needed. State for the next run — only if the run
relies on a past outcome; then store it externally, in an understandable
structure where a person can look and fix things. A person's edit must survive
to the next run.

**Result format** — in what form the result goes further: text to a person, a
structure with mandatory fields for code or another agent, a change in a system.
The model returns a structure, and code lays it out and writes it to the outside
— so the result can be checked before delivery. Conclusions about facts — with
links to the source. If the data was not enough, the result says so instead of
filling the gap with a guess.

**Failures** — a source is unavailable, a run crashed midway, a launch repeated.
No mandatory data — the run does not go further and reports this. A repeated
launch does not create duplicates: every write to the outside has a key by which
it can be recognised. A skipped run does not lose events: the next one takes
everything since the last successful one.

**Boundaries and risks** — what the agent never does. Who chooses the operation
and its parameters, who checks that it is allowed, what permissions execution
is limited by.

**Offline check** — before launch: an eval on real cases — does not lie, does not
harm, is it better than without. No eval — say so. No ground truth (an objective
outcome, as in evaluating people) — every claim with a link to the source plus
spot-checking of the interpretation by a person.

**Monitoring and feedback** — where a person says "wrong" (thread, reaction,
reply to the bot), who reviews it and how often, when and by what sign we decide
— keep or switch off. Every reviewed miss becomes a case for the eval. An agent
is a process change, and it is reviewed like any process: through a decision card
with a review date and sign.

**Cost** — a run and maintenance, including the person's time on checking. If
unknown — the minimal start measures it: tokens, run time, checking time. Unknown
cost does not prove that it does not pay off: name the architecture, and mark
payoff as unestablished.

**Owner** — who fixes and improves. No owner — this is a risk, name it.

**Rollout** — whose work the automation changes or replaces, how roles will
change, who to tell and when, at once or in stages. If the automation changes
someone's work, say it directly in the card: discuss it with this person before
launch and decide what they will do instead.

## Verdict

The simplest option is the point of comparison: name it and say in what way it
is worse. Sometimes it wins, sometimes it does not close the task.

- **Do not automate yet** — there is no target action; or the task is rare and
  quick by hand, while building and maintaining it takes longer; or checking the
  result is not cheaper than doing it by hand.
- **Script or ordinary alert** — the task is solved by rules and formulas, and
  the input data is clean. Say this directly, even if the person came for an
  agent. If fields are filled by people (tags, free text, different styles),
  rules silently err on variants — then a model at the input-parsing step is
  justified.
- **Workflow with a model** — the steps are known in advance, code drives the
  execution flow. The model works in one or several specified steps: interpret,
  formulate, match. Data collection and writing are done by code.
- **Agent** — the model itself manages the flow: chooses the next steps and
  tools. Its boundaries are held by permissions and code, not by the prompt.

The difference between a workflow and an agent is who manages the execution
flow, not the number of model calls.

## Scheme

Spell out 3–5 steps from the trigger to the person's action; each step has an
executor: `[code]` — collection, calculations, writing; `[model]` — what requires
understanding text; `[human]` — a decision. The first step is the trigger. For an
agent, instead of fixed steps: tools and permissions, completion condition, limit
on steps or time, moment of handover to a person. A script's scheme has no model.

## Judgement rules

- Writing to production systems — as a finite list of operations. Expensive and
  irreversible — through human confirmation. Narrow permissions, for specific
  operations only.
- An agent reads other people's messages or documents and can act externally →
  name the injection risk.
- Automation reads people's correspondence or does someone's work → name how the
  team will perceive this. Assess the trust risk and the legal risk separately.
- Collecting data on specific people (dossier, evaluation, activity monitoring).
  Public sources do not remove the risk: a summary on a person is a new entity
  that did not exist in the channels. Name it: hidden collection, once made
  public, will be perceived as surveillance, and conversations will move to
  private messages; a person cannot contest what they cannot see; volume ≠
  contribution; a personnel decision rests on a person, while texts go to an
  external model (legally — "check with a lawyer"). Propose an open option: what
  we collect and how everyone can view their own. The decision is the person's.
- A model draws conclusions about people from correspondence → every claim with a
  quote and a link; name how the model will err: it will take silence for a fact
  ("did not participate"), amplify tone ("sharply criticised"), take a joke or
  swearing for a conflict.
- Start simple: first a short instruction to the agent that fixes the pilot
  procedure. Build up the scaffolding when the eval showed it is better with it.

## Minimal start

The smallest configuration that tests the main hypothesis. By default — read-only
only, manual launch, a person checks the result. As many sources as needed for
the check: to reconcile two systems, both are needed. A specific first step for
a week.
