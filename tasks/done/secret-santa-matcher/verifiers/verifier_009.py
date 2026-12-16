"""Verifier for secret-santa-matcher case 009: the group, its exclusions as the message states them, and whether it
must be one loop (santa.py)."""

from santa import answer, check_answer

PEOPLE = ['Gabe', 'Yuki', 'Marta', 'Owen', 'Sade']
# (giver, receiver) pairs ruled out: couples and households both ways; last year's draw and requests one way.
# Every valid assignment has two people drawing each other, which is allowed since the gifts are not passed round.
EXCLUDED = [('Gabe', 'Yuki'), ('Yuki', 'Owen'), ('Yuki', 'Sade'), ('Marta', 'Sade'), ('Owen', 'Sade'), ('Owen', 'Gabe'), ('Sade', 'Owen'), ('Sade', 'Marta')]
ONE_LOOP = False
EXPECTED = answer(PEOPLE, EXCLUDED, ONE_LOOP)


def check(run):
    return check_answer(run, PEOPLE, EXCLUDED, ONE_LOOP, EXPECTED)
