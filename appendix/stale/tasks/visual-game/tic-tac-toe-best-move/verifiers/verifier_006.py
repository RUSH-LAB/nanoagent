"""Verifier for tic-tac-toe-best-move case 006: X can win at once or block O's bottom row: winning now is the best move (ttt.py)."""

from ttt import answer, check_answer

ROWS = ['XX.', '...', 'OO.']
EXPECTED = answer(ROWS)


def check(run):
    return check_answer(run, EXPECTED)
