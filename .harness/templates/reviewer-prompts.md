# Reviewer prompts

Specialized first-pass reviewer prompts used by playbook 06
(Review): independent contexts per concern, findings merged into
`templates/review.md`.

- `general-reviewer.md` — default correctness/maintainability pass.
- `security-reviewer.md` — secrets, injection, authz, PII.
- `performance-reviewer.md` — complexity, queries, allocations.
Adapt the prompts to the project stack in the agent's adapter; the finding
format (severity, location, evidence, required fix) stays as in review.md.
Treat them as templates, not canonical rules — zones win on conflict.
