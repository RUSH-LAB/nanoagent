"""Use case 003 of arxiv-daily-digest: the papers first submitted on 2024-05-28 by the people its prompt names, each in the
fields the prompt gives for them."""

from digest import check as check_digest
from digest import solve

PEOPLE = [
    ("Hao Chen", ["computer science"]),
    ("Jie Zhang", ["computer science"]),
    ("Wei Wang", ["computational linguistics"]),
    ("Yang Liu", ["computational linguistics"]),
    ("Ivor W. Tsang", ["computer science"]),
    ("Hongwei B. Li", ["computer vision", "image and video processing"]),
]
EXPECTED = solve("003", "2024-05-28", PEOPLE)


def check(run):
    return check_digest(run, EXPECTED)
