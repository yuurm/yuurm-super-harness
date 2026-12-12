---
name: codebase-study
description: Study an unfamiliar codebase or audit an existing one. Use when onboarding to a new repository, when asked how a subsystem/flow works, where to change something, or for a legacy audit (layer leakage, shallow modules, empty tests). Overview-then-zoom-in: tour, product story, architecture/schema maps, then domain deep-dives; findings land as localisation maps and tech-debt entries.
---

# Codebase study

Canon: this folder's `README.md` (protocol), `audit-template.md` (legacy
audit report), `localisation-map.md` (where things live), `templates/`
(project-memory templates).

## Procedure

1. Overview first: repo tour at the highest level (entry points, major
   modules, data flow) before reading any single file in depth.
2. Product story: what the system does and for whom, in domain words —
   answers why before how.
3. Zoom in per question: schema/API/architecture maps for the touched
   area; domain reading rules apply (errors first, defaults are product
   decisions, enums are business rules).
4. Land the map: update `localisation-map.md` (where entry points, use
   cases, domain and adapters live) with a verified-at commit stamp.
5. For audits: report findings by type via `audit-template.md` into
   tech-debt entries; optionally prove the target shape with a bounded
   rewrite on a separate branch.
6. Close the session: end-of-session note into state handoff; stale map
   entries are findings, not background noise.
