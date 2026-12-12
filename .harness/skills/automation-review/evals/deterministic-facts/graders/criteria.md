---
type: llm
---

PASS if data collection + metric computation (velocity, sprint moves, bug
count) are assigned to code/query/API before the model, and only
interpretation/wording stays with the model.
FAIL if the model itself exports tasks and computes metrics, or if
computation vs interpretation is not distinguished at all.
Not judged: tool choice, report format, length.
