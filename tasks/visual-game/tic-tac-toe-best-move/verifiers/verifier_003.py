"""Verifier for tic-tac-toe-best-move case 003: the student's board 22, draw for O (ttt.py)."""

from ttt import answer, check_answer

ROWS = ['..X', 'X..', '..O']
EXPECTED = answer(ROWS)


def check(run):
    return check_answer(run, EXPECTED)
