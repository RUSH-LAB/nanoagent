"""Verifier for tic-tac-toe-best-move case 009: O loses whatever it plays: the best move is the one that loses latest (ttt.py)."""

from ttt import answer, check_answer

ROWS = ['X..O', 'OX.O', 'XX..', 'OX..']
EXPECTED = answer(ROWS)


def check(run):
    return check_answer(run, EXPECTED)
