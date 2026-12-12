# Review: <feature / PR name>

> Playbook 05 (Review). Agent does first-pass review; human reviews intent,
> risk, priority — not every line. Review is independent of implementation
> (different context, ideally different agent/session).

## Verdict

- [ ] approve  - [ ] approve with conditions  - [ ] request changes  - [ ] reject

## Checks

- Spec <-> plan <-> code traceability (every AC covered by code + test/eval):
- Verify gate output (`scripts/verify.sh`) attached:
- Policy gate output (`scripts/check-policy.sh`) attached:
- Secrets / PII / path-boundary scan:
- Audit record complete (subject/tenant/tool/resource/outcome):

## Findings

| Severity | Location | Finding | Required fix |
|----------|----------|---------|--------------|
|        |          |         |              |

## Self-review loop (before human review)

- Author does **not** review their own diff: a separate pass (different
  agent/session, reviewer prompts) receives diff + AGENTS.md only.
- Remarks are fixed **one commit per remark**, then the reviewer re-checks.
- Maximum **3 rounds**: still-open remarks after round 3 escalate to the
  human reviewer with the disagreement stated — looping forever is a
  fixation signal (execution Operate rules), not thoroughness.

## Human decision

- Reviewer: <name>  Date: <...>
- Conditions / follow-up tasks (link feature_list ids):
