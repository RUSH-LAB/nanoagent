"""Use case 005 of arxiv-daily-digest: the papers first submitted on 2024-07-02 by the people its prompt names, each in the
fields the prompt gives for them."""

from digest import check as check_digest
from digest import solve

PEOPLE = [
    ("Sergey Levine", ["computer science"]),
    ("Chelsea Finn", ["computer science"]),
    ("Khyathi R. Chandu", ["computational linguistics"]),
    ("Wei Wang", ["computer vision", "machine learning"]),
    ("Nancy F. Chen", ["electrical engineering", "computational linguistics"]),
    ("William Y. Wang", ["computational linguistics"]),
]
EXPECTED = solve("005", "2024-07-02", PEOPLE)


def check(run):
    return check_digest(run, EXPECTED)
