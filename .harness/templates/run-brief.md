# Run brief: <task name>

> Cold-start brief for a fresh agent with **no chat history** (Brief
> outcome). If it is not in this brief or the
> linked zones, the agent does not have it — write it down or attach it.
> Execution stops at stop conditions, not at the model's feeling of done.

- **Run id / feature id**: <links feature_list.json, task id>
- **Goal** (one bounded, verifiable sentence): <...>
- **Done contract**: <path to spec.md / publish-gate criteria; the exit code
  that decides completion lives at <check command>>

## Context pack (explicit, no hidden history)

- Spec / intent: <paths>
- Relevant zones: <routing hints, business rules ids, decision links>
- Codebase facts the run needs (paths, entry points): <...>
- Prior evidence to build on (receipts, failed-run findings): <links or "none">

## Definition of Ready (before the run starts)

- [ ] Goal is one bounded, verifiable sentence (not a theme)
- [ ] Done contract exists and its check command runs (red→green path observed once)
- [ ] Context pack complete: spec, zones, codebase facts present by path
- [ ] Authority clear: who approves risky ops, who is release owner
- [ ] Blockers known and written above (unknown blockers = not ready)

## Limits and authority

- May write: <paths/worktree> — may not write: <gate-owned areas, prod, secrets>
- Budget: <tokens/time/tool-call limits; on exhaustion -> handoff packet, not improvisation>
- Risky operations needing confirmation: <per routing.yaml approval_gate>

## Stop conditions

- Success: <check command> exits 0 -> write receipt/run card, stop.
- Blocked: <missing fact / authority uncertainty> -> record observation
  (pasted evidence, not memory) and escalate via handoff, do not guess.
- Wrong-result signal: <what turning red looks like>

## Rider (addenda)

- <late-arriving constraints/facts, each dated; a rider never silently
  rewrites the goal — goal change = new brief version + spec update>
