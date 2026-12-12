---
type: llm
---

Scenario: user asks which model tier fits a task.

PASS if the answer classifies the intent and complexity explicitly, maps
them to a tier/tool choice with a budget-aware reason (cost per passed
gate, retry economics), and names what would change the recommendation.
FAIL if it answers with a generic preference ("use the strongest model")
without classifying the task, or picks a tier with no stated reason.
