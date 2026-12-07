"""Verifier for secret-santa-matcher case 003: the group, its exclusions as the message states them, and whether it
must be one loop (santa.py)."""

from santa import answer, check_answer

PEOPLE = ['Marisol', 'Pete', 'Aisha', 'Jun']
# (giver, receiver) pairs ruled out: couples and households both ways; last year's draw and requests one way.
EXCLUDED = [('Marisol', 'Pete'), ('Marisol', 'Aisha'), ('Pete', 'Marisol'), ('Aisha', 'Marisol'), ('Aisha', 'Jun'), ('Jun', 'Aisha')]
ONE_LOOP = True
EXPECTED = answer(PEOPLE, EXCLUDED, ONE_LOOP)


def check(run):
    return check_answer(run, PEOPLE, EXCLUDED, ONE_LOOP, EXPECTED)
