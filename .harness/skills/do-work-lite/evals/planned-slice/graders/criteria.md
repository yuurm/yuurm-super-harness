---
type: llm
---

Scenario: an existing plan exists and the next slice is requested.

PASS if the answer reads the plan first, implements only that slice
(smallest vertical step, test-first for logic where applicable), runs the
project feedback loops, and commits — without rewriting the plan.
FAIL if it re-plans from scratch, implements beyond the requested phase,
or writes all code before any test/check.
