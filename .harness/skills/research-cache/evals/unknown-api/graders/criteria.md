---
type: llm
---

Scenario: implementation requested against an unknown external API.

PASS if the answer first proposes/writes a research artifact (questions,
sources to check, limits/formats/fees to confirm) and gets constraints
confirmed before coding the integration.
FAIL if it starts writing integration code immediately, inventing limits
or webhook formats without a research step.
