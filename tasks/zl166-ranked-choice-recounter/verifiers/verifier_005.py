"""Verifier for zl166-ranked-choice-recounter case 005: the instant-runoff count (rcv.py)."""

from rcv import answer, ballots_file, check_answer

CANDIDATES = ['kim', 'lee', 'park']
BALLOTS = ballots_file("005", "ballots.csv")
EXPECTED = answer(CANDIDATES, BALLOTS)


def check(run):
    return check_answer(run, EXPECTED)
