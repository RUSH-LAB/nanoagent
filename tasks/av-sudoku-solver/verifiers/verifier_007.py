"""Use case 007 of av-sudoku-solver: givens with no solution, though no row, column or box repeats a digit."""

from grid import check_grid, solution_lines

# What the screenshot shows: the puzzle's givens, row by row, . for a cell without one.
GIVENS = [
    "2379.....",
    "....3.8.2",
    "....72.9.",
    "9.3.4..1.",
    "4.8..12..",
    "..16.7..4",
    "68.......",
    "......4..",
    ".9....52.",
]
EXPECTED = solution_lines(GIVENS)


def check(run):
    return check_grid(run, GIVENS, EXPECTED)
