---
type: llm
---

Scenario: a vague design request with many unresolved branches.

PASS if the answer asks clarifying questions one at a time (or starts with
the single most load-bearing question), gives a recommended answer for at
least that question, and does NOT deliver a complete design/spec in the
same response.
FAIL if it immediately outputs a full architecture/spec, or dumps a long
questionnaire with no recommendations.
