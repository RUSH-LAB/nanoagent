"""Checks that no shortest-path-grid case is degenerate: each plausible mistake, another solver, changes at least one
case's answer. Run from tasks/shortest-path-grid/verifiers. With "pool" as argument, reports for each of the
student's puzzles which mistakes it catches."""

import heapq
import importlib
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, ".")
import grid  # noqa: E402

right = grid.solve


def start_free(g, s, t):
    cost, path = right(g, s, t)
    return (None, []) if cost is None else (cost - grid.cell_cost(g, s), path)


def target_free(g, s, t):
    cost, path = right(g, s, t)
    return (None, []) if cost is None else (cost - grid.cell_cost(g, t), path)


def fewest_moves(g, s, t):
    """Breadth first: the cheapest of the paths with the fewest moves."""
    best = {s: (0, grid.cell_cost(g, s))}
    queue = deque([s])
    while queue:
        cell = queue.popleft()
        for step in grid.neighbors(g, cell):
            key = (best[cell][0] + 1, best[cell][1] + grid.cell_cost(g, step))
            if step not in best or key < best[step]:
                if step not in best:
                    queue.append(step)
                best[step] = key
    return (best[t][1], []) if t in best else (None, [])


def diagonal(g, s, t):
    """Dijkstra with the four diagonal moves allowed too."""
    best = {s: grid.cell_cost(g, s)}
    heap = [(best[s], s)]
    while heap:
        cost, cell = heapq.heappop(heap)
        if cell == t:
            return cost, []
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                step = (cell[0] + dr, cell[1] + dc)
                if step != cell and grid.is_open(g, step) and cost + grid.cell_cost(g, step) < best.get(step, 99999):
                    best[step] = cost + grid.cell_cost(g, step)
                    heapq.heappush(heap, (best[step], step))
    return None, []


def greedy(g, s, t):
    """Always step to the cheapest unvisited neighbour; stuck means no path."""
    path, seen = [s], {s}
    while path[-1] != t:
        options = [step for step in grid.neighbors(g, path[-1]) if step not in seen]
        if not options:
            return None, []
        step = min(options, key=lambda c: (grid.cell_cost(g, c), c))
        path.append(step)
        seen.add(step)
    return grid.path_cost(g, path), path


MISTAKES = {"start cell not counted": start_free, "target cell not counted": target_free,
            "fewest moves first": fewest_moves, "diagonal moves": diagonal, "greedy cheapest step": greedy}


def answer(solve, g, s, t):
    cost = solve(g, s, t)[0]
    return "No path" if cost is None else f"Cost: {cost}"


if sys.argv[1:] == ["pool"]:
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "submissions/shortest-path-grid/src/plugin"))
    from puzzles import PUZZLES
    for name, p in PUZZLES.items():
        g, s, t = p["grid"], tuple(p["start"]), tuple(p["target"])
        print(name, [m for m, f in MISTAKES.items() if answer(f, g, s, t) != answer(right, g, s, t)])
    raise SystemExit

results = []
for name, solve in MISTAKES.items():
    changed = []
    for case in ["001", "002", "003", "004", "005"]:
        module = importlib.import_module(f"verifier_{case}")
        start, target = module.START, module.TARGET
        if answer(solve, grid.read_grid(case), start, target) != module.EXPECTED[0]:
            changed.append(case)
    print(f"{name}: changes {changed or 'NOTHING'}")
    results.append(bool(changed))
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
