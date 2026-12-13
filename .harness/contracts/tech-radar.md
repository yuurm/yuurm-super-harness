# Tech radar

Executable technology radar as a single markdown source of truth in the
repo — not a wiki page. A radar that lives outside the code dies the next
day; a radar in `.harness/` is loaded by every agent session and checked by
gates. Kept stack-free: rows below are filled per project.

## Statuses

- **adopt** — approved default for new work in its scope.
- **trial** — allowed for new work, evaluation in progress, owner named.
- **assess** — under evaluation; no new adoption until reviewed.
- **hold** — do not introduce into new code; existing usage is tracked
  migration debt with a named replacement and deadline.

## Entry record

| Technology / practice | Status | Scope (all services / named) | Since | Justification (why, decision link) | Replacement / alternative | Owner | Review by |
|---|---|---|---|---|---|---|---|
| `<example capability, concrete name per project>` | trial | backend services | 2026-01-01 | `<decision + record id>` | `<incumbent with adopt status>` | `<team/person>` | `<date>` |

Rules per entry: a status is a decision — justification and owner are
required, "we use it because we use it" is not a justification. `hold`
without a replacement is incomplete: name what to use instead.

## Evaluating before adopt (scorecard, not a phrase)

`trial → adopt` requires a scored evaluation recorded with the entry —
one justification sentence is not an evaluation. Score each axis
(fit for the stated scope, maturity/ecosystem signals, total cost,
migration cost and reversibility, lock-in/risk), name the evidence per
axis (benchmarks, prior use, docs), and let the weakest axis drive the
decision discussion. A `hold` verdict from the scorecard names the
incumbent that stays adopt.

## How the radar executes

- **Agent reminder**: new code introducing a `hold` technology is a review
  finding before merge (reviewer prompts, playbook 05); the agent must
  surface the entry instead of quietly adopting it.
- **Version sweep**: one query/command aligns dependency versions across
  projects to `adopt` versions — the radar is the input, projects are the
  targets. Drift from `adopt` versions is reported, not silently fixed.
- **Expiry**: `trial`/`assess` entries carry a review-by date; overdue
  entries are findings in the cost/verify report until re-decided.
- **One place of truth**: decisions are recorded here in the
  same change; wiki copies, if any, are generated from this file or deleted.
- **Change loop**: when the team re-decides, edit this file; agents work
  to the new statuses from the next session — no redeploy of instructions.

## Project radar

<!-- Fill per project: one row per technology/practice decision. -->
