# Handoffs

Cross-harness task transfers live here as packets
(`<task-id>-<seq>.md`, template: `.harness/templates/handoff-packet.md`).

Triggers: token/session limit exhausted, capability gap (task needs a
specialist agent/model), cost-tier change, blocked state, user redirect.
Reasons are recorded in the packet and in the audit `routing` field
(routing.yaml `reroute.reasons`).

Rules:

- A packet is a snapshot: after writing it, the sender either stops the
  task or continues only via a new packet — two agents never co-own a task
  through chat history.
- The receiver starts from the packet + linked artifacts (spec, state,
  worktree branch), not from the sender's conversation.
- Completed packets stay as audit history; feature_list.json status is
  updated in the same change that creates/consumes a packet.
- Transport is interchangeable: file path in any harness, herdr
  `agent prompt` (see adapters/herdr), or headless CLI run. Acceptance is
  by verify gate + structured report-back, never by status polling.
