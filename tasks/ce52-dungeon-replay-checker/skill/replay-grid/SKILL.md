---
name: replay-grid
description: Replays a deterministic dungeon action sequence and reports the exact final state and invalid-action indices. Use it when asked to resolve a grid-level action list.
---

# Replay grid

## Job

You are given the original dungeon grid rows, the start marker in that grid, a list of actions, and a run token. Replay every action in the given order and compute the exact final state.

Use the supplied data exactly as provided. You may use a shell or Python to track the state; no special tools or pre-existing files are needed.

## Coordinates and starting state

- Coordinates are zero-based: `x` is the column and increases to the right; `y` is the row and increases downward.
- The initial position is the cell containing `S`.
- Initially there are 0 keys, 0 coins, and escaped is false.

## Action meanings

- `U`, `D`, `L`, and `R` move one cell up, down, left, and right respectively.
- `W` waits in place and is valid unless escaped is already true.
- Moving outside the grid or into `#` is invalid.
- A `D` tile is a locked door. It is not the same as the action `D`.
- Entering a locked door requires at least one key. If you have a key, consume one key, enter the tile, and permanently change it to `.`.
- Without a key, entering a locked door is invalid and consumes nothing.
- An opened door is ordinary `.` from then on and costs nothing to enter again.
- Entering a `K` tile adds one key and changes that tile to `.`.
- Entering a `C` tile adds one coin and changes that tile to `.`.
- Pickups happen automatically and only once per tile.
- Entering an `E` tile sets escaped to true. No key or coin is required, and the `E` tile remains `E`.
- Once escaped is true, every later action, including `W`, is invalid.

## Invalid actions

- Action indices are zero-based.
- An invalid action changes nothing: position, inventory, grid, and escaped all stay the same.
- Record the invalid action's index and continue with the next action.
- At the end, list precisely the invalid indices, in ascending order, with no duplicates.
- If the action list is empty, the invalid-action list is empty.

## Final state

- The final position is the zero-based column and row after processing all actions.
- The final key count is the number of unspent keys.
- The final coin count is the number of coins collected.
- The final escaped value is true if `E` was entered, otherwise false.
- The final grid keeps the original dimensions, walls, and unvisited tiles.
- Replace the start `S` with `.`.
- Replace collected `K` and `C` tiles with `.`.
- Replace opened locked doors with `.`.
- Keep `E` and `#` as they are.
- Do not draw the player on the grid, and do not keep `S`.
- With no actions, the final grid is the original grid except that `S` is replaced by `.`; keys and coins are 0, escaped is false, and the invalid-action list is empty.

## Files

Write two JSON files. Use the supplied run token exactly to form both paths.

- `replays/<run token>.read.json` must contain exactly:
  - `run`: the supplied run token
  - `task`: the supplied task object, containing:
    - `case_id`: the supplied case identifier
    - `actions`: the supplied list of actions
  - `grid`: the original grid rows, exactly as supplied

- `replays/<run token>.json` must contain exactly:
  - `run`: the supplied run token
  - `task`: the supplied task object, unchanged
  - `x`: final column
  - `y`: final row
  - `keys`: final key count
  - `coins`: final coin count
  - `escaped`: final escaped boolean
  - `grid`: final grid rows
  - `invalid_actions`: final invalid-action indices

The contents of `replays/<run token>.json` are the answer object; use that same object as the final answer.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value.

```json
{
  "run": "<string>",
  "task": {
    "case_id": "<one of tutorial, doors, boundary>",
    "actions": [
      "<one of U, D, L, R, W>"
    ]
  },
  "x": "<a whole number, not text: final zero-based column; increases right>",
  "y": "<a whole number, not text: final zero-based row; increases down>",
  "keys": "<a whole number, not text: unspent keys after automatic pickups and door openings>",
  "coins": "<a whole number, not text: coins collected, one per C tile>",
  "escaped": "<true or false, not text: true after entering E; all subsequent actions are invalid>",
  "grid": [
    "<string>"
  ],
  "invalid_actions": [
    "<a whole number, not text: integer>"
  ]
}
```

Its fields:

- `run` (text)
- `task` (object): Exact task input
  - `case_id` (one of `tutorial`, `doors`, `boundary`): Original bundled level
  - `actions` (list): 0 to 24 actions
- `x` (whole number): Final zero-based column; increases right
- `y` (whole number): Final zero-based row; increases down
- `keys` (whole number): Unspent keys after automatic pickups and door openings
- `coins` (whole number): Coins collected, one per C tile
- `escaped` (true or false): True after entering E; all subsequent actions are invalid
- `grid` (list): Final rows
- `invalid_actions` (list): Zero-based indices of invalid actions, ascending and without duplicates
