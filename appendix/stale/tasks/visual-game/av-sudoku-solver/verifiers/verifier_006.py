"""Use case 006 of av-sudoku-solver: the player's entries in blue, one of them wrong."""

from grid import check_grid, solution_lines

# What the screenshot shows: the puzzle's givens, row by row, . for a cell without one.
GIVENS = [
    "...25.6..",
    "3......1.",
    ".1..73.29",
    ".9.7...6.",
    ".31.9...7",
    "....365..",
    ".79.6....",
    "1.38.....",
    "48..1..7.",
]
EXPECTED = solution_lines(GIVENS)


def check(run):
    return check_grid(run, GIVENS, EXPECTED)
