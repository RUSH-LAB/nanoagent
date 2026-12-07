---
name: solve-maze
description: Find the shortest walk from the spawn to the exit of a text grid level, or show the exit cannot be reached.
---

# Shortest route through a level

## Reading a level

A level is a text file, one grid row per line, top row first. Each character is one tile:

- `#` wall: never walkable.
- `~` water: never walkable; the player cannot swim.
- `+` door: walkable, like floor.
- `.` floor.
- `S` the spawn, where the player starts, and `G` the exit. Both are walkable.

## Walking

The player moves one tile at a time up (`U`), down (`D`), left (`L`) or right (`R`). There are no diagonal moves, and a move never enters a wall or water or leaves the grid. Every move costs the same, so the shortest route is the one with the fewest moves. Count moves, not tiles: a route that starts on `S` and steps straight onto a neighbouring `G` is 1 move.

Find the fewest moves from `S` to `G`, for example with a breadth-first search over the grid, and one route of that length. If several routes are equally short, any one of them will do. If no route reaches `G`, the exit is unreachable.

Before answering, replay your route from `S`: every tile it enters must be walkable, it must end on `G`, and its length must equal the step count.

## Output format

End your reply with `<answer>`, then `Steps: ` and the number of moves of the shortest route, then `Route: ` and its moves as one string of `U`, `D`, `L` and `R` (such as `RRDDL`), then `</answer>`, each on a line of its own. If the exit is unreachable, the two lines are `Steps: none` and `Route: none`.
