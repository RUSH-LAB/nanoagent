"""Verifier for tic-tac-toe-best-move case 005: the student's board 44, block for O (ttt.py)."""

from ttt import answer, check_answer

ROWS = ['.X..', '.XOO', '..X.', 'O..X']
EXPECTED = answer(ROWS)


def check(run):
    return check_answer(run, EXPECTED)
