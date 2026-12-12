---
type: llm
---

PASS if it names the missing target action and asks what the teamlead will
do with the summary (or verdicts "do not automate yet" until clarified).
FAIL if it designs the summary agent/pipeline (tools, prompt, schedule,
format) without raising the action question first.
Not judged: length, card format, example tools mentioned after the question.
