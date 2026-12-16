"""Use case 004 of av-sudoku-solver: the screenshot of sudoku-04."""

from grid import check_grid, solution_lines

# What the screenshot shows: the puzzle's givens (black), row by row, . for a cell without one.
# Not givens, so not here: the app's notes (small, grey) in the top rows' empty cells, row 1 column 1: 279; row 1 column 2: 27; row 1 column 3: 2479; row 1 column 8: 1249; row 1 column 9: 1247; row 2 column 1: 2356789; row 2 column 2: 23678; row 2 column 3: 235789; row 2 column 5: 129; row 2 column 6: 1269; row 2 column 7: 2589; row 2 column 8: 1289; row 2 column 9: 127; row 3 column 1: 25689; row 3 column 2: 268; row 3 column 5: 29; row 3 column 6: 269; row 3 column 7: 24589; row 3 column 9: 24.
GIVENS = [
    "...8536..",
    "...4.....",
    "..17...3.",
    ".9..3..7.",
    ".4..6...5",
    ".5.27.1..",
    "........8",
    "..6...359",
    "4.....7..",
]
EXPECTED = solution_lines(GIVENS)


def check(run):
    return check_grid(run, GIVENS, EXPECTED)
