"""Use case 009 of crossword-grid-numbering: a 9x9 told in words, black only along both diagonals (an X)."""

from clues import check_answer, expected

SIZE = 9
ROWS = ["".join("#" if c in (r, SIZE - 1 - r) else "." for c in range(SIZE)) for r in range(SIZE)]
EXPECTED = expected(ROWS)


def check(run):
    return check_answer(run, EXPECTED)
