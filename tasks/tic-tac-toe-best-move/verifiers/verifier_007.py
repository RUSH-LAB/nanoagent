"""Verifier for tic-tac-toe-best-move case 007: against X's top-left corner and middle-right edge, only the centre holds the draw (ttt.py)."""

from ttt import answer, check_answer

ROWS = ['XO.', '..X', '...']
EXPECTED = answer(ROWS)


def check(run):
    return check_answer(run, EXPECTED)
