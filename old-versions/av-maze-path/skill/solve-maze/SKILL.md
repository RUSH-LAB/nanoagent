---
name: solve-maze
description: Finds the shortest path through a maze, or proves none exists. Use it whenever a minimum-move route is needed.
---

# Solve maze

## Goal
Given the maze data in the message, find the shortest path from the start to the goal, or determine that the goal cannot be reached.

## Maze conventions
- The maze is a rectangular grid; rows are listed top first.
- `#` is a wall, `.` is open floor, `S` is the start, and `G` is the goal.
- A move goes one cell up (`U`), down (`D`), left (`L`), or right (`R`).
- No move may enter a wall or leave the grid. `S` and `G` are usable cells.

## Solving
- Use the data supplied in the message. You may use your own shell or Python tools to compute the answer.
- Find the minimum number of moves from `S` to `G`; any valid route that reaches `G` is not enough.
- Treat all moves as equal cost, so the shortest path is the one with the fewest moves.
- If more than one path has that shortest length, any one of them is acceptable; there is no tie-break.
- If `G` cannot be reached, report it as unreachable and supply no move sequence.

## Checking
- Replay the move sequence from `S`, applying each `U`, `D`, `L`, or `R` in order.
- Check that every intermediate cell is inside the grid and is not `#`.
- Check that the final cell is `G`.
- Check that no shorter sequence can reach `G`; for example, compare against a breadth-first search over the grid.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "reachable": <true or false: whether G can be reached from S at all>,
  "moves": "<the moves of a shortest path from S to G, one letter each (U up, D down, L left, R right), e.g. RRDDL; empty when G cannot be reached>",
  "gave_up": <true or false: true only if you could not solve it>
}
```

Its fields:

- `reachable` (true or false): Whether G can be reached from S at all
- `moves` (text): The moves of a shortest path from S to G, one letter each (U up, D down, L left, R right), e.g. RRDDL; empty when G cannot be reached
- `gave_up` (true or false): True only if you could not solve it
