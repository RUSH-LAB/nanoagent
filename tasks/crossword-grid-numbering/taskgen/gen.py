"""Writes the grid files of crossword-grid-numbering: each grid's top half (and middle row) is drawn by hand and
the rest is its 180-degree rotation, as in published crosswords. Run from the repo root."""

from pathlib import Path

FILES = Path.cwd() / "tasks/crossword-grid-numbering/use-cases/files"

# Upper halves, middle row included; None marks a grid written out whole (not symmetric).
HALVES = {
    ("002", "sunday_mini.txt"): [
        "...#...",
        "...#...",
        ".......",
        "##...##",
    ],
    ("003", "pattern_v3.txt"): [
        "....#....",
        "....#....",
        "...#.#...",
        "##.....##",
        "...#.#...",
    ],
    ("004", "daily_15x15.txt"): [
        "....#.....#....",
        "....#.....#....",
        "...............",
        "...#....#......",
        "###.....#...###",
        ".....#.....#...",
        "......#...#....",
        "...#.......#...",
    ],
}
WHOLE = {
    ("005", "draft.txt"): [
        "..#....",
        "..#....",
        "#######",
        "....#..",
        "....#.#",
        ".#.....",
        ".#..#..",
    ],
}


def mirror(half):
    n = len(half[0])
    rows = list(half) + [row[::-1] for row in reversed(half[: n - len(half)])]
    assert len(rows) == n and all(len(row) == n for row in rows)
    assert all(rows[r][c] == rows[n - 1 - r][n - 1 - c] for r in range(n) for c in range(n))
    return rows


for (case, name), half in HALVES.items():
    (FILES / case).mkdir(parents=True, exist_ok=True)
    (FILES / case / name).write_text("\n".join(mirror(half)) + "\n", encoding="utf-8")
for (case, name), rows in WHOLE.items():
    (FILES / case).mkdir(parents=True, exist_ok=True)
    (FILES / case / name).write_text("\n".join(rows) + "\n", encoding="utf-8")
print("written")
