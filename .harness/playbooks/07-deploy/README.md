# Playbook 07 — Deploy

Deploy the task.

## Steps

1. Run publish gate.
2. Deploy the artifact.
3. Run post-deploy checks.
4. Run evals on the deployed artifact.
5. Produce the deploy report.
6. **Feature retro** (short, after deploy — the AI SDLC closes here, not at
   merge): what surprised us, where the agent/checks/human loop leaked
   time or quality, and **one retained change** — a regression case, a
   strengthened check, or a skill/rule fix (compound loop,
   evals/regression-gate). Record it in the run card's Compound row;
   a retro without a retained change is a discussion, not a retro.

## Rules

- Deploy is a step, not a gate.
- Deploy is run after review.
- Deploy is auditable, not implicit.
- The retro is part of deploying the feature: no retro, no closure —
  the next feature starts from the retained change, not from memory.
- Placeholder: replace with your deploy implementation.
