---
name: plan-dinner
description: Plans the latest feasible cooking schedule for a dinner from a serving time and kitchen setup. Use it when asked when cooking should start.
---

# Plan dinner

## Job

For each request, produce one latest-feasible schedule for the given menu and kitchen. Place every recipe step exactly once inside the planning window. Work backward from the serving time. Make the earliest start time among all recipe steps and required oven changes as late as possible. If no schedule fits, the plan is infeasible.

## Time and window

- The serving time is given as whole minutes after midnight; all times are integer minutes after midnight.
- The planning window starts at the later of midnight and two hours before serving, and ends at the serving time.
- Every recipe step and required oven change must fit entirely inside that window.
- Finish windows are relative to serving time. For example, “finish 10–30 minutes before serving” means no later than 10 minutes before serving and no earlier than 30 minutes before serving.

## Menus and steps

The user gives the menu's steps: each step's id, its length in minutes, whether it needs the cook (cook-only or hands-on), whether it runs unattended in an oven at a stated temperature or on a burner, which step it must follow, and how long before serving it must finish.

## Resources

- The user gives the kitchen's ovens, each with its starting temperature, and its burners, by id.
- One cook is shared by all cook-only and hands-on steps. Unattended steps and oven changes do not use the cook.
- Each oven and each burner runs one activity at a time. A step may start as soon as its prerequisite has ended, the needed equipment is free, and, if it needs the cook, the cook is free.
- Assign each oven step to an oven and each burner step to a burner. Cook-only steps have no equipment (`null`).

## Oven changes

- When a bake needs a different temperature than the oven’s current temperature, insert a change on that oven ending exactly when the bake starts.
- Oven changes occupy the oven and do not use the cook.
- Use the change times the user gives; each applies in either direction.
- After a change or a bake, the oven’s current temperature is the temperature just used.

## Objective and feasibility

- Maximize the earliest start time among all recipe steps and required oven changes; that is, make the whole schedule as late as possible.
- Work backward from serving time, placing each step as late as its constraints allow, then move steps earlier only as needed to resolve cook or equipment conflicts.
- If no placement of all recipe steps and required oven changes satisfies the constraints, the plan is infeasible.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "plan": {
    "kind": "<one of schedule, infeasible>",
    "steps": [
      {
        "step_id": "<string>",
        "start_minute": <a whole number: integer>,
        "equipment_id": <text or null: assigned oven or burner ID, or null for a cook-only step>
      }
    ]
  }
}
```

Its fields:

- `plan` (object)
  - `kind` (one of `schedule`, `infeasible`)
  - `steps` (list or null): Required for schedule, null for infeasible
    - `step_id` (text): one entry per recipe step; oven changes are not listed
    - `start_minute` (whole number)
    - `equipment_id` (text or null): Assigned oven or burner ID, or null for a cook-only step
