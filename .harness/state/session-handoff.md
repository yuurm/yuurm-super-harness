# Session handoff

Write this at the end of every working session that changed state. The next
session (human or agent) starts here. Keep it factual: links over prose.

## Goal of the session

- <one sentence>

## Done

- <what was completed, with artifact paths>

## In progress

- <feature id from feature_list.json, current playbook step, what remains>

## Blockers / decisions needed

- <none, or the exact question with context and options>

## Verification status

- `bash scripts/verify.sh` — pass/fail (output excerpt if fail)
- `bash scripts/check-policy.sh` — pass/fail
- `bash scripts/eval.sh` — pass/fail

## Next action

- <the single next step, phrased as a task-contract-ready instruction>
