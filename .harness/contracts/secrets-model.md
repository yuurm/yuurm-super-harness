# Secrets model

Secrets are not part of the context. They are stored in a secret store and
accessed by adapters. Config files hold *references*, never values
(reference pattern: upstream spring-ai-banking app `application.yml` +
`config/SecurityConfig.java`).

## Model

- Secrets are stored in a secret store (secret store, cloud manager, env injection).
- Secrets are accessed by adapters, not by the harness zones.
- Secrets are not logged, not cached in context, not shared between agents.
- Secrets are rotated regularly; rotation is a human-owned operation.
- Secret *access* is audited (name, subject, outcome) — never the value.

## Config contract (fail-closed)

- Reference format: `${SECRET_NAME}` with **empty default for real secrets**.
  A missing secret fails startup loudly; it never silently defaults to a
  usable value.
- Non-empty defaults are allowed only in explicitly-local development
  profiles, and the policy gate flags credential-shaped defaults outside them.
- Authentication mechanisms are conditional adapters: exactly one enabled
  per profile, selected at deploy time. "All mechanisms off" is a
  configuration error in any non-local profile, not a fallback.
- Passwords/hashes: delegating encoder / hashed storage only; no plaintext
  comparison, no secrets in logs, URLs, or audit inputs (summaries only).
- Public surface stays minimal: health/readiness endpoints may be
  unauthenticated; everything else requires an authenticated caller
  (caller-context.md).

## Secretless sandbox access

When agent code runs inside a sandbox (Z2), the sandbox must never hold
the real secret [DOC][ARCH]:

- The agent receives **placeholder credentials**; the real value stays in
  the trusted parent (outside every sandbox read/write grant) and is
  attached by an egress proxy only on requests to exact allowlisted
  host/route pairs. Listing the egress route is part of granting the
  credential — no route, no attachment.
- **Deny-by-default environment inheritance**: the child process gets a
  minimal declared base plus explicitly named passthrough variables.
  Ambient host credentials must not leak into the sandbox by inheritance;
  every needed variable is declared per agent, and the declaration is
  auditable.
- Proxied credentials are **short-lived and refreshable** by the parent
  (token brokers on sockets, refreshed before expiry); placeholders stay
  constant while values rotate underneath.
- A sandbox that cannot enforce this shape for a requested credential
  fails closed at launch instead of falling back to handing over the
  real secret.

## Adapter contract

- Adapter provides a secret store interface.
- Harness requests secrets by name, not by value.
- Adapter returns secrets by value, only to the requesting caller, only
  for the declared purpose; scope is checked against caller authorities.
- Adapter logs secret access (name/subject/outcome), not secret value.
- The deterministic policy gate (`scripts/check-policy.sh`) is the first
  line: credential-shaped strings in the repo block publish regardless of
  store-side controls (publish-gate.md, secret hard-fail step).
