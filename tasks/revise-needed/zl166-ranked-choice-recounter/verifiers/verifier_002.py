"""Verifier for zl166-ranked-choice-recounter case 002: the instant-runoff count (rcv.py)."""

from rcv import answer, check_answer

CANDIDATES = ['Hughes', 'Nakamura', 'Ortiz']
BALLOTS = [['Ortiz', 'Hughes'], ['Ortiz'], ['Nakamura', 'Ortiz'], ['Ortiz', 'Nakamura'], ['Hughes'], ['Ortiz', 'Hughes', 'Nakamura'], ['Ortiz']]
EXPECTED = answer(CANDIDATES, BALLOTS)


def check(run):
    return check_answer(run, EXPECTED)
