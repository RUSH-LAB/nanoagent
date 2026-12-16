"""Verifier for tic-tac-toe-best-move case 008: a fork for X on 4 by 4: no immediate win, but one move makes two threats (ttt.py)."""

from ttt import answer, check_answer

ROWS = ['OO.X', '....', '.XX.', 'O.OX']
EXPECTED = answer(ROWS)


def check(run):
    return check_answer(run, EXPECTED)
