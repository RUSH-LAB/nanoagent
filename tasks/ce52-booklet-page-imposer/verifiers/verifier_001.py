"""Use case 001 of ce52-booklet-page-imposer: a 10 page zine, its pages in reading order."""

from booklet import answer, check_answer

PAGES = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
EXPECTED = answer(PAGES)


def check(run):
    return check_answer(run, PAGES)
