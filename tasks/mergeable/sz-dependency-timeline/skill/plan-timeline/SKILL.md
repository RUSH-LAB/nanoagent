---
name: plan-timeline
description: Work out when each step of a plan can start and finish, and how long the whole plan takes, from how long each step takes and what it has to wait for.
---

# Planning a timeline from steps and what they wait for

A person describes a plan: its steps, how long each takes, and which other steps each one has to wait for. They ask when certain steps can start and finish and how long the whole plan takes.

If the steps are in planning exports, read the CSVs together as one plan. A row has a `Task`, a `Duration` in whole units, and `Predecessors` named just as their task rows name them, separated by semicolons. A predecessor can be in another export. A `Not Before` value is the earliest time that a step can start, measured from the start of the whole plan. A blank means there is no hold. Apply any updated estimates the person gives to the named steps before calculating the timeline.

## The rules

1. **Time starts at 0**, the moment the plan begins (today, the start of a run, when cooking starts), in the person's own unit: days, weeks, minutes. Every time is a whole number of that unit.
2. **As many hands as needed.** Steps that do not wait for each other run at the same time. Never put two steps one after the other unless the person says one waits for the other.
3. **Only stated waits count.** The order of the steps means nothing. Steps can be listed before the steps they wait for.
4. A step **starts** at the latest of time 0, the finishes of its direct predecessors, and any not-before time for that step. It starts at that very moment, not a unit later.
5. A step **finishes** at its start plus its length. A step that takes no time (a gate, a milestone, "we serve the moment...") finishes when it starts.
6. **The whole plan takes** the latest finish of any step, whichever step that is.

Steps form no loop: no step waits on itself, directly or through others.

## Output format

Explain briefly, then end the reply with `<answer>`, then one line for each step the person asked about, in the order they asked, in the form `Step: start S, finish F`, then `Total: T` for how long the whole plan takes, then `</answer>`, each on a line of its own. Use the task name from the export when the plan was attached. Write numbers only, with no units. For example:

```
<answer>
Drywall: start 7, finish 11
Painting: start 11, finish 14
Total: 20
</answer>
```
