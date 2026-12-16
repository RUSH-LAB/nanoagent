"""Verifier for secret-santa-matcher case 002: the group, its exclusions as the message states them, and whether it
must be one loop (santa.py)."""

from santa import answer, check_answer

PEOPLE = ['Darnell', 'Wen', 'Sofia', 'Kofi', 'Hannah', 'Ruth']
# (giver, receiver) pairs ruled out: couples and households both ways; last year's draw and requests one way.
EXCLUDED = [('Darnell', 'Wen'), ('Wen', 'Darnell'), ('Sofia', 'Kofi'), ('Sofia', 'Hannah'), ('Kofi', 'Hannah'), ('Hannah', 'Sofia'), ('Hannah', 'Ruth'), ('Ruth', 'Sofia')]
ONE_LOOP = True
EXPECTED = answer(PEOPLE, EXCLUDED, ONE_LOOP)


def check(run):
    return check_answer(run, PEOPLE, EXCLUDED, ONE_LOOP, EXPECTED)
