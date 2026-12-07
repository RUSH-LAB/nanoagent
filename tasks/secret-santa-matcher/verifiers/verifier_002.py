"""Verifier for secret-santa-matcher case 002: the group, its exclusions as the message states them, and whether it
must be one loop (santa.py)."""

from santa import answer, check_answer

PEOPLE = ['Omar', 'Pia', 'Quinn', 'Sam', 'Tess', 'Uma']
# (giver, receiver) pairs ruled out: couples and households both ways; last year's draw and requests one way.
EXCLUDED = [('Omar', 'Pia'), ('Pia', 'Omar'), ('Quinn', 'Sam'), ('Quinn', 'Tess'), ('Sam', 'Tess'), ('Tess', 'Quinn'), ('Tess', 'Uma'), ('Uma', 'Quinn')]
ONE_LOOP = True
EXPECTED = answer(PEOPLE, EXCLUDED, ONE_LOOP)


def check(run):
    return check_answer(run, PEOPLE, EXCLUDED, ONE_LOOP, EXPECTED)
