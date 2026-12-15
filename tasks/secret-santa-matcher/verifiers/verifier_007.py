"""Verifier for secret-santa-matcher case 007: the group, its exclusions as the message states them, and whether it
must be one loop (santa.py)."""

from santa import answer, check_answer

PEOPLE = ['Ray', 'June', 'Toby', 'Mel', 'Sanjay', 'Ana']
# (giver, receiver) pairs ruled out: couples and households both ways; last year's draw and requests one way.
EXCLUDED = [('Ray', 'June'), ('Ray', 'Toby'), ('June', 'Ray'), ('June', 'Toby'), ('Toby', 'Ray'), ('Toby', 'June'), ('Mel', 'Sanjay'), ('Mel', 'Ray'), ('Mel', 'June'), ('Sanjay', 'Mel'), ('Sanjay', 'June'), ('Sanjay', 'Ray')]
ONE_LOOP = False
# The message calls Ray "Uncle Ray" and June "Aunt June" first: both are the names it gives.
ALIASES = {'Uncle Ray': 'Ray', 'Aunt June': 'June'}
EXPECTED = answer(PEOPLE, EXCLUDED, ONE_LOOP)


def check(run):
    return check_answer(run, PEOPLE, EXCLUDED, ONE_LOOP, EXPECTED, ALIASES)
