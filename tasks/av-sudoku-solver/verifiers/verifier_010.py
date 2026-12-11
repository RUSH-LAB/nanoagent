"""Use case 010 of av-sudoku-solver: a dark mode screenshot, givens in white and the player's entries in teal."""

from grid import check_grid, solution_lines

# What the screenshot shows: the puzzle's givens, row by row, . for a cell without one.
GIVENS = [
    ".....6...",
    ".7.3...2.",
    ".6..2..43",
    ".29....68",
    "6.4......",
    "1.....25.",
    "9...3..72",
    "..87.....",
    "...21..3.",
]
EXPECTED = solution_lines(GIVENS)


def check(run):
    return check_grid(run, GIVENS, EXPECTED)
