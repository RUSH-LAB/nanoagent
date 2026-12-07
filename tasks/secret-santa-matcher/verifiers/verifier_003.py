"""Verifier for secret-santa-matcher case 003: the group, its exclusions as the message states them, and whether it
must be one loop (santa.py)."""

from santa import answer, check_answer

PEOPLE = ['Ava', 'Ben', 'Cleo', 'Dev']
# (giver, receiver) pairs ruled out: couples and households both ways; last year's draw and requests one way.
EXCLUDED = [('Ava', 'Ben'), ('Ava', 'Cleo'), ('Ben', 'Ava'), ('Cleo', 'Ava'), ('Cleo', 'Dev'), ('Dev', 'Cleo')]
ONE_LOOP = True
EXPECTED = answer(PEOPLE, EXCLUDED, ONE_LOOP)


def check(run):
    return check_answer(run, PEOPLE, EXCLUDED, ONE_LOOP, EXPECTED)
