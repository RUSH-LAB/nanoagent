---
name: plan-timeline
description: Work out when each step of a plan can start and finish, and how long the whole plan takes, from how long each step takes and what it has to wait for.
---

# Planning a timeline from steps and what they wait for

A person describes a plan: its steps, how long each takes, and which other steps each one has to wait for. They ask when certain steps can start and finish and how long the whole plan takes.

## The rules

1. **Time starts at 0**, the moment the plan begins (today, the start of a run, when cooking starts), in the person's own unit: days, weeks, minutes. Every time is a whole number of that unit.
2. **As many hands as needed.** Steps that do not wait for each other run at the same time. Never put two steps one after the other unless the person says one waits for the other.
3. **Only stated waits count.** The order the person tells the steps in means nothing. A step that waits for nothing starts at 0, even if it is mentioned last, and a step can be told before the steps it waits for.
4. A step **starts** at the latest finish of the steps it waits for directly, or at 0 if it waits for nothing. It starts at that very moment, not a unit later.
5. A step **finishes** at its start plus its length. A step that takes no time (a gate, a milestone, "we serve the moment...") finishes when it starts.
6. **The whole plan takes** the latest finish of any step, whichever step that is.

Steps form no loop: no step waits on itself, directly or through others.

## Output format

Explain briefly, then end the reply with `<answer>`, then one line for each step the person asked about, in the order they asked, in the form `Step: start S, finish F`, then `Total: T` for how long the whole plan takes, then `</answer>`, each on a line of its own. Write numbers only, with no units. For example:

```
<answer>
Drywall: start 7, finish 11
Painting: start 11, finish 14
Total: 20
</answer>
```
