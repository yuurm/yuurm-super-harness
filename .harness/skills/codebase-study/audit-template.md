# Legacy audit report (codebase-study protocol)

Run the same skillset that wrote the code over an existing service and
record findings as tech debt — do not just discuss them. One report per
service; findings land in `.harness/state/` as feature entries.

## Scope

- Service/repo: <path>
- Skillset version used: <from skills/registry.yaml>
- Branch/worktree note: audit is read-only unless a rewrite experiment is agreed

## Findings by type

| Type | Location | Evidence (file/class) | Impact | Debt entry id |
|---|---|---|---|---|
| Layer leakage (entry point reaches through layers; domain depends on transport) | | | | |
| Anemic model (data bags, logic elsewhere, invariants unenforced) | | | | |
| Primitive obsession (untyped domain values, swappable fields) | | | | |
| Meaningless mutation (setters without named transitions/guards) | | | | |
| Shallow module (interface ≈ implementation; pass-through layers the agent must trace file-by-file) | | | | |
| Empty tests (assert nothing / mirror implementation) | | | | |
| Hold-technology usage (vs contracts/tech-radar.md) | | | | |

## Optional: proof by rewrite

For one bounded slice, rewrite it with the skillset in a separate branch and
diff the result against the original. Demonstrating the target shape beats
explaining it — attach both versions, record the delta as debt entries.

## Outcome

- Debt entries created in `.harness/state/feature_list.json`: <ids>
- Standards gaps fed back into skills/tech-radar: <links>
