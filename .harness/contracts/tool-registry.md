# Tool registry

Verified tooling candidates around the harness, with status discipline:
every row is a claim about an external tool, so it carries a status label
(see status marking in `.harness/AGENTS.md` Contracts). [DOC] = checked
against docs/releases at adoption time — never proof it runs in *our*
contour; [POC] = actually run here; [DECISION] = needs an owner decision.

| Tool | Status | Confirmed | Risks / requirements |
|---|---|---|---|
| Fleet meta-harness orchestrator (Omnigent-class) | [DOC] | Layer above multiple agent CLIs: composition (one-line harness/model swap in a portable agent definition), stateful meta-layer policies (cost budgets, permissions enforced before actions, invisible to the model), live session sharing/steering, per-run sandboxes (contracts/meta-harness.md) | Pilot only: pin version ≥ fixed release, forbid `sandbox: none`, set runner workspace explicitly, no untrusted shared bundles, CVE scan in CI. Runner advisories included RCE via shared bundles — treat as high-risk until hardened |
| Harness-evolution frameworks (outer-loop search over harness code) | [DOC] | Agentic proposer reads candidate code + scores + traces from a filesystem archive, proposes harness edits, evaluates; gains reported on public benchmarks, transfer across model families claimed for structural components | Evolution blindness to regressions [DOC]; benchmark overfit risk; run only behind the observability discipline in meta-harness.md (falsifiable predictions, hold-out aggregates, canary + rollback) — never as an autonomous publisher |
| Agent protocol (ACP-class) | [DOC] | Registry + editor/agent support exists | Feature parity across agents not guaranteed; check added MCP tools don't silently widen rights [POC required] |
| Trace/eval store (Langfuse-class) | [DOC] | Self-hostable, OTel-compatible | Z1 only, role-based access, retention + masking decisions |
| Trace analysis for retro (HALO-class) | [DOC] | OTel traces, report for coding agent | Vendor-reported gains are not independent verification; usable against internal endpoint |
| Eval runner (Promptfoo-class) | [DOC] | Evals + CI integration | Vendor risk: pin version, keep graders independent of the package |
| Model providers | [DOC] | API models change silently (retired versions reroute) | Pin exact version per trace; evals need self-host or pin; no independent benchmarks assumed |
| Indexed code graph MCP (CodeGraph-class) | [DOC] | AST graph + call paths + blast radius, local | Resident-context cost on long sessions (retrieval-pipeline) |
| Judged semantic search (Jev-class) | [DOC] | Behavior search via external judge | Chunks leave the perimeter — allowlist or local judge only |
| Terminal agent multiplexer (herdr-class) | [DECISION] | Agent-aware panes, socket API | License is AGPL/commercial (canonical repo differs from early links) — legal decision before any corporate use |

| Code-navigation MCP (LSP-backed) | [DOC] | Symbol-level navigation over MCP | Tool/file permissions per contour; index stays local |
| Documentation MCP (versioned library docs) | [DOC] | Pinned-version library documentation lookup | Pin versions and allowed domains; read-only by design |

Rule: a tool enters the registry as [DOC] from docs alone, earns [POC]
only by running here, and drops to [UNVERIFIED] when a claim cannot be
checked against a primary source.
