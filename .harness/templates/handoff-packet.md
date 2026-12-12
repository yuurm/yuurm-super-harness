# Handoff packet: <task-id>-<seq>

> Cross-harness transfer unit (execution layer, handoff-contract.md).
> Copy to `.harness/state/handoffs/<task-id>-<seq>.md`, fill, and hand to the
> receiving harness/agent by path — never by pasting into chat history.
> Transfer is state movement, not shared memory: the sender stops or
> explicitly re-enters via a new packet.

- **Task id / feature id**: <...>
- **From** (harness/agent/model tier): <...>
- **To** (harness/agent/kind): <...>
- **Reroute reason**: limit_exceeded | capability_gap | cost_tier | blocked | user_redirect
- **Budget consumed / remaining**: <tokens, turns, wall time>

## Goal and spec

- Intent/spec: <paths>
- Acceptance criteria remaining: <list with AC ids>

## State snapshot

- feature_list entry: <id + current status>
- session-handoff: <path or inline summary>
- Branch / worktree: <name + path>; dirty files: <list or "clean">
- Artifacts produced so far: <paths>

## Decisions already made

- <decision + evidence link> (do not re-litigate without new evidence)

## Open questions / blockers

- <fact needed, what was already tried>

## Next action (single, executable)

- <imperative instruction the receiver starts with>

## Report-back contract

- Receiver writes result to: <path> and/or sends structured report to parent
- Acceptance: verify gate in receiver branch (`bash scripts/verify.sh` exit 0)
  + run card update; status polling alone never accepts a handoff.
