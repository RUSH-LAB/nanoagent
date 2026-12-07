"""Use case 002 of arxiv-daily-digest: the papers first submitted on 2024-03-12 by the people its prompt names, each in the
fields the prompt gives for them."""

from digest import check as check_digest
from digest import solve

PEOPLE = [
    ("Christopher D. Manning", ["computational linguistics"]),
    ("Shuoyao Wang", ["electrical engineering"]),
    ("Yang Liu", ["computational linguistics", "machine learning"]),
    ("Michael I. Jordan", ["computer science", "statistics"]),
    ("Diyi Yang", ["computer science"]),
]
EXPECTED = solve("002", "2024-03-12", PEOPLE)


def check(run):
    return check_digest(run, EXPECTED)
