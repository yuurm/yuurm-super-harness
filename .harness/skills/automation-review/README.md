# The teamlead harness: a skill for evaluating a task before automation

A skill for evaluating a work routine before giving it to an agent.

You describe a routine you want to give to an agent. The skill first asks clarifying questions, then fills in the case card and gives a verdict: do not automate yet, script, workflow with a model, or agent. At the end — a minimal start for a week.

The main question the interview starts with: who will do what with the result. If there is no answer, the verdict is — do not automate yet.

## Installation

Install via your tool's plugin marketplace, or copy this folder into
your skills directory (`<skills-dir>/automation-review`).

## How to use

Describe the task as you would to a colleague: "I want an agent that every Friday collects project status from the tracker and chat". The skill will pick up on its own, or call it explicitly: `/automation-review`.

After that the agent asks questions one by one. On "I don't know" it writes "unknown" in the card and moves on, so you do not have to answer everything.

## What is in the card

- **Why:** problem, target action, cost.
- **How it works:** facts, context and memory, procedure, result format, boundaries and risks, failures, a scheme of steps with executors `[code]` / `[model]` / `[human]`.
- **How to roll out:** offline check, owner, whose work we change, how it will die in a month, review date and sign.

## Spec for a developer agent

If the verdict is a script, workflow, or agent, the skill will propose putting together a spec in `automation-cards/<name>-spec.md`: goal, input, steps with executors, result contract, permissions, failures, acceptance, first stage, open questions. The skill does not choose a stack and systems you did not name — they go into open questions.

## Without an agent

`template.md` — the same questions and card, to fill in by hand or together with the team.

## Evals

There are six cases in `evals/`. Each is run with the skill and without it, so it is visible what the skill adds beyond the model:

```
run the evals with your tool's plugin eval command
```

| Case | With the skill | Without the skill |
|---|---|---|
| Asks first instead of giving a verdict | 5/6 | 0/6 |
| No target action — do not automate | 3/3 | 0/3 |
| Takes into account the people whose work it changes | 3/3 | 0/3 |
| Gives calculations to code | 3/3 | 3/3 |
| Sees that a script is enough | 3/3 | 3/3 |
| Restricts write boundaries | 3/3 | 3/3 |

The last three the model does without the skill as well. They remain as a check that the skill has not broken this.

## Further reading

- "How we keep agents from lying and breaking production" — crazyfrogspb blog (link removed during cleanup)
- "AI coding playbook" (aicodingplaybook) — link removed during cleanup
- varim_ml channel in Telegram — link removed during cleanup
