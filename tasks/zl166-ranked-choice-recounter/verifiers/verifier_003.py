"""Verifier for zl166-ranked-choice-recounter case 003: the instant-runoff count (rcv.py)."""

from rcv import answer, check_answer

CANDIDATES = ['anna', 'bea', 'cal', 'dirk']
BALLOTS = [['anna', 'cal'], ['anna', 'dirk'], ['anna'], ['bea', 'cal'], ['bea', 'dirk'], ['bea'], ['cal', 'bea'], ['cal', 'bea'], ['dirk', 'anna'], ['dirk', 'anna']]
EXPECTED = answer(CANDIDATES, BALLOTS)


def check(run):
    return check_answer(run, EXPECTED)
