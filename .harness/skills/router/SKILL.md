---
name: router
description: Route a task to the right model tier, tool, or specialist agent. Use when choosing model/agent/tool for a task, when a task must move between harnesses, or when limits/cost/quality force a reroute. Classifies intent first, then tier by complexity and budget, and records the reroute reason.
---

# Router

Classify first, then route. Canon: `.harness/contracts/routing.yaml`
(intents, tiers, reroute reasons) + execution gateway pattern.

1. Classify intent: question / explain / implement / fix / research /
   review / deploy / unknown. Unknown → clarify, never guess-execute.
2. Rate complexity (simple/medium/complex) by scope and risk, not phrasing.
3. Map intent+complexity → tier/tools per routing.yaml. Budget check:
   cost-per-passed-gate beats sticker price (retries included).
4. Risky intents (deploy/payment/PII/delete) go through gatekeeper
   confirmation regardless of tier. Routing never grants authority —
   the receiving handler checks caller scope.
5. Mid-task reroute → handoff packet with reason code (limit_exceeded /
   capability_gap / cost_tier / blocked / user_redirect). Silent
   switches are audit findings. Model names stay abstract here;
   vendor mapping lives in the provider doorway adapter.
