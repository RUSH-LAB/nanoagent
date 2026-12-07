"""Use case 005 of ce52-booklet-page-imposer: a 5 page chapbook, its pages in reading order."""

from booklet import answer, check_answer

PAGES = [1, 2, 3, 4, 5]
EXPECTED = answer(PAGES)


def check(run):
    return check_answer(run, PAGES)
