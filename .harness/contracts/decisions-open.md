# Open decisions registry

Decisions that block or shape adoption, each with a named owner role.
A decision closes by recording it (decision record + trigger, per
AGENTS Contracts) — not by forgetting it. MVP (stage 1) must not start
before the gate decisions R1–R5 are answered.

| ID | Decision | Owner |
|---|---|---|
| R1 | Model placement and code access (which contour may see corporate code) | Security Owner |
| R2 | Large-model fate: self-host (major GPU footprint) or do not use | Platform + Security Owner |
| R3 | Concrete model/CLI versions in the corporate contour + update policy (incl. silent-swap pinning) | Platform |
| R4 | Multiplexer license (AGPL/commercial) — needed at all? | Legal |
| R5 | Trace storage: retention, masking, access | Security Owner |
| R6 | Meta-harness (hardened) vs thin own runner for MVP | Architect |
| R7 | Named owners: Eval Maintainer, Quality Engineering, Security Owner, Platform | Leadership |
| R8 | Quality Score weights + threshold; judge calibration | Quality Engineering |
| R9 | Fix or drop an unverifiable literature reference | Document author |
| R10 | Which data classes external providers may receive | Data Owner |
| R11 | Sufficient container/sandbox isolation level | Security Owner |
| R12 | Approval procedure for eval dataset and grader changes | Eval Maintainer + Governance |
| R13 | Mandatory domain invariants per task type | Domain Owner |
| R14 | Human approval depth per risk class R0–R2 | Engineering Governance |
| R15 | Value metrics and criteria for multi-agent transition | Tech Lead |
| R16 | Runner behavior on cancel and session recovery | Platform |
| R17 | Audit log immutability mechanism | Security + Platform |

Closed decisions move out of this table into the decision records they
produced; keep IDs stable for traceability from traces and run cards.
