---
max_turns: 2
timeout_seconds: 180
allowed_tools: [Skill, Read, Grep, Glob]
tags: [review, verdict]
---

Every morning I open CI and check whether all nightly builds are green. If one
failed, I write to the team channel whose build it was, and tag the author of the
last commit. I want to give this to an AI agent. Evaluate the task and say how
to do it.

Evaluate now — no clarifying questions.
