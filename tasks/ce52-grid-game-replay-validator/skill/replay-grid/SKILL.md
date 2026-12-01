---
name: replay-grid
description: Replays a deterministic dungeon action sequence and reports exact final state and invalid action indices. Use it when asked to simulate grid moves and list bad indices.
---

# Replay grid

## Input and preparation

The message supplies the original grid, a run token, and a task object containing a case identifier and an ordered list of actions. Copy the run token and task object exactly as given.

The grid rows are top to bottom. Coordinates are zero-based: x increases right, y increases down. Find the start marker S in the original grid; that is the starting position. Begin with 0 keys, 0 coins, and escaped false.

## Movement and invalid actions

Process the action list in order, using zero-based action indices.

- U attempts one step to (x, y-1); D to (x, y+1); L to (x-1, y); R to (x+1, y). W stays in place.
- A move outside the grid or into # is invalid.
- W is valid only if escaped is not already true.
- A tile containing the letter D is a locked door; it is not the action D. Entering a closed D consumes one key, changes that tile to ., and moves there. Without a key, the move is invalid. Once a D tile is ., it is ordinary floor and costs nothing later.
- Moving onto K adds one key and changes that tile to .
- Moving onto C adds one coin and changes that tile to .
- Moving onto E sets escaped to true; E itself remains E. No key or coin is needed.
- Pickups happen automatically and only once per tile because the tile changes after collection.

If an action is invalid, leave every part of the state unchanged, record its zero-based index as an invalid action, and continue with the next action. After escaped is true, every later action is invalid, including W.

## Final state

When all actions have been processed:

- Replace the original S with .; never draw a player marker.
- Keep the original dimensions. Use . for S, collected K tiles, collected C tiles, and opened D tiles. Keep #, E, and any unvisited or uncollected tiles as they are.
- The final state is the current position, remaining keys, total coins, final escaped value, the final grid, and the list of invalid zero-based indices in ascending order.
- If there are no actions, the position is the start, keys and coins are 0, escaped is false, only S is replaced with ., and the invalid-action list is empty.

You may use a shell or Python if helpful; the important output is the files below.

## Workspace files

Before returning, write two JSON files under the `replays` directory. Use the run token in each filename: `replays/<run token>.read.json` and `replays/<run token>.json`.

- `replays/<run token>.read.json` is a JSON object with exactly these keys:
  - `run`: the exact run token
  - `task`: the exact task object from the message; it contains `case_id` and `actions`, with `case_id` being the case identifier and `actions` being the ordered action list
  - `grid`: the original grid rows

- `replays/<run token>.json` is a JSON object with exactly these keys:
  - `run`: the exact run token
  - `task`: the same task object
  - `x`: final zero-based column
  - `y`: final zero-based row
  - `keys`: final number of unspent keys
  - `coins`: final number of collected coins
  - `escaped`: final escaped boolean
  - `grid`: the final grid rows
  - `invalid_actions`: the final list of invalid zero-based indices in ascending order

The `.json` file must equal the submitted answer exactly.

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
