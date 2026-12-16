"""Verifier for secret-santa-matcher case 004: the group, its exclusions as the message states them, and whether it
must be one loop (santa.py)."""

from santa import answer, check_answer

PEOPLE = ['Kai', 'Lena', 'Gus', 'Hana', 'Ivan']
# (giver, receiver) pairs ruled out: couples and households both ways; last year's draw and requests one way.
EXCLUDED = [('Kai', 'Lena'), ('Lena', 'Kai'), ('Gus', 'Hana'), ('Gus', 'Ivan'), ('Hana', 'Gus'), ('Hana', 'Ivan'), ('Ivan', 'Gus'), ('Ivan', 'Hana')]
ONE_LOOP = False
EXPECTED = answer(PEOPLE, EXCLUDED, ONE_LOOP)


def check(run):
    return check_answer(run, PEOPLE, EXCLUDED, ONE_LOOP, EXPECTED)
