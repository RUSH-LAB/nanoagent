"""Use case 008 of av-sudoku-solver: an expert puzzle with the player's notes in many cells."""

from grid import check_grid, solution_lines

# What the screenshot shows: the puzzle's givens, row by row, . for a cell without one.
GIVENS = [
    "...9....5",
    "..1.53...",
    "..4.1.28.",
    ".2.89.6..",
    "..5....7.",
    "3......21",
    "2.....9..",
    ".8..2.35.",
    ".........",
]
EXPECTED = solution_lines(GIVENS)


def check(run):
    return check_grid(run, GIVENS, EXPECTED)
