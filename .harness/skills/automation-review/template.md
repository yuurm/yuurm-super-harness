# Task card before automation

A template for working without an agent. Fill it in yourself or together with
the team: the questions follow the same order in which the skill asks them.

## Questions in order

1. **Target action.** What will the person who receives the result do with it
   (not necessarily you)? What decision will they make? Or what will the system
   do itself and how will it be verified? Answers like "I will stay informed"
   and "so that it is visible" are not an action. If there is no action, stop
   filling it in: do not automate yet.
2. **Problem.** How much time or money does it cost now, and how often?
3. **Facts.** Where does the data come from? Are the needed figures computed by
   formulas? Does the source return everything: result limits, history depth,
   closed channels? How will you tell that the data arrived, rather than an empty
   result?
4. **Links.** How are records linked to each other: one person in different
   systems, task ↔ code ↔ discussion, deadlines, who was responsible?
5. **Procedure.** Are the steps the same every time, or is something different
   looked at each time? When is the work considered done?
6. **Context and memory.** What else needs to be known besides the data:
   definitions, past decisions, who is who? Where does it lie and who updates it?
   What needs to be remembered between runs, and where can it be fixed by hand?
7. **Result format.** In what form does the recipient need the result: text, a
   structure with fields, a change in a system? Are links to sources needed? What
   should be returned if the data was not enough? What will the code check before
   publication?
8. **Trigger.** When to launch: manually, on a schedule, on an event?
9. **Boundaries.** Will the automation change anything externally: write, grant,
   delete? What exactly, and what does an error threaten?
10. **Human in the loop.** Where does a decision necessarily be made by a person?
11. **Failures.** How will the system behave if a source is unavailable, a run
    crashed midway, or it launched twice?
12. **Offline check.** How will you make sure before launch that the result is
    correct? If there is no ground truth — every claim with a link to the source
    and spot-checking.
13. **Monitoring and feedback.** Where will people say "wrong" and who will review
    it? When and by what sign will you decide whether to keep the automation or
    switch it off?
14. **Owner.** Who will fix and maintain it?
15. **Rollout.** Who currently does this work or part of it, and do they know
    about the idea? How will their tasks change?

## Card

```
Task:

Problem:
Target action:
Facts:                → collected by code / a model is needed; links: what code glues together, what the model guesses; how we will tell that the data was enough
Context and memory:   what to know, who updates it; what to remember between runs — where and who edits it, or "not needed"
Result format:        form and mandatory fields; what the code checks before publication; what if the data was not enough
Boundaries and risks: what must never be done; who chooses the operation, who executes it
Failures:             how the system behaves — no data / crashed / launched twice
Offline check:        eval on real cases before launch
Cost:                 runs and the person's time on checking; unknown — measure at the start
Owner:
Rollout:              whose work we change, who to tell and when, at once or in stages

Verdict:
Simpler option:       and in what way it is worse
Scheme:               3–5 steps from the trigger to the decision, each with [code] / [model] / [human]; for an agent — when it stops
Write to the outside: what and where; who chooses the operation, who executes it
How it will die:      one or two failure scenarios in a month
Minimal start:
Review:               where people say "wrong", who reviews it; date and sign
```

Separate what is known, what is unknown, and what you propose: "Owner: not
assigned, proposed to appoint before the pilot". Do not fill in fields with
guesses.

Save the card next to other process decisions and open it on the review date.

## Verdict: no more complex than the action needs

The simplest option is the point of comparison, not a ready answer. Name it and
decide in what way it is worse.

- **Do not automate** — there is no action that will change because of the result,
  or it does not pay off: rare and quick by hand, and checking the result is not
  cheaper than doing it.
- **Script or ordinary alert** — everything is described by rules and formulas,
  and the data is clean. Fields filled by people break rules — then a model is
  needed.
- **Workflow with a model** — the steps are known, code drives the flow; the
  model works in one or several specified steps: interpret, formulate, match.
- **Agent** — the model itself chooses the steps. Its boundaries are held by
  permissions and code, not by the prompt. Specify the completion condition, the
  limit, and the moment of handover to a person.

## Minimal start

The smallest configuration that tests the main hypothesis. By default —
read-only only, manual launch, a person checks the result; as many sources as
needed for the check. Save the runs: successful and failed ones will be useful
as cases for the eval.
