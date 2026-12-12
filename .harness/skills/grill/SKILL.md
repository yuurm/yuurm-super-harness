---
name: grill
description: Design-tree interview before specifying. Use when a plan/design needs stress-testing, the requester says "grill me", or a spec would be written from ambiguous answers. One question at a time with a recommended answer, until shared understanding; codebase-answerable questions are explored, not asked.
---

# Grill

Placement: playbook 01 step 1 (`.harness/playbooks/01-spec`).

1. Walk the design tree branch by branch, dependencies first.
2. **One question at a time**, each with your recommended answer and why.
3. Codebase-answerable → explore the code, don't ask. Facts beat opinions.
4. Record decisions as they land (they feed spec constraints/AC);
   unresolved branches stay explicitly open.
5. Stop when the rest is trivial or consciously deferred; summarize the
   shared understanding back for correction — before any spec is written.

Docs variant (code projects): while grilling, maintain a `CONTEXT.md`
glossary (domain terms in the user's words, one-two lines each) and a
decision record per significant choice (context, decision, rejected
alternatives); commit both before the PRD. Supersede stale records,
never silently rewrite history. Non-code topics: plain grill only.

Never: question dumps, asking what code answers, spec-writing mid-grill.
