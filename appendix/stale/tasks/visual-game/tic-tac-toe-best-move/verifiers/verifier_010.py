"""Verifier for tic-tac-toe-best-move case 010: a fork for O on 4 by 4 (ttt.py)."""

from ttt import answer, check_answer

ROWS = ['.O.X', '...X', 'XOOX', '..XO']
EXPECTED = answer(ROWS)


def check(run):
    return check_answer(run, EXPECTED)
