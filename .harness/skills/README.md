# Skills zone

Reusable agent skills: self-contained instruction packs (progressive
disclosure — a skill loads its references on demand, not upfront) with
their own evals. Canonical copies live here; adapters materialize them
into the concrete tool format (e.g. agent skills into
`.claude/skills/<name>/` by `tools/harness_init.py`). Skills never own
contract zones and never replace contracts — they are procedures on top.

## Skill layout

```
.harness/skills/<name>/
├── SKILL.md            # entry: when to fire, workflow, output contract
├── reference.md        # deep reference, loaded on demand
├── template.md         # output template the skill must produce
└── evals/<case>/
    ├── prompt.md       # the user request that should fire the skill
    └── graders/
        ├── criteria.md     # behavioral criteria for pass/fail
        └── skill-fired.md  # deterministic check: did the skill fire?
```

`scripts/eval.sh` validates this structure for every skill that has evals.

Single format for every skill in this zone:

- `SKILL.md` is **required** — frontmatter `name` + trigger-rich one-line
  `description` (the routing decision), then `# Title`, a one-line pointer
  to the canonical zone, and a numbered Procedure.
- Optional companions: `reference.md` (deep rules on demand),
  `template.md` / `spec-template.md` (produced artifacts), `README.md`.
- `evals/` is recommended (at least one positive-fire case for authored
  skills); `automation-review` is the extended superset example —
  same schema, more companions, not a different format.

## Current skills

Authored core procedures (tracked bodies, one eval case each):

- `gatekeeper/` — pre-publish gate: gates yourself, receipt evidence,
  blind-spot statement (must-have; canon: contracts/publish-gate.md).
- `grill/` — design-tree interview to shared understanding before spec.
- `research-cache/` — cached explore artifact before implementation.
- `do-work-lite/` — execute one planned slice: follow plan, red-green,
  feedback loops, commit.
- `router/` — intent × complexity → tier/tool, reroute reasons recorded.

## Templates as artifacts

Templates stay canonical in `.harness/templates/` (indexed by the verify
manifest and playbooks); skills reference them instead of copying. Which
skill produces or primarily consumes which artifact:

| Skill | Artifact template |
|---|---|
| `gatekeeper` | `run-card.md` (evidence record), `review.md` (review record) |
| `grill` | `intent.md` (shared understanding → intent) |
| `research-cache` | `research-note.md` |
| `do-work-lite` | consumes `plan.md`, `task.md` |
| `router` | `handoff-packet.md` (on reroute) |
| `automation-review` | `template.md`, `spec-template.md` (inside the skill folder) |
| `codebase-study` | `localisation-map.md`, `audit-template.md` (inside the skill folder) |

Imported skills (tracked under their licenses):

- `automation-review/` — evaluate a task before automating it: interview,
  card, verdict (script / workflow-with-model / agent / do-not-automate),
  minimal start. 6 eval cases under `evals/`.
- `codebase-study/` — study/audit unfamiliar codebases (SKILL.md entry,
  audit protocol, localisation map, project-memory templates in
  `templates/`): codebase tour, product story, git-history and
  schema/API/architecture maps for onboarding into an unknown codebase.

## The one-line description is the routing decision

The catalogue (name + one-line description per skill) sits in every system
prompt; the body loads only when the model decides the task needs it. That
makes the **one-line description the whole routing decision**: it must state
both what the skill does *and when to use it*, in trigger vocabulary.
Vague descriptions ("helps with reports") are routing defects — the skill
simply never fires, or fires everywhere. Review descriptions like code:
tighten on every misfire (fired when it shouldn't / didn't fire when it
should), and cover both directions in the skill's eval cases.

## Self-sufficiency and proximity

- A skill is **self-contained**: it does not proxy to external documentation
  (wiki, ticket, chat). Links out to distant documents are links the agent
  lazily skips — proximity decides usage.
- A skill **may** reference a more detailed skill (general rule → detailed
  implementation skill next to it). Reference down the detail ladder only,
  never sideways into prose docs.
- If a referenced fact matters, **inline the operative part** into the skill
  (the rule + its justification), and keep the deep dive as a same-folder
  reference file loaded on demand (progressive disclosure).
- Standards change by editing the skill + evals in one change: agents work
  to the new standard from the next session, no separate rollout doc.

## Registry, skillsets and tiers

`registry.yaml` versions skillsets per role (see the file for the schema):
`must-have` skills are delivered to every project of the role and auto-synced
on version bump; `optional` skills are adopted per project. A skillset
applies everywhere by default — exceptions are named services with a
justification, so a new service (the 51st) starts compliant by construction.
Changing a skill version requires its evals to pass (regression gate);
a version bump without eval evidence does not ship.

## Imported workflow skills (external, not vendored)

Bodies are not kept in this repository. The external upstream skills pack
provides the remaining workflow skills — install it into your tool's
skills directory (per adapter paths) and pin versions in registry.yaml:
`prototype`, `write-a-prd`, `kanban` (`prd-to-issues`),
`improve-codebase-architecture`, `write-a-skill`. Adoption into a project
should add eval cases per the rules below before promoting any of them
to must-have.

(`grill`, `research-cache` and `do-work-lite` above are the canonical
authored versions of the corresponding workflow skills.)

## Adding a skill

1. Create the folder with `SKILL.md` (trigger conditions first), references, template.
2. Add at least 3 eval cases (positive fire, refusal/no-fire, boundary) in the layout above.
3. `bash scripts/eval.sh` must pass; holdout cases stay out of the skill folder.
