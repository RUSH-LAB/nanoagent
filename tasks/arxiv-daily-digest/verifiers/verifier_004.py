"""Use case 004 of arxiv-daily-digest: the papers first submitted on 2024-02-08 by the people its prompt names, each in the
fields the prompt gives for them."""

from digest import check as check_digest
from digest import solve

PEOPLE = [
    ("Onel L. A. López", ["computer science", "electrical engineering"]),
    ("Jonay I. González Hernández", ["astrophysics"]),
    ("Sergey Levine", ["computer science"]),
    ("Chelsea Finn", ["computer science"]),
    ("Wei Wang", ["software engineering", "computer vision"]),
]
EXPECTED = solve("004", "2024-02-08", PEOPLE)


def check(run):
    return check_digest(run, EXPECTED)
