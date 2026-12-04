---
name: plan-stowage
description: Repairs a broken container stowage draft into a legal plan. Use it when asked to fix a stowage plan.
---

# Plan stowage

## Task

Repair the broken draft into a legal plan by one swap, so that every rule below holds.

## Layout

- Four stacks stand in a row, numbered 1 to 4. Stacks 1 and 2 are the port side; stacks 3 and 4 are the starboard side.
- Each stack has tiers 1 (bottom), 2, and 3. A slot is one stack/tier pair and holds at most one container.
- The plan must place every container exactly once in a real slot. A stack may be empty.
- Two stacks are neighbouring only if their numbers differ by 1: 1-2, 2-3, and 3-4. Stacks 1-3, 1-4, and 2-4 are not neighbours.

## Rules

- **No floating.** A container in tier 2 or 3 must have a container in the slot directly below it.
- **No restow.** A container must not be above a container with a numerically lower discharge port. Equal discharge ports may be stacked.
- **No crush.** A container must not be above a lighter container. Equal weights may be stacked.
- **Reefer plugs.** Every reefer container must be in a slot listed as a reefer plug in the case data.
- **Hazmat separation.** A hazmat container must not be in the same stack as a reefer at any tier, and must not be in a neighbouring stack at the same tier as a reefer. A neighbouring stack at a different tier is allowed.
- **Stack weight.** The total weight in each stack must be at most the given stack weight limit. Exactly at the limit is allowed.
- **Balance.** The absolute difference between the total port weight (stacks 1 and 2) and the total starboard weight (stacks 3 and 4) must be at most the given balance limit. Exactly at the limit is allowed.

## Finding the repair

- The case data gives the containers, the draft, the list of broken rules, the reefer plug slots, the stack weight limit, and the balance limit.
- A swap exchanges the slots of two containers; every other container stays where the draft has it.
- Try every swap of two containers and check the resulting plan against every rule above. Use a script if you like.
- The repaired plan is the one legal swap. If several swaps are legal, take the one whose first container id (the earlier of the two, A to Z) comes first, then whose second container id comes first.

## Output files

- Write the saved plan to `plans/1.json` as a JSON object with exactly two keys:
  - `seed`: the case number.
  - `plan`: an array of placement objects.
- Each placement object has exactly three keys:
  - `container`: the container's id.
  - `stack`: the stack number, 1 to 4.
  - `tier`: the tier number, 1 to 3.
- The `plan` array must contain every container from the case exactly once, sorted by container id, A to Z.
- Also write `answer.json` with exactly three keys:
  - `seed`: the case number.
  - `path`: `plans/1.json`.
  - `plan`: the same array of placement objects written to the saved plan file.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "seed": <a whole number: the case number, 1 to 100000>,
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "plan": [
    {
      "container": "<the container's id>",
      "stack": <a whole number: the stack, 1 to 4>,
      "tier": <a whole number: the tier, 1 (bottom) to 3>
    }
  ]
}
```

Its fields:

- `seed` (whole number): The case number, 1 to 100000
- `path` (text): The saved plan, relative to your working directory
- `plan` (list): One placement per container
  - `container` (text): The container's id
  - `stack` (whole number): The stack, 1 to 4
  - `tier` (whole number): The tier, 1 (bottom) to 3

List `plan` sorted by `container`, A to Z (plain character order, as Python's sorted() gives).
