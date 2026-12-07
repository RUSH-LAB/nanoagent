"""Verifier for secret-santa-matcher case 001: the group, its exclusions as the message states them, and whether it
must be one loop (santa.py)."""

from santa import answer, check_answer

PEOPLE = ['Rosa', 'Leo', 'Jade', 'Finn', 'Gia', 'Hugo', 'Maya', 'Cyd']
# (giver, receiver) pairs ruled out: couples and households both ways; last year's draw and requests one way.
EXCLUDED = [('Rosa', 'Leo'), ('Rosa', 'Jade'), ('Leo', 'Rosa'), ('Leo', 'Jade'), ('Leo', 'Hugo'), ('Jade', 'Rosa'), ('Jade', 'Leo'), ('Finn', 'Leo'), ('Finn', 'Gia'), ('Gia', 'Finn'), ('Hugo', 'Maya'), ('Maya', 'Hugo'), ('Maya', 'Cyd'), ('Cyd', 'Rosa')]
ONE_LOOP = True
# The message calls Rosa "Grandma Rosa" first: both are the names it gives.
ALIASES = {'Grandma Rosa': 'Rosa'}
EXPECTED = answer(PEOPLE, EXCLUDED, ONE_LOOP)


def check(run):
    return check_answer(run, PEOPLE, EXCLUDED, ONE_LOOP, EXPECTED, ALIASES)
