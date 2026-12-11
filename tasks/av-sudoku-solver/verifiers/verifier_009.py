"""Use case 009 of av-sudoku-solver: a nearly finished easy puzzle, most cells entered by the player in blue."""

from grid import check_grid, solution_lines

# What the screenshot shows: the puzzle's givens, row by row, . for a cell without one.
GIVENS = [
    "..7.64...",
    ".....1359",
    "5.29.36..",
    "72..961..",
    "6........",
    "15...2.4.",
    ".9514..62",
    "..1..8...",
    "8...3..17",
]
EXPECTED = solution_lines(GIVENS)


def check(run):
    return check_grid(run, GIVENS, EXPECTED)
