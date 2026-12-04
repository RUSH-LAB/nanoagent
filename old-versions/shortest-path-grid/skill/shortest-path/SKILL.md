---
name: shortest-path
description: Finds a cheapest path across a weighted grid with walls, and says when none exists. Use it when asked for the lowest-cost route from a start to a target.
---

# Shortest path

## Task

You are given a rectangular grid, a start cell, and a target cell. The grid’s rows are strings: each character is either a digit 0-9, the cost of entering that open cell, or `#` for a wall. Find a path from the start to the target with the smallest possible total cost, or determine that no such path exists. The data is supplied in your message; no other data source is needed. Use your own tools, such as a shell or Python, as you like.

## Grid and cells

- Rows are numbered from 0 at the top; columns are numbered from 0 at the left.
- A cell is identified by its row and column.
- The digit in a cell contributes to the cost whenever the path contains that cell.
- A wall cell cannot be entered.

## Valid paths

- A path starts at the start cell and ends at the target cell.
- Each move goes one cell up, down, left, or right; diagonal moves are not allowed.
- A path may not go off the grid, may not enter a wall, and may not visit a cell more than once.
- If the start and target are the same cell, the valid path is just that cell.
- The cost of a path is the sum of the digits of every cell on the path, including the start and target.
- The cells of the path are in order from start to target inclusive, with consecutive cells exactly one move apart.

## Finding the minimum

- Find the minimum-cost path, not necessarily the one with the fewest moves. A longer path can be cheaper if its cells have lower digits.
- Use Dijkstra’s algorithm or an equivalent approach. Since all cell costs are nonnegative, Dijkstra’s algorithm finds the minimum total cost.
- If multiple paths have the same minimum cost, any one of them is acceptable.
- If the target is not reached after exploring every cell reachable from the start, no path exists; the correct result is no path, with an empty path and no cost.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "puzzle_id": "<one of warmup-3x3, single-cell, start-is-target, one-row, one-column, next-door, all-zero, all-ties, detour, toll-gate, zero-corridor, spiral, reverse-corners, walled-target, boxed-start, split-board, gen-5x5, gen-6x6, gen-7x7, gen-7x7-low-costs, gen-8x8, gen-8x8-dense-walls, gen-9x9, gen-10x10, gen-10x10-maze>",
  "reachable": <true or false: whether any path joins the start to the target>,
  "cost": <a whole number or null: the cost of the path>,
  "path": [
    {
      "row": <a whole number: row index, 0 at the top>,
      "col": <a whole number: column index, 0 at the left>
    }
  ]
}
```

Its fields:

- `puzzle_id` (one of `warmup-3x3`, `single-cell`, `start-is-target`, `one-row`, `one-column`, `next-door`, `all-zero`, `all-ties`, `detour`, `toll-gate`, `zero-corridor`, `spiral`, `reverse-corners`, `walled-target`, `boxed-start`, `split-board`, `gen-5x5`, `gen-6x6`, `gen-7x7`, `gen-7x7-low-costs`, `gen-8x8`, `gen-8x8-dense-walls`, `gen-9x9`, `gen-10x10`, `gen-10x10-maze`): The puzzle's id, e.g. warmup-3x3
- `reachable` (true or false): Whether any path joins the start to the target
- `cost` (whole number or null): The cost of the path
- `path` (list): A cheapest path, every cell from the start to the target inclusive, each one move from the last; [] when unreachable
  - `row` (whole number): Row index, 0 at the top
  - `col` (whole number): Column index, 0 at the left
