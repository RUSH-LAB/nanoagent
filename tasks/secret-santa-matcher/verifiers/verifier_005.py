"""Verifier for secret-santa-matcher case 005: the group, its exclusions as the message states them, and whether it
must be one loop (santa.py)."""

from santa import answer, check_answer

PEOPLE = ['Eli', 'Kira', 'Nico', 'Zoe', 'Ari', 'Bea', 'Jon']
# (giver, receiver) pairs ruled out: couples and households both ways; last year's draw and requests one way.
EXCLUDED = [('Eli', 'Kira'), ('Kira', 'Eli'), ('Nico', 'Zoe'), ('Zoe', 'Jon'), ('Ari', 'Bea'), ('Bea', 'Ari'), ('Jon', 'Eli')]
ONE_LOOP = False
EXPECTED = answer(PEOPLE, EXCLUDED, ONE_LOOP)


def check(run):
    return check_answer(run, PEOPLE, EXCLUDED, ONE_LOOP, EXPECTED)
