# Business rules

Business rules are the rules of the domain, expressed as auditable contracts
and traced to specs. They are domain-specific (never harness logic), scoped
(not global), and every rule must be verifiable: by a test, an eval case,
or a policy gate.

## Rule record

Each business rule is a record, not prose buried in code:

```yaml
- id: BR-001            # stable id, referenced from specs and tests
  statement: <one declarative sentence, present tense>
  source: <who owns it: regulation, product decision, decision-record link>
  scope: <accounts/tenants/operations it applies to>
  verified_by: <test path | eval case id | gate name>
  on_violation: <refuse | escalate | log-and-continue> (default: refuse)
```

## Rules

- A spec acceptance criterion that encodes a business rule references its
  rule id; a rule without a `verified_by` is a finding, not a rule.
- Rules live here / in the project-context folder, code references them —
  never the reverse (code is not the source of domain truth).
- Changing a rule is a decision: record it with a trigger, and
  the eval golden set gains/updates a case in the same change.
- Sensitive domains (payments, PII, regulated data) default `on_violation`
  to refuse and require approval per `routing.yaml` approval_gate.
- Rule conflicts resolve by scope specificity first, then by decision recency;
  unresolved conflicts escalate to a human — agents do not pick silently.

## Domain smell checklist (abstract — from demo analysis)

A senior-grade design removes ways to shoot yourself in the foot; a bare
agent writes working but unprotected code. Review against these smells
(implementation language stays in adapters; the smells are structural):

- **Primitive obsession**: domain values carried as raw strings/numbers
  (phone, email, money, ids) accept any input (`"hello world"` as a phone)
  and allow swapping same-typed fields (email ↔ phone compiles fine).
  Fix: typed value objects with validation at construction; the compiler/
  type system, not attention, prevents misuse.
- **Stringly-typed states**: lifecycle states as free strings invite
  invalid transitions by construction. Fix: sealed/algebraic state types
  where only legal transitions are constructible (data-oriented design).
- **Meaningless mutation**: generic setters (`setX`) hide *why* state
  changed and allow invalid sequences. Fix: named transitions
  (`changePhone`, `suspend`, `approve`) that encode the reason and guard
  preconditions.
- **Expected business errors as exceptions**: a foreseeable refusal
  (insufficient funds, duplicate) thrown as an exception mixes control
  flow with failures. Fix: typed result/error values for expected
  outcomes; exceptions reserved for defects.
- **Anemic entities**: objects as data bags with all logic elsewhere;
  invariants unenforceable. Fix: behavior on the entity, invariants in
  constructors/transitions.
- **Layer leakage**: entry points reaching through layers, domain depending
  on transport types. Fix per C4 container/component map; audited by the
  codebase-study audit protocol and (future) fitness gates.

Each smell found maps to a rule record above or is recorded as tech debt in
`.harness/state/` — audit findings are not left in chat.

## Domain invariant map (template — fill per domain)

Invariants are eval cases and gates, not wishes. The Domain Owner fixes
the mandatory list per task type; each row gets a verification mechanism.

| Area | Invariant shape | Verify by |
|---|---|---|
| Dates & periods | business date ≠ system date; backdated ops; period close; recovery after crash | scenario tests with controlled business date |
| Accounting-ish effects | debit = credit; no duplicates; balances match turnovers; reprocessing changes nothing; closed-period posts refused | SQL assertions, reconciliation |
| Calculations | rounding/kopecks rules, interest/penalties/fees, partial & early repayment distribution, multi-currency | golden dataset, property-based tests |
| Messaging | at-least-once delivery, duplicates, idempotency keys, transactional outbox, event order | redelivery + crash-between-write-and-send tests |
| Concurrency | two instances never process one operation; no lost updates or double charges; retry/backoff; deadlock behavior | concurrency integration tests; DB unique constraints as last line |
| Control | author ≠ approver; requirement → test → posting traceability; period closure | process + audit, not tests alone |

Two cross-cutting rules:

- **DB-level idempotency is the last line**: application-level checks are
  bypassable by crashes/concurrency — unique constraints + stable business
  operation keys + outbox decide. Never rely on Java-side checks alone.
- **Traceability chain**: requirement → contract → code change → test →
  business event → accounting effect. A finished feature is not closed
  until every mandatory requirement links to implementation + evidence
  (`not applicable` needs written justification).

## Verified domain facts

Rules rest on facts. The factual substrate — what is true about the
domain, codebase, and tooling, with status and provenance — lives in
the verified-fact registry (`contracts/domain-facts.json`, format and
wiki formation in `contracts/domain-wiki.md`). A rule's `source` should
cite fact ids where the claim is factual; facts cite the rules they
affect via `affects`. Unsettled claims stay `[UNVERIFIED]` with a
decay trigger, usually a research item in `state/tech-debt.json` —
never promoted into a rule on confidence alone.

## Project rules

<!-- Fill per project: one record per rule, format above. -->
