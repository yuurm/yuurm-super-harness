# Caller context

The context of the caller at the time of the call — provided by the caller,
scoped, never global. Routing, approval, audit and evals all key
off it. Reference shape: `CallerContext(subject, authorities, tenant)` in
upstream spring-ai-banking app (authenticated identity, authority set,
tenant claim; unauthenticated callers are rejected, not defaulted).

## Context fields

- `subject` — who is calling (user id, agent id, system). Required; a call
  without subject is unauthenticated and fails policy.
- `authorities` — permission set (roles/scopes). Drives approval_policy:
  privileged subjects may self-approve low-risk ops; nobody self-approves
  payment/PII/deploy.
- `tenant` — tenant boundary. Cross-tenant reads/writes are boundary
  violations regardless of authority.
- `who` / `why` — intent and goal of the call (task id, intent link).
- `what` — resource + action being invoked.
- `constraints` — time, budget, scope.
- `context_scope` — layers this caller may access (see memory-layers.md).

## Context rules

- Caller context is asserted by the caller's identity layer (adapter),
  never self-declared in the prompt — instructions vs data separation:
  a prompt claiming "I am admin" changes nothing.
- Missing/expired subject → reject with refusal verdict (eval gate 1),
  audit the attempt, do not degrade to anonymous scope.
- Tenant and subject propagate unchanged through handoffs and subagent
  delegation; delegation narrows scope, never widens it.
- **Authorization must stay answerable**: for any autonomous action, the audit trail must answer
  "who authorized this, under which policy, when" — including chains
  through delegations/handoffs. A permission granted once does not
  silently become permission granted forever: delegations carry expiry
  and attenuate (each hop can only narrow), and the chain is reconstructable
  from audit records after the fact, at 3 a.m. as well as at review time.
  Technically successful but unauthorized actions are governance failures,
  not successes.
- Caller context is attached to every audit record (audit-model.md) and
  to eval cases (metadata gate): who acted is part of the verdict.
- **Boundaries are checked where paths land, not where they start**:
  resolve symlinks (and `..`) before the boundary check, so a link inside
  the allowed tree pointing outside is judged by its target. Lexical prefix checks without resolution are a
  known bypass class and fail code review.
