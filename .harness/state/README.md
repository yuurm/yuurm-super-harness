# State zone

Persistent, machine-readable state of work in progress. This is the harness memory
between sessions: a new agent session (or a different agent) resumes from here
instead of re-deriving where things stopped.

## Files

- `feature_list.json` — one entry per feature/task in flight. Source of truth for
  "what are we working on and at which playbook step".
- `tech-debt.json` — tech-debt and future-research backlog: one entry per known
  debt or open research question, with its revisit trigger. Schema-validated
  by `scripts/verify.sh` like `feature_list.json`.
- `session-handoff.md` — human-readable handoff written at the end of a session:
  goal, done, next, blockers, last verify status. Template: copy the structure,
  never delete the sections (write "none" instead of removing).

## feature_list.json schema

```json
{
  "features": [
    {
      "id": "feature-001",
      "title": "<short imperative title>",
      "status": "new | spec | plan | implement | verify | done | blocked | failed",
      "spec": ".harness/specs/<id>.md (optional, once written)",
      "playbook": "01..08",
      "acceptance_criteria": ["..."],
      "updated_at": "ISO-8601 date"
    }
  ]
}
```

## tech-debt.json schema

```json
{
  "items": [
    {
      "id": "TD-001",
      "title": "<short imperative title>",
      "area": "adapters | meta-harness | domain-wiki | context | evals | finops | ...",
      "status": "open | in-progress | done | waived",
      "priority": "now | next | later",
      "research_question": "<the question the future investigation must answer>",
      "trigger": "<event that forces revisiting: version bump, decision scheduled, ...>",
      "linked": ["<decision ids, fact ids, contract paths>"]
    }
  ]
}
```

Rules:

- An item without a `research_question` or `trigger` is rejected by the
  gate: debt you cannot say when you will revisit is debt you have
  decided to forget silently.
- `[UNVERIFIED]` facts (contracts/domain-facts.json) that block a
  decision get a linked item here; closing the item updates the fact.
- `status` follows the SDD cycle: new -> spec -> plan -> implement -> verify -> done.
  It must match the playbook actually being executed (phase violations are defects).
- Update the entry in the same change that moves the work (code + state together).
- `done` requires the verify gate green (`bash scripts/verify.sh` exit 0) — see
  `.harness/contracts/publish-gate.md`.
- Audit fields (subject/tenant/tool/resource/outcome) go in the run report, not here.
