"""Use case 001 of av-sudoku-solver: the screenshot of sudoku-01."""

from grid import check_grid, solution_lines

# What the screenshot shows: the puzzle's givens (black), row by row, . for a cell without one.
GIVENS = [
    ".79.6.5.8",
    ".6..917.2",
    "....5....",
    "...4.6.21",
    ".8.9.3...",
    ".24.159.6",
    "5....7683",
    "..75.219.",
    "418.39..7",
]
EXPECTED = solution_lines(GIVENS)


def check(run):
    return check_grid(run, GIVENS, EXPECTED)
