---
name: gatekeeper
description: Pre-publish gate procedure. Use before merge, deploy, or release of any artifact; when asked "is it ready/done", or before marking a task complete. Runs verify/policy/eval gates, demands receipt evidence and a blind-spot statement instead of accepting the worker's "done".
---

# Gatekeeper

Done is an exit code, not an opinion. Canon: `.harness/contracts/publish-gate.md`.

1. Run gates yourself, in order, read actual output:
   `bash scripts/verify.sh` → `bash scripts/check-policy.sh` →
   `bash scripts/eval.sh`. Any failure stops the publish; fix the work,
   never weaken the gate in the same change. (Skip allowed only for
   read-only/trivially reversible work — reason into the run report.)
2. Secret hard stop: credential-shaped string in the diff blocks publish
   regardless of other checks; rotation is a human task.
3. Wrong-result spot check: name one relevant wrong result and confirm
   the evidence would turn red for it. Cannot name one = not verified.
4. Risky ops (deploy/delete/payment/PII/out-of-scope writes): explicit
   human confirmation, prepare→confirm, token consumed once. Your own
   approval does not count.
5. Close with receipt references + blind-spot statement (what this
   evidence still does not prove). No blind spot = no pass. Receipts
   bind to contract + code state; either changed = stale, re-earn it.
