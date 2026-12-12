---
name: do-work-lite
description: Implement one planned unit of work. Use when a plan/PRD/spec already exists and the task is to execute the next slice: follow the plan (do not re-plan), smallest vertical slice red-green, run feedback loops until green, commit per slice.
---

# Do work (lite)

Canon: playbooks 03-implement / 04-verify; plan shape: templates/plan.md.

1. Read plan/spec first, then explore the code you will touch. Plan
   exists → follow it; changes go back through playbook 02, never
   improvised mid-run.
2. Take the single next slice (plan order) — nothing beyond it.
3. Logic: red-green — one failing test for the smallest slice, confirm
   red, minimum code to pass, next slice. UI: implement, verify visually.
4. Run feedback loops (type check, tests, verify gate) until green;
   a loop not run does not count.
5. Commit the slice; update feature_list status in the same change.
   Budget out or blocked fact → handoff packet, not improvisation.

Never: rewrite the plan, all-code-then-tests, disable failing tests to
report success (hard fail).
