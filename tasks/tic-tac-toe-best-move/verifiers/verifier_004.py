"""Verifier for tic-tac-toe-best-move case 004: the student's board 47, fork for X (ttt.py)."""

from ttt import answer, check_answer

ROWS = ['O...', 'OOOX', 'OX.X', 'X.X.']
EXPECTED = answer(ROWS)


def check(run):
    return check_answer(run, EXPECTED)
