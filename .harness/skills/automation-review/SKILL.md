---
name: automation-review
description: >
  Use when a person describes a work task or routine and asks whether to give it
  to an AI agent, how to automate it, where to start, or whether an agent is
  needed here — "I want to automate X", "I want an agent that…", "can this be
  given to an agent", "review my routine". It conducts an interview using the
  evaluation framework, then fills in the card and gives a verdict: script,
  workflow with a model, agent, or do not automate yet — plus a minimal start.
  Do NOT use when a person asks to write code, a pipeline, or CI for a task they
  have already decided to automate.
---

# Evaluating a task before automation

Decide whether the task is worth automating and in what form. Start from
"what will change because of the result"; tools and skills last.
Do not invent the person's systems, volumes, or processes. In the card,
mark every line: said (as-is) / unknown / proposed. Restate answers in the
person's own words and names ("chats", not a specific messenger); if you
need a frequency, ask — never convert "rarely, but painfully" to "monthly".
Deep rules (fields, verdict selection): `reference.md`, on demand.

## 1. Interview

First response is a question, not a verdict; no evaluation hints before it.
One question per topic, wait for the answer (options tool with 2–4 typical
options if available). Decision questions (permissions, confirmation,
launch, failure behavior) carry your recommended answer. Verify facts only
in sources the person named — name the source; ask about decisions and
everything not in those sources. Skip topics the story already answers.
After each answer: one reaction line (what it changes); dossier/evaluation/
monitoring of specific people → name that risk immediately, in plain words.

Topics, in order:

1. **Target action** (always first) — what the recipient (or the system)
   will do with the result, and how it is verified. "Stay informed" →
   ask once more with a concrete example; still no action → interview over,
   verdict "do not automate yet".
2. **Problem** — time/money cost now, and frequency.
3. **Facts** — sources; formula-computed or not; limits (caps, history
   depth, closed channels); how to tell data was complete (empty result =
   "no problems" or "did not arrive"?).
4. **Links** — records across systems, deadlines, who was responsible.
5. **Procedure** — same steps every time or judgment each time; when done.
   (Decides workflow vs agent.)
6. **Context/memory** — what else must be known, where it lives, who
   updates it; what persists between runs (outcomes, the person's edits).
7. **Result format** — form/fields, source links, behavior on insufficient
   data, pre-publication checks (fields present, figures agree).
8. **Trigger** — manual / schedule / event.
9. **Boundaries** — what changes externally; what an error costs.
10. **Human in the loop** — decisions a person must make.
11. **Failures** — source down, crash midway, double launch.
12. **Offline check** — how correctness is confirmed before launch.
13. **Monitoring** — where humans say "wrong", who reviews, keep/switch-off sign.
14. **Owner** — who fixes and maintains it.
15. **Rollout** — whose job changes; who knows about the idea.

"I don't know" → topic = unknown, move on (exception: target action, above).
End when all topics closed, the person asks for the evaluation, or there is
no target action. Asked to evaluate right away → card from what there is.

## 2. Evaluation

Verdict = simplest option that suffices for the target action:
do not automate yet → script → workflow with a model → agent.
Name the simplest option and how it is worse. Unknown target action →
conditional verdict ("<verdict>, if they decide <X>; otherwise — do not
automate yet"). "Do not automate yet" gets no card: short why + the
condition for returning.

Card on screen: 1–2 lines per field, ≤3 risks; procedure/trigger/human/
stop-condition in the Scheme. You evaluate; the person implements later.

```
Task: <one line>
Problem: …
Target action: …
Facts: … → collected by code / model needed; links: code glues, model guesses; completeness test
Context and memory: …
Result format: form + mandatory fields; pre-publication checks; insufficient-data behavior
Boundaries and risks: …
Failures: no data / crashed / launched twice
Offline check: …
Cost: …
Owner: …
Rollout: whose work changes — who to tell and when
Verdict: <script | workflow with a model | agent> — why, 1–2 phrases
Simpler option: … — how it is worse
Scheme:
  1. [code] trigger: …
  2. [model] …
  3. [code] …
  4. [human] …
Write to the outside: what/where; who chooses, who executes
How it will die: 1–2 failure scenarios in a month
Minimal start: first step for a week
Review: where "wrong" is said, who reviews; date + sign — expand, keep, or switch off
```

## 3. After the card

Propose saving to `automation-cards/<short-name>.md` (start + review dates);
save only after agreement. For script/workflow/agent verdicts, next line
propose a developer spec from the card (template: `spec-template.md` next
to this file) — write to `<short-name>-spec.md`, show only path + what's
open. Spec from card+answers only: unnamed stacks/tools go to Open questions.
