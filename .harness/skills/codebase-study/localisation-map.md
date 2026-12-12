# Change-localisation map (codebase-study artifact)

A one-page map of "where things live" so an agent (and a new engineer)
finds the right module on the first try instead of hallucinating structure.
Predictable placement lowers hallucination: use-cases, repositories and
entry points in stable, named locations.

```markdown
# Localisation map — <service>
Last verified: <date> · commit <hash> | Skillset: <version>

## Entry points (transport)
- HTTP handlers: <path pattern>
- CLI / workers / consumers: <path pattern>

## Use cases (application logic)
- <capability> -> <module path>

## Domain
- Aggregates / entities: <path>
- Value objects & rules: <path> (see contracts/business-rules.md)

## Persistence
- Repositories / ports: <path>
- Adapters implementing ports: <path>

## Cross-cutting
- Errors & codes: <path> (check contracts/tech-radar.md holds)
- Config: <path>
```

Rules: keep it factual (paths that exist — verify with the retrieval
pipeline, cite them); update it in the same change that moves code; if a
change cannot be localised from this map, that is a finding (structure
drift), recorded as tech debt per audit-template.md.
