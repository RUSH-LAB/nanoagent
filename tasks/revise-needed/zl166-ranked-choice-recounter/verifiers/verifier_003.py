"""Verifier for zl166-ranked-choice-recounter case 003: the instant-runoff count (rcv.py)."""

from rcv import answer, check_answer

CANDIDATES = ['Farah', 'Hollis', 'Mateo', 'Tobias']
BALLOTS = [['Farah', 'Mateo'], ['Farah', 'Tobias'], ['Farah'], ['Hollis', 'Mateo'], ['Hollis', 'Tobias'], ['Hollis'], ['Mateo', 'Hollis'], ['Mateo', 'Hollis'], ['Tobias', 'Farah'], ['Tobias', 'Farah']]
EXPECTED = answer(CANDIDATES, BALLOTS)


def check(run):
    return check_answer(run, EXPECTED)
