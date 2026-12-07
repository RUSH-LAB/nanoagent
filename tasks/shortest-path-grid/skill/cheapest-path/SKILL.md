---
name: cheapest-path
description: Find the cheapest route across a grid of cell costs with walls, from a start cell to a target cell, or say that none exists.
---

# Cheapest path on a grid

The grid comes as `grid.txt`, one row per line. Each character is a digit 0 to 9, the cost of that open cell, or `#`, a wall. Rows count from 0 at the top and columns from 0 at the left; a cell is (row, col).

## Paths

- A path goes from the start cell to the target cell, one move at a time up, down, left or right. No diagonal moves.
- It never leaves the grid, never enters a wall and never visits a cell twice.
- Its cost is the sum of the digits of every cell on it, the start and the target included.
- If the start is the target, the path is just that cell.

## The cheapest path

Find the minimum cost over all paths, not the path with the fewest moves: a longer path through cheap cells can beat a short one through expensive cells. Dijkstra's algorithm finds it, as all costs are nonnegative; a greedy walk that always steps to the cheapest neighbour does not. If several paths share the minimum cost, any of them is fine. If the target cannot be reached at all, there is no path.

## Output format

End your reply with `<answer>` on a line of its own, then `Cost: ` and the minimum cost, then `Path: ` and the cells of one cheapest path in order from start to target, each as `(row, col)` separated by spaces, then `</answer>` on a line of its own:

```
<answer>
Cost: 8
Path: (0, 0) (1, 0) (2, 0) (2, 1) (2, 2)
</answer>
```

If the target cannot be reached, the block holds only `No path`.
