"""Use case 001 of arxiv-daily-digest: the papers first submitted on 2024-03-19 by the people its prompt names, each in the
fields the prompt gives for them."""

from digest import check as check_digest
from digest import solve

PEOPLE = [
    ("Sergey Levine", ["computer science"]),
    ("Chelsea Finn", ["computer science"]),
    ("Noah A. Smith", ["computer science"]),
    ("Wei Wang", ["computer vision"]),
    ("Jun Zhu", ["statistical machine learning"]),
    ("Percy Liang", ["computer science"]),
    ("Weiyao Wang", ["computer science"]),
    ("Faming Liang", ["machine learning"]),
]
EXPECTED = solve("001", "2024-03-19", PEOPLE)


def check(run):
    return check_digest(run, EXPECTED)
