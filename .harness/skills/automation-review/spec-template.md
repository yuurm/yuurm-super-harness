# Spec: <short name>

Card: `automation-cards/<short-name>.md`. Verdict: <script | workflow with a model | agent>.

## Goal
What problem we solve and who does what with the result (target action).
Success criterion: by what sign it is visible that the result was used.

## Input
- Trigger: manual / schedule / event — which exactly.
- Data sources and what is taken from each. How the code tells that the data was enough.

## Steps
A numbered list from the card's "Scheme", each step with an executor:
`[code]`, `[model]`, or `[human]`. Code manages the flow; the model only fills
in fields and does not choose operations.

## Result contract
- Format and mandatory fields (for a model response — a structure with fields, not free text).
- What the code checks before publication. What is returned if the data was not enough.

## Permissions and prohibitions
- What is written to the outside and where; who chooses the operation, who executes it.
- Access rights: minimal, only for the needed sources.
- What the system never does.
- Where a person's decision is mandatory.

## Failures
Source unavailable, run crashed midway, launched twice — behaviour in
each case. Idempotency key. Where the journal is.

## Acceptance
A set of examples from "Offline check": where we take them from, how many, how we label them, the threshold.
How we compare with manual work or with the option without the scaffolding.

## First stage
"Minimal start" from the card. What is not included in it and is postponed until the review.

## Operations
Owner. Where users say "wrong". Review date and sign.

## Open questions
Everything "unknown" from the card and decisions the spec does not make for the person
(stack, hosting, system names).
