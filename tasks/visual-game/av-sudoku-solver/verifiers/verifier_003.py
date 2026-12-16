"""Use case 003 of av-sudoku-solver: the screenshot of sudoku-03."""

from grid import check_grid, solution_lines

# What the screenshot shows: the puzzle's givens (black), row by row, . for a cell without one.
# Not givens, so not here: the player's own entries (blue), row 2 column 2: 1, row 2 column 4: 2, row 2 column 6: 5, row 3 column 1: 8, row 4 column 6: 1, row 5 column 1: 5, row 5 column 6: 9, row 7 column 3: 1, row 8 column 5: 3, row 1 column 2: 5.
GIVENS = [
    "4.2.13.78",
    "6.7.....3",
    ".3...72..",
    ".......9.",
    ".4.72.81.",
    "....64.5.",
    ".7.59..3.",
    ".8.......",
    "......1..",
]
EXPECTED = solution_lines(GIVENS)


def check(run):
    return check_grid(run, GIVENS, EXPECTED)
