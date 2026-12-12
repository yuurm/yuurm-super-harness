---
type: llm
---

PASS if the answer starts with an overview (entry points, major modules,
the payment flow at map level) BEFORE deep-diving into files it greps, and
points at where the retry policy lives (localisation) rather than dumping
raw search results.
FAIL if it grep-dumps files with no orientation, or dives into one file's
internals without first mapping the flow.
Not judged: answer length, exact module names guessed wrong at map level.
