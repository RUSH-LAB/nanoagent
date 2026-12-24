"""Verifier for tic-tac-toe-best-move case 002: the student's board 39, block for X (ttt.py)."""

from ttt import answer, check_answer

ROWS = ['.X.', 'O.O', 'X..']
EXPECTED = answer(ROWS)


def check(run):
    return check_answer(run, EXPECTED)
