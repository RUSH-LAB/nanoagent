"""Use case 005 of av-sudoku-solver: the screenshot of sudoku-05."""

from grid import check_grid, solution_lines

# What the screenshot shows: the puzzle's givens (black), row by row, . for a cell without one.
GIVENS = [
    "5..8..4..",
    ".92..65..",
    "1.4735..9",
    "2.5......",
    "..95.38.7",
    "38.......",
    ".37.....6",
    "..86.71..",
    "4.6..9...",
]
EXPECTED = solution_lines(GIVENS)


def check(run):
    return check_grid(run, GIVENS, EXPECTED)
