"""Use case 002 of av-sudoku-solver: the screenshot of sudoku-02."""

from grid import check_grid, solution_lines

# What the screenshot shows: the puzzle's givens (black), row by row, . for a cell without one.
# Not givens, so not here: the player's own entries (blue), row 1 column 5: 9, row 1 column 6: 2, row 1 column 8: 6, row 1 column 9: 1, row 3 column 8: 8, row 4 column 4: 1, row 6 column 4: 9, row 6 column 5: 7, row 7 column 1: 5, row 7 column 6: 1, row 7 column 8: 4, row 8 column 9: 5, row 9 column 2: 1, row 9 column 8: 2.
GIVENS = [
    "7..8..4..",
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
