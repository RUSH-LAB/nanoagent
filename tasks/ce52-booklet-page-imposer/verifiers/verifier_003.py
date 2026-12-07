"""Use case 003 of ce52-booklet-page-imposer: pages 5 to 16 of a manual PDF, its pages in reading order."""

from booklet import answer, check_answer

PAGES = [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]
EXPECTED = answer(PAGES)


def check(run):
    return check_answer(run, PAGES)
