"""Verifier for secret-santa-matcher case 006: the group, its exclusions as the message states them, and whether it
must be one loop (santa.py)."""

from santa import answer, check_answer

PEOPLE = ['Theo', 'Bri', 'Omar', 'Lucy', 'Dev', 'Nell']
# (giver, receiver) pairs ruled out: couples and households both ways; last year's draw and requests one way.
# Last year's draw rules out only the giver drawing the same receiver again: read both ways, no loop exists.
EXCLUDED = [('Theo', 'Bri'), ('Bri', 'Theo'), ('Omar', 'Lucy'), ('Omar', 'Dev'), ('Lucy', 'Omar'), ('Lucy', 'Nell'), ('Dev', 'Nell'), ('Dev', 'Lucy'), ('Nell', 'Dev'), ('Nell', 'Omar')]
ONE_LOOP = True
EXPECTED = answer(PEOPLE, EXCLUDED, ONE_LOOP)


def check(run):
    return check_answer(run, PEOPLE, EXCLUDED, ONE_LOOP, EXPECTED)
