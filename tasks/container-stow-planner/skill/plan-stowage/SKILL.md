---
name: plan-stowage
description: Find every swap of two containers that turns a broken deck stowage draft into a plan that keeps all the stowage rules.
---

# Fixing a deck stowage draft by one swap

A small feeder ship carries containers on deck in four stacks of up to three tiers. A planner's draft places every container of the loading list, but it breaks some stowage rule. Find every swap of two containers (each takes the other's slot, everything else stays where the draft has it) after which the plan breaks no rule.

## The deck

- Stacks 1, 2, 3 and 4 stand in one row across the ship. Stacks 1 and 2 are the port side, stacks 3 and 4 the starboard side.
- Each stack has tiers 1 (bottom), 2 and 3. A slot is one stack and tier and holds one container.
- Two stacks are neighbours when their numbers differ by 1: 1 and 2, 2 and 3 (across the centreline), 3 and 4. No other pairs are neighbours.

## The files

- `loading_list.csv`: one row per container: `Container No.`, `ISO Type`, `Gross Weight (t)` in tonnes, `POD` (port of discharge) and `IMDG Class`. A container with an IMDG class is **hazmat**. A container whose ISO type has `R` as its third character (such as `22R1`) is a **reefer**. All others are dry.
- `draft_plan.csv`: one row per container: `Container No.`, `Stack`, `Tier`.

The planner tells you the port rotation (the order the ship calls at the discharge ports), the reefer plug slots, the stack weight limit and the port/starboard balance limit.

## The rules

"Above" means anywhere higher in the same stack, not only directly on top.

- **No floating.** A container in tier 2 or 3 has a container in the slot directly below it.
- **No restow.** No container is above one that is discharged at an earlier port of the rotation. Containers for the same port may be stacked in any order.
- **No crush.** No container is above a lighter one. Equal weights may be stacked.
- **Reefer plugs.** Every reefer is in a reefer plug slot.
- **Hazmat separation.** A hazmat container is never in the same stack as a reefer (at any tier), and never in a neighbouring stack at the same tier as a reefer. A neighbouring stack at a different tier is fine.
- **Stack weight.** Each stack's total weight is at most the stack weight limit; exactly the limit is fine.
- **Balance.** The difference between the port side's total weight (stacks 1 and 2) and the starboard side's (stacks 3 and 4) is at most the balance limit; exactly the limit is fine.

## Method

Try every pair of containers in the draft: swap their slots and check the resulting plan against every rule. A short Python script is the reliable way. Keep every swap whose plan breaks nothing.

## Output format

Say briefly what the draft breaks and how the swap fixes it, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, holding one line per swap that fixes the draft: `Swap: <container> and <container>`, the two container numbers exactly as in the files, the alphabetically earlier first, and the lines sorted alphabetically. If no single swap fixes the draft, the one line is `Swap: none`. For example:

```
<answer>
Swap: CAIU2317768 and TGHU7310204
</answer>
```
