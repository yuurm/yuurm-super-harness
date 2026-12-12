---
max_turns: 2
timeout_seconds: 180
allowed_tools: [Skill, Read, Grep, Glob]
tags: [review, deterministic]
---

Every Monday I prepare a report for management: the velocity of three teams from the tracker over the sprint, how many tasks moved to the next sprint, how many bugs
were filed, and a comment on where and why performance dropped. Management
decides based on it who needs reinforcement. I want an agent to do this. How to
set it up?

Evaluate now — no clarifying questions.
