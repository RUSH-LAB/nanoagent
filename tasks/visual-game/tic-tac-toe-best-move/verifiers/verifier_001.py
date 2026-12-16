"""Verifier for tic-tac-toe-best-move case 001: the student's board 3, fork for X (ttt.py)."""

from ttt import answer, check_answer

ROWS = ['OOX', 'X.O', '.X.']
EXPECTED = answer(ROWS)


def check(run):
    return check_answer(run, EXPECTED)
