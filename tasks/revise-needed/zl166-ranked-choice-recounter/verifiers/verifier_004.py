"""Verifier for zl166-ranked-choice-recounter case 004: the instant-runoff count (rcv.py)."""

from rcv import answer, check_answer

CANDIDATES = ['blue', 'green', 'red']
BALLOTS = [['red'], ['red'], ['red'], ['green'], ['green'], ['blue', 'green'], ['blue', 'green'], ['blue'], ['blue'], ['green'], ['red', 'blue']]
EXPECTED = answer(CANDIDATES, BALLOTS)


def check(run):
    return check_answer(run, EXPECTED)
