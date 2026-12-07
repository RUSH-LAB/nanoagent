"""Write the level files of av-maze-path's five cases and check that every plausible mistake changes some case's answer.

Run: <repo>/.venv/bin/python gen.py <repo>
"""

import sys
from collections import deque
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/av-maze-path"
sys.path.insert(0, str(TASK / "verifiers"))
sys.path.insert(0, str(REPO / "submissions/av-maze-path/src"))
sys.path.insert(0, str(REPO / "submissions/av-maze-path"))
import route  # noqa: E402
from plugin.mazes import MAZES  # noqa: E402


def edit(rows, changes):
    rows = [list(line) for line in rows]
    for (r, c), tile in changes.items():
        assert rows[r][c] in ".#", (r, c, rows[r][c])
        rows[r][c] = tile
    return ["".join(line) for line in rows]


ARENA = [
    "##############",
    "#S...........#",
    "#............#",
    "#..........~.#",
    "#~~~~~~~~~~~.#",
    "#....~~......#",
    "#............#",
    "#G...........#",
    "##############",
]
LEVELS = {
    "001": ("level3.txt", edit(MAZES["maze-03"], {(5, 9): "+", (11, 3): "+"})),
    "002": ("crypt.txt", edit(MAZES["maze-05"], {(11, 10): "~", (9, 6): "~", (3, 5): "+"})),
    "003": ("sewers.txt", edit(MAZES["maze-02"], {(6, 1): "~", (7, 1): "~", (1, 4): "+", (3, 9): "+"})),
    "004": ("keep_level.txt", edit(MAZES["maze-04"], {(1, 2): "+", (3, 7): "+", (7, 9): "+", (15, 9): "+", (19, 18): "+"})),
    "005": ("arena.txt", ARENA),
}


def solve(rows, mistake=None):
    """Steps of the shortest walk from S to G (None if unreachable) under ``mistake``."""
    walk = {"#"} if mistake == "water-walkable" else {"#", "~", "+"} if mistake == "door-blocks" else {"#", "~"}
    steps = [(-1, 0), (1, 0), (0, -1), (0, 1)] + ([(-1, -1), (-1, 1), (1, -1), (1, 1)] if mistake == "diagonal" else [])
    start = next((r, c) for r, line in enumerate(rows) for c, ch in enumerate(line) if ch == "S")
    seen = {start: 0}
    todo = deque([start])
    while todo:
        r, c = todo.popleft()
        if rows[r][c] == "G":
            return seen[(r, c)] + (1 if mistake == "counts-cells" else 0)
        for dr, dc in steps:
            n = (r + dr, c + dc)
            if 0 <= n[0] < len(rows) and 0 <= n[1] < len(rows[0]) and rows[n[0]][n[1]] not in walk and n not in seen:
                seen[n] = seen[(r, c)] + 1
                todo.append(n)
    return None


for case, (name, rows) in LEVELS.items():
    folder = TASK / "use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text("\n".join(rows) + "\n", encoding="utf-8")
    want = route.expected(case, name)
    assert want[0] == f"Steps: {solve(rows) if solve(rows) is not None else 'none'}", (case, want)
    print(case, name, want[0], {m: solve(rows, m) for m in ("water-walkable", "door-blocks", "diagonal", "counts-cells")})

for mistake in ("water-walkable", "door-blocks", "diagonal", "counts-cells"):
    hits = [case for case, (_, rows) in LEVELS.items() if solve(rows, mistake) != solve(rows)]
    assert hits, f"no case catches {mistake}"
    print(f"{mistake:16} caught by {', '.join(hits)}")
