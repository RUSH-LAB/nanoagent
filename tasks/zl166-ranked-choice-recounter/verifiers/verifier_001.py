"""Verifier for zl166-ranked-choice-recounter case 001: the instant-runoff count (rcv.py)."""

from rcv import answer, check_answer

CANDIDATES = ['maple', 'oak', 'pine', 'willow']
BALLOTS = [['oak', 'pine'], ['oak', 'maple'], ['oak'], ['pine', 'maple'], ['pine', 'oak'], ['maple', 'pine'], ['maple', 'willow', 'pine'], ['willow', 'maple'], ['pine', 'willow']]
EXPECTED = answer(CANDIDATES, BALLOTS)


def check(run):
    return check_answer(run, EXPECTED)
