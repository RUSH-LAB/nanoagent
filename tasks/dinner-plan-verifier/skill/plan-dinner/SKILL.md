---
name: plan-dinner
description: Work out the latest time a home cook can start making a dinner so every dish is ready on time, or say that it cannot be done.
---

# When to start cooking dinner

Someone tells you what they are cooking, when they want to eat, when they can start, and their kitchen. Work out the latest time they can start and still have every dish ready, or that no plan works.

## What the cook tells you

- **Steps.** Each dish is a few steps, each with its length in minutes. A step either needs the cook's hands (chopping, stirring, searing) or runs by itself (baking, simmering, boiling). A step that follows another starts only once that one has finished.
- **Equipment.** A step happens in an oven at a temperature, on a burner, or on the counter with no equipment.
- **Ready window.** Each dish's last step must end within a window before serving: "rests 10 to 30 minutes" means it ends at least 10 and at most 30 minutes before serving; "within 5 minutes" means 0 to 5 minutes before. A dish with no stated window ends exactly at serving.
- **Times.** When they want to eat (serving), and the earliest they can start (when they get home, say).
- **Kitchen.** How many ovens and burners, and how long an oven takes to heat to each temperature from cold, and to change from one temperature to another (either way).

## The rules

- There is one cook, who does one hands-on step at a time. Steps that run by themselves need no cook.
- Each oven and each burner holds one dish at a time, so two dishes never share an oven or a burner at once.
- Ovens start cold. Before a bake at a temperature the oven is not already at, the oven heats or changes temperature for the time the cook gave; this occupies the oven, needs no cook, and ends exactly when the bake starts. After a bake the oven stays at that temperature.
- Everything, oven heating included, happens between the earliest start and serving.
- The **start** is the moment the first thing happens: the first step or the first oven heating, whichever is earlier. Find the plan whose start is as late as possible.
- If no plan fits every rule, the dinner is not possible.

A small script that tries every order of the steps on the cook, each oven and each burner is the reliable way to be sure of the latest start.

## Output format

Explain the plan briefly (what starts when), then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, holding exactly one line: `Start: HH:MM`, the latest start in 24-hour time with two digits each (for example `Start: 16:05`), or `Start: not possible` when no plan works.

```
<answer>
Start: 16:05
</answer>
```
